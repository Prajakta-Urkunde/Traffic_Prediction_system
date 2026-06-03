#!/usr/bin/env python3
"""
Backend API Model Integration Example
Shows how to integrate the saved traffic model in a FastAPI backend
"""

import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

# Initialize FastAPI app
app = FastAPI(title="Traffic Violation Prediction API", version="1.0.0")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for model
model = None
scaler = None
feature_columns = None
model_metadata = None

class TrafficViolationRequest(BaseModel):
    """Request model for traffic violation prediction"""
    fine_amount: float
    speed_limit: int
    actual_speed: int
    location_Downtown: int = 0
    location_Highway: int = 0
    violation_type_Parking: int = 0
    violation_type_Red_Light: int = 0
    violation_type_Speeding: int = 0
    vehicle_type_Car: int = 0
    vehicle_type_Motorcycle: int = 0
    vehicle_type_Truck: int = 0
    weather_encoded: int = 1
    road_condition_encoded: int = 1
    traffic_density_encoded: int = 1
    hour: int
    day_of_week: int
    day_of_month: int
    month: int
    quarter: int
    year: int
    hour_sin: float = 0.0
    hour_cos: float = 1.0
    day_sin: float = 0.0
    day_cos: float = 1.0
    is_weekend: int = 0
    is_rush_hour: int = 0
    is_night: int = 0
    weather_road_interaction: int = 1

class PredictionResponse(BaseModel):
    """Response model for prediction results"""
    prediction: int
    risk_level: str
    confidence: float
    probabilities: dict

def load_model():
    """Load the trained model and scaler"""
    global model, scaler, feature_columns, model_metadata
    
    try:
        # Load the model
        model_data = joblib.load('traffic_model.pkl')
        
        model = model_data['model']
        scaler = model_data['scaler']
        feature_columns = model_data['feature_columns']
        model_metadata = model_data['model_metadata']
        
        logger.info(f"Model loaded successfully: {model_data['model_name']}")
        logger.info(f"Features: {len(feature_columns)}")
        logger.info(f"Accuracy: {model_metadata['accuracy']:.4f}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        return False

def predict_violation_risk(data: TrafficViolationRequest):
    """Make prediction using the loaded model"""
    try:
        # Convert request to DataFrame
        input_data = pd.DataFrame([data.dict()])
        
        # Ensure all required features are present
        for col in feature_columns:
            if col not in input_data.columns:
                input_data[col] = 0
        
        # Select features in correct order
        X = input_data[feature_columns]
        
        # Scale if needed (Decision Tree doesn't need scaling)
        if scaler is not None and model_metadata.get('model_name') != 'Decision Tree':
            X_scaled = scaler.transform(X)
            prediction = model.predict(X_scaled)[0]
            probabilities = model.predict_proba(X_scaled)[0]
        else:
            prediction = model.predict(X)[0]
            probabilities = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
        
        # Map prediction to risk level
        risk_levels = {1: 'Low', 2: 'Medium', 3: 'High'}
        risk_level = risk_levels.get(prediction, 'Unknown')
        
        # Calculate confidence
        confidence = float(max(probabilities)) if probabilities is not None else 0.0
        
        # Create probability dictionary
        prob_dict = {}
        if probabilities is not None:
            for i, prob in enumerate(probabilities):
                level = risk_levels.get(i+1, f'Class {i+1}')
                prob_dict[level] = float(prob)
        
        return PredictionResponse(
            prediction=int(prediction),
            risk_level=risk_level,
            confidence=confidence,
            probabilities=prob_dict
        )
        
    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    if not load_model():
        raise Exception("Failed to load model on startup")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Traffic Violation Prediction API",
        "model_loaded": model is not None,
        "features_count": len(feature_columns) if feature_columns else 0,
        "accuracy": model_metadata['accuracy'] if model_metadata else 0.0
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "model_type": type(model).__name__ if model else None
    }

@app.get("/model/info")
async def model_info():
    """Get model information"""
    if not model_metadata:
        raise HTTPException(status_code=404, detail="Model metadata not available")
    
    return {
        "model_name": model_metadata.get('model_name', 'Unknown'),
        "accuracy": model_metadata.get('accuracy', 0.0),
        "training_samples": model_metadata.get('training_samples', 0),
        "features_count": model_metadata.get('features_count', 0),
        "target_classes": model_metadata.get('target_classes', []),
        "features": feature_columns
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict_violation(request: TrafficViolationRequest):
    """Predict traffic violation risk"""
    if not model:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return predict_violation_risk(request)

@app.post("/predict/batch", response_model=List[PredictionResponse])
async def predict_batch(requests: List[TrafficViolationRequest]):
    """Predict multiple traffic violations at once"""
    if not model:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    results = []
    for request in requests:
        result = predict_violation_risk(request)
        results.append(result)
    
    return results

if __name__ == "__main__":
    import uvicorn
    
    # Load model before starting server
    if load_model():
        print("✅ Model loaded successfully!")
        print("🚀 Starting FastAPI server...")
        uvicorn.run(app, host="0.0.0.0", port=8001)
    else:
        print("❌ Failed to load model. Exiting...")
        exit(1)
