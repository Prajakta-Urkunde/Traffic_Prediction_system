from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import pandas as pd

from app.database.models import TrafficData, TrafficViolation
from app.schemas.traffic import TrafficData as TrafficDataSchema, TrafficViolation as TrafficViolationSchema, TrafficMetrics
from app.data_processing.traffic_processor import TrafficDataProcessor, ViolationDataProcessor


class TrafficService:
    """Service for traffic data operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.processor = TrafficDataProcessor()
        self.violation_processor = ViolationDataProcessor()
    
    async def get_current_traffic(self, location: Optional[str] = None, limit: int = 100) -> List[TrafficDataSchema]:
        """Get current traffic data"""
        query = self.db.query(TrafficData)
        
        if location:
            query = query.filter(TrafficData.location.ilike(f"%{location}%"))
        
        # Get recent data (last 30 minutes)
        thirty_minutes_ago = datetime.utcnow() - timedelta(minutes=30)
        query = query.filter(TrafficData.timestamp >= thirty_minutes_ago)
        
        traffic_data = query.order_by(TrafficData.timestamp.desc()).limit(limit).all()
        
        return [TrafficDataSchema.from_orm(data) for data in traffic_data]
    
    async def get_violations(self, start_time: Optional[datetime], end_time: Optional[datetime], 
                           location: Optional[str] = None) -> List[TrafficViolationSchema]:
        """Get traffic violations within time range"""
        query = self.db.query(TrafficViolation)
        
        if start_time:
            query = query.filter(TrafficViolation.timestamp >= start_time)
        
        if end_time:
            query = query.filter(TrafficViolation.timestamp <= end_time)
        
        if location:
            query = query.filter(TrafficViolation.location.ilike(f"%{location}%"))
        
        violations = query.order_by(TrafficViolation.timestamp.desc()).all()
        
        return [TrafficViolationSchema.from_orm(violation) for violation in violations]
    
    async def get_metrics(self, location: str, time_range: str = "1h") -> TrafficMetrics:
        """Get traffic metrics for location"""
        # Calculate time range
        time_delta = self._parse_time_range(time_range)
        start_time = datetime.utcnow() - time_delta
        
        # Get traffic data for the location
        traffic_query = self.db.query(TrafficData).filter(
            and_(
                TrafficData.location.ilike(f"%{location}%"),
                TrafficData.timestamp >= start_time
            )
        )
        
        # Get violation data for the location
        violation_query = self.db.query(TrafficViolation).filter(
            and_(
                TrafficViolation.location.ilike(f"%{location}%"),
                TrafficViolation.timestamp >= start_time
            )
        )
        
        # Calculate metrics
        traffic_data = traffic_query.all()
        violation_data = violation_query.all()
        
        total_vehicles = sum([data.vehicle_count for data in traffic_data]) if traffic_data else 0
        avg_speed = sum([data.average_speed for data in traffic_data]) / len(traffic_data) if traffic_data else 0
        avg_density = sum([data.traffic_density for data in traffic_data]) / len(traffic_data) if traffic_data else 0
        violation_count = len(violation_data)
        
        # Determine congestion level
        if avg_density < 0.3:
            congestion_level = "low"
        elif avg_density < 0.6:
            congestion_level = "medium"
        else:
            congestion_level = "high"
        
        return TrafficMetrics(
            location=location,
            total_vehicles=total_vehicles,
            average_speed=avg_speed,
            traffic_density=avg_density,
            violation_count=violation_count,
            congestion_level=congestion_level,
            timestamp=datetime.utcnow(),
            time_range=time_range
        )
    
    async def report_traffic_data(self, traffic_data: TrafficDataSchema) -> Dict[str, Any]:
        """Report new traffic data"""
        try:
            # Convert to database model
            db_traffic_data = TrafficData(
                timestamp=traffic_data.timestamp,
                location=traffic_data.location,
                latitude=traffic_data.latitude,
                longitude=traffic_data.longitude,
                vehicle_count=traffic_data.vehicle_count,
                average_speed=traffic_data.average_speed,
                traffic_density=traffic_data.traffic_density,
                weather_condition=traffic_data.weather_condition,
                road_type=traffic_data.road_type,
                additional_data=traffic_data.additional_data
            )
            
            # Save to database
            self.db.add(db_traffic_data)
            self.db.commit()
            self.db.refresh(db_traffic_data)
            
            # Process for real-time analysis
            processed_data = self.processor.process_real_time_data([traffic_data.dict()])
            
            # Detect anomalies
            if len(processed_data) > 10:  # Need enough data for anomaly detection
                anomalies = self.processor.detect_traffic_anomalies(processed_data)
                if anomalies:
                    # Trigger alerts for anomalies
                    await self._trigger_anomaly_alerts(anomalies)
            
            return {
                "status": "success",
                "message": "Traffic data reported successfully",
                "data_id": str(db_traffic_data.id)
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error reporting traffic data: {e}")
    
    async def get_traffic_heatmap(self, city: str, time_range: str = "1h") -> List[Dict[str, Any]]:
        """Get traffic heatmap data"""
        time_delta = self._parse_time_range(time_range)
        start_time = datetime.utcnow() - time_delta
        
        # Get traffic data for the city
        traffic_data = self.db.query(TrafficData).filter(
            and_(
                TrafficData.location.ilike(f"%{city}%"),
                TrafficData.timestamp >= start_time
            )
        ).all()
        
        # Convert to schema
        traffic_schemas = [TrafficDataSchema.from_orm(data) for data in traffic_data]
        
        # Create heatmap data
        heatmap_data = self.processor.create_traffic_heatmap_data(traffic_schemas)
        
        return heatmap_data
    
    async def get_violation_hotspots(self, city: str, time_range: str = "24h") -> List[Dict[str, Any]]:
        """Get violation hotspots"""
        time_delta = self._parse_time_range(time_range)
        start_time = datetime.utcnow() - time_delta
        
        # Get violation data for the city
        violations = self.db.query(TrafficViolation).filter(
            and_(
                TrafficViolation.location.ilike(f"%{city}%"),
                TrafficViolation.timestamp >= start_time
            )
        ).all()
        
        # Convert to dict format
        violation_dicts = []
        for violation in violations:
            violation_dicts.append({
                'latitude': violation.latitude,
                'longitude': violation.longitude,
                'violation_type': violation.violation_type,
                'timestamp': violation.timestamp,
                'confidence_score': violation.confidence_score
            })
        
        # Identify hotspots
        hotspots = self.violation_processor.identify_violation_hotspots(violation_dicts)
        
        return hotspots
    
    def _parse_time_range(self, time_range: str) -> timedelta:
        """Parse time range string to timedelta"""
        time_ranges = {
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "24h": timedelta(hours=24),
            "7d": timedelta(days=7),
            "30d": timedelta(days=30)
        }
        
        return time_ranges.get(time_range, timedelta(hours=1))
    
    async def _trigger_anomaly_alerts(self, anomalies: List[Dict[str, Any]]):
        """Trigger alerts for detected anomalies"""
        # This would integrate with alerting system
        # For now, just log the anomalies
        for anomaly in anomalies:
            print(f"Traffic anomaly detected: {anomaly}")
        
        # TODO: Implement actual alerting mechanism
        pass
