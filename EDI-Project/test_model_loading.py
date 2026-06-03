#!/usr/bin/env python3
"""
Test Model Loading
Simple script to test that the saved model can be loaded and used
"""

import joblib
import pandas as pd
import numpy as np

def test_model_loading():
    """Test loading and using the saved model"""
    print("🧪 Testing Model Loading and Usage")
    print("="*40)
    
    try:
        # Load the model
        print("📁 Loading model...")
        model_data = joblib.load('traffic_model.pkl')
        
        # Extract model components
        model = model_data['model']
        scaler = model_data['scaler']
        feature_columns = model_data['feature_columns']
        target_column = model_data['target_column']
        model_metadata = model_data['model_metadata']
        
        print("✅ Model loaded successfully!")
        print(f"🤖 Model type: {type(model).__name__}")
        print(f"📊 Features: {len(feature_columns)}")
        print(f"🎯 Target: {target_column}")
        print(f"📈 Accuracy: {model_metadata['accuracy']:.4f}")
        
        # Create test data
        print("\n🔧 Creating test data...")
        test_data = {
            'fine_amount': 150.0,
            'speed_limit': 35,
            'actual_speed': 45,
            'location_Downtown': 1,
            'location_Highway': 0,
            'violation_type_Parking': 0,
            'violation_type_Red Light': 1,
            'violation_type_Speeding': 0,
            'vehicle_type_Car': 1,
            'vehicle_type_Motorcycle': 0,
            'vehicle_type_Truck': 0,
            'weather_encoded': 1,
            'road_condition_encoded': 2,
            'traffic_density_encoded': 2,
            'hour': 14,
            'day_of_week': 2,
            'day_of_month': 15,
            'month': 6,
            'quarter': 2,
            'year': 2023,
            'hour_sin': 0.0,
            'hour_cos': 1.0,
            'day_sin': 0.0,
            'day_cos': 1.0,
            'is_weekend': 0,
            'is_rush_hour': 0,
            'is_night': 0,
            'weather_road_interaction': 2
        }
        
        # Convert to DataFrame
        df = pd.DataFrame([test_data])
        
        # Ensure all required features are present
        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        # Select features in correct order
        X = df[feature_columns]
        
        print(f"📋 Test data shape: {X.shape}")
        print(f"📋 Features used: {list(X.columns)}")
        
        # Make prediction
        print("\n🔮 Making prediction...")
        
        # Scale if needed
        if scaler is not None and model_metadata.get('model_name') != 'Decision Tree':
            X_scaled = scaler.transform(X)
            prediction = model.predict(X_scaled)[0]
            probabilities = model.predict_proba(X_scaled)[0] if hasattr(model, 'predict_proba') else None
        else:
            prediction = model.predict(X)[0]
            probabilities = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
        
        # Map prediction to risk level
        risk_levels = {1: 'Low', 2: 'Medium', 3: 'High'}
        risk_level = risk_levels.get(prediction, 'Unknown')
        
        print(f"🎯 Prediction: {prediction}")
        print(f"🚦 Risk Level: {risk_level}")
        
        if probabilities is not None:
            print(f"📊 Probabilities:")
            for i, prob in enumerate(probabilities):
                level = risk_levels.get(i+1, f'Class {i+1}')
                print(f"   {level}: {prob:.2%}")
        
        print("\n✅ Model test completed successfully!")
        print("🚀 Model is ready for backend API integration!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during model test: {e}")
        return False

def test_model_info():
    """Test reading model information from JSON"""
    print("\n📄 Testing Model Information File")
    print("="*40)
    
    try:
        import json
        
        # Load model info
        with open('traffic_model_info.json', 'r') as f:
            model_info = json.load(f)
        
        print("✅ Model info loaded successfully!")
        print(f"🤖 Model: {model_info['model_name']}")
        print(f"📊 Features: {model_info['features_count']}")
        print(f"📈 Accuracy: {model_info['accuracy']:.4f}")
        print(f"🎯 Target: {model_info['target']}")
        
        print(f"\n📋 Features list:")
        for i, feature in enumerate(model_info['features'], 1):
            print(f"   {i:2d}. {feature}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading model info: {e}")
        return False

def main():
    """Main function"""
    print("🚦 Traffic Model Testing Suite")
    print("="*50)
    
    # Test model loading
    success1 = test_model_loading()
    
    # Test model info
    success2 = test_model_info()
    
    if success1 and success2:
        print("\n🎉 All tests passed!")
        print("💾 Model files ready for backend:")
        print("   • traffic_model.pkl - Main model")
        print("   • traffic_model_info.json - Model info")
        print("🚀 Ready to integrate with backend API!")
    else:
        print("\n❌ Some tests failed!")
        print("🔧 Please check model files and try again.")

if __name__ == "__main__":
    main()
