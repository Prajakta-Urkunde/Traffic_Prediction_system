from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from app.database.models import TrafficSignal
from app.schemas.signals import SignalStatus, SignalControlRequest, SignalOptimizationResult, SignalPerformance
from app.reinforcement_learning.signal_control import SignalControlAgent


class SignalService:
    """Service for traffic signal control and optimization"""
    
    def __init__(self, db: Session):
        self.db = db
        self.signal_agent = SignalControlAgent()
        
        # Load pre-trained RL model if available
        try:
            self.signal_agent.load_model()
        except:
            print("No pre-trained signal control model found")
    
    async def get_signal_status(self, intersection_id: Optional[str] = None) -> List[SignalStatus]:
        """Get current status of traffic signals"""
        query = self.db.query(TrafficSignal)
        
        if intersection_id:
            query = query.filter(TrafficSignal.intersection_id == intersection_id)
        
        signals = query.filter(TrafficSignal.is_active == True).all()
        
        return [SignalStatus.from_orm(signal) for signal in signals]
    
    async def optimize_signal_timing(self, request: SignalControlRequest) -> SignalOptimizationResult:
        """Optimize traffic signal timing using reinforcement learning"""
        try:
            # Get current signal configuration
            signal = self.db.query(TrafficSignal).filter(
                TrafficSignal.intersection_id == request.intersection_id
            ).first()
            
            if not signal:
                raise Exception(f"Signal not found for intersection: {request.intersection_id}")
            
            # Use RL agent for optimization
            optimization_result = self.signal_agent.optimize_signal_timing(request)
            
            # Update signal configuration with optimized settings
            if optimization_result.recommended_phases:
                # Apply the first recommended phase
                first_phase = optimization_result.recommended_phases[0]
                signal.current_phase = first_phase['phase_name']
                signal.phase_duration = first_phase['duration']
                signal.control_mode = "rl_optimized"
                signal.last_updated = datetime.utcnow()
                
                self.db.commit()
            
            return optimization_result
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error optimizing signal timing: {e}")
    
    async def control_signal(self, intersection_id: str, phase_duration: int, 
                           force_override: bool = False) -> Dict[str, Any]:
        """Manually control traffic signal"""
        try:
            signal = self.db.query(TrafficSignal).filter(
                TrafficSignal.intersection_id == intersection_id
            ).first()
            
            if not signal:
                raise Exception(f"Signal not found for intersection: {intersection_id}")
            
            # Update signal
            signal.phase_duration = phase_duration
            if force_override:
                signal.control_mode = "manual"
            signal.last_updated = datetime.utcnow()
            
            self.db.commit()
            
            return {
                "status": "success",
                "message": f"Signal {intersection_id} updated successfully",
                "phase_duration": phase_duration,
                "control_mode": signal.control_mode
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error controlling signal: {e}")
    
    async def get_signal_performance(self, intersection_id: str, 
                                   time_range: str = "24h") -> SignalPerformance:
        """Get signal performance metrics"""
        try:
            # Calculate time range
            time_delta = self._parse_time_range(time_range)
            start_time = datetime.utcnow() - time_delta
            
            # Get signal data
            signal = self.db.query(TrafficSignal).filter(
                TrafficSignal.intersection_id == intersection_id
            ).first()
            
            if not signal:
                raise Exception(f"Signal not found for intersection: {intersection_id}")
            
            # Calculate performance metrics
            # In a real implementation, this would analyze actual traffic flow data
            # For now, return simulated metrics
            
            performance = SignalPerformance(
                intersection_id=intersection_id,
                average_delay=45.5,  # seconds
                average_stops=2.3,
                throughput=850.0,  # vehicles per hour
                queue_length=12.5,  # vehicles
                level_of_service="C",  # A-F scale
                time_period=time_range,
                timestamp=datetime.utcnow()
            )
            
            return performance
            
        except Exception as e:
            raise Exception(f"Error getting signal performance: {e}")
    
    async def train_signal_agent(self, intersection_config: Dict[str, Any], 
                                total_timesteps: int = 100000) -> Dict[str, Any]:
        """Train the reinforcement learning agent for signal control"""
        try:
            # Train the agent
            training_result = self.signal_agent.train_agent(
                intersection_config, 
                total_timesteps
            )
            
            return training_result
            
        except Exception as e:
            raise Exception(f"Error training signal agent: {e}")
    
    def _parse_time_range(self, time_range: str) -> timedelta:
        """Parse time range string to timedelta"""
        time_ranges = {
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "24h": timedelta(hours=24),
            "7d": timedelta(days=7)
        }
        
        return time_ranges.get(time_range, timedelta(hours=24))
