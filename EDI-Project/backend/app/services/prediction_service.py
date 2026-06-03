from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
import uuid

from app.database.models import PredictionLog
from app.schemas.predictions import PredictionRequest, PredictionResponse, ViolationHotspot
from app.prediction_models.violation_predictor import ViolationPredictor


class PredictionService:
    """Service for traffic violation predictions"""
    
    def __init__(self, db: Session):
        self.db = db
        self.predictor = ViolationPredictor()
        
        # Load pre-trained model if available
        try:
            self.predictor.load_model()
        except:
            print("No pre-trained model found, using default initialization")
    
    async def predict_violation_probability(self, request: PredictionRequest) -> PredictionResponse:
        """Predict traffic violation probability"""
        try:
            # Make prediction
            prediction = self.predictor.predict(request)
            
            # Log prediction
            prediction_log = PredictionLog(
                id=uuid.uuid4(),
                timestamp=datetime.utcnow(),
                location=request.location,
                latitude=request.latitude,
                longitude=request.longitude,
                prediction_type=request.prediction_type,
                predicted_probability=prediction.predicted_probability,
                predicted_value=prediction.predicted_value,
                model_version=prediction.model_version,
                confidence_interval=prediction.confidence_interval,
                input_features=request.additional_features or {}
            )
            
            self.db.add(prediction_log)
            self.db.commit()
            
            return prediction
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error making prediction: {e}")
    
    async def get_hotspots(self, city: str, time_window: str = "24h", 
                          min_probability: float = 0.5) -> List[ViolationHotspot]:
        """Get traffic violation hotspots"""
        try:
            # Calculate time range
            time_delta = self._parse_time_window(time_window)
            start_time = datetime.utcnow() - time_delta
            
            # Get recent predictions for the city
            predictions = self.db.query(PredictionLog).filter(
                PredictionLog.location.ilike(f"%{city}%"),
                PredictionLog.timestamp >= start_time,
                PredictionLog.predicted_probability >= min_probability
            ).all()
            
            # Group by location clusters
            hotspots = self._cluster_predictions(predictions)
            
            return hotspots
            
        except Exception as e:
            raise Exception(f"Error getting hotspots: {e}")
    
    async def get_batch_predictions(self, locations: List[str], 
                                   time_horizon: str = "1h") -> List[Dict[str, Any]]:
        """Get batch predictions for multiple locations"""
        predictions = []
        
        for location in locations:
            try:
                # Create prediction request
                request = PredictionRequest(
                    location=location,
                    latitude=0.0,  # Would get from geocoding
                    longitude=0.0,  # Would get from geocoding
                    prediction_type="violation",
                    time_horizon=time_horizon
                )
                
                # Make prediction
                prediction = await self.predict_violation_probability(request)
                predictions.append({
                    "location": location,
                    "prediction": prediction.dict()
                })
                
            except Exception as e:
                predictions.append({
                    "location": location,
                    "error": str(e)
                })
        
        return predictions
    
    async def submit_feedback(self, prediction_id: str, actual_outcome: bool) -> Dict[str, Any]:
        """Submit feedback for prediction to improve model accuracy"""
        try:
            # Find the prediction log
            prediction = self.db.query(PredictionLog).filter(
                PredictionLog.id == prediction_id
            ).first()
            
            if not prediction:
                raise Exception("Prediction not found")
            
            # Update with feedback
            prediction.actual_outcome = actual_outcome
            prediction.feedback_received = True
            
            self.db.commit()
            
            # Retrain model periodically with feedback
            # This would be implemented as a background task
            
            return {
                "status": "success",
                "message": "Feedback submitted successfully",
                "prediction_id": prediction_id
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error submitting feedback: {e}")
    
    def _parse_time_window(self, time_window: str) -> timedelta:
        """Parse time window string to timedelta"""
        time_windows = {
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "24h": timedelta(hours=24),
            "7d": timedelta(days=7)
        }
        
        return time_windows.get(time_window, timedelta(hours=24))
    
    def _cluster_predictions(self, predictions: List[PredictionLog]) -> List[ViolationHotspot]:
        """Cluster predictions into hotspots"""
        if not predictions:
            return []
        
        # Simple clustering by location proximity
        # In a real implementation, use DBSCAN or similar clustering algorithm
        
        hotspots = []
        location_groups = {}
        
        # Group by approximate location (rounded coordinates)
        for pred in predictions:
            lat_key = round(pred.latitude, 3)  # ~100m precision
            lon_key = round(pred.longitude, 3)
            location_key = f"{lat_key}_{lon_key}"
            
            if location_key not in location_groups:
                location_groups[location_key] = []
            
            location_groups[location_key].append(pred)
        
        # Create hotspots from groups
        for location_key, group_predictions in location_groups.items():
            if len(group_predictions) >= 3:  # Minimum predictions for hotspot
                avg_lat = sum([p.latitude for p in group_predictions]) / len(group_predictions)
                avg_lon = sum([p.longitude for p in group_predictions]) / len(group_predictions)
                avg_probability = sum([p.predicted_probability for p in group_predictions]) / len(group_predictions)
                
                # Get common violation types
                violation_types = list(set([p.prediction_type for p in group_predictions]))
                
                # Calculate peak hours
                hours = [p.timestamp.hour for p in group_predictions]
                peak_hours = list(set([str(h) for h in hours if hours.count(h) >= 2]))
                
                hotspot = ViolationHotspot(
                    location=f"Hotspot_{location_key}",
                    latitude=avg_lat,
                    longitude=avg_lon,
                    violation_probability=avg_probability,
                    common_violation_types=violation_types,
                    peak_hours=peak_hours,
                    risk_score=avg_probability
                )
                
                hotspots.append(hotspot)
        
        # Sort by risk score
        hotspots.sort(key=lambda x: x.risk_score, reverse=True)
        
        return hotspots[:20]  # Return top 20 hotspots
