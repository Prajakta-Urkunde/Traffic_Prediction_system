#!/usr/bin/env python3
"""
FastAPI Backend for Traffic Violation Prediction
Serves ML model predictions via REST API
"""

import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime, time
import json
import os
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Traffic Violation Prediction API",
    description="API for predicting traffic violation risk using machine learning",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Global variables for model
model = None
scaler = None
feature_columns = None
model_metadata = None
model_loaded = False

# Enums for better validation
class VehicleType(str, Enum):
    CAR = "car"
    TRUCK = "truck"
    MOTORCYCLE = "motorcycle"
    BUS = "bus"

class ViolationType(str, Enum):
    SPEEDING = "speeding"
    RED_LIGHT = "red_light"
    PARKING = "parking"
    ILLEGAL_TURN = "illegal_turn"

class LocationType(str, Enum):
    DOWNTOWN = "downtown"
    HIGHWAY = "highway"
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"

class WeatherCondition(str, Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    SNOWY = "snowy"
    FOGGY = "foggy"

class RoadCondition(str, Enum):
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    VERY_POOR = "very_poor"

class TrafficDensity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

# Pydantic models for request/response
class TrafficData(BaseModel):
    """Input data for traffic violation prediction"""
    vehicle_count: int = Field(..., ge=1, le=1000, description="Number of vehicles")
    vehicle_type: VehicleType = Field(..., description="Type of vehicle")
    location: LocationType = Field(..., description="Location type")
    speed_limit: int = Field(..., ge=5, le=100, description="Speed limit in mph")
    actual_speed: int = Field(..., ge=0, le=200, description="Actual speed in mph")
    violation_type: ViolationType = Field(..., description="Type of violation")
    weather: WeatherCondition = Field(..., description="Weather conditions")
    road_condition: RoadCondition = Field(..., description="Road condition")
    traffic_density: TrafficDensity = Field(..., description="Traffic density")
    timestamp: Optional[datetime] = Field(None, description="Timestamp of observation")
    fine_amount: Optional[float] = Field(None, ge=0, description="Fine amount (optional)")

class PredictionResponse(BaseModel):
    """Response model for prediction results"""
    success: bool
    prediction: int
    risk_level: str
    confidence: float
    probabilities: Dict[str, float]
    timestamp: datetime
    model_info: Dict[str, Any]

class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    model_loaded: bool
    model_type: Optional[str] = None
    accuracy: Optional[float] = None
    uptime: str
    version: str

class BatchPredictionRequest(BaseModel):
    """Request for batch predictions"""
    predictions: List[TrafficData]

class BatchPredictionResponse(BaseModel):
    """Response for batch predictions"""
    success: bool
    total_predictions: int
    results: List[PredictionResponse]
    processing_time: float

def load_model():
    """Load the trained model and scaler"""
    global model, scaler, feature_columns, model_metadata, model_loaded
    
    try:
        if not os.path.exists('traffic_model.pkl'):
            logger.error("Model file 'traffic_model.pkl' not found!")
            return False
        
        # Load the model
        model_data = joblib.load('traffic_model.pkl')
        
        model = model_data['model']
        scaler = model_data['scaler']
        feature_columns = model_data['feature_columns']
        model_metadata = model_data.get('model_metadata', {})
        
        model_loaded = True
        
        logger.info(f"Model loaded successfully: {model_data.get('model_name', 'Unknown')}")
        logger.info(f"Features: {len(feature_columns)}")
        logger.info(f"Accuracy: {model_metadata.get('accuracy', 'N/A')}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        model_loaded = False
        return False

def encode_categorical_data(data: TrafficData) -> Dict[str, Any]:
    """Encode categorical data to match model features"""
    
    # Initialize with default values
    encoded = {
        'fine_amount': 150.0,  # Default fine amount
        'speed_limit': data.speed_limit,
        'actual_speed': data.actual_speed,
        'location_Downtown': 0,
        'location_Highway': 0,
        'violation_type_Parking': 0,
        'violation_type_Red_Light': 0,
        'violation_type_Speeding': 0,
        'vehicle_type_Car': 0,
        'vehicle_type_Motorcycle': 0,
        'vehicle_type_Truck': 0,
        'weather_encoded': 1,
        'road_condition_encoded': 1,
        'traffic_density_encoded': 1,
        'hour': 12,
        'day_of_week': 0,
        'day_of_month': 1,
        'month': 1,
        'quarter': 1,
        'year': 2023,
        'hour_sin': 0.0,
        'hour_cos': 1.0,
        'day_sin': 0.0,
        'day_cos': 1.0,
        'is_weekend': 0,
        'is_rush_hour': 0,
        'is_night': 0,
        'weather_road_interaction': 1
    }
    
    # Override with provided data
    if data.fine_amount:
        encoded['fine_amount'] = data.fine_amount
    
    # Encode location
    if data.location == LocationType.DOWNTOWN:
        encoded['location_Downtown'] = 1
    elif data.location == LocationType.HIGHWAY:
        encoded['location_Highway'] = 1
    
    # Encode violation type
    if data.violation_type == ViolationType.PARKING:
        encoded['violation_type_Parking'] = 1
    elif data.violation_type == ViolationType.RED_LIGHT:
        encoded['violation_type_Red_Light'] = 1
    elif data.violation_type == ViolationType.SPEEDING:
        encoded['violation_type_Speeding'] = 1
    
    # Encode vehicle type
    if data.vehicle_type == VehicleType.CAR:
        encoded['vehicle_type_Car'] = 1
    elif data.vehicle_type == VehicleType.MOTORCYCLE:
        encoded['vehicle_type_Motorcycle'] = 1
    elif data.vehicle_type == VehicleType.TRUCK:
        encoded['vehicle_type_Truck'] = 1
    
    # Encode weather
    weather_mapping = {
        WeatherCondition.CLEAR: 1,
        WeatherCondition.CLOUDY: 2,
        WeatherCondition.RAINY: 3,
        WeatherCondition.SNOWY: 4,
        WeatherCondition.FOGGY: 5
    }
    encoded['weather_encoded'] = weather_mapping[data.weather]
    
    # Encode road condition
    road_mapping = {
        RoadCondition.GOOD: 1,
        RoadCondition.FAIR: 2,
        RoadCondition.POOR: 3,
        RoadCondition.VERY_POOR: 4
    }
    encoded['road_condition_encoded'] = road_mapping[data.road_condition]
    
    # Encode traffic density
    density_mapping = {
        TrafficDensity.LOW: 1,
        TrafficDensity.MEDIUM: 2,
        TrafficDensity.HIGH: 3,
        TrafficDensity.VERY_HIGH: 4
    }
    encoded['traffic_density_encoded'] = density_mapping[data.traffic_density]
    
    # Handle timestamp
    timestamp = data.timestamp or datetime.now()
    encoded['hour'] = timestamp.hour
    encoded['day_of_week'] = timestamp.weekday()
    encoded['day_of_month'] = timestamp.day
    encoded['month'] = timestamp.month
    encoded['quarter'] = (timestamp.month - 1) // 3 + 1
    encoded['year'] = timestamp.year
    
    # Create cyclical features
    encoded['hour_sin'] = np.sin(2 * np.pi * timestamp.hour / 24)
    encoded['hour_cos'] = np.cos(2 * np.pi * timestamp.hour / 24)
    encoded['day_sin'] = np.sin(2 * np.pi * timestamp.weekday() / 7)
    encoded['day_cos'] = np.cos(2 * np.pi * timestamp.weekday() / 7)
    
    # Create binary features
    encoded['is_weekend'] = 1 if timestamp.weekday() >= 5 else 0
    encoded['is_rush_hour'] = 1 if (7 <= timestamp.hour <= 9) or (17 <= timestamp.hour <= 19) else 0
    encoded['is_night'] = 1 if timestamp.hour >= 22 or timestamp.hour <= 6 else 0
    
    # Create interaction feature
    encoded['weather_road_interaction'] = encoded['weather_encoded'] * encoded['road_condition_encoded']
    
    return encoded

def predict_violation_risk(data: TrafficData) -> PredictionResponse:
    """Make prediction using the loaded model"""
    try:
        if not model_loaded:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Encode input data
        encoded_data = encode_categorical_data(data)
        
        # Convert to DataFrame
        df = pd.DataFrame([encoded_data])
        
        # Ensure all required features are present
        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        # Select features in correct order
        X = df[feature_columns]
        
        # Scale if needed (Decision Tree doesn't need scaling)
        if scaler is not None and model_metadata.get('model_name') != 'Decision Tree':
            X_scaled = scaler.transform(X)
            prediction = model.predict(X_scaled)[0]
            probabilities = model.predict_proba(X_scaled)[0]
        else:
            prediction = model.predict(X)[0]
            probabilities = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
        
        # Map prediction to risk level
        risk_levels = {1: 'Low', 2: 'Medium', 3: 'High'}
        risk_level = risk_levels.get(prediction, 'Unknown')
        
        # Calculate confidence
        confidence = float(max(probabilities)) if probabilities is not None else 0.0
        
        # Create probability dictionary
        prob_dict = {}
        if probabilities is not None:
            for i, prob in enumerate(probabilities):
                level = risk_levels.get(i+1, f'Class {i+1}')
                prob_dict[level] = float(prob)
        
        # Model information
        model_info = {
            "model_type": type(model).__name__,
            "accuracy": model_metadata.get('accuracy', 0.0),
            "features_used": len(feature_columns)
        }
        
        return PredictionResponse(
            success=True,
            prediction=int(prediction),
            risk_level=risk_level,
            confidence=confidence,
            probabilities=prob_dict,
            timestamp=datetime.now(),
            model_info=model_info
        )
        
    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    logger.info("Starting Traffic Violation Prediction API...")
    if load_model():
        logger.info("✅ Model loaded successfully!")
    else:
        logger.error("❌ Failed to load model on startup")

@app.get("/", response_model=Dict[str, Any])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Traffic Violation Prediction API",
        "version": "1.0.0",
        "model_loaded": model_loaded,
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "batch_predict": "/predict/batch",
            "docs": "/docs",
            "model_info": "/model/info"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model_loaded else "unhealthy",
        model_loaded=model_loaded,
        model_type=type(model).__name__ if model else None,
        accuracy=model_metadata.get('accuracy') if model_metadata else None,
        uptime="running",
        version="1.0.0"
    )

@app.get("/model/info")
async def model_info():
    """Get detailed model information"""
    if not model_metadata:
        raise HTTPException(status_code=404, detail="Model metadata not available")
    
    return {
        "model_name": model_metadata.get('model_name', 'Unknown'),
        "model_type": type(model).__name__ if model else None,
        "accuracy": model_metadata.get('accuracy', 0.0),
        "training_samples": model_metadata.get('training_samples', 0),
        "features_count": model_metadata.get('features_count', 0),
        "target_classes": model_metadata.get('target_classes', []),
        "features": feature_columns,
        "target_column": "severity_encoded"
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict_violation(data: TrafficData):
    """Predict traffic violation risk for a single observation"""
    logger.info(f"Received prediction request for {data.vehicle_type} at {data.location}")
    
    try:
        result = predict_violation_risk(data)
        logger.info(f"Prediction completed: {result.risk_level} risk (confidence: {result.confidence:.2f})")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in prediction: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    """Predict multiple traffic violations at once"""
    logger.info(f"Received batch prediction request for {len(request.predictions)} items")
    
    start_time = datetime.now()
    results = []
    
    try:
        for i, data in enumerate(request.predictions):
            try:
                result = predict_violation_risk(data)
                results.append(result)
            except Exception as e:
                logger.error(f"Error in batch prediction item {i}: {e}")
                # Create error response for this item
                error_result = PredictionResponse(
                    success=False,
                    prediction=0,
                    risk_level="Error",
                    confidence=0.0,
                    probabilities={},
                    timestamp=datetime.now(),
                    model_info={}
                )
                results.append(error_result)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Batch prediction completed: {len(results)} results in {processing_time:.2f}s")
        
        return BatchPredictionResponse(
            success=True,
            total_predictions=len(results),
            results=results,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error in batch prediction: {e}")
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

@app.get("/predict/sample")
async def sample_prediction():
    """Get a sample prediction for testing"""
    logger.info("🔮 Generating sample prediction")
    
    try:
        if not model_loaded:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Create sample traffic data
        sample_data = TrafficData(
            vehicle_count=50,
            vehicle_type=VehicleType.CAR,
            location=LocationType.DOWNTOWN,
            speed_limit=35,
            actual_speed=45,
            violation_type=ViolationType.SPEEDING,
            weather=WeatherCondition.CLEAR,
            road_condition=RoadCondition.GOOD,
            traffic_density=TrafficDensity.MEDIUM,
            timestamp=datetime.now(),
            fine_amount=150.0
        )
        
        return predict_violation_risk(sample_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating sample prediction: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate sample prediction")

# Legacy API endpoints for frontend compatibility
@app.get("/api/v1/traffic")
async def get_legacy_traffic_data():
    """Legacy traffic data endpoint for frontend compatibility"""
    logger.info("📊 Providing legacy traffic data")
    
    # Mock traffic data that matches frontend expectations
    intersections = [
        {
            "id": 1,
            "intersection": "Times Square",
            "latitude": 40.7580,
            "longitude": -73.9855,
            "vehicle_count": 50,
            "average_speed": 25.5,
            "violation_probability": 0.75,
            "congestion_level": "medium",
            "signal_phase": "green",
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 2,
            "intersection": "Central Park",
            "latitude": 40.7829,
            "longitude": -73.9654,
            "vehicle_count": 30,
            "average_speed": 35.2,
            "violation_probability": 0.45,
            "congestion_level": "low",
            "signal_phase": "yellow",
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 3,
            "intersection": "Brooklyn Bridge",
            "latitude": 40.7061,
            "longitude": -73.9969,
            "vehicle_count": 80,
            "average_speed": 15.8,
            "violation_probability": 0.85,
            "congestion_level": "high",
            "signal_phase": "red",
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 4,
            "intersection": "Wall Street",
            "latitude": 40.7074,
            "longitude": -74.0113,
            "vehicle_count": 60,
            "average_speed": 20.3,
            "violation_probability": 0.65,
            "congestion_level": "medium",
            "signal_phase": "green",
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 5,
            "intersection": "Grand Central",
            "latitude": 40.7527,
            "longitude": -73.9772,
            "vehicle_count": 45,
            "average_speed": 28.7,
            "violation_probability": 0.55,
            "congestion_level": "medium",
            "signal_phase": "green",
            "last_updated": datetime.now().isoformat()
        }
    ]
    
    return {
        "intersections": intersections,
        "total_vehicles": sum(i["vehicle_count"] for i in intersections),
        "average_speed": sum(i["average_speed"] for i in intersections) / len(intersections),
        "high_risk_count": sum(1 for i in intersections if i["violation_probability"] > 0.7),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/predictions")
async def get_legacy_predictions():
    """Legacy predictions endpoint for frontend compatibility"""
    logger.info("🔮 Providing legacy predictions data")
    
    # Mock predictions data that matches frontend expectations
    return {
        "predictions": {
            "high_risk_intersections": [
                {
                    "intersection": "Times Square",
                    "latitude": 40.7580,
                    "longitude": -73.9855,
                    "violation_probability": 0.85,
                    "risk_level": "High",
                    "predicted_violations": 12,
                    "time_window": "1h"
                },
                {
                    "intersection": "Brooklyn Bridge",
                    "latitude": 40.7061,
                    "longitude": -73.9969,
                    "violation_probability": 0.78,
                    "risk_level": "High",
                    "predicted_violations": 15,
                    "time_window": "1h"
                }
            ],
            "medium_risk_intersections": [
                {
                    "intersection": "Central Park",
                    "latitude": 40.7829,
                    "longitude": -73.9654,
                    "violation_probability": 0.45,
                    "risk_level": "Medium",
                    "predicted_violations": 5,
                    "time_window": "2h"
                },
                {
                    "intersection": "Wall Street",
                    "latitude": 40.7074,
                    "longitude": -74.0113,
                    "violation_probability": 0.55,
                    "risk_level": "Medium",
                    "predicted_violations": 8,
                    "time_window": "2h"
                }
            ],
            "low_risk_intersections": [
                {
                    "intersection": "Grand Central",
                    "latitude": 40.7527,
                    "longitude": -73.9772,
                    "violation_probability": 0.25,
                    "risk_level": "Low",
                    "predicted_violations": 2,
                    "time_window": "3h"
                }
            ]
        },
        "timestamp": datetime.now().isoformat(),
        "model_version": "v2.1.0"
    }

@app.get("/api/v1/heatmap")
async def get_legacy_heatmap():
    """Legacy heatmap endpoint for frontend compatibility"""
    logger.info("🗺️ Providing legacy heatmap data")
    
    # Mock heatmap data
    zones = [
        {
            "id": 1,
            "name": "Times Square Area",
            "latitude": 40.7580,
            "longitude": -73.9855,
            "risk_level": "high",
            "intensity": 0.85,
            "violation_count": 45,
            "radius": 500
        },
        {
            "id": 2,
            "name": "Brooklyn Bridge",
            "latitude": 40.7061,
            "longitude": -73.9969,
            "risk_level": "high",
            "intensity": 0.78,
            "violation_count": 38,
            "radius": 400
        },
        {
            "id": 3,
            "name": "Central Park",
            "latitude": 40.7829,
            "longitude": -73.9654,
            "risk_level": "medium",
            "intensity": 0.45,
            "violation_count": 22,
            "radius": 600
        },
        {
            "id": 4,
            "name": "Wall Street",
            "latitude": 40.7074,
            "longitude": -74.0113,
            "risk_level": "medium",
            "intensity": 0.55,
            "violation_count": 28,
            "radius": 450
        },
        {
            "id": 5,
            "name": "Grand Central",
            "latitude": 40.7527,
            "longitude": -73.9772,
            "risk_level": "low",
            "intensity": 0.25,
            "violation_count": 12,
            "radius": 350
        }
    ]
    
    return {
        "zones": zones,
        "timestamp": datetime.now().isoformat(),
        "city": "New York",
        "time_range": "1h"
    }

@app.get("/api/v1/intersections")
async def get_legacy_intersections():
    """Legacy intersections endpoint for frontend compatibility"""
    logger.info("🚦 Providing legacy intersections data")
    
    # Mock intersections data
    intersections = [
        {
            "id": 1,
            "name": "Times Square",
            "latitude": 40.7580,
            "longitude": -73.9855,
            "vehicle_count": 50,
            "average_speed": 25.5,
            "signal_phase": "green",
            "signal_timing": {
                "green": 45,
                "yellow": 5,
                "red": 40
            },
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 2,
            "name": "Central Park",
            "latitude": 40.7829,
            "longitude": -73.9654,
            "vehicle_count": 30,
            "average_speed": 35.2,
            "signal_phase": "yellow",
            "signal_timing": {
                "green": 40,
                "yellow": 5,
                "red": 45
            },
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 3,
            "name": "Brooklyn Bridge",
            "latitude": 40.7061,
            "longitude": -73.9969,
            "vehicle_count": 80,
            "average_speed": 15.8,
            "signal_phase": "red",
            "signal_timing": {
                "green": 35,
                "yellow": 5,
                "red": 50
            },
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 4,
            "name": "Wall Street",
            "latitude": 40.7074,
            "longitude": -74.0113,
            "vehicle_count": 60,
            "average_speed": 20.3,
            "signal_phase": "green",
            "signal_timing": {
                "green": 50,
                "yellow": 5,
                "red": 35
            },
            "last_updated": datetime.now().isoformat()
        },
        {
            "id": 5,
            "name": "Grand Central",
            "latitude": 40.7527,
            "longitude": -73.9772,
            "vehicle_count": 45,
            "average_speed": 28.7,
            "signal_phase": "green",
            "signal_timing": {
                "green": 45,
                "yellow": 5,
                "red": 40
            },
            "last_updated": datetime.now().isoformat()
        }
    ]
    
    return {
        "intersections": intersections,
        "total_count": len(intersections),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/signals/{intersection_id}/optimize")
async def optimize_legacy_signal(intersection_id: int):
    """Legacy signal optimization endpoint for frontend compatibility"""
    logger.info(f"🚦 Optimizing signal for intersection {intersection_id}")
    
    # Mock signal optimization response
    return {
        "success": True,
        "intersection_id": intersection_id,
        "optimized_timing": {
            "green": 55,
            "yellow": 5,
            "red": 40
        },
        "expected_improvement": "15% reduction in congestion",
        "optimization_time": datetime.now().isoformat(),
        "algorithm": "AI-based optimization"
    }

if __name__ == "__main__":
    import uvicorn
    
    # Load model before starting server
    if load_model():
        print("✅ Model loaded successfully!")
        print("🚀 Starting FastAPI server...")
        print("📖 API Documentation: http://localhost:8001/docs")
        print("🔍 ReDoc: http://localhost:8001/redoc")
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8001,
            log_level="info",
            access_log=True
        )
    else:
        print("❌ Failed to load model. Exiting...")
        exit(1)
