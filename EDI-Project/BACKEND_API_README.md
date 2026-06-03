# Traffic Violation Prediction API

FastAPI backend for serving traffic violation risk predictions using machine learning.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r backend_requirements.txt
```

### 2. Start the Backend Server
```bash
python fastapi_backend.py
```

### 3. Access the API
- **API Base URL**: http://localhost:8001
- **Documentation**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

## 📋 Available Endpoints

### Health Check
```http
GET /health
```
Returns the health status of the API and model.

### Model Information
```http
GET /model/info
```
Returns detailed information about the loaded ML model.

### Single Prediction
```http
POST /predict
```
Predict traffic violation risk for a single observation.

**Request Body:**
```json
{
  "vehicle_count": 50,
  "vehicle_type": "car",
  "location": "downtown",
  "speed_limit": 35,
  "actual_speed": 45,
  "violation_type": "speeding",
  "weather": "clear",
  "road_condition": "good",
  "traffic_density": "medium",
  "timestamp": "2023-06-15T14:30:00",
  "fine_amount": 150.0
}
```

**Response:**
```json
{
  "success": true,
  "prediction": 3,
  "risk_level": "High",
  "confidence": 0.95,
  "probabilities": {
    "Low": 0.02,
    "Medium": 0.03,
    "High": 0.95
  },
  "timestamp": "2023-06-15T14:30:00",
  "model_info": {
    "model_type": "DecisionTreeClassifier",
    "accuracy": 0.385,
    "features_used": 28
  }
}
```

### Batch Prediction
```http
POST /predict/batch
```
Predict multiple traffic violations at once.

### Sample Prediction
```http
GET /predict/sample
```
Get a sample prediction for testing.

## 🎯 Input Parameters

### Vehicle Types
- `car` - Passenger car
- `truck` - Truck/Heavy vehicle
- `motorcycle` - Motorcycle
- `bus` - Bus

### Location Types
- `downtown` - Downtown area
- `highway` - Highway
- `residential` - Residential area
- `commercial` - Commercial area

### Violation Types
- `speeding` - Speed violation
- `red_light` - Red light violation
- `parking` - Parking violation
- `illegal_turn` - Illegal turn

### Weather Conditions
- `clear` - Clear weather
- `cloudy` - Cloudy weather
- `rainy` - Rainy weather
- `snowy` - Snowy weather
- `foggy` - Foggy weather

### Road Conditions
- `good` - Good road condition
- `fair` - Fair road condition
- `poor` - Poor road condition
- `very_poor` - Very poor road condition

### Traffic Density
- `low` - Low traffic density
- `medium` - Medium traffic density
- `high` - High traffic density
- `very_high` - Very high traffic density

## 🧪 Testing

Run the test script to verify all endpoints:
```bash
python test_backend.py
```

## 📊 Model Information

- **Model Type**: Decision Tree Classifier
- **Accuracy**: 38.5%
- **Features**: 28 engineered features
- **Target Classes**: Low (1), Medium (2), High (3) risk levels
- **Training Samples**: 800

## 🔧 Features Used

1. **fine_amount** - Violation fine amount
2. **speed_limit** - Posted speed limit
3. **actual_speed** - Actual vehicle speed
4. **location_Downtown** - Downtown location indicator
5. **location_Highway** - Highway location indicator
6. **violation_type_Parking** - Parking violation indicator
7. **violation_type_Red_Light** - Red light violation indicator
8. **violation_type_Speeding** - Speeding violation indicator
9. **vehicle_type_Car** - Car vehicle type indicator
10. **vehicle_type_Motorcycle** - Motorcycle type indicator
11. **vehicle_type_Truck** - Truck vehicle type indicator
12. **weather_encoded** - Weather conditions (1-5)
13. **road_condition_encoded** - Road surface condition (1-4)
14. **traffic_density_encoded** - Traffic density level (1-4)
15. **hour** - Hour of day (0-23)
16. **day_of_week** - Day of week (0-6)
17. **day_of_month** - Day of month (1-31)
18. **month** - Month (1-12)
19. **quarter** - Quarter (1-4)
20. **year** - Year
21. **hour_sin** - Cyclical hour (sine)
22. **hour_cos** - Cyclical hour (cosine)
23. **day_sin** - Cyclical day (sine)
24. **day_cos** - Cyclical day (cosine)
25. **is_weekend** - Weekend indicator (0/1)
26. **is_rush_hour** - Rush hour indicator (0/1)
27. **is_night** - Night time indicator (0/1)
28. **weather_road_interaction** - Weather × road condition

## 🚀 Frontend Integration

### JavaScript Example
```javascript
const predictViolation = async (data) => {
  const response = await fetch('http://localhost:8001/predict', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data)
  });
  
  const result = await response.json();
  return result;
};

// Usage
const prediction = await predictViolation({
  vehicle_count: 50,
  vehicle_type: "car",
  location: "downtown",
  speed_limit: 35,
  actual_speed: 45,
  violation_type: "speeding",
  weather: "clear",
  road_condition: "good",
  traffic_density: "medium"
});

console.log(`Risk Level: ${prediction.risk_level}`);
console.log(`Confidence: ${prediction.confidence}`);
```

### Python Example
```python
import requests

def predict_violation(data):
    response = requests.post(
        'http://localhost:8001/predict',
        json=data
    )
    return response.json()

# Usage
prediction = predict_violation({
    'vehicle_count': 50,
    'vehicle_type': 'car',
    'location': 'downtown',
    'speed_limit': 35,
    'actual_speed': 45,
    'violation_type': 'speeding',
    'weather': 'clear',
    'road_condition': 'good',
    'traffic_density': 'medium'
})

print(f"Risk Level: {prediction['risk_level']}")
print(f"Confidence: {prediction['confidence']}")
```

## 🔍 Error Handling

The API returns appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid input)
- `500` - Internal Server Error
- `503` - Service Unavailable (model not loaded)

## 📝 Logs

The API provides detailed logging for:
- Model loading
- Prediction requests
- Errors and exceptions

## 🛠️ Development

### Running in Development Mode
```bash
uvicorn fastapi_backend:app --reload --host 0.0.0.0 --port 8001
```

### Environment Variables
- `MODEL_PATH` - Path to the model file (default: traffic_model.pkl)
- `LOG_LEVEL` - Logging level (default: INFO)

## 📄 License

This project is part of the Intelligent Traffic Violation Prediction System.
