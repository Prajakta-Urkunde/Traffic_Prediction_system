# Frontend-Backend Integration Guide

## 🚀 Overview

This guide demonstrates the complete integration between the React frontend dashboard and the FastAPI backend API for traffic violation prediction using machine learning.

## 📋 Architecture

```
┌─────────────────┐    HTTP/REST API    ┌─────────────────┐
│   React Frontend │ ◄──────────────────► │  FastAPI Backend │
│   (Port 3000)    │                     │   (Port 8001)    │
└─────────────────┘                     └─────────────────┘
                                              │
                                              ▼
                                      ┌─────────────────┐
                                      │  ML Model (PKL) │
                                      │  Decision Tree  │
                                      └─────────────────┘
```

## 🔧 Components

### Frontend (React)
- **Dashboard**: Main dashboard with ML prediction card
- **Predictions Page**: Create and view ML predictions
- **API Service**: Axios-based HTTP client
- **ML Prediction Card**: Real-time prediction display

### Backend (FastAPI)
- **Prediction API**: `/predict` endpoint
- **Batch API**: `/predict/batch` endpoint
- **Health Check**: `/health` endpoint
- **Model Info**: `/model/info` endpoint
- **Sample API**: `/predict/sample` endpoint

### ML Model
- **Type**: Decision Tree Classifier
- **Accuracy**: 38.5%
- **Features**: 28 engineered features
- **Classes**: Low (1), Medium (2), High (3) risk levels

## 🌐 Access Points

### Frontend Dashboard
- **URL**: http://localhost:3000
- **Browser Preview**: http://127.0.0.1:50566
- **Features**: Real-time ML predictions, traffic analytics

### Backend API
- **Base URL**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

## 📊 API Endpoints

### Health Check
```http
GET /health
```
Returns API health status and model information.

### Single Prediction
```http
POST /predict
Content-Type: application/json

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

### Batch Prediction
```http
POST /predict/batch
Content-Type: application/json

{
  "predictions": [
    { /* prediction data 1 */ },
    { /* prediction data 2 */ }
  ]
}
```

### Sample Prediction
```http
GET /predict/sample
```
Returns a sample prediction for testing.

## 🎨 Frontend Features

### Dashboard Integration
- **ML Prediction Card**: Real-time risk prediction display
- **Live Data**: Fetches predictions from backend API
- **Error Handling**: Graceful error states and loading indicators
- **Auto-refresh**: Updates every 30 seconds

### Prediction Creation
- **Form Interface**: ML model input fields
- **Real-time Validation**: Input validation and error messages
- **Success Feedback**: Confirmation messages and result display

### Prediction Display
- **Risk Levels**: Color-coded risk indicators
- **Confidence Scores**: ML model confidence percentages
- **Probability Distribution**: Detailed probability breakdown
- **Model Information**: ML model type and accuracy

## 🔧 Integration Details

### API Client Configuration
```javascript
// src/services/api.js
const api = axios.create({
  baseURL: 'http://localhost:8001',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' }
});
```

### ML Prediction Function
```javascript
export const predictViolationRisk = async (trafficData) => {
  try {
    const response = await api.post('/predict', trafficData);
    return response;
  } catch (error) {
    console.error('Error predicting violation risk:', error);
    throw error;
  }
};
```

### Data Transformation
```javascript
export const transformToMLInput = (trafficData) => {
  return {
    vehicle_count: trafficData.vehicle_count || 50,
    vehicle_type: trafficData.vehicle_type || 'car',
    location: trafficData.location || 'downtown',
    speed_limit: trafficData.speed_limit || 35,
    actual_speed: trafficData.actual_speed || 45,
    violation_type: trafficData.violation_type || 'speeding',
    weather: trafficData.weather || 'clear',
    road_condition: trafficData.road_condition || 'good',
    traffic_density: trafficData.traffic_density || 'medium',
    timestamp: trafficData.timestamp || new Date().toISOString(),
    fine_amount: trafficData.fine_amount || 150.0
  };
};
```

## 🚀 Quick Start

### 1. Start Backend API
```bash
python fastapi_backend.py
```
The backend will start on http://localhost:8001

### 2. Start Frontend
```bash
cd frontend_dashboard
npm start
```
The frontend will start on http://localhost:3000

### 3. Test Integration
```bash
python test_integration.py
```

## 📱 Usage Examples

### React Component Usage
```jsx
import { predictViolationRisk } from '../services/api';

const MyComponent = () => {
  const [prediction, setPrediction] = useState(null);
  
  const handlePredict = async () => {
    try {
      const result = await predictViolationRisk({
        vehicle_count: 50,
        vehicle_type: 'car',
        location: 'downtown',
        speed_limit: 35,
        actual_speed: 45,
        violation_type: 'speeding',
        weather: 'clear',
        road_condition: 'good',
        traffic_density: 'medium'
      });
      setPrediction(result);
    } catch (error) {
      console.error('Prediction failed:', error);
    }
  };
  
  return (
    <div>
      <button onClick={handlePredict}>Predict Risk</button>
      {prediction && (
        <div>
          <h3>Risk Level: {prediction.risk_level}</h3>
          <p>Confidence: {(prediction.confidence * 100).toFixed(1)}%</p>
        </div>
      )}
    </div>
  );
};
```

### JavaScript Fetch Usage
```javascript
const predictRisk = async (data) => {
  const response = await fetch('http://localhost:8001/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  
  const result = await response.json();
  return result;
};

// Usage
const prediction = await predictRisk({
  vehicle_count: 50,
  vehicle_type: 'car',
  location: 'downtown',
  speed_limit: 35,
  actual_speed: 45,
  violation_type: 'speeding',
  weather: 'clear',
  road_condition: 'good',
  traffic_density: 'medium'
});

console.log(`Risk: ${prediction.risk_level}`);
```

## 📊 Model Performance

### Current Model Metrics
- **Model Type**: Decision Tree Classifier
- **Accuracy**: 38.5%
- **Features**: 28 engineered features
- **Training Samples**: 800
- **Target Classes**: Low (1), Medium (2), High (3)

### Feature Importance
1. **fine_amount** - Violation fine amount (31.7%)
2. **actual_speed** - Actual vehicle speed (26.1%)
3. **speed_limit** - Posted speed limit (9.6%)
4. **weather_road_interaction** - Weather × road condition (5.7%)
5. **traffic_density_encoded** - Traffic density level (4.6%)

## 🔍 Error Handling

### Frontend Error States
- **Loading States**: Spinners and loading indicators
- **API Errors**: Error messages and retry options
- **Validation Errors**: Form validation feedback
- **Network Errors**: Connection error handling

### Backend Error Responses
- **400 Bad Request**: Invalid input data
- **500 Internal Server Error**: Model prediction error
- **503 Service Unavailable**: Model not loaded

## 🧪 Testing

### Integration Tests
```bash
python test_integration.py
```

### Backend Tests
```bash
python test_backend.py
```

### Frontend Tests
```bash
cd frontend_dashboard
npm test
```

## 📝 Development Notes

### Frontend
- **React 18** with functional components and hooks
- **Ant Design** for UI components
- **React Query** for data fetching and caching
- **Axios** for HTTP requests
- **Tailwind CSS** for styling

### Backend
- **FastAPI** for REST API
- **Scikit-learn** for ML model serving
- **Joblib** for model persistence
- **Pydantic** for data validation
- **Uvicorn** for ASGI server

### Model
- **Decision Tree Classifier** for prediction
- **Feature Engineering** for categorical encoding
- **Standard Scaling** for numerical features
- **Cross-validation** for model evaluation

## 🚀 Production Considerations

### Scaling
- **Backend**: Horizontal scaling with load balancers
- **Frontend**: Static asset serving with CDN
- **Model**: Model versioning and A/B testing

### Monitoring
- **API Health**: Health check endpoints
- **Performance**: Request/response time tracking
- **Errors**: Centralized error logging
- **Metrics**: Prediction accuracy and usage statistics

### Security
- **CORS**: Cross-origin resource sharing
- **Input Validation**: Request data validation
- **Rate Limiting**: API rate limiting
- **Authentication**: JWT token authentication

## 📄 File Structure

```
├── frontend_dashboard/
│   ├── src/
│   │   ├── components/
│   │   │   └── MLPredictionCard.js
│   │   ├── pages/
│   │   │   ├── Dashboard.js
│   │   │   └── Predictions.js
│   │   └── services/
│   │       └── api.js
├── fastapi_backend.py
├── traffic_model.pkl
├── test_integration.py
└── test_backend.py
```

## 🎯 Next Steps

1. **Model Improvement**: Train more accurate models
2. **Feature Engineering**: Add more predictive features
3. **Real-time Data**: Integrate with real-time traffic data
4. **User Interface**: Enhance UI/UX with more visualizations
5. **Performance**: Optimize API response times
6. **Monitoring**: Add comprehensive monitoring and logging

## 📞 Support

For issues and questions:
1. Check the API documentation at http://localhost:8001/docs
2. Review the integration test results
3. Check browser console for frontend errors
4. Review backend logs for API errors
