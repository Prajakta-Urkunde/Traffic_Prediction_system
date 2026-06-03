"""
Traffic Violation Prediction Model

This module implements machine learning models to predict traffic violation probability
at intersections based on various features including traffic conditions, weather, and time.
"""

import pandas as pd
import numpy as np
import pickle
import json
import os
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional, Union
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

# For LSTM model
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    LSTM_AVAILABLE = True
except ImportError:
    LSTM_AVAILABLE = False
    print("TensorFlow not available. LSTM model will be disabled.")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficViolationPredictor:
    """Machine learning model for traffic violation prediction"""
    
    def __init__(self, model_type: str = 'random_forest', config: Optional[Dict[str, Any]] = None):
        """
        Initialize the violation predictor
        
        Args:
            model_type: Type of model ('random_forest', 'lstm')
            config: Configuration dictionary
        """
        self.model_type = model_type
        self.config = config or self._get_default_config()
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = 'violation_probability'
        self.is_trained = False
        self.model_metadata = {}
        
        # Validate model type
        if model_type == 'lstm' and not LSTM_AVAILABLE:
            raise ValueError("LSTM model requires TensorFlow. Install with: pip install tensorflow")
        
        logger.info(f"Initialized {model_type} violation predictor")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'model_params': {
                'random_forest': {
                    'n_estimators': 100,
                    'max_depth': 10,
                    'min_samples_split': 5,
                    'min_samples_leaf': 2,
                    'random_state': 42,
                    'n_jobs': -1
                },
                'lstm': {
                    'units': 64,
                    'dropout_rate': 0.2,
                    'learning_rate': 0.001,
                    'batch_size': 32,
                    'epochs': 50,
                    'sequence_length': 24  # 24 hours sequence
                }
            },
            'feature_columns': [
                'vehicle_count',
                'average_speed',
                'congestion_level',
                'weather_condition',
                'hour_of_day'
            ],
            'target_type': 'probability',  # 'probability' or 'classification'
            'validation_split': 0.2,
            'random_state': 42,
            'cross_validation_folds': 5
        }
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load and prepare training data"""
        logger.info(f"Loading data from {file_path}")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
        data = pd.read_csv(file_path)
        logger.info(f"Loaded {len(data)} records with {len(data.columns)} columns")
        
        # Validate required columns
        required_columns = self.config['feature_columns'] + ['historical_violation_count']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        return data
    
    def prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for training"""
        logger.info("Preparing features...")
        
        # Create a copy to avoid modifying original data
        features_df = data.copy()
        
        # Select required feature columns
        available_features = [col for col in self.config['feature_columns'] if col in data.columns]
        self.feature_columns = available_features
        
        logger.info(f"Using features: {self.feature_columns}")
        
        # Handle categorical variables
        categorical_columns = ['congestion_level', 'weather_condition']
        for col in categorical_columns:
            if col in features_df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    features_df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(
                        features_df[col].astype(str)
                    )
                else:
                    features_df[f'{col}_encoded'] = self.label_encoders[col].transform(
                        features_df[col].astype(str)
                    )
        
        # Create final feature set
        final_features = []
        for col in self.feature_columns:
            if col in categorical_columns:
                final_features.append(f'{col}_encoded')
            else:
                final_features.append(col)
        
        self.feature_columns = final_features
        features_df = features_df[self.feature_columns]
        
        # Handle missing values
        features_df.fillna(features_df.mean(), inplace=True)
        
        logger.info(f"Prepared {len(features_df.columns)} features")
        return features_df
    
    def prepare_target(self, data: pd.DataFrame) -> pd.Series:
        """Prepare target variable"""
        logger.info("Preparing target variable...")
        
        if self.config['target_type'] == 'probability':
            # Create probability target (0-1 scale)
            max_violations = data['historical_violation_count'].max()
            if max_violations > 0:
                target = data['historical_violation_count'] / max_violations
            else:
                target = pd.Series([0.0] * len(data))
        else:
            # Create classification target (Low/Medium/High)
            violations = data['historical_violation_count']
            conditions = [
                violations <= violations.quantile(0.33),
                (violations > violations.quantile(0.33)) & (violations <= violations.quantile(0.66)),
                violations > violations.quantile(0.66)
            ]
            choices = [0, 1, 2]  # Low, Medium, High
            target = pd.Series(np.select(conditions, choices, default=1))
        
        logger.info(f"Target type: {self.config['target_type']}")
        logger.info(f"Target distribution: {target.value_counts().to_dict()}")
        
        return target
    
    def train_random_forest(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """Train Random Forest model"""
        logger.info("Training Random Forest model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=self.config['validation_split'],
            random_state=self.config['random_state'],
            stratify=y if self.config['target_type'] == 'classification' else None
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Choose model type based on target
        if self.config['target_type'] == 'probability':
            self.model = RandomForestRegressor(**self.config['model_params']['random_forest'])
        else:
            self.model = RandomForestClassifier(**self.config['model_params']['random_forest'])
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred = self.model.predict(X_test_scaled)
        
        # Calculate metrics
        if self.config['target_type'] == 'probability':
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            metrics = {
                'mse': mse,
                'rmse': np.sqrt(mse),
                'r2_score': r2,
                'mae': np.mean(np.abs(y_test - y_pred))
            }
        else:
            accuracy = self.model.score(X_test_scaled, y_test)
            cv_scores = cross_val_score(self.model, X_train_scaled, y_train, 
                                      cv=self.config['cross_validation_folds'])
            
            metrics = {
                'accuracy': accuracy,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'classification_report': classification_report(y_test, y_pred)
            }
        
        # Feature importance
        feature_importance = dict(zip(self.feature_columns, self.model.feature_importances_))
        
        # Store metadata
        self.model_metadata = {
            'model_type': 'random_forest',
            'target_type': self.config['target_type'],
            'feature_columns': self.feature_columns,
            'feature_importance': feature_importance,
            'metrics': metrics,
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'training_date': datetime.now().isoformat()
        }
        
        self.is_trained = True
        
        logger.info(f"Random Forest training completed. Metrics: {metrics}")
        return metrics
    
    def train_lstm(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """Train LSTM model for time series prediction"""
        if not LSTM_AVAILABLE:
            raise ImportError("TensorFlow is required for LSTM model")
        
        logger.info("Training LSTM model...")
        
        # For LSTM, we need sequence data
        sequence_length = self.config['model_params']['lstm']['sequence_length']
        
        # Create sequences
        X_sequences, y_sequences = self._create_sequences(X, y, sequence_length)
        
        # Split data
        split_idx = int(len(X_sequences) * (1 - self.config['validation_split']))
        X_train_seq, X_test_seq = X_sequences[:split_idx], X_sequences[split_idx:]
        y_train_seq, y_test_seq = y_sequences[:split_idx], y_sequences[split_idx:]
        
        # Scale features
        # Reshape for scaling (samples, features)
        X_train_reshaped = X_train_seq.reshape(-1, X_train_seq.shape[-1])
        X_test_reshaped = X_test_seq.reshape(-1, X_test_seq.shape[-1])
        
        X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
        X_test_scaled = self.scaler.transform(X_test_reshaped)
        
        # Reshape back to sequences
        X_train_scaled = X_train_scaled.reshape(X_train_seq.shape)
        X_test_scaled = X_test_scaled.reshape(X_test_seq.shape)
        
        # Build LSTM model
        model_params = self.config['model_params']['lstm']
        
        self.model = Sequential([
            LSTM(model_params['units'], return_sequences=True, input_shape=(sequence_length, len(self.feature_columns))),
            Dropout(model_params['dropout_rate']),
            LSTM(model_params['units'], return_sequences=False),
            Dropout(model_params['dropout_rate']),
            Dense(32, activation='relu'),
            Dense(16, activation='relu'),
            Dense(1, activation='sigmoid') if self.config['target_type'] == 'probability' else Dense(3, activation='softmax')
        ])
        
        # Compile model
        optimizer = Adam(learning_rate=model_params['learning_rate'])
        
        if self.config['target_type'] == 'probability':
            self.model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])
        else:
            self.model.compile(optimizer=optimizer, loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
            ReduceLROnPlateau(patience=5, factor=0.5)
        ]
        
        # Train model
        history = self.model.fit(
            X_train_scaled, y_train_seq,
            validation_data=(X_test_scaled, y_test_seq),
            epochs=model_params['epochs'],
            batch_size=model_params['batch_size'],
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        
        if self.config['target_type'] == 'probability':
            mse = mean_squared_error(y_test_seq, y_pred.flatten())
            r2 = r2_score(y_test_seq, y_pred.flatten())
            metrics = {
                'mse': mse,
                'rmse': np.sqrt(mse),
                'r2_score': r2,
                'mae': np.mean(np.abs(y_test_seq - y_pred.flatten())),
                'history': history.history
            }
        else:
            y_pred_classes = np.argmax(y_pred, axis=1)
            accuracy = np.mean(y_pred_classes == y_test_seq)
            metrics = {
                'accuracy': accuracy,
                'history': history.history
            }
        
        # Store metadata
        self.model_metadata = {
            'model_type': 'lstm',
            'target_type': self.config['target_type'],
            'feature_columns': self.feature_columns,
            'sequence_length': sequence_length,
            'metrics': metrics,
            'training_samples': len(X_train_seq),
            'test_samples': len(X_test_seq),
            'training_date': datetime.now().isoformat()
        }
        
        self.is_trained = True
        
        logger.info(f"LSTM training completed. Metrics: {metrics}")
        return metrics
    
    def _create_sequences(self, X: pd.DataFrame, y: pd.Series, sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM training"""
        X_array = X.values
        y_array = y.values
        
        X_sequences = []
        y_sequences = []
        
        for i in range(sequence_length, len(X_array)):
            X_sequences.append(X_array[i-sequence_length:i])
            y_sequences.append(y_array[i])
        
        return np.array(X_sequences), np.array(y_sequences)
    
    def train(self, data_file: str) -> Dict[str, Any]:
        """Train the model with data from file"""
        logger.info(f"Starting model training with {self.model_type}")
        
        # Load and prepare data
        data = self.load_data(data_file)
        X = self.prepare_features(data)
        y = self.prepare_target(data)
        
        # Train based on model type
        if self.model_type == 'random_forest':
            metrics = self.train_random_forest(X, y)
        elif self.model_type == 'lstm':
            metrics = self.train_lstm(X, y)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
        return metrics
    
    def predict_violation(self, intersection_features: Dict[str, Any]) -> float:
        """
        Predict violation probability for intersection features
        
        Args:
            intersection_features: Dictionary containing features
                - vehicle_count: Number of vehicles
                - average_speed: Average speed in km/h
                - congestion_level: Congestion level (low/medium/high/severe)
                - weather_condition: Weather condition
                - hour_of_day: Hour of day (0-23)
        
        Returns:
            Violation probability score between 0 and 1
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Convert input to DataFrame
        input_df = pd.DataFrame([intersection_features])
        
        # Validate required features
        missing_features = [col for col in self.feature_columns if col not in input_df.columns]
        if missing_features:
            raise ValueError(f"Missing required features: {missing_features}")
        
        # Prepare features (same as training)
        features_df = input_df.copy()
        
        # Handle categorical encoding
        categorical_columns = ['congestion_level', 'weather_condition']
        for col in categorical_columns:
            if col in features_df.columns and f'{col}_encoded' in self.feature_columns:
                if col in self.label_encoders:
                    try:
                        features_df[f'{col}_encoded'] = self.label_encoders[col].transform(
                            features_df[col].astype(str)
                        )
                    except ValueError as e:
                        # Handle unseen categories
                        logger.warning(f"Unseen category in {col}: {e}")
                        features_df[f'{col}_encoded'] = 0  # Default to most common
                else:
                    features_df[f'{col}_encoded'] = 0
        
        # Select and order features
        final_features = []
        for col in self.feature_columns:
            if col in features_df.columns:
                final_features.append(col)
        
        features_df = features_df[final_features]
        
        # Scale features
        features_scaled = self.scaler.transform(features_df)
        
        # Make prediction
        if self.model_type == 'lstm':
            # For LSTM, we need sequence data - use last available sequence
            # This is a simplified approach for single prediction
            prediction = self.model.predict(features_scaled.reshape(1, 1, -1))
            probability = float(prediction[0][0])
        else:
            prediction = self.model.predict(features_scaled)
            probability = float(prediction[0])
            
            # Ensure probability is in [0, 1] range
            probability = max(0.0, min(1.0, probability))
        
        return probability
    
    def predict_batch(self, features_list: List[Dict[str, Any]]) -> List[float]:
        """Predict violation probabilities for multiple intersections"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        probabilities = []
        for features in features_list:
            try:
                prob = self.predict_violation(features)
                probabilities.append(prob)
            except Exception as e:
                logger.error(f"Error predicting for features {features}: {e}")
                probabilities.append(0.5)  # Default probability
        
        return probabilities
    
    def save_model(self, model_path: str) -> str:
        """Save trained model and metadata"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Save model
        if self.model_type == 'lstm':
            model_file = model_path.replace('.pkl', '.h5')
            self.model.save(model_file)
        else:
            model_file = model_path
            with open(model_file, 'wb') as f:
                pickle.dump(self.model, f)
        
        # Save preprocessing objects
        preprocessing_data = {
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'config': self.config,
            'metadata': self.model_metadata
        }
        
        preprocessing_file = model_path.replace('.pkl', '_preprocessing.pkl')
        with open(preprocessing_file, 'wb') as f:
            pickle.dump(preprocessing_data, f)
        
        # Save metadata as JSON
        metadata_file = model_path.replace('.pkl', '_metadata.json')
        with open(metadata_file, 'w') as f:
            json.dump(self.model_metadata, f, indent=2, default=str)
        
        logger.info(f"Model saved to {model_file}")
        logger.info(f"Preprocessing data saved to {preprocessing_file}")
        logger.info(f"Metadata saved to {metadata_file}")
        
        return model_file
    
    def load_model(self, model_path: str) -> None:
        """Load trained model and preprocessing objects"""
        # Load preprocessing data
        preprocessing_file = model_path.replace('.pkl', '_preprocessing.pkl')
        with open(preprocessing_file, 'rb') as f:
            preprocessing_data = pickle.load(f)
        
        self.scaler = preprocessing_data['scaler']
        self.label_encoders = preprocessing_data['label_encoders']
        self.feature_columns = preprocessing_data['feature_columns']
        self.config = preprocessing_data['config']
        self.model_metadata = preprocessing_data['metadata']
        
        # Load model
        if self.model_type == 'lstm':
            model_file = model_path.replace('.pkl', '.h5')
            self.model = tf.keras.models.load_model(model_file)
        else:
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
        
        self.is_trained = True
        logger.info(f"Model loaded from {model_path}")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance (for Random Forest)"""
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        if self.model_type == 'random_forest' and hasattr(self.model, 'feature_importances_'):
            return dict(zip(self.feature_columns, self.model.feature_importances_))
        else:
            return {}
    
    def evaluate_model(self, test_data_file: str) -> Dict[str, Any]:
        """Evaluate model on test data"""
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        # Load test data
        test_data = self.load_data(test_data_file)
        X_test = self.prepare_features(test_data)
        y_test = self.prepare_target(test_data)
        
        # Scale features
        X_test_scaled = self.scaler.transform(X_test)
        
        # Make predictions
        if self.model_type == 'lstm':
            # For LSTM evaluation, we need sequences
            sequence_length = self.config['model_params']['lstm']['sequence_length']
            X_sequences, y_sequences = self._create_sequences(X_test, y_test, sequence_length)
            X_test_scaled = X_test_scaled.reshape(-1, sequence_length, len(self.feature_columns))
            y_pred = self.model.predict(X_test_scaled)
            
            if self.config['target_type'] == 'probability':
                y_pred = y_pred.flatten()
                y_true = y_sequences
            else:
                y_pred = np.argmax(y_pred, axis=1)
                y_true = y_sequences
        else:
            y_pred = self.model.predict(X_test_scaled)
            y_true = y_test
        
        # Calculate metrics
        if self.config['target_type'] == 'probability':
            mse = mean_squared_error(y_true, y_pred)
            r2 = r2_score(y_true, y_pred)
            metrics = {
                'mse': mse,
                'rmse': np.sqrt(mse),
                'r2_score': r2,
                'mae': np.mean(np.abs(y_true - y_pred))
            }
        else:
            accuracy = np.mean(y_pred == y_true)
            metrics = {
                'accuracy': accuracy,
                'classification_report': classification_report(y_true, y_pred)
            }
        
        logger.info(f"Model evaluation completed: {metrics}")
        return metrics


# Convenience function for easy usage
def predict_violation(intersection_features: Dict[str, Any], 
                     model_path: str = 'ml_models/violation_predictor.pkl') -> float:
    """
    Convenience function to predict violation probability
    
    Args:
        intersection_features: Dictionary with traffic features
        model_path: Path to saved model
    
    Returns:
        Violation probability (0-1)
    """
    # Determine model type from path
    if 'lstm' in model_path:
        model_type = 'lstm'
    else:
        model_type = 'random_forest'
    
    # Load and use model
    predictor = TrafficViolationPredictor(model_type=model_type)
    predictor.load_model(model_path)
    
    return predictor.predict_violation(intersection_features)


def main():
    """Main function for training and testing the model"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Traffic Violation Prediction Model')
    parser.add_argument('--mode', choices=['train', 'predict', 'evaluate'], 
                       default='train', help='Operation mode')
    parser.add_argument('--model', choices=['random_forest', 'lstm'], 
                       default='random_forest', help='Model type')
    parser.add_argument('--data', default='data_processing/output/processed_traffic_data.csv',
                       help='Training data file')
    parser.add_argument('--model_path', default='ml_models/violation_predictor.pkl',
                       help='Model save/load path')
    parser.add_argument('--target_type', choices=['probability', 'classification'],
                       default='probability', help='Target variable type')
    
    args = parser.parse_args()
    
    # Create models directory
    os.makedirs('ml_models', exist_ok=True)
    
    # Configure model
    config = {
        'target_type': args.target_type,
        'model_params': {
            'random_forest': {
                'n_estimators': 100,
                'max_depth': 10,
                'random_state': 42
            }
        }
    }
    
    # Initialize predictor
    predictor = TrafficViolationPredictor(model_type=args.model, config=config)
    
    try:
        if args.mode == 'train':
            print(f"Training {args.model} model...")
            metrics = predictor.train(args.data)
            
            # Save model
            model_path = predictor.save_model(args.model_path)
            
            print(f"\nTraining completed!")
            print(f"Model saved to: {model_path}")
            print(f"Metrics: {metrics}")
            
            # Show feature importance if available
            if args.model == 'random_forest':
                importance = predictor.get_feature_importance()
                print(f"\nFeature Importance:")
                for feature, score in sorted(importance.items(), key=lambda x: x[1], reverse=True):
                    print(f"  {feature}: {score:.4f}")
        
        elif args.mode == 'predict':
            # Example prediction
            example_features = {
                'vehicle_count': 75,
                'average_speed': 35.5,
                'congestion_level': 'medium',
                'weather_condition': 'clear',
                'hour_of_day': 14
            }
            
            probability = predict_violation(example_features, args.model_path)
            print(f"Violation probability: {probability:.3f}")
        
        elif args.mode == 'evaluate':
            print(f"Evaluating model on test data...")
            metrics = predictor.evaluate_model(args.data)
            print(f"Evaluation metrics: {metrics}")
    
    except Exception as e:
        logger.error(f"Error in {args.mode} mode: {e}")
        raise


if __name__ == "__main__":
    main()
