#!/usr/bin/env python3
"""
Traffic Violation Prediction Demo
Demonstrates how to use the trained model for predictions
"""

import pandas as pd
import numpy as np
from traffic_violation_ml_model import TrafficViolationPredictor

def create_sample_prediction_data():
    """Create sample data for prediction demonstration"""
    sample_data = [
        {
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
            'severity_encoded': 2,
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
        },
        {
            'fine_amount': 300.0,
            'speed_limit': 55,
            'actual_speed': 75,
            'location_Downtown': 0,
            'location_Highway': 1,
            'violation_type_Parking': 0,
            'violation_type_Red Light': 0,
            'violation_type_Speeding': 1,
            'vehicle_type_Car': 0,
            'vehicle_type_Motorcycle': 1,
            'vehicle_type_Truck': 0,
            'severity_encoded': 3,
            'weather_encoded': 3,
            'road_condition_encoded': 3,
            'traffic_density_encoded': 3,
            'hour': 18,
            'day_of_week': 4,
            'day_of_month': 20,
            'month': 12,
            'quarter': 4,
            'year': 2023,
            'hour_sin': 0.0,
            'hour_cos': -1.0,
            'day_sin': 0.0,
            'day_cos': -1.0,
            'is_weekend': 0,
            'is_rush_hour': 1,
            'is_night': 0,
            'weather_road_interaction': 9
        }
    ]
    
    return pd.DataFrame(sample_data)

def main():
    """Main function to demonstrate model predictions"""
    print("🔮 Traffic Violation Prediction Demo")
    print("="*50)
    
    # Initialize predictor and load trained model
    predictor = TrafficViolationPredictor()
    
    # Load the trained model
    if not predictor.load_model('traffic_violation_model.pkl'):
        print("❌ Error: Could not load trained model!")
        print("💡 Please run the training script first.")
        return
    
    print(f"✅ Model loaded: {predictor.best_model_name}")
    print(f"📊 Features used: {len(predictor.feature_columns)}")
    
    # Create sample data for prediction
    print("\n📋 Creating sample prediction data...")
    sample_data = create_sample_prediction_data()
    
    print("\n🔍 Sample Data:")
    print(sample_data[['fine_amount', 'speed_limit', 'actual_speed', 'hour', 'is_rush_hour']].head())
    
    # Make predictions
    print("\n🔮 Making Predictions:")
    print("-" * 30)
    
    for i, row in sample_data.iterrows():
        print(f"\n📊 Prediction {i+1}:")
        print(f"   💰 Fine Amount: ${row['fine_amount']}")
        print(f"   🚗 Speed Limit: {row['speed_limit']} mph")
        print(f"   ⚡ Actual Speed: {row['actual_speed']} mph")
        print(f"   ⏰ Hour: {row['hour']}")
        print(f"   🚦 Rush Hour: {'Yes' if row['is_rush_hour'] else 'No'}")
        
        # Make prediction
        predictions, probabilities = predictor.predict_violation_risk(row.to_dict())
        
        if predictions is not None:
            risk_level = predictions[0]
            risk_labels = {1: 'Low', 2: 'Medium', 3: 'High'}
            
            print(f"   🎯 Predicted Risk: {risk_labels.get(risk_level, 'Unknown')}")
            
            if probabilities is not None:
                print(f"   📈 Risk Probabilities:")
                for j, prob in enumerate(probabilities[0]):
                    label = risk_labels.get(j+1, f'Class {j+1}')
                    print(f"      {label}: {prob:.2%}")
    
    print("\n🎉 Prediction demo completed!")
    print("🚀 The model is ready for real-time traffic violation risk prediction!")

if __name__ == "__main__":
    main()
