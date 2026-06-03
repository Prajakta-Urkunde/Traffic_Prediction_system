from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database.connection import get_db
from app.schemas.signals import SignalControlRequest, SignalStatus, SignalOptimizationResult
from app.services.signal_service import SignalService

router = APIRouter()


@router.get("/status", response_model=List[SignalStatus])
async def get_signal_status(
    intersection_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get current status of traffic signals"""
    service = SignalService(db)
    return await service.get_signal_status(intersection_id)


@router.post("/optimize", response_model=SignalOptimizationResult)
async def optimize_signal_timing(
    request: SignalControlRequest,
    db: Session = Depends(get_db)
):
    """Optimize traffic signal timing using reinforcement learning"""
    service = SignalService(db)
    return await service.optimize_signal_timing(request)


@router.put("/control")
async def control_signal(
    intersection_id: str,
    phase_duration: int,
    force_override: bool = False,
    db: Session = Depends(get_db)
):
    """Manually control traffic signal"""
    service = SignalService(db)
    return await service.control_signal(intersection_id, phase_duration, force_override)


@router.get("/performance")
async def get_signal_performance(
    intersection_id: str,
    time_range: str = Query("24h", regex="^(1h|6h|24h|7d)$"),
    db: Session = Depends(get_db)
):
    """Get signal performance metrics"""
    service = SignalService(db)
    return await service.get_signal_performance(intersection_id, time_range)
