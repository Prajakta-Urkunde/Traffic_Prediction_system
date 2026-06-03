# FastAPI Backend for Traffic Prediction System

This FastAPI backend provides comprehensive REST API endpoints for traffic data management, violation risk assessment, heatmap generation, and signal optimization.

## 🚀 **Features**

### **Core Endpoints**
- **Traffic Data**: Simulated and real-time traffic information
- **Violation Risk**: ML-based violation probability assessment
- **Heatmap Generation**: Spatial risk visualization data
- **Signal Optimization**: RL-based traffic signal optimization
- **System Statistics**: Comprehensive system metrics

### **Integration Ready**
- **React Dashboard**: Optimized for React frontend integration
- **CORS Support**: Cross-origin requests enabled
- **Async Processing**: Background task support
- **Real-time Updates**: WebSocket support for live data

## 🛠️ **Installation & Setup**

### **Prerequisites**
- Python 3.8+
- PostgreSQL (optional)
- Redis (optional)

### **Installation**
```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run the server
python main.py
```

### **Environment Variables**
```bash
# .env file
API_TITLE=Traffic Prediction System API
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Database (optional)
DATABASE_URL=postgresql://user:pass@localhost:5432/traffic_db

# Redis (optional)
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-here

# ML Models
MODEL_PATH=ml_models
```

## 📡 **API Endpoints**

### **Base URL**
```
http://localhost:8000
```

### **Documentation**
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### **Core Endpoints**

#### **GET /traffic-data**
Get simulated traffic data for intersections.

**Query Parameters:**
- `limit` (int): Maximum records (default: 100)
- `intersection_id` (str): Filter by intersection
- `start_time` (datetime): Filter by start time
- `end_time` (datetime): Filter by end time

**Response:**
```json
{
  "data": [
    {
      "intersection_id": "INT_001",
      "timestamp": "2024-01-15T10:30:00Z",
      "vehicle_count": 85,
      "average_speed": 35.5,
      "congestion_level": "medium",
      "weather_condition": "clear",
      "violation_probability": 0.45
    }
  ],
  "total_count": 50,
  "generated_at": "2024-01-15T10:30:00Z",
  "metadata": {
    "limit": 100,
    "intersection_id": null,
    "total_intersections": 20
  }
}
```

#### **GET /violation-risk**
Get violation probability for each intersection.

**Query Parameters:**
- `intersection_id` (str): Filter by intersection
- `risk_threshold` (float): Filter by risk threshold (default: 0.5)

**Response:**
```json
{
  "intersections": [
    {
      "intersection_id": "INT_001",
      "name": "Times Square",
      "latitude": 40.7589,
      "longitude": -73.9851,
      "violation_probability": 0.75,
      "risk_score": 0.82,
      "traffic_density": 0.8,
      "congestion_level": "high",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  ],
  "total_count": 20,
  "high_risk_count": 5,
  "average_risk": 0.45,
  "generated_at": "2024-01-15T10:30:00Z"
}
```

#### **GET /heatmap**
Return heatmap JSON data for frontend visualization.

**Query Parameters:**
- `grid_size` (int): Grid size (default: 50)
- `color_scheme` (str): Color scheme (default: "viridis")
- `include_intersections` (bool): Include intersection data (default: true)

**Response:**
```json
{
  "metadata": {
    "generated_at": "2024-01-15T10:30:00Z",
    "total_intersections": 20,
    "grid_size": 50,
    "bounds": {
      "lat_min": 40.70,
      "lat_max": 40.80,
      "lon_min": -74.00,
      "lon_max": -73.95
    }
  },
  "heatmap_grid": {
    "latitude": [[...]],
    "longitude": [[...]],
    "risk_values": [[...]]
  },
  "intersections": [...],
  "config": {
    "grid_size": 50,
    "color_scheme": "viridis",
    "opacity": 0.7
  }
}
```

#### **POST /optimize-signal**
Run reinforcement learning signal optimization.

**Request Body:**
```json
{
  "intersection_id": "INT_001",
  "optimization_episodes": 100,
  "traffic_scenario": "normal",
  "optimization_target": "balanced"
}
```

**Response:**
```json
{
  "optimization_id": "opt_20240115_103000_INT_001",
  "intersection_id": "INT_001",
  "status": "queued",
  "progress": 0.0,
  "started_at": "2024-01-15T10:30:00Z"
}
```

#### **GET /optimize-signal/{optimization_id}**
Get status of signal optimization task.

**Response:**
```json
{
  "optimization_id": "opt_20240115_103000_INT_001",
  "intersection_id": "INT_001",
  "status": "completed",
  "progress": 1.0,
  "results": {
    "optimization_parameters": {...},
    "performance": {...},
    "optimized_policy": {...},
    "recommendations": [...]
  },
  "started_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:35:00Z"
}
```

### **Utility Endpoints**

#### **GET /intersections**
Get list of all intersections.

**Response:**
```json
[
  {
    "intersection_id": "INT_001",
    "name": "Times Square",
    "latitude": 40.7589,
    "longitude": -73.9851,
    "capacity": 200,
    "current_metrics": {
      "traffic_density": 0.8,
      "violation_probability": 0.75,
      "risk_score": 0.82,
      "congestion_level": "high",
      "vehicle_count": 150,
      "average_speed": 25.0
    }
  }
]
```

#### **GET /system/stats**
Get system-wide statistics.

**Response:**
```json
{
  "network": {
    "total_intersections": 20,
    "total_edges": 35,
    "network_density": 0.175
  },
  "traffic": {
    "total_vehicles": 1250,
    "average_speed": 35.2,
    "average_density": 0.62,
    "total_capacity": 3000
  },
  "risk": {
    "average_risk_score": 0.45,
    "high_risk_intersections": 5,
    "max_risk_score": 0.82,
    "min_risk_score": 0.12
  },
  "congestion_distribution": {
    "low": 8,
    "medium": 7,
    "high": 4,
    "severe": 1
  },
  "active_optimizations": 2,
  "generated_at": "2024-01-15T10:30:00Z"
}
```

#### **GET /health**
System health check.

**Response:**
```json
{
  "status": "healthy",
  "uptime": 3600.0,
  "active_optimizations": 2,
  "total_intersections": 20,
  "last_data_update": "2024-01-15T10:30:00Z",
  "system_health": {
    "traffic_simulator": "healthy",
    "heatmap_generator": "healthy",
    "signal_optimizer": "healthy"
  }
}
```

## 🔧 **React Integration**

### **API Client Setup**
```javascript
// api.js
const API_BASE_URL = 'http://localhost:8000';

class TrafficAPI {
  // Get traffic data
  async getTrafficData(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/traffic-data?${queryString}`);
    return response.json();
  }

  // Get violation risk
  async getViolationRisk(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/violation-risk?${queryString}`);
    return response.json();
  }

  // Get heatmap data
  async getHeatmapData(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/heatmap?${queryString}`);
    return response.json();
  }

  // Start signal optimization
  async optimizeSignal(request) {
    const response = await fetch(`${API_BASE_URL}/optimize-signal`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    return response.json();
  }

  // Get optimization status
  async getOptimizationStatus(optimizationId) {
    const response = await fetch(`${API_BASE_URL}/optimize-signal/${optimizationId}`);
    return response.json();
  }

  // Get intersections
  async getIntersections() {
    const response = await fetch(`${API_BASE_URL}/intersections`);
    return response.json();
  }

  // Get system stats
  async getSystemStats() {
    const response = await fetch(`${API_BASE_URL}/system/stats`);
    return response.json();
  }
}

export default new TrafficAPI();
```

### **React Component Example**
```jsx
// TrafficDashboard.jsx
import React, { useState, useEffect } from 'react';
import TrafficAPI from './api';

const TrafficDashboard = () => {
  const [trafficData, setTrafficData] = useState([]);
  const [violationRisk, setViolationRisk] = useState([]);
  const [heatmapData, setHeatmapData] = useState(null);
  const [systemStats, setSystemStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [traffic, risk, heatmap, stats] = await Promise.all([
          TrafficAPI.getTrafficData({ limit: 50 }),
          TrafficAPI.getViolationRisk(),
          TrafficAPI.getHeatmapData(),
          TrafficAPI.getSystemStats()
        ]);

        setTrafficData(traffic.data);
        setViolationRisk(risk.intersections);
        setHeatmapData(heatmap);
        setSystemStats(stats);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    
    // Set up real-time updates
    const interval = setInterval(fetchData, 30000); // Update every 30 seconds
    
    return () => clearInterval(interval);
  }, []);

  const handleOptimizeSignal = async (intersectionId) => {
    try {
      const result = await TrafficAPI.optimizeSignal({
        intersection_id: intersectionId,
        optimization_episodes: 100,
        traffic_scenario: 'normal',
        optimization_target: 'balanced'
      });

      console.log('Optimization started:', result.optimization_id);
      
      // Poll for completion
      const checkStatus = async () => {
        const status = await TrafficAPI.getOptimizationStatus(result.optimization_id);
        if (status.status === 'completed') {
          console.log('Optimization completed:', status.results);
        } else if (status.status === 'failed') {
          console.error('Optimization failed:', status.error_message);
        } else {
          setTimeout(checkStatus, 2000); // Check again in 2 seconds
        }
      };
      
      setTimeout(checkStatus, 2000);
    } catch (error) {
      console.error('Error starting optimization:', error);
    }
  };

  if (loading) {
    return <div>Loading...</div>;
  }

  return (
    <div className="traffic-dashboard">
      {/* Traffic Data Table */}
      <section>
        <h2>Traffic Data</h2>
        <table>
          <thead>
            <tr>
              <th>Intersection</th>
              <th>Vehicle Count</th>
              <th>Avg Speed</th>
              <th>Congestion</th>
              <th>Risk</th>
            </tr>
          </thead>
          <tbody>
            {trafficData.map((data, index) => (
              <tr key={index}>
                <td>{data.intersection_id}</td>
                <td>{data.vehicle_count}</td>
                <td>{data.average_speed.toFixed(1)}</td>
                <td>{data.congestion_level}</td>
                <td>{data.violation_probability.toFixed(3)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* Violation Risk List */}
      <section>
        <h2>Violation Risk Assessment</h2>
        <div className="risk-list">
          {violationRisk.map((intersection, index) => (
            <div key={index} className={`risk-item ${intersection.risk_score > 0.7 ? 'high-risk' : ''}`}>
              <h3>{intersection.name}</h3>
              <p>Risk Score: {intersection.risk_score.toFixed(3)}</p>
              <p>Congestion: {intersection.congestion_level}</p>
              <button onClick={() => handleOptimizeSignal(intersection.intersection_id)}>
                Optimize Signal
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* System Statistics */}
      <section>
        <h2>System Statistics</h2>
        {systemStats && (
          <div className="stats-grid">
            <div className="stat-card">
              <h3>Total Intersections</h3>
              <p>{systemStats.network.total_intersections}</p>
            </div>
            <div className="stat-card">
              <h3>Average Risk Score</h3>
              <p>{systemStats.risk.average_risk_score.toFixed(3)}</p>
            </div>
            <div className="stat-card">
              <h3>High Risk Intersections</h3>
              <p>{systemStats.risk.high_risk_intersections}</p>
            </div>
            <div className="stat-card">
              <h3>Active Optimizations</h3>
              <p>{systemStats.active_optimizations}</p>
            </div>
          </div>
        )}
      </section>
    </div>
  );
};

export default TrafficDashboard;
```

## 🔒 **Security**

### **Authentication (Optional)**
```javascript
// With authentication
const headers = {
  'Authorization': 'Bearer YOUR_TOKEN',
  'Content-Type': 'application/json'
};

const response = await fetch(`${API_BASE_URL}/protected-endpoint`, {
  headers
});
```

### **Rate Limiting**
- **Default**: 100 requests per minute per IP
- **Headers**: Rate limit info in response headers
- **Customizable**: Configure in settings

## 📊 **Error Handling**

### **Standard Error Response**
```json
{
  "detail": "Error message",
  "status_code": 400,
  "error_type": "validation_error"
}
```

### **Common HTTP Status Codes**
- `200`: Success
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `429`: Too Many Requests
- `500`: Internal Server Error
- `503`: Service Unavailable

## 🚀 **Deployment**

### **Development**
```bash
python main.py
```

### **Production**
```bash
# Using Gunicorn
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app

# Using Docker
docker build -t traffic-api .
docker run -p 8000:8000 traffic-api
```

### **Environment Variables**
```bash
export API_HOST=0.0.0.0
export API_PORT=8000
export DATABASE_URL=postgresql://...
export SECRET_KEY=your-production-secret
```

## 📝 **Logging**

### **Log Levels**
- `DEBUG`: Detailed debugging information
- `INFO`: General information (default)
- `WARNING`: Warning messages
- `ERROR`: Error messages
- `CRITICAL`: Critical errors

### **Log Files**
- **API Logs**: `logs/api.log`
- **Error Logs**: `logs/error.log`
- **Access Logs**: `logs/access.log`

## 🧪 **Testing**

### **Run Tests**
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest

# Run specific test file
pytest tests/test_traffic_data.py

# Run with coverage
pytest --cov=app tests/
```

### **Test Coverage**
- Unit tests for all endpoints
- Integration tests for data flow
- Performance tests for optimization
- Load tests for API stability

## 📈 **Monitoring**

### **Health Checks**
```bash
curl http://localhost:8000/health
```

### **Metrics Endpoint**
```bash
curl http://localhost:8000/metrics
```

### **Performance Monitoring**
- Response time tracking
- Request rate monitoring
- Error rate tracking
- Resource usage monitoring

## 🔧 **Configuration**

### **Custom Settings**
```python
# config/custom.py
from config import Settings

class CustomSettings(Settings):
    CUSTOM_SETTING = "value"
    MAX_OPTIMIZATIONS = 10
```

### **Feature Flags**
```python
# Enable/disable features
ENABLE_REAL_TIME_UPDATES = True
ENABLE_ADVANCED_OPTIMIZATION = False
ENABLE_WEATHER_INTEGRATION = True
```

## 📚 **Advanced Usage**

### **WebSocket Integration**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/traffic-updates');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  // Handle real-time updates
};
```

### **Batch Processing**
```javascript
// Batch optimization requests
const requests = intersections.map(intersection => ({
  intersection_id: intersection.id,
  optimization_episodes: 50
}));

const results = await Promise.all(
  requests.map(req => TrafficAPI.optimizeSignal(req))
);
```

### **Custom Optimization Scenarios**
```javascript
const customScenario = {
  traffic_scenario: 'rush_hour',
  optimization_target: 'congestion',
  custom_parameters: {
    weather_impact: 0.3,
    event_multiplier: 1.5
  }
};
```

## 🐛 **Troubleshooting**

### **Common Issues**
1. **CORS Errors**: Check allowed origins in config
2. **Database Connection**: Verify database URL and credentials
3. **Model Loading**: Ensure ML models are in correct path
4. **Memory Issues**: Reduce optimization episodes or batch size
5. **Timeout Errors**: Increase timeout settings

### **Debug Mode**
```bash
DEBUG=True python main.py
```

### **Performance Tuning**
- Use connection pooling for database
- Enable Redis caching for frequent requests
- Optimize ML model loading
- Use async processing for long operations

---

**FastAPI Backend** - High-performance API for traffic prediction and optimization system.
