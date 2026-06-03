import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
import joblib
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

from app.schemas.predictions import PredictionRequest, PredictionResponse, PredictionType


class ViolationPredictor:
    """AI model for predicting traffic violations"""
    
    def __init__(self, model_path: str = "./models"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = "violation_occurred"
        self.logger = logging.getLogger(__name__)
        
        # Initialize model
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the machine learning model"""
        try:
            # Use ensemble of models for better performance
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=6,
                random_state=42
            )
            self.logger.info("Violation predictor model initialized")
        except Exception as e:
            self.logger.error(f"Error initializing model: {e}")
            raise
    
    def prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for prediction"""
        try:
            # Time-based features
            data['hour'] = pd.to_datetime(data['timestamp']).dt.hour
            data['day_of_week'] = pd.to_datetime(data['timestamp']).dt.dayofweek
            data['is_weekend'] = data['day_of_week'].isin([5, 6]).astype(int)
            
            # Rush hour indicators
            data['is_morning_rush'] = ((data['hour'] >= 7) & (data['hour'] <= 9)).astype(int)
            data['is_evening_rush'] = ((data['hour'] >= 17) & (data['hour'] <= 19)).astype(int)
            
            # Weather encoding
            if 'weather_condition' in data.columns:
                if 'weather_condition' not in self.label_encoders:
                    self.label_encoders['weather_condition'] = LabelEncoder()
                    data['weather_encoded'] = self.label_encoders['weather_condition'].fit_transform(data['weather_condition'].fillna('unknown'))
                else:
                    data['weather_encoded'] = self.label_encoders['weather_condition'].transform(data['weather_condition'].fillna('unknown'))
            
            # Road type encoding
            if 'road_type' in data.columns:
                if 'road_type' not in self.label_encoders:
                    self.label_encoders['road_type'] = LabelEncoder()
                    data['road_type_encoded'] = self.label_encoders['road_type'].fit_transform(data['road_type'].fillna('unknown'))
                else:
                    data['road_type_encoded'] = self.label_encoders['road_type'].transform(data['road_type'].fillna('unknown'))
            
            # Traffic density features
            data['traffic_density_squared'] = data['traffic_density'] ** 2
            data['speed_density_ratio'] = np.where(
                data['traffic_density'] > 0,
                data['average_speed'] / data['traffic_density'],
                0
            )
            
            # Location-based features (simplified)
            data['location_cluster'] = (data['latitude'].round(2).astype(str) + '_' + 
                                       data['longitude'].round(2).astype(str))
            
            # Select feature columns
            feature_cols = [
                'hour', 'day_of_week', 'is_weekend', 'is_morning_rush', 'is_evening_rush',
                'vehicle_count', 'average_speed', 'traffic_density', 'traffic_density_squared',
                'speed_density_ratio'
            ]
            
            if 'weather_encoded' in data.columns:
                feature_cols.append('weather_encoded')
            if 'road_type_encoded' in data.columns:
                feature_cols.append('road_type_encoded')
            
            self.feature_columns = feature_cols
            return data[feature_cols]
            
        except Exception as e:
            self.logger.error(f"Error preparing features: {e}")
            raise
    
    def train(self, training_data: pd.DataFrame) -> Dict[str, Any]:
        """Train the violation prediction model"""
        try:
            self.logger.info("Starting model training...")
            
            # Prepare features
            X = self.prepare_features(training_data)
            y = training_data[self.target_column]
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model.fit(X_train_scaled, y_train)
            
            # Make predictions
            y_pred = self.model.predict(X_test_scaled)
            y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
            
            # Calculate metrics
            metrics = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred),
                'recall': recall_score(y_test, y_pred),
                'auc_roc': roc_auc_score(y_test, y_pred_proba)
            }
            
            self.logger.info(f"Model training completed. Metrics: {metrics}")
            
            # Save model
            self._save_model()
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error training model: {e}")
            raise
    
    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """Make prediction for violation probability"""
        try:
            # Prepare input data
            input_data = pd.DataFrame([{
                'timestamp': datetime.now(),
                'location': request.location,
                'latitude': request.latitude,
                'longitude': request.longitude,
                'vehicle_count': 50,  # Default values, should be from real-time data
                'average_speed': 30.0,
                'traffic_density': 0.5,
                'weather_condition': 'clear',
                'road_type': 'urban'
            }])
            
            # Add additional features if provided
            if request.additional_features:
                for key, value in request.additional_features.items():
                    input_data[key] = value
            
            # Prepare features
            X = self.prepare_features(input_data)
            X_scaled = self.scaler.transform(X)
            
            # Make prediction
            prediction_proba = self.model.predict_proba(X_scaled)[0, 1]
            prediction = int(prediction_proba > 0.5)
            
            # Determine risk level
            if prediction_proba < 0.3:
                risk_level = "low"
            elif prediction_proba < 0.7:
                risk_level = "medium"
            else:
                risk_level = "high"
            
            # Generate recommendations
            recommendations = self._generate_recommendations(prediction_proba, risk_level)
            
            # Calculate confidence interval
            confidence_interval = {
                "lower": max(0, prediction_proba - 0.1),
                "upper": min(1, prediction_proba + 0.1)
            }
            
            return PredictionResponse(
                id=f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                location=request.location,
                latitude=request.latitude,
                longitude=request.longitude,
                prediction_type=request.prediction_type,
                predicted_probability=prediction_proba,
                predicted_value=float(prediction),
                confidence_interval=confidence_interval,
                model_version="1.0.0",
                timestamp=datetime.now(),
                time_horizon=request.time_horizon,
                risk_level=risk_level,
                recommendations=recommendations
            )
            
        except Exception as e:
            self.logger.error(f"Error making prediction: {e}")
            raise
    
    def _generate_recommendations(self, probability: float, risk_level: str) -> List[str]:
        """Generate recommendations based on prediction"""
        recommendations = []
        
        if risk_level == "high":
            recommendations.extend([
                "Increase police patrol in this area",
                "Deploy mobile speed detection units",
                "Issue traffic advisories for drivers",
                "Consider temporary traffic calming measures"
            ])
        elif risk_level == "medium":
            recommendations.extend([
                "Monitor traffic conditions closely",
                "Prepare additional enforcement resources",
                "Check signal timing optimization"
            ])
        else:
            recommendations.extend([
                "Continue normal monitoring",
                "Maintain regular patrol schedules"
            ])
        
        return recommendations
    
    def _save_model(self):
        """Save the trained model"""
        try:
            import os
            os.makedirs(self.model_path, exist_ok=True)
            
            joblib.dump(self.model, f"{self.model_path}/violation_predictor.pkl")
            joblib.dump(self.scaler, f"{self.model_path}/scaler.pkl")
            joblib.dump(self.label_encoders, f"{self.model_path}/label_encoders.pkl")
            
            self.logger.info("Model saved successfully")
        except Exception as e:
            self.logger.error(f"Error saving model: {e}")
    
    def load_model(self):
        """Load a pre-trained model"""
        try:
            self.model = joblib.load(f"{self.model_path}/violation_predictor.pkl")
            self.scaler = joblib.load(f"{self.model_path}/scaler.pkl")
            self.label_encoders = joblib.load(f"{self.model_path}/label_encoders.pkl")
            
            self.logger.info("Model loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            raise
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from the trained model"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        importance = self.model.feature_importances_
        feature_importance = dict(zip(self.feature_columns, importance))
        
        # Sort by importance
        sorted_features = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))
        
        return sorted_features
