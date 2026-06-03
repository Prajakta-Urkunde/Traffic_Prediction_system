"""
FastAPI Backend for Traffic Prediction System

This module provides REST API endpoints for traffic data, violation risk,
heatmap generation, and signal optimization.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import asyncio
import logging
from datetime import datetime, timedelta
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_generation.traffic_data_simulator import TrafficDataSimulator
from ml_models.violation_predictor import predict_violation
from heatmap_generator.risk_heatmap import ViolationRiskHeatmapGenerator, IntersectionData, HeatmapConfig
from reinforcement_learning.traffic_signal_env import create_traffic_signal_env
from reinforcement_learning.q_learning_agent import create_q_learning_agent
from road_network.network_model import create_sample_network
from traci_integration import TraCISimulationManager, get_simulation_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Traffic Prediction System API",
    description="Intelligent Urban Traffic Violation Prediction & Prevention Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for system components
traffic_simulator = None
heatmap_generator = None
signal_env = None
signal_agent = None
road_network = None

# Pydantic models for API requests/responses
class TrafficDataPoint(BaseModel):
    intersection_id: str
    timestamp: datetime
    vehicle_count: int
    average_speed: float
    congestion_level: str
    weather_condition: str
    violation_probability: float

class TrafficDataResponse(BaseModel):
    data: List[TrafficDataPoint]
    total_count: int
    generated_at: datetime
    metadata: Dict[str, Any]

class ViolationRiskPoint(BaseModel):
    intersection_id: str
    name: str
    latitude: float
    longitude: float
    violation_probability: float
    risk_score: float
    traffic_density: float
    congestion_level: str
    timestamp: datetime

class ViolationRiskResponse(BaseModel):
    intersections: List[ViolationRiskPoint]
    total_count: int
    high_risk_count: int
    average_risk: float
    generated_at: datetime

class HeatmapDataResponse(BaseModel):
    metadata: Dict[str, Any]
    heatmap_grid: Dict[str, Any]
    intersections: List[Dict[str, Any]]
    config: Dict[str, Any]

class SignalOptimizationRequest(BaseModel):
    intersection_id: str
    optimization_episodes: int = Field(default=100, ge=10, le=1000)
    traffic_scenario: str = Field(default="normal", pattern="^(normal|rush_hour|light_traffic|heavy_traffic)$")
    optimization_target: str = Field(default="balanced", pattern="^(congestion|violations|balanced)$")

class SignalOptimizationResponse(BaseModel):
    optimization_id: str
    intersection_id: str
    status: str
    progress: float
    results: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

class SystemStatusResponse(BaseModel):
    status: str
    uptime: float
    active_optimizations: int
    total_intersections: int
    last_data_update: datetime
    system_health: Dict[str, str]

# Background task storage
optimization_tasks = {}

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize system components on startup"""
    global traffic_simulator, heatmap_generator, signal_env, signal_agent, road_network
    
    logger.info("Starting Traffic Prediction System API...")
    
    try:
        # Initialize traffic simulator
        traffic_simulator = TrafficDataSimulator()
        logger.info("Traffic simulator initialized")
        
        # Initialize road network
        road_network = create_sample_network()
        logger.info("Road network initialized")
        
        # Initialize heatmap generator
        heatmap_config = HeatmapConfig(
            grid_size=50,
            interpolation_method='cubic',
            color_scheme='viridis',
            opacity=0.7
        )
        heatmap_generator = ViolationRiskHeatmapGenerator(heatmap_config)
        logger.info("Heatmap generator initialized")
        
        # Initialize signal optimization environment
        signal_env = create_traffic_signal_env(road_network, 'INT_001')
        # Initialize the environment state
        signal_env.reset()
        signal_agent = create_q_learning_agent(
            state_size=signal_env.get_state_space_size(),
            action_size=signal_env.get_action_space_size()
        )
        logger.info("Signal optimization environment initialized")
        
        logger.info("✅ All system components initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize system components: {e}")
        raise

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Traffic Prediction System API...")

# Dependency to check system status
async def get_system_status():
    """Get current system status"""
    return {
        "status": "healthy",
        "active_optimizations": len(optimization_tasks),
        "system_health": {
            "traffic_simulator": "healthy" if traffic_simulator else "unhealthy",
            "heatmap_generator": "healthy" if heatmap_generator else "unhealthy",
            "signal_optimizer": "healthy" if signal_env and signal_agent else "unhealthy"
        }
    }

# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Traffic Prediction System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=SystemStatusResponse)
async def health_check(status: Dict[str, Any] = Depends(get_system_status)):
    """Health check endpoint"""
    return SystemStatusResponse(
        status=status["status"],
        uptime=0.0,  # TODO: Implement uptime tracking
        active_optimizations=status["active_optimizations"],
        total_intersections=len(road_network.nodes) if road_network else 0,
        last_data_update=datetime.now(),
        system_health=status["system_health"]
    )

@app.get("/api/v1/traffic", response_model=TrafficDataResponse)
async def get_traffic_data_v1(
    limit: int = 100,
    intersection_id: Optional[str] = None,
    city: str = "New York",
    timeRange: str = "24h"
):
    """Get traffic data (v1 endpoint for frontend compatibility)"""
    return await get_traffic_data(limit, intersection_id)

@app.get("/traffic-data", response_model=TrafficDataResponse)
async def get_traffic_data(
    limit: int = 100,
    intersection_id: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None
):
    """
    Get simulated traffic data
    
    Args:
        limit: Maximum number of records to return
        intersection_id: Filter by specific intersection
        start_time: Filter by start time
        end_time: Filter by end time
    """
    try:
        # Generate traffic data
        if not traffic_simulator:
            raise HTTPException(status_code=503, detail="Traffic simulator not available")
        
        # Generate sample data (in production, this would come from database)
        sample_data = []
        
        # Get intersection IDs
        if intersection_id:
            intersection_ids = [intersection_id]
        else:
            intersection_ids = list(road_network.nodes.keys()) if road_network else ['INT_001', 'INT_002', 'INT_003']
        
        # Generate data for each intersection
        for int_id in intersection_ids:
            for i in range(min(limit // len(intersection_ids), 20)):  # 20 records per intersection
                timestamp = datetime.now() - timedelta(minutes=i*5)
                
                # Simulate traffic metrics
                import random
                vehicle_count = random.randint(20, 150)
                average_speed = random.uniform(15, 60)
                congestion_level = random.choice(['low', 'medium', 'high', 'severe'])
                weather_condition = random.choice(['clear', 'cloudy', 'rain', 'snow', 'fog'])
                
                # Calculate violation probability using ML model
                features = {
                    'vehicle_count': vehicle_count,
                    'average_speed': average_speed,
                    'congestion_level': congestion_level,
                    'weather_condition': weather_condition,
                    'hour_of_day': timestamp.hour
                }
                
                try:
                    violation_probability = predict_violation(features)
                except:
                    violation_probability = random.uniform(0.1, 0.8)
                
                data_point = TrafficDataPoint(
                    intersection_id=int_id,
                    timestamp=timestamp,
                    vehicle_count=vehicle_count,
                    average_speed=average_speed,
                    congestion_level=congestion_level,
                    weather_condition=weather_condition,
                    violation_probability=violation_probability
                )
                
                sample_data.append(data_point)
        
        # Apply filters
        if start_time:
            sample_data = [d for d in sample_data if d.timestamp >= start_time]
        
        if end_time:
            sample_data = [d for d in sample_data if d.timestamp <= end_time]
        
        # Sort by timestamp
        sample_data.sort(key=lambda x: x.timestamp, reverse=True)
        
        # Apply limit
        sample_data = sample_data[:limit]
        
        return TrafficDataResponse(
            data=sample_data,
            total_count=len(sample_data),
            generated_at=datetime.now(),
            metadata={
                "limit": limit,
                "intersection_id": intersection_id,
                "start_time": start_time,
                "end_time": end_time,
                "total_intersections": len(intersection_ids)
            }
        )
        
    except Exception as e:
        logger.error(f"Error generating traffic data: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/api/v1/predictions")
async def get_predictions_v1():
    """Get violation predictions (v1 endpoint for frontend compatibility)"""
    try:
        # Generate sample predictions data
        predictions = {
            "predictions": {
                "high_risk_intersections": [
                    {
                        "intersection_id": "INT_001",
                        "location": "Times Square",
                        "predicted_probability": 0.85,
                        "risk_level": "high",
                        "latitude": 40.7580,
                        "longitude": -73.9855
                    },
                    {
                        "intersection_id": "INT_002",
                        "location": "Grand Central",
                        "predicted_probability": 0.72,
                        "risk_level": "high",
                        "latitude": 40.7527,
                        "longitude": -73.9772
                    }
                ],
                "medium_risk_intersections": [
                    {
                        "intersection_id": "INT_003",
                        "location": "Empire State",
                        "predicted_probability": 0.45,
                        "risk_level": "medium",
                        "latitude": 40.7484,
                        "longitude": -73.9857
                    }
                ],
                "low_risk_intersections": [
                    {
                        "intersection_id": "INT_004",
                        "location": "Central Park S",
                        "predicted_probability": 0.15,
                        "risk_level": "low",
                        "latitude": 40.7654,
                        "longitude": -73.9812
                    }
                ]
            },
            "timestamp": datetime.now().isoformat(),
            "model_version": "1.0.0"
        }
        return predictions
    except Exception as e:
        logger.error(f"Error generating predictions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/violation-risk", response_model=ViolationRiskResponse)
async def get_violation_risk(
    intersection_id: Optional[str] = None,
    risk_threshold: float = 0.5
):
    """
    Get violation probability for each intersection
    
    Args:
        intersection_id: Filter by specific intersection
        risk_threshold: Filter by risk threshold
    """
    try:
        if not road_network:
            raise HTTPException(status_code=503, detail="Road network not available")
        
        # Get intersection IDs
        if intersection_id:
            intersection_ids = [intersection_id]
        else:
            intersection_ids = list(road_network.nodes.keys())
        
        violation_data = []
        high_risk_count = 0
        total_risk = 0.0
        
        # Generate violation risk data for each intersection
        for int_id in intersection_ids:
            if int_id in road_network.nodes:
                node = road_network.nodes[int_id]
                
                # Create intersection data
                intersection = ViolationRiskPoint(
                    intersection_id=int_id,
                    name=node.name,
                    latitude=node.latitude,
                    longitude=node.longitude,
                    violation_probability=node.violation_probability,
                    risk_score=node.risk_score,
                    traffic_density=node.traffic_density,
                    congestion_level=node.congestion_level.value,
                    timestamp=datetime.now()
                )
                
                violation_data.append(intersection)
                
                total_risk += node.risk_score
                if node.risk_score >= risk_threshold:
                    high_risk_count += 1
        
        # Sort by risk score (descending)
        violation_data.sort(key=lambda x: x.risk_score, reverse=True)
        
        return ViolationRiskResponse(
            intersections=violation_data,
            total_count=len(violation_data),
            high_risk_count=high_risk_count,
            average_risk=total_risk / len(violation_data) if violation_data else 0,
            generated_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error generating violation risk data: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/api/v1/heatmap")
async def get_heatmap_data_v1(
    city: str = "New York",
    timeRange: str = "1h"
):
    """Get heatmap data (v1 endpoint for frontend compatibility)"""
    return await get_heatmap_data(grid_size=50, color_scheme="viridis")

@app.get("/heatmap", response_model=HeatmapDataResponse)
async def get_heatmap_data(
    grid_size: int = 50,
    color_scheme: str = "viridis",
    include_intersections: bool = True
):
    """
    Return heatmap JSON data
    
    Args:
        grid_size: Size of the interpolation grid
        color_scheme: Color scheme for the heatmap
        include_intersections: Whether to include individual intersection data
    """
    try:
        if not heatmap_generator or not road_network:
            raise HTTPException(status_code=503, detail="Heatmap generator not available")
        
        # Update heatmap generator config
        heatmap_generator.config.grid_size = grid_size
        heatmap_generator.config.color_scheme = color_scheme
        
        # Clear existing intersections and add current ones
        heatmap_generator.intersections.clear()
        
        for node_id, node in road_network.nodes.items():
            intersection = IntersectionData(
                intersection_id=node_id,
                name=node.name,
                latitude=node.latitude,
                longitude=node.longitude,
                violation_probability=node.violation_probability,
                traffic_density=node.traffic_density,
                vehicle_count=node.vehicle_count,
                average_speed=node.average_speed,
                congestion_level=node.congestion_level.value,
                timestamp=datetime.now()
            )
            heatmap_generator.add_intersection(intersection)
        
        # Generate heatmap data
        heatmap_data = heatmap_generator.generate_heatmap_data()
        
        # Prepare response
        response_data = HeatmapDataResponse(
            metadata=heatmap_data['metadata'],
            heatmap_grid=heatmap_data['heatmap_grid'],
            intersections=heatmap_data['intersections'] if include_intersections else [],
            config=heatmap_data['config']
        )
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error generating heatmap data: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/optimize-signal", response_model=SignalOptimizationResponse)
async def optimize_signal(
    request: SignalOptimizationRequest,
    background_tasks: BackgroundTasks
):
    """
    Run reinforcement learning signal optimization
    
    Args:
        request: Signal optimization request
    """
    try:
        if not signal_env or not signal_agent:
            raise HTTPException(status_code=503, detail="Signal optimizer not available")
        
        # Generate unique optimization ID
        optimization_id = f"opt_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{request.intersection_id}"
        
        # Create initial response
        response = SignalOptimizationResponse(
            optimization_id=optimization_id,
            intersection_id=request.intersection_id,
            status="queued",
            progress=0.0,
            started_at=datetime.now()
        )
        
        # Store optimization task
        optimization_tasks[optimization_id] = response
        
        # Add background task
        background_tasks.add_task(
            run_signal_optimization,
            optimization_id,
            request
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error starting signal optimization: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/optimize-signal/{optimization_id}", response_model=SignalOptimizationResponse)
async def get_optimization_status(optimization_id: str):
    """
    Get status of signal optimization task
    
    Args:
        optimization_id: ID of the optimization task
    """
    if optimization_id not in optimization_tasks:
        raise HTTPException(status_code=404, detail="Optimization task not found")
    
    return optimization_tasks[optimization_id]

@app.get("/optimize-signal/{optimization_id}/results")
async def get_optimization_results(optimization_id: str):
    """
    Get detailed results of completed optimization
    
    Args:
        optimization_id: ID of the optimization task
    """
    if optimization_id not in optimization_tasks:
        raise HTTPException(status_code=404, detail="Optimization task not found")
    
    task = optimization_tasks[optimization_id]
    
    if task.status != "completed":
        raise HTTPException(status_code=400, detail="Optimization not completed")
    
    if not task.results:
        raise HTTPException(status_code=404, detail="Results not available")
    
    return task.results

@app.get("/predict/sample")
async def get_sample_prediction():
    """Get sample prediction for ML card"""
    return {
        "predicted_probability": 0.75,
        "risk_level": "high",
        "location": "Times Square",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/intersections", response_model=List[Dict[str, Any]])
async def get_intersections_v1():
    """Get intersections (v1 endpoint)"""
    return await get_intersections()

@app.get("/intersections", response_model=List[Dict[str, Any]])
async def get_intersections():
    """Get list of all intersections"""
    if not road_network:
        raise HTTPException(status_code=503, detail="Road network not available")
    
    intersections = []
    for node_id, node in road_network.nodes.items():
        intersections.append({
            "intersection_id": node_id,
            "name": node.name,
            "latitude": node.latitude,
            "longitude": node.longitude,
            "capacity": node.capacity,
            "current_metrics": {
                "traffic_density": node.traffic_density,
                "violation_probability": node.violation_probability,
                "risk_score": node.risk_score,
                "congestion_level": node.congestion_level.value,
                "vehicle_count": node.vehicle_count,
                "average_speed": node.average_speed
            }
        })
    
    return intersections

@app.get("/system/stats", response_model=Dict[str, Any])
async def get_system_statistics():
    """Get system-wide statistics"""
    try:
        if not road_network:
            raise HTTPException(status_code=503, detail="Road network not available")
        
        # Calculate statistics
        total_intersections = len(road_network.nodes)
        total_edges = len(road_network.edges)
        
        # Traffic statistics
        total_vehicles = sum(node.vehicle_count for node in road_network.nodes.values())
        avg_speed = np.mean([node.average_speed for node in road_network.nodes.values()])
        avg_density = np.mean([node.traffic_density for node in road_network.nodes.values()])
        
        # Risk statistics
        risk_scores = [node.risk_score for node in road_network.nodes.values()]
        avg_risk = np.mean(risk_scores)
        high_risk_count = len([r for r in risk_scores if r > 0.7])
        
        # Congestion distribution
        congestion_levels = {}
        for node in road_network.nodes.values():
            level = node.congestion_level.value
            congestion_levels[level] = congestion_levels.get(level, 0) + 1
        
        return {
            "network": {
                "total_intersections": total_intersections,
                "total_edges": total_edges,
                "network_density": nx.density(road_network.graph) if total_intersections > 0 else 0
            },
            "traffic": {
                "total_vehicles": int(total_vehicles),
                "average_speed": float(avg_speed),
                "average_density": float(avg_density),
                "total_capacity": sum(node.capacity for node in road_network.nodes.values())
            },
            "risk": {
                "average_risk_score": float(avg_risk),
                "high_risk_intersections": high_risk_count,
                "max_risk_score": float(max(risk_scores)) if risk_scores else 0,
                "min_risk_score": float(min(risk_scores)) if risk_scores else 0
            },
            "congestion_distribution": congestion_levels,
            "active_optimizations": len(optimization_tasks),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error generating system statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Background task for signal optimization
async def run_signal_optimization(optimization_id: str, request: SignalOptimizationRequest):
    """Run signal optimization in background"""
    try:
        # Update task status
        optimization_tasks[optimization_id].status = "running"
        optimization_tasks[optimization_id].progress = 0.1
        
        # Configure environment for optimization
        if not signal_env or not signal_agent:
            raise Exception("Signal optimizer not available")
        
        # Update intersection metrics for optimization
        if request.intersection_id in road_network.nodes:
            node = road_network.nodes[request.intersection_id]
            signal_env.update_intersection_metrics(
                request.intersection_id,
                node.vehicle_count,
                node.average_speed
            )
        
        # Run optimization
        logger.info(f"Starting signal optimization for {request.intersection_id}")
        
        training_rewards = []
        episodes_completed = 0
        
        for episode in range(request.optimization_episodes):
            # Update progress
            progress = (episode + 1) / request.optimization_episodes
            optimization_tasks[optimization_id].progress = 0.1 + (progress * 0.8)
            
            # Run one episode
            state = signal_env.reset()
            episode_reward = 0
            
            for step in range(200):  # Max 200 steps per episode
                action = signal_agent.get_action(state, training=True)
                next_state, reward, done, info = signal_env.step(action)
                
                # Learn from experience
                signal_agent.learn(state, action, reward, next_state, done)
                
                episode_reward += reward
                state = next_state
                
                if done:
                    break
            
            training_rewards.append(episode_reward)
            episodes_completed += 1
        
        # Calculate optimization results
        avg_reward = np.mean(training_rewards)
        final_reward = training_rewards[-1] if training_rewards else 0
        improvement = (final_reward - training_rewards[0]) if len(training_rewards) > 1 else 0
        
        # Get optimized signal timing
        final_state = signal_env.get_state_vector()
        q_values = signal_agent.get_q_values(final_state)
        best_action = np.argmax(q_values)
        
        results = {
            "optimization_parameters": {
                "episodes": request.optimization_episodes,
                "traffic_scenario": request.traffic_scenario,
                "optimization_target": request.optimization_target
            },
            "performance": {
                "average_reward": float(avg_reward),
                "final_reward": float(final_reward),
                "improvement": float(improvement),
                "episodes_completed": episodes_completed,
                "training_rewards": [float(r) for r in training_rewards]
            },
            "optimized_policy": {
                "best_action": int(best_action),
                "action_name": ["INCREASE_GREEN", "DECREASE_GREEN", "MAINTAIN_TIMING", "EXTEND_GREEN", "SKIP_PHASE"][best_action],
                "q_values": [float(q) for q in q_values],
                "final_state_metrics": {
                    "traffic_density": float(signal_env.current_state.traffic_density) if signal_env.current_state else 0,
                    "violation_probability": float(signal_env.current_state.violation_probability) if signal_env.current_state else 0,
                    "congestion_level": signal_env.current_state.congestion_level.value if signal_env.current_state else "unknown"
                }
            },
            "recommendations": generate_optimization_recommendations(avg_reward, improvement)
        }
        
        # Update task status
        optimization_tasks[optimization_id].status = "completed"
        optimization_tasks[optimization_id].progress = 1.0
        optimization_tasks[optimization_id].results = results
        optimization_tasks[optimization_id].completed_at = datetime.now()
        
        logger.info(f"Signal optimization completed for {request.intersection_id}")
        
    except Exception as e:
        logger.error(f"Error in signal optimization: {e}")
        optimization_tasks[optimization_id].status = "failed"
        optimization_tasks[optimization_id].error_message = str(e)
        optimization_tasks[optimization_id].completed_at = datetime.now()

def generate_optimization_recommendations(avg_reward: float, improvement: float) -> List[str]:
    """Generate recommendations based on optimization results"""
    recommendations = []
    
    if avg_reward > 15:
        recommendations.append("Excellent performance achieved. Consider deploying this policy.")
    elif avg_reward > 10:
        recommendations.append("Good performance achieved. Further optimization may provide marginal benefits.")
    elif avg_reward > 5:
        recommendations.append("Moderate performance. Consider adjusting optimization parameters.")
    else:
        recommendations.append("Poor performance. Review traffic conditions and optimization parameters.")
    
    if improvement > 5:
        recommendations.append("Significant improvement achieved during optimization.")
    elif improvement < -2:
        recommendations.append("Performance degraded during optimization. Review optimization strategy.")
    
    recommendations.append("Monitor real-world performance after deployment.")
    recommendations.append("Consider periodic retraining with updated traffic data.")
    
    return recommendations

# SUMO Simulation Endpoints
@app.post("/simulation/start")
async def start_simulation():
    """Connect to running SUMO simulation"""
    try:
        manager = get_simulation_manager()
        success = manager.connect()
        if success:
            return {"status": "success", "message": "Connected to SUMO"}
        return {"status": "error", "message": "Failed to connect to SUMO"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/simulation/stop")
async def stop_simulation():
    """Disconnect from SUMO simulation"""
    try:
        manager = get_simulation_manager()
        success = manager.disconnect()
        if success:
            return {"status": "success", "message": "Disconnected from SUMO"}
        return {"status": "error", "message": "Failed to disconnect"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/simulation/live-data")
async def get_live_simulation_data():
    """Get live traffic data from running SUMO simulation"""
    try:
        manager = get_simulation_manager()
        
        # Step simulation to advance state
        manager.step_simulation()
        
        # Read metrics from simulation
        metrics = manager.get_traffic_metrics()
        
        return {
            "vehicle_count": metrics.vehicle_count,
            "traffic_density": metrics.traffic_density,
            "average_speed": metrics.average_speed,
            "waiting_time": metrics.waiting_time,
            "congestion_level": metrics.congestion_level,
            "signal_status": metrics.signal_status,
            "timestamp": metrics.timestamp
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Import numpy for calculations
import numpy as np
import networkx as nx

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
