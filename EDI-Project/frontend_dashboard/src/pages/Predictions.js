import React, { useState } from 'react';
import { Button, Select, Input, Space, Tag, Progress, Modal, Form, InputNumber, Badge, message } from 'antd';
import { SearchOutlined, PlusOutlined, EyeOutlined, CheckCircleOutlined, ReloadOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { fetchPredictions, predictViolationRisk, createMockTrafficData, transformToMLInput } from '../services/api';
import { useSimulation } from '../context/SimulationContext';

const { Option } = Select;
const { TextArea } = Input;

const Predictions = () => {
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const queryClient = useQueryClient();

  const { mode, liveData } = useSimulation();

  const { data: predictions, isLoading } = useQuery(
    'predictions',
    () => fetchPredictions(),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000, // Refresh every 30 seconds
    }
  );

  const createPredictionMutation = useMutation(
    async (values) => {
      try {
        // Transform form values to ML API format
        const mlInput = transformToMLInput(values);
        
        // Get prediction from ML API
        const prediction = await predictViolationRisk(mlInput);
        
        // Create a prediction object in the expected format
        return {
          id: `ml_${Date.now()}`,
          location: values.location || 'Unknown',
          latitude: 40.7505 + (Math.random() - 0.5) * 0.01,
          longitude: -73.9867 + (Math.random() - 0.5) * 0.01,
          prediction_type: 'violation_risk',
          predicted_probability: prediction.confidence,
          time_horizon: '1h',
          model_version: 'v2.1',
          recommendations: [
            'Increase police presence',
            'Adjust traffic signals',
            'Install speed cameras'
          ],
          ml_prediction: prediction // Store the full ML prediction
        };
      } catch (error) {
        console.error('Error creating prediction:', error);
        throw error;
      }
    },
    {
      onSuccess: (data) => {
        queryClient.invalidateQueries('predictions');
        setIsModalVisible(false);
        form.resetFields();
        message.success('Prediction created successfully!');
      },
      onError: (error) => {
        message.error('Failed to create prediction. Please check if the ML API is running.');
      }
    }
  );

  const handleCreatePrediction = (values) => {
    createPredictionMutation.mutate(values);
  };

  const getRiskLevel = (probability) => {
    if (probability > 0.8) return { level: 'Critical', color: 'red', glow: 'shadow-[0_0_20px_rgba(239,68,68,0.6)]' };
    if (probability > 0.6) return { level: 'High', color: 'orange', glow: 'shadow-[0_0_20px_rgba(245,158,11,0.6)]' };
    if (probability > 0.4) return { level: 'Medium', color: 'yellow', glow: 'shadow-[0_0_20px_rgba(234,179,8,0.6)]' };
    return { level: 'Low', color: 'green', glow: 'shadow-[0_0_20px_rgba(34,197,94,0.6)]' };
  };

  const getCongestionLevel = (level) => {
    switch(level?.toLowerCase()) {
      case 'critical': return { level: 'Critical', color: 'red', glow: 'shadow-[0_0_15px_rgba(239,68,68,0.5)]' };
      case 'high': return { level: 'High', color: 'orange', glow: 'shadow-[0_0_15px_rgba(245,158,11,0.5)]' };
      case 'medium': return { level: 'Medium', color: 'yellow', glow: 'shadow-[0_0_15px_rgba(234,179,8,0.5)]' };
      case 'low': return { level: 'Low', color: 'green', glow: 'shadow-[0_0_15px_rgba(34,197,94,0.5)]' };
      default: return { level: 'Unknown', color: 'gray', glow: 'shadow-[0_0_15px_rgba(156,163,175,0.5)]' };
    }
  };

  // Mock data for demonstration
  const mockPredictions = [
    {
      id: "mock_1",
      location: "5th Ave & 42nd St",
      latitude: 40.7505,
      longitude: -73.9867,
      predicted_probability: 0.87,
      prediction_type: "violation",
      time_horizon: "1h",
      congestion_level: "high",
      recommendations: ["Increase enforcement", "Adjust signal timing"],
      model_version: "v2.1.0"
    },
    {
      id: "mock_2",
      location: "Broadway & 34th St",
      latitude: 40.7489,
      longitude: -73.9680,
      predicted_probability: 0.71,
      prediction_type: "congestion",
      time_horizon: "30m",
      congestion_level: "critical",
      recommendations: ["Deploy traffic officers", "Optimize signal patterns"],
      model_version: "v2.1.0"
    },
    {
      id: "mock_3",
      location: "Park Ave & 59th St",
      latitude: 40.7685,
      longitude: -73.9635,
      predicted_probability: 0.45,
      prediction_type: "violation",
      time_horizon: "2h",
      congestion_level: "medium",
      recommendations: ["Monitor regularly", "Prepare contingency plans"],
      model_version: "v2.1.0"
    },
    {
      id: "mock_4",
      location: "Madison Ave & 34th St",
      latitude: 40.7489,
      longitude: -73.9849,
      predicted_probability: 0.23,
      prediction_type: "accident",
      time_horizon: "3h",
      congestion_level: "low",
      recommendations: ["Normal monitoring", "Maintain current patterns"],
      model_version: "v2.1.0"
    },
    {
      id: "mock_5",
      location: "Lexington Ave & 42nd St",
      latitude: 40.7505,
      longitude: -73.9740,
      predicted_probability: 0.92,
      prediction_type: "violation",
      time_horizon: "45m",
      congestion_level: "critical",
      recommendations: ["Immediate intervention", "Alert nearby units"],
      model_version: "v2.1.0"
    },
    {
      id: "mock_6",
      location: "Central Park South",
      latitude: 40.7614,
      longitude: -73.9776,
      predicted_probability: 0.58,
      prediction_type: "congestion",
      time_horizon: "1h",
      congestion_level: "high",
      recommendations: ["Pre-position resources", "Update traffic patterns"],
      model_version: "v2.1.0"
    }
  ];

  let displayPredictions = predictions || mockPredictions;

  if (mode === 'simulation' && liveData) {
    const livePrediction = {
      id: `live_${Date.now()}`,
      location: "SUMO Live Network",
      latitude: 40.7505,
      longitude: -73.9867,
      predicted_probability: liveData.vehicle_count > 25 ? 0.85 : (liveData.vehicle_count > 10 ? 0.45 : 0.15),
      prediction_type: "violation",
      time_horizon: "Real-time",
      congestion_level: liveData.congestion_level,
      recommendations: ["Monitor live simulation", "Adjust parameters dynamically"],
      model_version: "Live Tracker"
    };
    displayPredictions = [livePrediction, ...mockPredictions];
  }

  const filteredPredictions = displayPredictions.filter(prediction => {
    const matchesSearch = prediction.location.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesFilter = filterType === 'all' || prediction.prediction_type === filterType;
    return matchesSearch && matchesFilter;
  });

  const PredictionCard = ({ prediction }) => {
    const risk = getRiskLevel(prediction.predicted_probability);
    const congestion = getCongestionLevel(prediction.congestion_level);
    
    // Safely check if this is an ML prediction (handles numeric and undefined IDs)
    const predictionId = prediction?.id != null ? String(prediction.id) : '';
    const isMLPrediction = predictionId.startsWith('ml_') || predictionId.startsWith('live_');
    const mlResult = prediction.ml_prediction;

    return (
      <div className={`bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)] hover:shadow-[0_0_25px_rgba(0,255,255,0.6)] transition-all duration-300 ${risk.glow}`}>
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h3 className="text-white text-lg font-semibold mb-2">{prediction.location}</h3>
            <div className="text-gray-400 text-sm mb-3">
              {prediction.latitude.toFixed(4)}, {prediction.longitude.toFixed(4)}
            </div>
            {isMLPrediction && (
              <Tag color="purple" className="mb-2">
                ML Prediction
              </Tag>
            )}
          </div>
          <Badge 
            count={prediction.prediction_type.toUpperCase()} 
            style={{ 
              backgroundColor: '#0891b2',
              boxShadow: '0 0 10px rgba(8, 145, 178, 0.5)'
            }} 
          />
        </div>

        <div className="space-y-4">
          {/* ML Risk Level (if available) */}
          {isMLPrediction && mlResult && (
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400 text-sm">AI Risk Level</span>
                <span className="text-purple-400 text-xl font-bold">
                  {mlResult.risk_level}
                </span>
              </div>
              <div className="text-xs text-gray-500 mb-2">
                Confidence: {(mlResult.confidence * 100).toFixed(1)}%
              </div>
              {mlResult.probabilities && (
                <div className="space-y-1">
                  {Object.entries(mlResult.probabilities).map(([level, prob]) => (
                    <div key={level} className="flex justify-between text-xs">
                      <span className="text-gray-400 capitalize">{level}</span>
                      <span className="text-white">{(prob * 100).toFixed(1)}%</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Violation Probability */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-gray-400 text-sm">
                {isMLPrediction ? 'ML Probability' : 'Violation Probability'}
              </span>
              <span className="text-cyan-400 text-2xl font-bold neon-number">
                {(prediction.predicted_probability * 100).toFixed(1)}%
              </span>
            </div>
            <Progress
              percent={prediction.predicted_probability * 100}
              strokeColor={{
                '0%': '#0891b2',
                '100%': '#8b5cf6',
              }}
              trailColor="rgba(8, 145, 178, 0.1)"
              size={8}
            />
          </div>

          {/* Risk Level */}
          <div className="flex justify-between items-center">
            <span className="text-gray-400 text-sm">Risk Level</span>
            <Tag 
              color={risk.color}
              className="border-current"
              style={{
                boxShadow: `0 0 10px rgba(${risk.color === 'red' ? '239,68,68' : risk.color === 'orange' ? '245,158,11' : risk.color === 'yellow' ? '234,179,8' : '34,197,94'}, 0.5)`
              }}
            >
              {risk.level}
            </Tag>
          </div>

          {/* Congestion Level */}
          <div className="flex justify-between items-center">
            <span className="text-gray-400 text-sm">Congestion Level</span>
            <Tag 
              color={congestion.color}
              className="border-current"
              style={{
                boxShadow: `0 0 10px rgba(${congestion.color === 'red' ? '239,68,68' : congestion.color === 'orange' ? '245,158,11' : congestion.color === 'yellow' ? '234,179,8' : '34,197,94'}, 0.5)`
              }}
            >
              {congestion.level}
            </Tag>
          </div>

          {/* Time Horizon */}
          <div className="flex justify-between items-center">
            <span className="text-gray-400 text-sm">Time Horizon</span>
            <span className="text-purple-400 font-medium">{prediction.time_horizon}</span>
          </div>

          {/* Model Info */}
          {isMLPrediction && mlResult?.model_info && (
            <div className="text-xs text-gray-500 border-t border-gray-700 pt-2">
              <div>Model: {mlResult.model_info.model_type}</div>
              <div>Accuracy: {((mlResult.model_info.accuracy || 0) * 100).toFixed(1)}%</div>
            </div>
          )}

          {/* Recommendations */}
          <div>
            <span className="text-gray-400 text-sm block mb-2">Recommended Actions</span>
            <div className="space-y-1">
              {prediction.recommendations?.slice(0, 2).map((rec, index) => (
                <div key={index} className="flex items-center text-gray-300 text-sm">
                  <CheckCircleOutlined className="text-cyan-400 mr-2" style={{ fontSize: '12px' }} />
                  {rec}
                </div>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="flex justify-between items-center pt-4 border-t border-gray-700">
            <span className="text-gray-500 text-xs">
              {isMLPrediction ? 'ML Model' : 'Model'}: {prediction.model_version}
            </span>
            <Button
              type="link"
              icon={<EyeOutlined />}
              className="text-cyan-400 hover:text-cyan-300 p-0"
              onClick={() => {
                Modal.info({
                  title: 'Prediction Details',
                  width: 600,
                  content: (
                    <div className="text-gray-300">
                      <p><strong className="text-white">Location:</strong> {prediction.location}</p>
                      <p><strong className="text-white">Coordinates:</strong> {prediction.latitude.toFixed(4)}, {prediction.longitude.toFixed(4)}</p>
                      <p><strong className="text-white">Type:</strong> {prediction.prediction_type}</p>
                      <p><strong className="text-white">Probability:</strong> {(prediction.predicted_probability * 100).toFixed(1)}%</p>
                      <p><strong className="text-white">Risk Level:</strong> {risk.level}</p>
                      <p><strong className="text-white">Time Horizon:</strong> {prediction.time_horizon}</p>
                      <p><strong className="text-white">Congestion:</strong> {congestion.level}</p>
                      <p><strong className="text-white">Model Version:</strong> {prediction.model_version}</p>
                      <p><strong className="text-white">Recommendations:</strong></p>
                      <ul className="ml-4">
                        {prediction.recommendations?.map((rec, index) => (
                          <li key={index}>{rec}</li>
                        ))}
                      </ul>
                    </div>
                  ),
                });
              }}
            >
              Details
            </Button>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="w-full p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white neon-text">AI Predictions</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setIsModalVisible(true)}
          className="bg-gradient-to-r from-cyan-500 to-purple-500 border-cyan-500 text-white hover:from-cyan-600 hover:to-purple-600"
        >
          New Prediction
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Total Predictions</div>
          <div className="text-cyan-400 text-2xl font-bold neon-number">{filteredPredictions.length}</div>
        </div>
        <div className="bg-[#0f172a] border border-red-500 rounded-xl p-6 shadow-[0_0_15px_rgba(239,68,68,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Critical Risk</div>
          <div className="text-red-400 text-2xl font-bold">
            {filteredPredictions.filter(p => p.predicted_probability > 0.8).length}
          </div>
        </div>
        <div className="bg-[#0f172a] border border-orange-500 rounded-xl p-6 shadow-[0_0_15px_rgba(245,158,11,0.4)]">
          <div className="text-gray-400 text-sm mb-2">High Risk</div>
          <div className="text-orange-400 text-2xl font-bold">
            {filteredPredictions.filter(p => p.predicted_probability > 0.6 && p.predicted_probability <= 0.8).length}
          </div>
        </div>
        <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(139,92,246,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Avg Probability</div>
          <div className="text-purple-400 text-2xl font-bold neon-number-purple">
            {(filteredPredictions.reduce((acc, p) => acc + p.predicted_probability, 0) / filteredPredictions.length * 100).toFixed(1)}%
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
        <h2 className="text-white text-xl font-semibold mb-4 neon-text">Filters</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="text-gray-400 text-sm block mb-2">Search Location</label>
            <Input
              placeholder="Search intersections..."
              prefix={<SearchOutlined className="text-cyan-400" />}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="bg-[#0f172a] border-cyan-500 text-cyan-400"
            />
          </div>
          <div>
            <label className="text-gray-400 text-sm block mb-2">Prediction Type</label>
            <Select
              value={filterType}
              onChange={setFilterType}
              className="w-full bg-[#0f172a] border-cyan-500"
            >
              <Option value="all">All Types</Option>
              <Option value="violation">Traffic Violation</Option>
              <Option value="congestion">Traffic Congestion</Option>
              <Option value="accident">Traffic Accident</Option>
            </Select>
          </div>
        </div>
      </div>

      {/* Prediction Cards Grid */}
      <div>
        <h2 className="text-white text-xl font-semibold mb-4 neon-text">Active Predictions</h2>
        {isLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="text-cyan-400 text-lg">Loading predictions...</div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredPredictions.map(prediction => (
              <PredictionCard key={prediction.id} prediction={prediction} />
            ))}
          </div>
        )}
      </div>

      {/* Create Prediction Modal */}
      <Modal
        title={<span className="text-white neon-text">Create New Prediction</span>}
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={600}
        className="bg-[#0f172a]"
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleCreatePrediction}
        >
          <Form.Item
            name="location"
            label={<span className="text-gray-400">Location</span>}
            rules={[{ required: true, message: 'Please enter location' }]}
          >
            <Select placeholder="Select location" className="bg-[#0f172a] border-cyan-500">
              <Option value="downtown">Downtown</Option>
              <Option value="highway">Highway</Option>
              <Option value="residential">Residential</Option>
              <Option value="commercial">Commercial</Option>
            </Select>
          </Form.Item>

          <div className="grid grid-cols-2 gap-4">
            <Form.Item
              name="vehicle_count"
              label={<span className="text-gray-400">Vehicle Count</span>}
              rules={[{ required: true, message: 'Please enter vehicle count' }]}
            >
              <InputNumber
                style={{ width: '100%' }}
                placeholder="Number of vehicles"
                min={1}
                max={1000}
                className="bg-[#0f172a] border-cyan-500"
              />
            </Form.Item>

            <Form.Item
              name="vehicle_type"
              label={<span className="text-gray-400">Vehicle Type</span>}
              rules={[{ required: true, message: 'Please select vehicle type' }]}
            >
              <Select placeholder="Select vehicle type" className="bg-[#0f172a] border-cyan-500">
                <Option value="car">Car</Option>
                <Option value="truck">Truck</Option>
                <Option value="motorcycle">Motorcycle</Option>
                <Option value="bus">Bus</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Form.Item
              name="speed_limit"
              label={<span className="text-gray-400">Speed Limit (mph)</span>}
              rules={[{ required: true, message: 'Please enter speed limit' }]}
            >
              <InputNumber
                style={{ width: '100%' }}
                placeholder="Speed limit"
                min={5}
                max={100}
                className="bg-[#0f172a] border-cyan-500"
              />
            </Form.Item>

            <Form.Item
              name="actual_speed"
              label={<span className="text-gray-400">Actual Speed (mph)</span>}
              rules={[{ required: true, message: 'Please enter actual speed' }]}
            >
              <InputNumber
                style={{ width: '100%' }}
                placeholder="Actual speed"
                min={0}
                max={200}
                className="bg-[#0f172a] border-cyan-500"
              />
            </Form.Item>
          </div>

          <Form.Item
            name="violation_type"
            label={<span className="text-gray-400">Violation Type</span>}
            rules={[{ required: true, message: 'Please select violation type' }]}
          >
            <Select placeholder="Select violation type" className="bg-[#0f172a] border-cyan-500">
              <Option value="speeding">Speeding</Option>
              <Option value="red_light">Red Light</Option>
              <Option value="parking">Parking</Option>
              <Option value="illegal_turn">Illegal Turn</Option>
            </Select>
          </Form.Item>

          <div className="grid grid-cols-3 gap-4">
            <Form.Item
              name="weather"
              label={<span className="text-gray-400">Weather</span>}
              rules={[{ required: true, message: 'Please select weather' }]}
            >
              <Select placeholder="Weather" className="bg-[#0f172a] border-cyan-500">
                <Option value="clear">Clear</Option>
                <Option value="cloudy">Cloudy</Option>
                <Option value="rainy">Rainy</Option>
                <Option value="snowy">Snowy</Option>
                <Option value="foggy">Foggy</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name="road_condition"
              label={<span className="text-gray-400">Road Condition</span>}
              rules={[{ required: true, message: 'Please select road condition' }]}
            >
              <Select placeholder="Road condition" className="bg-[#0f172a] border-cyan-500">
                <Option value="good">Good</Option>
                <Option value="fair">Fair</Option>
                <Option value="poor">Poor</Option>
                <Option value="very_poor">Very Poor</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name="traffic_density"
              label={<span className="text-gray-400">Traffic Density</span>}
              rules={[{ required: true, message: 'Please select traffic density' }]}
            >
              <Select placeholder="Traffic density" className="bg-[#0f172a] border-cyan-500">
                <Option value="low">Low</Option>
                <Option value="medium">Medium</Option>
                <Option value="high">High</Option>
                <Option value="very_high">Very High</Option>
              </Select>
            </Form.Item>
          </div>

          <Form.Item
            name="fine_amount"
            label={<span className="text-gray-400">Fine Amount (Optional)</span>}
          >
            <InputNumber
              style={{ width: '100%' }}
              placeholder="Fine amount in USD"
              min={0}
              step={0.01}
              className="bg-[#0f172a] border-cyan-500"
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={createPredictionMutation.isLoading}
                className="bg-gradient-to-r from-cyan-500 to-purple-500 border-cyan-500 text-white hover:from-cyan-600 hover:to-purple-600"
              >
                Create Prediction
              </Button>
              <Button onClick={() => setIsModalVisible(false)} className="bg-gray-600 border-gray-600 text-white">
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Predictions;
