from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class TrafficData(BaseModel):
    id: Optional[str] = None
    timestamp: datetime
    location: str = Field(..., description="Location identifier")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    vehicle_count: int = Field(default=0, ge=0)
    average_speed: float = Field(default=0.0, ge=0)
    traffic_density: float = Field(default=0.0, ge=0)
    weather_condition: Optional[str] = None
    road_type: Optional[str] = None
    additional_data: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class ViolationType(str, Enum):
    SPEEDING = "speeding"
    RED_LIGHT = "red_light"
    WRONG_LANE = "wrong_lane"
    ILLEGAL_PARKING = "illegal_parking"
    DANGEROUS_DRIVING = "dangerous_driving"
    OTHER = "other"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TrafficViolation(BaseModel):
    id: Optional[str] = None
    timestamp: datetime
    location: str
    latitude: float
    longitude: float
    violation_type: ViolationType
    severity: Severity
    vehicle_type: Optional[str] = None
    weather_condition: Optional[str] = None
    road_conditions: Optional[str] = None
    detected_by: Optional[str] = None
    confidence_score: float = Field(default=0.0, ge=0, le=1)
    verified: bool = False
    additional_data: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class TrafficMetrics(BaseModel):
    location: str
    total_vehicles: int
    average_speed: float
    traffic_density: float
    violation_count: int
    congestion_level: str
    timestamp: datetime
    time_range: str
