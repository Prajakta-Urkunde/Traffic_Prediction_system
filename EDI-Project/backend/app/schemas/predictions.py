from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class PredictionType(str, Enum):
    VIOLATION = "violation"
    CONGESTION = "congestion"
    ACCIDENT = "accident"


class PredictionRequest(BaseModel):
    location: str = Field(..., description="Location identifier")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    prediction_type: PredictionType
    time_horizon: str = Field(default="1h", regex="^(30m|1h|3h|6h|12h|24h)$")
    additional_features: Optional[Dict[str, Any]] = None


class PredictionResponse(BaseModel):
    id: str
    location: str
    latitude: float
    longitude: float
    prediction_type: PredictionType
    predicted_probability: float = Field(..., ge=0, le=1)
    predicted_value: Optional[float] = None
    confidence_interval: Dict[str, float]
    model_version: str
    timestamp: datetime
    time_horizon: str
    risk_level: str
    recommendations: List[str]


class ViolationHotspot(BaseModel):
    location: str
    latitude: float
    longitude: float
    violation_probability: float = Field(..., ge=0, le=1)
    radius: float = Field(default=100, description="Hotspot radius in meters")
    common_violation_types: List[str]
    peak_hours: List[str]
    risk_score: float


class BatchPrediction(BaseModel):
    location: str
    prediction: PredictionResponse


class PredictionFeedback(BaseModel):
    prediction_id: str
    actual_outcome: bool
    feedback_timestamp: datetime
    accuracy_score: Optional[float] = None
