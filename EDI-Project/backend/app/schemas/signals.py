from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ControlMode(str, Enum):
    AUTO = "auto"
    MANUAL = "manual"
    RL_OPTIMIZED = "rl_optimized"


class SignalPhase(str, Enum):
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    RED_YELLOW = "red_yellow"


class SignalStatus(BaseModel):
    id: str
    intersection_id: str
    location: str
    latitude: float
    longitude: float
    current_phase: SignalPhase
    phase_duration: int
    last_updated: datetime
    is_active: bool
    control_mode: ControlMode
    configuration: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class SignalControlRequest(BaseModel):
    intersection_id: str
    optimization_objective: str = Field(default="minimize_delay", regex="^(minimize_delay|minimize_stops|maximize_flow)$")
    traffic_conditions: Dict[str, Any] = Field(default_factory=dict)
    time_horizon: str = Field(default="1h", regex="^(30m|1h|3h|6h)$")
    constraints: Optional[Dict[str, Any]] = None


class SignalOptimizationResult(BaseModel):
    intersection_id: str
    optimization_id: str
    recommended_phases: List[Dict[str, Any]]
    expected_improvement: Dict[str, float]
    optimization_score: float
    confidence: float
    execution_time: float
    timestamp: datetime


class SignalPerformance(BaseModel):
    intersection_id: str
    average_delay: float
    average_stops: float
    throughput: float
    queue_length: float
    level_of_service: str
    time_period: str
    timestamp: datetime
