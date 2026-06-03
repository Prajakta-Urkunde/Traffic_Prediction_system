import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Progress, Tag, Button, Spin, Alert, message } from 'antd';
import {
  ThunderboltOutlined,
  WarningOutlined,
  CheckCircleOutlined,
  ReloadOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';
import { predictViolationRisk, getSamplePrediction, createMockTrafficData, transformToMLInput } from '../services/api';

const MLPredictionCard = ({ location = 'downtown', vehicleType = 'car', mode, liveData }) => {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [mockData, setMockData] = useState(null);

  const fetchPrediction = async () => {
    setLoading(true);
    setError(null);
    
    try {
      let trafficData;
      
      // Use live data if in simulation mode, otherwise create mock data
      if (mode === 'simulation' && liveData) {
        trafficData = {
          vehicle_count: liveData.vehicle_count,
          vehicle_type: vehicleType,
          location: location,
          speed_limit: 35,
          actual_speed: Math.round(liveData.average_speed || 0),
          violation_type: 'speeding',
          weather: 'clear',
          road_condition: 'good',
          traffic_density: liveData.congestion_level === 'critical' ? 'very_high' : (liveData.congestion_level === 'high' ? 'high' : 'medium'),
          timestamp: liveData.timestamp || new Date().toISOString(),
          fine_amount: 150.0
        };
      } else {
        // Create mock traffic data for demonstration
        trafficData = createMockTrafficData(location, vehicleType);
      }
      
      setMockData(trafficData);
      
      // Transform to ML API format
      const mlInput = transformToMLInput(trafficData);
      
      // Get prediction from ML API
      const result = await predictViolationRisk(mlInput);
      setPrediction(result);
      
    } catch (err) {
      console.error('Error fetching prediction:', err);
      setError('Failed to fetch prediction. Please check if the backend API is running.');
      message.error('Prediction service unavailable');
    } finally {
      setLoading(false);
    }
  };

  const fetchSamplePrediction = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const result = await getSamplePrediction();
      setPrediction(result);
      setMockData(createMockTrafficData(location, vehicleType));
    } catch (err) {
      console.error('Error fetching sample prediction:', err);
      setError('Failed to fetch sample prediction');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (mode === 'simulation') {
      if (liveData) {
        // Debounce or directly call fetchPrediction when liveData updates
        // liveData updates every 2 seconds, which might be too frequent for the ML API,
        // but since we want real-time predictions matching live data, we'll fetch it.
        fetchPrediction();
      }
    } else {
      fetchSamplePrediction();
    }
  }, [location, vehicleType, mode, liveData]);

  const getRiskColor = (riskLevel) => {
    switch (riskLevel?.toLowerCase()) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const getRiskIcon = (riskLevel) => {
    switch (riskLevel?.toLowerCase()) {
      case 'high': return <WarningOutlined />;
      case 'medium': return <ThunderboltOutlined />;
      case 'low': return <CheckCircleOutlined />;
      default: return <InfoCircleOutlined />;
    }
  };

  const getProgressColor = (riskLevel) => {
    switch (riskLevel?.toLowerCase()) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  return (
    <div className="space-y-6">
      {/* ML Prediction Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-white neon-text">
          AI-Powered Risk Prediction
        </h2>
        <div className="flex gap-2">
          <Button
            type="primary"
            icon={<ReloadOutlined />}
            onClick={fetchPrediction}
            loading={loading}
            className="bg-cyan-500 border-cyan-500 hover:bg-cyan-600"
          >
            Get Live Prediction
          </Button>
          <Button
            icon={<ReloadOutlined />}
            onClick={fetchSamplePrediction}
            loading={loading}
            className="bg-purple-500 border-purple-500 hover:bg-purple-600"
          >
            Sample Data
          </Button>
        </div>
      </div>

      {error && (
        <Alert
          message="Prediction Error"
          description={error}
          type="error"
          showIcon
          className="mb-4"
        />
      )}

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <Spin size="large" className="text-cyan-400" />
        </div>
      ) : prediction ? (
        <Row gutter={[16, 16]}>
          {/* Main Prediction Result */}
          <Col xs={24} lg={12}>
            <Card className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
              <div className="text-center">
                <div className="mb-4">
                  {getRiskIcon(prediction.risk_level)}
                </div>
                <h3 className="text-2xl font-bold text-white mb-2">
                  Risk Level: {prediction.risk_level}
                </h3>
                <div className="text-4xl font-bold mb-4" style={{ color: getRiskColor(prediction.risk_level) }}>
                  {(prediction.confidence * 100).toFixed(1)}%
                </div>
                <Tag 
                  color={getRiskColor(prediction.risk_level)}
                  className="text-sm px-3 py-1"
                >
                  Confidence Score
                </Tag>
              </div>
              
              {/* Risk Probability Progress Bar */}
              <div className="mt-6">
                <div className="text-gray-400 text-sm mb-2">Risk Probability</div>
                <Progress
                  percent={prediction.confidence * 100}
                  strokeColor={getProgressColor(prediction.risk_level)}
                  trailColor="rgba(255,255,255,0.1)"
                  size="small"
                  showInfo={false}
                />
              </div>
            </Card>
          </Col>

          {/* Detailed Probabilities */}
          <Col xs={24} lg={12}>
            <Card className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(168,85,247,0.4)]">
              <h3 className="text-lg font-semibold text-white mb-4">Risk Distribution</h3>
              
              {prediction.probabilities && Object.entries(prediction.probabilities).map(([risk, prob]) => (
                <div key={risk} className="mb-4">
                  <div className="flex justify-between items-center mb-1">
                    <span className="text-gray-400 capitalize">{risk}</span>
                    <span className="text-white font-semibold">{(prob * 100).toFixed(1)}%</span>
                  </div>
                  <Progress
                    percent={prob * 100}
                    strokeColor={getProgressColor(risk)}
                    trailColor="rgba(255,255,255,0.1)"
                    size="small"
                    showInfo={false}
                  />
                </div>
              ))}
              
              <div className="mt-4 pt-4 border-t border-gray-700">
                <div className="text-gray-400 text-sm">
                  <div>Model: {prediction.model_info?.model_type || 'Decision Tree'}</div>
                  <div>Accuracy: {((prediction.model_info?.accuracy || 0.385) * 100).toFixed(1)}%</div>
                  <div>Features: {prediction.model_info?.features_used || 28}</div>
                </div>
              </div>
            </Card>
          </Col>

          {/* Input Data Display */}
          <Col xs={24}>
            <Card className="bg-[#0f172a] border border-green-500 rounded-xl p-6 shadow-[0_0_15px_rgba(16,185,129,0.4)]">
              <h3 className="text-lg font-semibold text-white mb-4">Traffic Data Context</h3>
              
              {mockData && (
                <Row gutter={[16, 16]}>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-cyan-400">{mockData.vehicle_count}</div>
                      <div className="text-gray-400 text-sm">Vehicle Count</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-purple-400 capitalize">{mockData.vehicle_type}</div>
                      <div className="text-gray-400 text-sm">Vehicle Type</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-green-400">{mockData.actual_speed} mph</div>
                      <div className="text-gray-400 text-sm">Actual Speed</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-yellow-400">{mockData.speed_limit} mph</div>
                      <div className="text-gray-400 text-sm">Speed Limit</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-lg font-bold text-cyan-400 capitalize">{mockData.location}</div>
                      <div className="text-gray-400 text-sm">Location</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-lg font-bold text-purple-400 capitalize">{mockData.violation_type.replace('_', ' ')}</div>
                      <div className="text-gray-400 text-sm">Violation Type</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-lg font-bold text-green-400 capitalize">{mockData.weather}</div>
                      <div className="text-gray-400 text-sm">Weather</div>
                    </div>
                  </Col>
                  <Col xs={12} sm={6}>
                    <div className="text-center">
                      <div className="text-lg font-bold text-yellow-400 capitalize">{mockData.traffic_density}</div>
                      <div className="text-gray-400 text-sm">Traffic Density</div>
                    </div>
                  </Col>
                </Row>
              )}
            </Card>
          </Col>
        </Row>
      ) : (
        <div className="text-center text-gray-400 py-8">
          No prediction data available
        </div>
      )}
    </div>
  );
};

export default MLPredictionCard;
