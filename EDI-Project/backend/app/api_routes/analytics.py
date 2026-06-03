from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.database.connection import get_db
from app.schemas.analytics import AnalyticsReport, TrafficPattern, ViolationTrend
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/dashboard", response_model=AnalyticsReport)
async def get_dashboard_analytics(
    city: str,
    time_range: str = Query("24h", regex="^(1h|6h|24h|7d|30d)$"),
    db: Session = Depends(get_db)
):
    """Get comprehensive dashboard analytics"""
    service = AnalyticsService(db)
    return await service.get_dashboard_analytics(city, time_range)


@router.get("/patterns", response_model=List[TrafficPattern])
async def get_traffic_patterns(
    location: str,
    pattern_type: str = Query("daily", regex="^(hourly|daily|weekly)$"),
    db: Session = Depends(get_db)
):
    """Get traffic patterns for analysis"""
    service = AnalyticsService(db)
    return await service.get_traffic_patterns(location, pattern_type)


@router.get("/trends", response_model=List[ViolationTrend])
async def get_violation_trends(
    city: str,
    violation_type: Optional[str] = Query(None),
    time_range: str = Query("30d", regex="^(7d|30d|90d)$"),
    db: Session = Depends(get_db)
):
    """Get violation trends over time"""
    service = AnalyticsService(db)
    return await service.get_violation_trends(city, violation_type, time_range)


@router.get("/correlations")
async def get_violation_correlations(
    city: str,
    factors: List[str] = Query(["weather", "time", "traffic_volume"]),
    db: Session = Depends(get_db)
):
    """Get correlation analysis between violations and various factors"""
    service = AnalyticsService(db)
    return await service.get_violation_correlations(city, factors)
