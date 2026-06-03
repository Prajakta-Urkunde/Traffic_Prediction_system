"""
Simple training script for traffic violation prediction model
"""

import os
import sys
import logging
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_models.violation_predictor import TrafficViolationPredictor, predict_violation

def setup_logging():
    """Setup logging configuration"""
    os.makedirs('ml_models/logs', exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('ml_models/logs/training.log'),
            logging.StreamHandler()
        ]
    )

def train_random_forest_model():
    """Train a Random Forest model for violation prediction"""
    logger = logging.getLogger(__name__)
    
    print("=" * 60)
    print("TRAINING RANDOM FOREST VIOLATION PREDICTION MODEL")
    print("=" * 60)
    
    # Configuration
    config = {
        'target_type': 'probability',  # Predict probability (0-1)
        'model_params': {
            'random_forest': {
                'n_estimators': 100,
                'max_depth': 15,
                'min_samples_split': 5,
                'min_samples_leaf': 2,
                'random_state': 42,
                'n_jobs': -1
            }
        },
        'feature_columns': [
            'vehicle_count',
            'average_speed',
            'congestion_level',
            'weather_condition',
            'hour_of_day'
        ],
        'validation_split': 0.2,
        'random_state': 42
    }
    
    # Initialize predictor
    predictor = TrafficViolationPredictor(model_type='random_forest', config=config)
    
    # Check if data file exists
    data_file = 'data_processing/output/processed_traffic_data.csv'
    if not os.path.exists(data_file):
        # Try alternative locations
        alternative_files = [
            'data_generation/output/traffic_data.csv',
            'data_processing/output/processed_traffic_data_train.csv'
        ]
        
        for alt_file in alternative_files:
            if os.path.exists(alt_file):
                data_file = alt_file
                break
        else:
            logger.error("No training data found. Please run the data processing pipeline first.")
            print("\nERROR: No training data found!")
            print("Please run the following commands first:")
            print("1. cd data_generation")
            print("2. python main.py --mode generate")
            print("3. cd ../data_processing")
            print("4. python main.py --mode pipeline")
            return None
    
    print(f"Using training data: {data_file}")
    
    try:
        # Train the model
        print("\nTraining Random Forest model...")
        metrics = predictor.train(data_file)
        
        # Save the model
        model_path = 'ml_models/random_forest_violation_predictor.pkl'
        saved_path = predictor.save_model(model_path)
        
        # Display results
        print(f"\n✅ TRAINING COMPLETED SUCCESSFULLY!")
        print(f"Model saved to: {saved_path}")
        print(f"\n📊 MODEL METRICS:")
        for metric, value in metrics.items():
            if isinstance(value, (int, float)):
                print(f"  {metric}: {value:.4f}")
        
        # Display feature importance
        feature_importance = predictor.get_feature_importance()
        if feature_importance:
            print(f"\n🎯 FEATURE IMPORTANCE:")
            for feature, importance in sorted(feature_importance.items(), 
                                           key=lambda x: x[1], reverse=True):
                print(f"  {feature}: {importance:.4f}")
        
        # Test prediction
        print(f"\n🧪 TESTING PREDICTION FUNCTION:")
        test_features = {
            'vehicle_count': 85,
            'average_speed': 32.5,
            'congestion_level': 'high',
            'weather_condition': 'rain',
            'hour_of_day': 18  # 6 PM
        }
        
        probability = predictor.predict_violation(test_features)
        print(f"  Test features: {test_features}")
        print(f"  Predicted violation probability: {probability:.3f}")
        
        # Test convenience function
        convenience_prob = predict_violation(test_features, saved_path)
        print(f"  Convenience function result: {convenience_prob:.3f}")
        
        return predictor
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        print(f"\n❌ TRAINING FAILED: {e}")
        return None

def train_lstm_model():
    """Train an LSTM model for violation prediction"""
    logger = logging.getLogger(__name__)
    
    print("=" * 60)
    print("TRAINING LSTM VIOLATION PREDICTION MODEL")
    print("=" * 60)
    
    # Check if TensorFlow is available
    try:
        import tensorflow as tf
        print(f"TensorFlow version: {tf.__version__}")
    except ImportError:
        print("❌ TensorFlow not available. Install with: pip install tensorflow")
        return None
    
    # Configuration
    config = {
        'target_type': 'probability',
        'model_params': {
            'lstm': {
                'units': 64,
                'dropout_rate': 0.2,
                'learning_rate': 0.001,
                'batch_size': 32,
                'epochs': 20,  # Reduced for demo
                'sequence_length': 24
            }
        },
        'feature_columns': [
            'vehicle_count',
            'average_speed',
            'congestion_level',
            'weather_condition',
            'hour_of_day'
        ],
        'validation_split': 0.2,
        'random_state': 42
    }
    
    # Initialize predictor
    predictor = TrafficViolationPredictor(model_type='lstm', config=config)
    
    # Check data file
    data_file = 'data_processing/output/processed_traffic_data.csv'
    if not os.path.exists(data_file):
        print("❌ No training data found. Please run data processing first.")
        return None
    
    try:
        # Train the model
        print("\nTraining LSTM model...")
        metrics = predictor.train(data_file)
        
        # Save the model
        model_path = 'ml_models/lstm_violation_predictor.pkl'
        saved_path = predictor.save_model(model_path)
        
        # Display results
        print(f"\n✅ LSTM TRAINING COMPLETED!")
        print(f"Model saved to: {saved_path}")
        print(f"\n📊 MODEL METRICS:")
        for metric, value in metrics.items():
            if metric != 'history' and isinstance(value, (int, float)):
                print(f"  {metric}: {value:.4f}")
        
        # Test prediction
        test_features = {
            'vehicle_count': 75,
            'average_speed': 28.0,
            'congestion_level': 'severe',
            'weather_condition': 'snow',
            'hour_of_day': 8  # 8 AM
        }
        
        probability = predictor.predict_violation(test_features)
        print(f"\n🧪 TEST PREDICTION:")
        print(f"  Features: {test_features}")
        print(f"  Predicted probability: {probability:.3f}")
        
        return predictor
        
    except Exception as e:
        logger.error(f"LSTM training failed: {e}")
        print(f"\n❌ LSTM TRAINING FAILED: {e}")
        return None

def demo_predictions():
    """Demonstrate prediction functionality"""
    print("\n" + "=" * 60)
    print("VIOLATION PREDICTION DEMONSTRATION")
    print("=" * 60)
    
    # Test scenarios
    scenarios = [
        {
            'name': 'Low Risk - Clear Weather, Light Traffic',
            'features': {
                'vehicle_count': 25,
                'average_speed': 55.0,
                'congestion_level': 'low',
                'weather_condition': 'clear',
                'hour_of_day': 10  # 10 AM
            }
        },
        {
            'name': 'Medium Risk - Rain, Moderate Traffic',
            'features': {
                'vehicle_count': 60,
                'average_speed': 35.0,
                'congestion_level': 'medium',
                'weather_condition': 'rain',
                'hour_of_day': 17  # 5 PM
            }
        },
        {
            'name': 'High Risk - Snow, Heavy Traffic, Rush Hour',
            'features': {
                'vehicle_count': 95,
                'average_speed': 20.0,
                'congestion_level': 'high',
                'weather_condition': 'snow',
                'hour_of_day': 8  # 8 AM
            }
        },
        {
            'name': 'Severe Risk - Fog, Severe Congestion',
            'features': {
                'vehicle_count': 120,
                'average_speed': 15.0,
                'congestion_level': 'severe',
                'weather_condition': 'fog',
                'hour_of_day': 18  # 6 PM
            }
        }
    ]
    
    # Try Random Forest model
    rf_model_path = 'ml_models/random_forest_violation_predictor.pkl'
    if os.path.exists(rf_model_path):
        print(f"\n🌲 RANDOM FOREST PREDICTIONS:")
        for scenario in scenarios:
            try:
                probability = predict_violation(scenario['features'], rf_model_path)
                risk_level = "Low" if probability < 0.3 else "Medium" if probability < 0.7 else "High"
                print(f"  {scenario['name']}: {probability:.3f} ({risk_level} Risk)")
            except Exception as e:
                print(f"  {scenario['name']}: Error - {e}")
    
    # Try LSTM model
    lstm_model_path = 'ml_models/lstm_violation_predictor.pkl'
    if os.path.exists(lstm_model_path):
        print(f"\n🧠 LSTM PREDICTIONS:")
        for scenario in scenarios:
            try:
                probability = predict_violation(scenario['features'], lstm_model_path)
                risk_level = "Low" if probability < 0.3 else "Medium" if probability < 0.7 else "High"
                print(f"  {scenario['name']}: {probability:.3f} ({risk_level} Risk)")
            except Exception as e:
                print(f"  {scenario['name']}: Error - {e}")

def main():
    """Main function"""
    setup_logging()
    
    print("🚦 TRAFFIC VIOLATION PREDICTION MODEL TRAINER")
    print("=" * 60)
    
    # Train Random Forest model
    rf_predictor = train_random_forest_model()
    
    # Train LSTM model (optional)
    print("\n" + "=" * 60)
    user_input = input("Train LSTM model as well? (y/n): ").lower().strip()
    if user_input == 'y':
        lstm_predictor = train_lstm_model()
    
    # Demonstrate predictions
    if rf_predictor:
        demo_predictions()
    
    print("\n" + "=" * 60)
    print("TRAINING COMPLETE!")
    print("=" * 60)
    print("\n📁 Generated Files:")
    print("  - ml_models/random_forest_violation_predictor.pkl")
    print("  - ml_models/random_forest_violation_predictor_preprocessing.pkl")
    print("  - ml_models/random_forest_violation_predictor_metadata.json")
    
    if os.path.exists('ml_models/lstm_violation_predictor.pkl'):
        print("  - ml_models/lstm_violation_predictor.pkl")
        print("  - ml_models/lstm_violation_predictor_preprocessing.pkl")
        print("  - ml_models/lstm_violation_predictor_metadata.json")
    
    print("\n🎯 Usage Example:")
    print("```python")
    print("from ml_models.violation_predictor import predict_violation")
    print("")
    print("features = {")
    print("    'vehicle_count': 75,")
    print("    'average_speed': 35.5,")
    print("    'congestion_level': 'medium',")
    print("    'weather_condition': 'clear',")
    print("    'hour_of_day': 14")
    print("}")
    print("")
    print("probability = predict_violation(features)")
    print("print(f'Violation probability: {probability:.3f}')")
    print("```")
    
    print("\n✅ Models are ready for use!")

if __name__ == "__main__":
    main()
