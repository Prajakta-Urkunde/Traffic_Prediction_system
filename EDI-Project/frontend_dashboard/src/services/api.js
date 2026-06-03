import axios from 'axios';

// Create axios instance with default configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8001',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add authentication token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Traffic API
export const fetchTrafficData = async (city = 'New York', timeRange = '24h') => {
  // Map to /api/v1/traffic
  try {
    const response = await api.get('/api/v1/traffic');
    console.log('🚦 Traffic API Response:', response);
    return response; // Response is already unwrapped by interceptor
  } catch (error) {
    console.error('Error fetching traffic data:', error);
    return { intersections: [] };
  }
};

export const fetchViolations = async (params = {}) => {
  // Map to /api/v1/predictions
  try {
    const response = await api.get('/api/v1/predictions');
    console.log('🚔 Violations API Response:', response);
    return response.predictions || []; // Response is already unwrapped
  } catch (error) {
    console.error('Error fetching violations:', error);
    return [];
  }
};

export const fetchTrafficMetrics = async (params = {}) => {
  // Map to /api/v1/traffic for basic metrics
  try {
    const response = await api.get('/api/v1/traffic');
    console.log('📊 Traffic Metrics API Response:', response);
    const intersections = response.intersections || []; // Response is already unwrapped
    return {
      total_vehicles: intersections.reduce((sum, i) => sum + i.vehicle_count, 0),
      average_speed: intersections.reduce((sum, i) => sum + i.average_speed, 0) / intersections.length,
      congestion_level: 'medium',
      timestamp: new Date().toISOString()
    };
  } catch (error) {
    console.error('Error fetching traffic metrics:', error);
    return {
      total_vehicles: 250,
      average_speed: 25.5,
      congestion_level: 'medium',
      timestamp: new Date().toISOString()
    };
  }
};

export const reportTrafficData = async (trafficData) => {
  // Mock implementation - not available in lightweight API
  console.log('Reporting traffic data:', trafficData);
  return { success: true };
};

export const fetchTrafficHeatmap = async (params = {}) => {
  // Map to /api/v1/heatmap
  try {
    return await api.get('/api/v1/heatmap', { params });
  } catch (error) {
    console.error('Error fetching heatmap:', error);
    return { data: { zones: [] } };
  }
};

export const fetchViolationHotspots = async (params = {}) => {
  // Map to /api/v1/predictions
  try {
    const response = await api.get('/api/v1/predictions');
    const hotspots = [
      ...(response.predictions?.high_risk_intersections || []).map(i => ({ ...i, risk_level: 'high' })),
      ...(response.predictions?.medium_risk_intersections || []).map(i => ({ ...i, risk_level: 'medium' }))
    ];
    return { data: hotspots };
  } catch (error) {
    console.error('Error fetching violation hotspots:', error);
    return { data: [] };
  }
};

// Predictions API
export const createPrediction = async (predictionData) => {
  // Mock implementation - not available in lightweight API
  console.log('Creating prediction:', predictionData);
  return { success: true, prediction_id: Math.random().toString(36).substr(2, 9) };
};

export const fetchPredictions = async (params = {}) => {
  // Map to /api/v1/predictions and transform to array format
  try {
    console.log('🔍 Fetching predictions from API...');
    const response = await api.get('/api/v1/predictions');
    
    console.log('📡 API Response:', response);
    console.log('📊 Response Data:', response);
    
    // Safety check for response (response is already unwrapped by interceptor)
    if (!response) {
      console.error('❌ No response data found');
      return [];
    }
    
    // Transform API response into an array of prediction objects
    const predictions = [];
    
    // Convert high_risk_intersections to prediction objects
    if (response.predictions?.high_risk_intersections) {
      console.log('🔴 Processing high-risk intersections...');
      response.predictions.high_risk_intersections.forEach((item, index) => {
        predictions.push({
          id: `high_${index}`,
          location: item.intersection || 'Unknown',
          latitude: item.latitude || 40.7505 + (Math.random() - 0.5) * 0.01,
          longitude: item.longitude || -73.9867 + (Math.random() - 0.5) * 0.01,
          prediction_type: 'violation_risk',
          predicted_probability: item.violation_probability || 0.8,
          time_horizon: item.time_window || '1h',
          model_version: response.model_version || 'v2.1',
          recommendations: [
            'Increase police presence',
            'Adjust traffic signals',
            'Install speed cameras'
          ]
        });
      });
    }
    
    // Convert medium_risk_intersections
    if (response.predictions?.medium_risk_intersections) {
      console.log('🟡 Processing medium-risk intersections...');
      response.predictions.medium_risk_intersections.forEach((item, index) => {
        predictions.push({
          id: `medium_${index}`,
          location: item.intersection || 'Unknown',
          latitude: item.latitude || 40.7489 + (Math.random() - 0.5) * 0.01,
          longitude: item.longitude || -73.9680 + (Math.random() - 0.5) * 0.01,
          prediction_type: 'violation_risk',
          predicted_probability: item.violation_probability || 0.6,
          time_horizon: item.time_window || '2h',
          model_version: response.model_version || 'v2.1',
          recommendations: [
            'Monitor traffic flow',
            'Consider signal timing adjustments'
          ]
        });
      });
    }
    
    // Convert low_risk_intersections
    if (response.predictions?.low_risk_intersections) {
      console.log('🟢 Processing low-risk intersections...');
      response.predictions.low_risk_intersections.forEach((item, index) => {
        predictions.push({
          id: `low_${index}`,
          location: item.intersection || 'Unknown',
          latitude: item.latitude || 40.7500 + (Math.random() - 0.5) * 0.01,
          longitude: item.longitude || -73.9800 + (Math.random() - 0.5) * 0.01,
          prediction_type: 'violation_risk',
          predicted_probability: item.violation_probability || 0.3,
          time_horizon: item.time_window || '3h',
          model_version: response.model_version || 'v2.1',
          recommendations: [
            'Continue normal monitoring',
            'Maintain current traffic patterns'
          ]
        });
      });
    }
    
    console.log(`✅ Processed ${predictions.length} predictions`);
    return predictions;
    
  } catch (error) {
    console.error('❌ Error fetching predictions:', error);
    return [];
  }
};

export const submitPredictionFeedback = async (predictionId, actualOutcome) => {
  // Mock implementation
  console.log('Submitting feedback for prediction:', predictionId, actualOutcome);
  return { success: true };
};

// SUMO Simulation API
export const startSimulation = async () => {
  try {
    const response = await api.post('/simulation/start');
    console.log('🚀 Simulation started:', response);
    return response;
  } catch (error) {
    console.error('❌ Error starting simulation:', error);
    return { status: 'error', message: error.message };
  }
};

export const stopSimulation = async () => {
  try {
    const response = await api.post('/simulation/stop');
    console.log('🛑 Simulation stopped:', response);
    return response;
  } catch (error) {
    console.error('❌ Error stopping simulation:', error);
    return { status: 'error', message: error.message };
  }
};

export const getSimulationStatus = async () => {
  try {
    const response = await api.get('/simulation/status');
    console.log('📊 Simulation status:', response);
    return response;
  } catch (error) {
    console.error('❌ Error getting simulation status:', error);
    return { status: 'error', message: error.message };
  }
};

export const getLiveSimulationData = async () => {
  try {
    const response = await api.get('/simulation/live-data');
    console.log('📡 Live simulation data:', response);
    return response;
  } catch (error) {
    console.error('❌ Error getting live simulation data:', error);
    return { 
      vehicle_count: 0,
      traffic_density: 0,
      average_speed: 0,
      waiting_time: 0,
      congestion_level: 'unknown',
      signal_status: {},
      timestamp: new Date().toISOString()
    };
  }
};

// Signals API
export const fetchSignals = async (intersectionId) => {
  // Map to /api/v1/intersections
  try {
    const response = await api.get('/api/v1/intersections');
    const intersections = response.intersections || [];
    if (intersectionId) {
      const intersection = intersections.find(i => i.id === intersectionId);
      return intersection ? [intersection] : [];
    }
    return intersections;
  } catch (error) {
    console.error('Error fetching signals:', error);
    return [];
  }
};

export const optimizeSignal = async (signalData) => {
  // Map to /api/v1/signals/{id}/optimize
  try {
    const intersectionId = signalData.intersection_id || 1;
    return await api.post(`/api/v1/signals/${intersectionId}/optimize`);
  } catch (error) {
    console.error('Error optimizing signal:', error);
    return { success: false, message: 'Signal optimization failed' };
  }
};

export const controlSignal = async (signalData) => {
  // Mock implementation
  console.log('Controlling signal:', signalData);
  return { success: true };
};

export const fetchSignalPerformance = async (intersectionId, params = {}) => {
  // Mock implementation
  console.log('Fetching signal performance for:', intersectionId);
  return {
    intersection_id: intersectionId,
    performance_score: 0.85,
    optimization_count: 3,
    last_optimization: new Date().toISOString()
  };
};

// Analytics API
export const fetchDashboardAnalytics = async (params = {}) => {
  // Mock implementation - return basic analytics from traffic data
  try {
    const trafficResponse = await api.get('/api/v1/traffic');
    const intersections = trafficResponse.intersections || [];
    
    return {
      total_intersections: intersections.length,
      active_intersections: intersections.length,
      total_vehicles: intersections.reduce((sum, i) => sum + i.vehicle_count, 0),
      average_speed: Math.round(intersections.reduce((sum, i) => sum + i.average_speed, 0) / intersections.length),
      high_risk_zones: intersections.filter(i => i.violation_probability > 0.7).length,
      congestion_index: 0.45,
      timestamp: new Date().toISOString()
    };
  } catch (error) {
    console.error('Error fetching dashboard analytics:', error);
    return {
      total_intersections: 5,
      active_intersections: 5,
      total_vehicles: 250,
      average_speed: 26,
      high_risk_zones: 2,
      congestion_index: 0.45,
      timestamp: new Date().toISOString()
    };
  }
};

export const fetchAnalyticsData = async (city, timeRange = '24h') => {
  try {
    const dashboard = await fetchDashboardAnalytics({ city, time_range: timeRange });
    
    // Mock additional analytics data
    return {
      ...dashboard,
      traffic_patterns: [
        { hour: '06:00', volume: 45, violations: 2 },
        { hour: '12:00', volume: 120, violations: 8 },
        { hour: '18:00', volume: 95, violations: 6 }
      ],
      violation_trends: [
        { date: '2024-01-01', violations: 15 },
        { date: '2024-01-02', violations: 22 },
        { date: '2024-01-03', violations: 18 }
      ],
      correlations: [
        { factor: 'time', correlation: 0.75 },
        { factor: 'weather', correlation: 0.45 },
        { factor: 'traffic_volume', correlation: 0.82 }
      ],
    };
  } catch (error) {
    console.error('Error fetching analytics data:', error);
    return {
      traffic_patterns: [],
      violation_trends: [],
      correlations: [],
    };
  }
};

// Utility functions
export const formatDateTime = (dateTime) => {
  return new Date(dateTime).toLocaleString();
};

export const formatCoordinates = (lat, lon) => {
  return `${lat.toFixed(4)}, ${lon.toFixed(4)}`;
};

export const getRiskLevel = (probability) => {
  if (probability > 0.8) return { level: 'Very High', color: '#d32f2f' };
  if (probability > 0.6) return { level: 'High', color: '#f57c00' };
  if (probability > 0.4) return { level: 'Medium', color: '#fbc02d' };
  if (probability > 0.2) return { level: 'Low', color: '#388e3c' };
  return { level: 'Very Low', color: '#1976d2' };
};

// ML Prediction API Functions
export const predictViolationRisk = async (trafficData) => {
  try {
    const response = await api.post('/predict', trafficData);
    return response;
  } catch (error) {
    console.error('Error predicting violation risk:', error);
    throw error;
  }
};

export const predictBatchViolationRisk = async (trafficDataArray) => {
  try {
    const response = await api.post('/predict/batch', {
      predictions: trafficDataArray
    });
    return response;
  } catch (error) {
    console.error('Error predicting batch violation risk:', error);
    throw error;
  }
};

export const getSamplePrediction = async () => {
  try {
    const response = await api.get('/predict/sample');
    return response;
  } catch (error) {
    console.error('Error getting sample prediction:', error);
    throw error;
  }
};

export const getMLModelInfo = async () => {
  try {
    const response = await api.get('/model/info');
    return response;
  } catch (error) {
    console.error('Error getting ML model info:', error);
    throw error;
  }
};

export const getAPIHealth = async () => {
  try {
    const response = await api.get('/health');
    return response;
  } catch (error) {
    console.error('Error checking API health:', error);
    throw error;
  }
};

// Utility function to transform frontend data to ML API format
export const transformToMLInput = (trafficData) => {
  return {
    vehicle_count: trafficData.vehicle_count ?? 50,
    vehicle_type: trafficData.vehicle_type || 'car',
    location: trafficData.location || 'downtown',
    speed_limit: trafficData.speed_limit ?? 35,
    actual_speed: trafficData.actual_speed ?? 45,
    violation_type: trafficData.violation_type || 'speeding',
    weather: trafficData.weather || 'clear',
    road_condition: trafficData.road_condition || 'good',
    traffic_density: trafficData.traffic_density || 'medium',
    timestamp: trafficData.timestamp || new Date().toISOString(),
    fine_amount: trafficData.fine_amount ?? 150.0
  };
};

// Utility function to create mock traffic data for predictions
export const createMockTrafficData = (location = 'downtown', vehicleType = 'car') => {
  return {
    vehicle_count: Math.floor(Math.random() * 100) + 20,
    vehicle_type: vehicleType,
    location: location,
    speed_limit: Math.floor(Math.random() * 40) + 25,
    actual_speed: Math.floor(Math.random() * 50) + 30,
    violation_type: ['speeding', 'red_light', 'parking', 'illegal_turn'][Math.floor(Math.random() * 4)],
    weather: ['clear', 'cloudy', 'rainy', 'snowy', 'foggy'][Math.floor(Math.random() * 5)],
    road_condition: ['good', 'fair', 'poor', 'very_poor'][Math.floor(Math.random() * 4)],
    traffic_density: ['low', 'medium', 'high', 'very_high'][Math.floor(Math.random() * 4)],
    timestamp: new Date().toISOString(),
    fine_amount: Math.floor(Math.random() * 400) + 50
  };
};

export default api;

// Create trafficAPI object with methods that match what the components expect
export const trafficAPI = {
  getSystemStats: async (params = {}) => {
    // Map to available endpoint - use /api/v1/traffic for basic stats
    try {
      const response = await api.get('/api/v1/traffic');
      // Transform the data to match expected format
      const intersections = response.intersections || [];
      return {
        totalIntersections: intersections.length,
        highRiskIntersections: intersections.filter(i => i.violation_probability > 0.7).length,
        averageRiskScore: intersections.reduce((sum, i) => sum + i.violation_probability, 0) / intersections.length,
        activeOptimizations: 2, // Mock data
        totalVehicles: intersections.reduce((sum, i) => sum + i.vehicle_count, 0),
        averageSpeed: intersections.reduce((sum, i) => sum + i.average_speed, 0) / intersections.length,
      };
    } catch (error) {
      console.error('Error fetching system stats:', error);
      return {
        totalIntersections: 5,
        highRiskIntersections: 2,
        averageRiskScore: 0.45,
        activeOptimizations: 1,
        totalVehicles: 250,
        averageSpeed: 25.5,
      };
    }
  },

  getTrafficData: async (params = {}) => {
    return await api.get('/api/v1/traffic', { params });
  },

  getViolationRisk: async (params = {}) => {
    // Map to predictions endpoint
    try {
      const response = await api.get('/api/v1/predictions');
      return {
        high_risk_intersections: response.predictions?.high_risk_intersections || [],
        medium_risk_intersections: response.predictions?.medium_risk_intersections || [],
        low_risk_intersections: response.predictions?.low_risk_intersections || [],
      };
    } catch (error) {
      console.error('Error fetching violation risk:', error);
      return {
        high_risk_intersections: [],
        medium_risk_intersections: [],
        low_risk_intersections: [],
      };
    }
  },

  getIntersections: async () => {
    return await api.get('/api/v1/intersections');
  },

  getHeatmap: async (params = {}) => {
    return await api.get('/api/v1/heatmap', { params });
  },

  optimizeSignal: async (intersectionId) => {
    return await api.post(`/api/v1/signals/${intersectionId}/optimize`);
  },
};
