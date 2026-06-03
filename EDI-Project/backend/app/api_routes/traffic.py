from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.database.connection import get_db
from app.schemas.traffic import TrafficData, TrafficViolation, TrafficMetrics
from app.services.traffic_service import TrafficService

router = APIRouter()


@router.get("/current", response_model=List[TrafficData])
async def get_current_traffic(
    location: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db)
):
    """Get current traffic data for specified location"""
    service = TrafficService(db)
    return await service.get_current_traffic(location, limit)


@router.get("/violations", response_model=List[TrafficViolation])
async def get_violations(
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    location: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get traffic violations within time range"""
    service = TrafficService(db)
    return await service.get_violations(start_time, end_time, location)


@router.get("/metrics", response_model=TrafficMetrics)
async def get_traffic_metrics(
    location: str,
    time_range: str = Query("1h", regex="^(1h|6h|24h|7d)$"),
    db: Session = Depends(get_db)
):
    """Get traffic metrics for location"""
    service = TrafficService(db)
    return await service.get_metrics(location, time_range)


@router.post("/report")
async def report_traffic_data(
    traffic_data: TrafficData,
    db: Session = Depends(get_db)
):
    """Report new traffic data"""
    service = TrafficService(db)
    return await service.report_traffic_data(traffic_data)
