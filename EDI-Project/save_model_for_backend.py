#!/usr/bin/env python3
"""
Save Traffic Model for Backend API
Saves the trained ML model in the correct format for backend integration
"""

import os
import joblib
import pandas as pd
from traffic_violation_ml_model import TrafficViolationPredictor

def save_model_for_backend():
    """Save the trained model specifically for backend API use"""
    print("💾 Saving Traffic Model for Backend API")
    print("="*50)
    
    # Check if processed data exists
    data_file = "traffic_violations_processed.csv"
    if not os.path.exists(data_file):
        print(f"❌ Error: Preprocessed data file '{data_file}' not found!")
        print("💡 Please run the preprocessing and training scripts first.")
        return False
    
    # Initialize predictor
    predictor = TrafficViolationPredictor()
    
    # Try to load existing trained model
    model_file = "traffic_model.pkl"
    if os.path.exists(model_file):
        print(f"📁 Loading existing model from: {model_file}")
        if predictor.load_model(model_file):
            print("✅ Model loaded successfully!")
        else:
            print("❌ Error loading existing model, will train new one...")
            train_new_model(predictor, data_file)
    else:
        print("🔧 No existing model found, training new model...")
        train_new_model(predictor, data_file)
    
    # Save model in backend-compatible format
    print("\n🔧 Preparing model for backend API...")
    
    # Create backend-specific model data
    backend_model_data = {
        'model': predictor.best_model,
        'model_name': predictor.best_model_name,
        'feature_columns': predictor.feature_columns,
        'target_column': predictor.target_column,
        'scaler': predictor.scalers.get('standard'),
        'model_metadata': {
            'accuracy': predictor.models[predictor.best_model_name]['test_score'],
            'training_samples': len(predictor.y_train) if predictor.y_train is not None else 0,
            'features_count': len(predictor.feature_columns) if predictor.feature_columns else 0,
            'target_classes': list(predictor.y_train.unique()) if predictor.y_train is not None else []
        }
    }
    
    # Save with joblib for backend compatibility
    try:
        joblib.dump(backend_model_data, 'traffic_model.pkl', compress=3)
        print("✅ Model saved successfully as 'traffic_model.pkl'")
        
        # Verify model can be loaded
        test_model = joblib.load('traffic_model.pkl')
        print(f"✅ Model verification successful!")
        print(f"🤖 Model type: {test_model['model_name']}")
        print(f"📊 Features: {len(test_model['feature_columns'])}")
        print(f"🎯 Target: {test_model['target_column']}")
        print(f"📈 Accuracy: {test_model['model_metadata']['accuracy']:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving model: {e}")
        return False

def train_new_model(predictor, data_file):
    """Train a new model if none exists"""
    print("🤖 Training new model...")
    
    # Load data
    df = predictor.load_data(data_file)
    if df is None:
        return False
    
    # Prepare features and target
    X, y = predictor.prepare_features_and_target(df)
    if X is None:
        return False
    
    # Split and scale data
    predictor.split_data(X, y)
    predictor.scale_features()
    
    # Train models
    predictor.train_models()
    
    # Evaluate and tune
    predictor.evaluate_models()
    predictor.hyperparameter_tuning()
    
    print("✅ Model training completed!")

def create_model_info_file():
    """Create a model information file for backend reference"""
    print("\n📄 Creating model information file...")
    
    try:
        # Load model to get info
        model_data = joblib.load('traffic_model.pkl')
        
        info = {
            'model_name': model_data['model_name'],
            'model_type': type(model_data['model']).__name__,
            'features': model_data['feature_columns'],
            'target': model_data['target_column'],
            'accuracy': float(model_data['model_metadata']['accuracy']),
            'training_samples': int(model_data['model_metadata']['training_samples']),
            'features_count': int(model_data['model_metadata']['features_count']),
            'target_classes': [int(x) for x in model_data['model_metadata']['target_classes']],
            'usage': {
                'load_model': "joblib.load('traffic_model.pkl')",
                'predict': "model['model'].predict(scaled_data)",
                'features_required': "All columns in model['feature_columns']"
            }
        }
        
        # Save as JSON for easy backend reading
        import json
        with open('traffic_model_info.json', 'w') as f:
            json.dump(info, f, indent=2)
        
        print("✅ Model info saved as 'traffic_model_info.json'")
        return True
        
    except Exception as e:
        print(f"❌ Error creating info file: {e}")
        return False

def test_model_loading():
    """Test that the model can be loaded and used"""
    print("\n🧪 Testing model loading and prediction...")
    
    try:
        # Load model
        model_data = joblib.load('traffic_model.pkl')
        model = model_data['model']
        scaler = model_data['scaler']
        feature_columns = model_data['feature_columns']
        
        print("✅ Model loaded successfully")
        
        # Create sample data for testing
        sample_data = pd.DataFrame({
            'fine_amount': [150.0],
            'speed_limit': [35],
            'actual_speed': [45],
            'location_Downtown': [1],
            'location_Highway': [0],
            'violation_type_Parking': [0],
            'violation_type_Red Light': [1],
            'violation_type_Speeding': [0],
            'vehicle_type_Car': [1],
            'vehicle_type_Motorcycle': [0],
            'vehicle_type_Truck': [0],
            'weather_encoded': [1],
            'road_condition_encoded': [2],
            'traffic_density_encoded': [2],
            'hour': [14],
            'day_of_week': [2],
            'day_of_month': [15],
            'month': [6],
            'quarter': [2],
            'year': [2023],
            'hour_sin': [0.0],
            'hour_cos': [1.0],
            'day_sin': [0.0],
            'day_cos': [1.0],
            'is_weekend': [0],
            'is_rush_hour': [0],
            'is_night': [0],
            'weather_road_interaction': [2]
        })
        
        # Ensure we have all required features
        for col in feature_columns:
            if col not in sample_data.columns:
                sample_data[col] = 0
        
        # Select features in correct order
        X_sample = sample_data[feature_columns]
        
        # Scale if needed
        if scaler is not None and model_data['model_name'] != 'Decision Tree':
            X_sample_scaled = scaler.transform(X_sample)
            prediction = model.predict(X_sample_scaled)
        else:
            prediction = model.predict(X_sample)
        
        print(f"✅ Test prediction successful: {prediction[0]}")
        return True
        
    except Exception as e:
        print(f"❌ Error in model test: {e}")
        return False

def main():
    """Main function to save model for backend"""
    print("🚦 Traffic Model Backend Preparation")
    print("="*50)
    
    # Save model for backend
    if not save_model_for_backend():
        print("❌ Failed to save model for backend")
        return
    
    # Create model info file
    create_model_info_file()
    
    # Test model loading
    test_model_loading()
    
    print("\n🎉 Model preparation completed!")
    print("📁 Files created:")
    print("   • traffic_model.pkl - Main model file")
    print("   • traffic_model_info.json - Model information")
    print("🚀 Model is ready for backend API integration!")

if __name__ == "__main__":
    main()
