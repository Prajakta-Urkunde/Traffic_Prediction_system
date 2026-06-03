from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import asyncio

from app.database.connection import get_db
from app.schemas.predictions import PredictionRequest, PredictionResponse, ViolationHotspot
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("/violation-probability", response_model=PredictionResponse)
async def predict_violation_probability(
    request: PredictionRequest,
    db: Session = Depends(get_db)
):
    """Predict traffic violation probability for given location and time"""
    service = PredictionService(db)
    return await service.predict_violation_probability(request)


@router.get("/hotspots", response_model=List[ViolationHotspot])
async def get_violation_hotspots(
    city: str,
    time_window: str = Query("24h", regex="^(1h|6h|24h|7d)$"),
    min_probability: float = Query(0.5, ge=0.0, le=1.0),
    db: Session = Depends(get_db)
):
    """Get traffic violation hotspots in a city"""
    service = PredictionService(db)
    return await service.get_hotspots(city, time_window, min_probability)


@router.get("/batch-predictions")
async def get_batch_predictions(
    locations: List[str] = Query(...),
    time_horizon: str = Query("1h", regex="^(30m|1h|3h|6h)$"),
    db: Session = Depends(get_db)
):
    """Get batch predictions for multiple locations"""
    service = PredictionService(db)
    return await service.get_batch_predictions(locations, time_horizon)


@router.post("/feedback")
async def submit_prediction_feedback(
    prediction_id: str,
    actual_outcome: bool,
    db: Session = Depends(get_db)
):
    """Submit feedback for prediction to improve model accuracy"""
    service = PredictionService(db)
    return await service.submit_feedback(prediction_id, actual_outcome)
