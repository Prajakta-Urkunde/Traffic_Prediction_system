from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
import uuid
from datetime import datetime

from app.database.connection import Base


class TrafficData(Base):
    __tablename__ = "traffic_data"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    vehicle_count = Column(Integer, default=0)
    average_speed = Column(Float, default=0.0)
    traffic_density = Column(Float, default=0.0)
    weather_condition = Column(String(50))
    road_type = Column(String(50))
    additional_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class TrafficViolation(Base):
    __tablename__ = "traffic_violations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    violation_type = Column(String(100), nullable=False)
    severity = Column(String(20), nullable=False)  # low, medium, high
    vehicle_type = Column(String(50))
    weather_condition = Column(String(50))
    road_conditions = Column(String(100))
    detected_by = Column(String(50))  # camera, sensor, manual
    confidence_score = Column(Float, default=0.0)
    verified = Column(Boolean, default=False)
    additional_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class TrafficSignal(Base):
    __tablename__ = "traffic_signals"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intersection_id = Column(String(100), unique=True, nullable=False)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    current_phase = Column(String(50), nullable=False)
    phase_duration = Column(Integer, default=60)
    last_updated = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    control_mode = Column(String(20), default="auto")  # auto, manual, rl_optimized
    configuration = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class PredictionLog(Base):
    __tablename__ = "prediction_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    prediction_type = Column(String(50), nullable=False)  # violation, congestion, accident
    predicted_probability = Column(Float, nullable=False)
    predicted_value = Column(Float)
    actual_outcome = Column(Boolean)
    model_version = Column(String(50))
    confidence_interval = Column(JSON)
    input_features = Column(JSON)
    feedback_received = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class RoadNetwork(Base):
    __tablename__ = "road_network"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    road_id = Column(String(100), unique=True, nullable=False)
    road_name = Column(String(255))
    road_type = Column(String(50), nullable=False)  # highway, arterial, local
    speed_limit = Column(Integer)
    lanes = Column(Integer, default=1)
    direction = Column(String(20))  # bidirectional, oneway
    geometry = Column(Geometry('LINESTRING', srid=4326))
    traffic_capacity = Column(Integer)
    congestion_factor = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
