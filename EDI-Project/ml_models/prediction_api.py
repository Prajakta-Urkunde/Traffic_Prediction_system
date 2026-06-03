"""
Simple API for traffic violation prediction
"""

from flask import Flask, request, jsonify
import os
import logging
from datetime import datetime
import traceback

# Add parent directory to path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_models.violation_predictor import TrafficViolationPredictor, predict_violation

app = Flask(__name__)

# Global variables for models
rf_predictor = None
lstm_predictor = None
models_loaded = False

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_models():
    """Load trained models"""
    global rf_predictor, lstm_predictor, models_loaded
    
    try:
        # Load Random Forest model
        rf_path = 'ml_models/random_forest_violation_predictor.pkl'
        if os.path.exists(rf_path):
            rf_predictor = TrafficViolationPredictor(model_type='random_forest')
            rf_predictor.load_model(rf_path)
            logger.info("Random Forest model loaded successfully")
        
        # Load LSTM model
        lstm_path = 'ml_models/lstm_violation_predictor.pkl'
        if os.path.exists(lstm_path):
            lstm_predictor = TrafficViolationPredictor(model_type='lstm')
            lstm_predictor.load_model(lstm_path)
            logger.info("LSTM model loaded successfully")
        
        models_loaded = True
        logger.info("All models loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading models: {e}")
        models_loaded = False

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': models_loaded,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/predict', methods=['POST'])
def predict_violation_api():
    """Predict violation probability API endpoint"""
    if not models_loaded:
        return jsonify({
            'error': 'Models not loaded',
            'message': 'Please train models first using train_model.py'
        }), 500
    
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided',
                'message': 'Please provide traffic features in JSON format'
            }), 400
        
        # Validate required fields
        required_fields = ['vehicle_count', 'average_speed', 'congestion_level', 'weather_condition', 'hour_of_day']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields
            }), 400
        
        # Validate field values
        try:
            vehicle_count = int(data['vehicle_count'])
            if vehicle_count < 0 or vehicle_count > 500:
                return jsonify({
                    'error': 'Invalid vehicle_count',
                    'message': 'vehicle_count must be between 0 and 500'
                }), 400
            
            average_speed = float(data['average_speed'])
            if average_speed < 0 or average_speed > 120:
                return jsonify({
                    'error': 'Invalid average_speed',
                    'message': 'average_speed must be between 0 and 120 km/h'
                }), 400
            
            hour_of_day = int(data['hour_of_day'])
            if hour_of_day < 0 or hour_of_day > 23:
                return jsonify({
                    'error': 'Invalid hour_of_day',
                    'message': 'hour_of_day must be between 0 and 23'
                }), 400
            
        except (ValueError, TypeError) as e:
            return jsonify({
                'error': 'Invalid data type',
                'message': str(e)
            }), 400
        
        # Validate categorical fields
        valid_congestion_levels = ['low', 'medium', 'high', 'severe']
        if data['congestion_level'] not in valid_congestion_levels:
            return jsonify({
                'error': 'Invalid congestion_level',
                'message': f'Must be one of: {valid_congestion_levels}'
            }), 400
        
        valid_weather_conditions = ['clear', 'cloudy', 'rain', 'snow', 'fog']
        if data['weather_condition'] not in valid_weather_conditions:
            return jsonify({
                'error': 'Invalid weather_condition',
                'message': f'Must be one of: {valid_weather_conditions}'
            }), 400
        
        # Make predictions
        results = {}
        
        # Random Forest prediction
        if rf_predictor:
            try:
                rf_probability = rf_predictor.predict_violation(data)
                results['random_forest'] = {
                    'probability': round(rf_probability, 4),
                    'risk_level': get_risk_level(rf_probability)
                }
            except Exception as e:
                logger.error(f"Random Forest prediction error: {e}")
                results['random_forest'] = {
                    'error': str(e)
                }
        
        # LSTM prediction
        if lstm_predictor:
            try:
                lstm_probability = lstm_predictor.predict_violation(data)
                results['lstm'] = {
                    'probability': round(lstm_probability, 4),
                    'risk_level': get_risk_level(lstm_probability)
                }
            except Exception as e:
                logger.error(f"LSTM prediction error: {e}")
                results['lstm'] = {
                    'error': str(e)
                }
        
        # Calculate ensemble prediction (average of available models)
        available_probabilities = []
        for model_result in results.values():
            if 'probability' in model_result:
                available_probabilities.append(model_result['probability'])
        
        if available_probabilities:
            ensemble_probability = sum(available_probabilities) / len(available_probabilities)
            results['ensemble'] = {
                'probability': round(ensemble_probability, 4),
                'risk_level': get_risk_level(ensemble_probability),
                'models_used': len(available_probabilities)
            }
        
        # Add metadata
        results['input_features'] = data
        results['timestamp'] = datetime.now().isoformat()
        
        return jsonify(results)
    
    except Exception as e:
        logger.error(f"Prediction API error: {e}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/predict/batch', methods=['POST'])
def predict_batch_api():
    """Batch prediction API endpoint"""
    if not models_loaded:
        return jsonify({
            'error': 'Models not loaded',
            'message': 'Please train models first using train_model.py'
        }), 500
    
    try:
        data = request.get_json()
        
        if not data or 'features_list' not in data:
            return jsonify({
                'error': 'No features_list provided',
                'message': 'Please provide features_list in JSON format'
            }), 400
        
        features_list = data['features_list']
        
        if not isinstance(features_list, list) or len(features_list) == 0:
            return jsonify({
                'error': 'Invalid features_list',
                'message': 'features_list must be a non-empty list'
            }), 400
        
        # Limit batch size
        if len(features_list) > 100:
            return jsonify({
                'error': 'Batch size too large',
                'message': 'Maximum batch size is 100'
            }), 400
        
        # Make batch predictions
        if rf_predictor:
            rf_probabilities = rf_predictor.predict_batch(features_list)
        else:
            rf_probabilities = []
        
        if lstm_predictor:
            lstm_probabilities = lstm_predictor.predict_batch(features_list)
        else:
            lstm_probabilities = []
        
        # Format results
        results = []
        for i, features in enumerate(features_list):
            result = {
                'index': i,
                'input_features': features
            }
            
            if i < len(rf_probabilities):
                result['random_forest'] = {
                    'probability': round(rf_probabilities[i], 4),
                    'risk_level': get_risk_level(rf_probabilities[i])
                }
            
            if i < len(lstm_probabilities):
                result['lstm'] = {
                    'probability': round(lstm_probabilities[i], 4),
                    'risk_level': get_risk_level(lstm_probabilities[i])
                }
            
            # Ensemble prediction
            available_probs = []
            if i < len(rf_probabilities):
                available_probs.append(rf_probabilities[i])
            if i < len(lstm_probabilities):
                available_probs.append(lstm_probabilities[i])
            
            if available_probs:
                ensemble_prob = sum(available_probs) / len(available_probs)
                result['ensemble'] = {
                    'probability': round(ensemble_prob, 4),
                    'risk_level': get_risk_level(ensemble_prob)
                }
            
            results.append(result)
        
        return jsonify({
            'results': results,
            'batch_size': len(features_list),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Batch prediction API error: {e}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@app.route('/model/info', methods=['GET'])
def model_info():
    """Get model information"""
    info = {
        'models_loaded': models_loaded,
        'available_models': [],
        'feature_columns': [],
        'model_metadata': {}
    }
    
    if rf_predictor and rf_predictor.is_trained:
        info['available_models'].append('random_forest')
        info['feature_columns'] = rf_predictor.feature_columns
        info['model_metadata']['random_forest'] = rf_predictor.model_metadata
    
    if lstm_predictor and lstm_predictor.is_trained:
        info['available_models'].append('lstm')
        if not info['feature_columns']:
            info['feature_columns'] = lstm_predictor.feature_columns
        info['model_metadata']['lstm'] = lstm_predictor.model_metadata
    
    return jsonify(info)

def get_risk_level(probability):
    """Get risk level based on probability"""
    if probability < 0.3:
        return "Low"
    elif probability < 0.7:
        return "Medium"
    else:
        return "High"

@app.route('/', methods=['GET'])
def index():
    """API documentation"""
    return jsonify({
        'title': 'Traffic Violation Prediction API',
        'version': '1.0.0',
        'description': 'API for predicting traffic violation probability at intersections',
        'endpoints': {
            '/health': {
                'method': 'GET',
                'description': 'Health check endpoint'
            },
            '/predict': {
                'method': 'POST',
                'description': 'Predict violation probability for single intersection',
                'required_fields': [
                    'vehicle_count (int, 0-500)',
                    'average_speed (float, 0-120 km/h)',
                    'congestion_level (str: low/medium/high/severe)',
                    'weather_condition (str: clear/cloudy/rain/snow/fog)',
                    'hour_of_day (int, 0-23)'
                ],
                'example': {
                    'vehicle_count': 75,
                    'average_speed': 35.5,
                    'congestion_level': 'medium',
                    'weather_condition': 'clear',
                    'hour_of_day': 14
                }
            },
            '/predict/batch': {
                'method': 'POST',
                'description': 'Batch prediction for multiple intersections',
                'required_fields': {
                    'features_list': 'list of feature dictionaries'
                },
                'max_batch_size': 100
            },
            '/model/info': {
                'method': 'GET',
                'description': 'Get model information and metadata'
            }
        },
        'response_format': {
            'random_forest': {
                'probability': 'float (0-1)',
                'risk_level': 'str (Low/Medium/High)'
            },
            'lstm': {
                'probability': 'float (0-1)',
                'risk_level': 'str (Low/Medium/High)'
            },
            'ensemble': {
                'probability': 'float (0-1)',
                'risk_level': 'str (Low/Medium/High)',
                'models_used': 'int'
            }
        }
    })

if __name__ == '__main__':
    # Load models before starting server
    print("Loading models...")
    load_models()
    
    if models_loaded:
        print("✅ Models loaded successfully!")
        print("🚀 Starting prediction API server...")
        print("📡 API will be available at: http://localhost:5000")
        print("📖 API documentation: http://localhost:5000")
    else:
        print("❌ Models not loaded. Please train models first:")
        print("   python ml_models/train_model.py")
    
    # Start Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
