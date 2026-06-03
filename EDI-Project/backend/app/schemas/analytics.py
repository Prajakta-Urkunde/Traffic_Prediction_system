from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AnalyticsReport(BaseModel):
    city: str
    time_range: str
    total_violations: int
    violation_rate: float
    hotspots_count: int
    average_traffic_density: float
    peak_hours: List[str]
    violation_by_type: Dict[str, int]
    weather_impact: Dict[str, float]
    signal_efficiency: float
    generated_at: datetime


class TrafficPattern(BaseModel):
    location: str
    pattern_type: str  # hourly, daily, weekly
    time_periods: List[str]
    traffic_volumes: List[float]
    average_speeds: List[float]
    violation_rates: List[float]
    confidence_intervals: List[Dict[str, float]]


class ViolationTrend(BaseModel):
    date: datetime
    violation_count: int
    violation_type: Optional[str] = None
    location: str
    trend_direction: str  # increasing, decreasing, stable
    change_percentage: float
    predicted_next_period: Optional[float] = None


class CorrelationResult(BaseModel):
    factor: str
    correlation_coefficient: float
    p_value: float
    significance: str
    description: str


class PerformanceMetrics(BaseModel):
    model_accuracy: float
    prediction_precision: float
    prediction_recall: float
    false_positive_rate: float
    average_response_time: float
    system_uptime: float
    data_quality_score: float
