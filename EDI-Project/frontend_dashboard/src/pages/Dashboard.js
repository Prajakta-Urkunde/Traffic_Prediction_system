import React, { useEffect } from 'react';
import { Row, Col, Card, Statistic, Progress, List, Tag, Button, Switch, Alert } from 'antd';
import {
  CarOutlined,
  ExclamationCircleOutlined,
  AlertOutlined,
  CheckCircleOutlined,
  PlayCircleOutlined,
  PauseCircleOutlined,
  DatabaseOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { useQuery } from 'react-query';
import TrafficChart from '../components/Charts/TrafficChart';
import ViolationChart from '../components/Charts/ViolationChart';
import MLPredictionCard from '../components/MLPredictionCard';
import TrafficMap from '../components/TrafficMap';
import { 
  fetchDashboardAnalytics, 
  fetchTrafficData, 
  fetchPredictions,
  getSimulationStatus,
} from '../services/api';
import { useSimulation } from '../context/SimulationContext';

const Dashboard = () => {
  const {
    mode,
    simulationRunning,
    liveData,
    simulationError,
    setSimulationError,
    handleStartSimulation,
    handleStopSimulation,
    handleModeChange
  } = useSimulation();

  // Dataset mode queries
  const { data: analytics, isLoading, error } = useQuery(
    'dashboardAnalytics',
    () => fetchDashboardAnalytics('New York', '24h'),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  const { data: trafficData } = useQuery(
    'trafficData',
    () => fetchTrafficData('New York', '24h'),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  const { data: predictions } = useQuery(
    'predictions',
    () => fetchPredictions(),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  if (isLoading) {
    return <div className="flex items-center justify-center h-screen text-cyan-400 neon-text">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="flex items-center justify-center h-screen text-red-400 neon-text">Error loading dashboard data</div>;
  }

  // Calculate dynamic metrics and analytics
  const totalVehicles = mode === 'simulation' 
    ? liveData?.vehicle_count || 0
    : trafficData?.intersections?.reduce((sum, i) => sum + i.vehicle_count, 0) || 0;
  
  const averageSpeed = mode === 'simulation'
    ? liveData?.average_speed || 0
    : analytics?.average_speed || 0;
  
  const congestionLevel = mode === 'simulation'
    ? liveData?.congestion_level || 'unknown'
    : analytics?.congestion_level || 'medium';
  
  const waitingTime = mode === 'simulation'
    ? liveData?.waiting_time || 0
    : analytics?.average_waiting_time || 0;
  
  const trafficDensity = mode === 'simulation'
    ? liveData?.traffic_density || 0
    : analytics?.traffic_density || 0;
  const totalViolations = analytics?.total_violations || 0;
  const activePredictions = predictions?.length || 0;
  const highRiskAreas = trafficData?.intersections?.filter(i => i.violation_probability > 0.7).length || 0;
  const signalEfficiency = analytics?.signal_efficiency || 85;

  // Generate dynamic peak hours based on traffic data
  const getPeakHours = () => {
    const currentHour = new Date().getHours();
    const peakHours = [];
    
    // Generate peak hours based on typical traffic patterns
    const morningPeak = (currentHour >= 6 && currentHour <= 9);
    const eveningPeak = (currentHour >= 16 && currentHour <= 19);
    
    if (morningPeak) {
      peakHours.push('07:00-09:00', 'Morning Rush');
    }
    if (eveningPeak) {
      peakHours.push('17:00-19:00', 'Evening Rush');
    }
    
    // Add current hour if it's a peak time
    if (morningPeak || eveningPeak) {
      peakHours.unshift(`${currentHour}:00`, 'Current Peak');
    }
    
    return peakHours.length > 0 ? peakHours : ['12:00-14:00', 'Lunch Hour'];
  };

  // Generate dynamic alerts from predictions and traffic data
  const getRecentAlerts = () => {
    const alerts = [];
    
    // Add high-risk predictions as alerts
    if (predictions) {
      const highRiskPredictions = predictions
        .filter(p => p.predicted_probability > 0.7)
        .slice(0, 3);
      
      highRiskPredictions.forEach((prediction, index) => {
        alerts.push({
          type: 'High violation risk',
          location: prediction.location || `Location ${index + 1}`,
          time: `${index * 3 + 2} min ago`,
          severity: prediction.predicted_probability > 0.8 ? 'critical' : 'high'
        });
      });
    }
    
    // Add traffic congestion alerts
    if (trafficData?.intersections) {
      const congestedAreas = trafficData.intersections
        .filter(i => i.vehicle_count > 60)
        .slice(0, 2);
      
      congestedAreas.forEach((intersection, index) => {
        alerts.push({
          type: 'Traffic congestion',
          location: intersection.intersection,
          time: `${index * 5 + 5} min ago`,
          severity: 'medium'
        });
      });
    }
    
    // Add signal alerts
    if (trafficData?.intersections) {
      const signalIssues = trafficData.intersections
        .filter(i => i.signal_phase === 'red' && Math.random() > 0.7)
        .slice(0, 1);
      
      signalIssues.forEach((intersection) => {
        alerts.push({
          type: 'Signal timing issue',
          location: intersection.intersection,
          time: '12 min ago',
          severity: 'low'
        });
      });
    }
    
    return alerts.length > 0 ? alerts : [
      { type: 'System normal', location: 'All areas', time: 'Just now', severity: 'normal' }
    ];
  };

  // Generate weather impact data
  const getWeatherImpact = () => {
    // Simulate weather impact based on current conditions
    return {
      'Clear': 0.25,
      'Cloudy': 0.35,
      'Rainy': 0.65,
      'Foggy': 0.85,
      'Snowy': 0.95
    };
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-white neon-text">Traffic Control Dashboard</h1>
        
        {/* Mode Toggle */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 bg-[#0f172a] border border-purple-500 rounded-lg p-2">
            <Button
              type={mode === 'dataset' ? 'primary' : 'default'}
              icon={<DatabaseOutlined />}
              onClick={() => handleModeChange('dataset')}
              className={mode === 'dataset' ? 'bg-cyan-500 border-cyan-500' : 'text-gray-400'}
            >
              Dataset Mode
            </Button>
            <Button
              type={mode === 'simulation' ? 'primary' : 'default'}
              icon={<ThunderboltOutlined />}
              onClick={() => handleModeChange('simulation')}
              className={mode === 'simulation' ? 'bg-purple-500 border-purple-500' : 'text-gray-400'}
            >
              Live Simulation Mode
            </Button>
          </div>
          
          {mode === 'simulation' && (
            <div className="flex items-center gap-2">
              {simulationRunning ? (
                <Button
                  type="primary"
                  danger
                  icon={<PauseCircleOutlined />}
                  onClick={handleStopSimulation}
                  className="bg-red-500 border-red-500"
                >
                  Stop Simulation
                </Button>
              ) : (
                <Button
                  type="primary"
                  icon={<PlayCircleOutlined />}
                  onClick={handleStartSimulation}
                  className="bg-green-500 border-green-500"
                >
                  Start Simulation
                </Button>
              )}
            </div>
          )}
        </div>
      </div>

      {simulationError && (
        <Alert
          message="Simulation Error"
          description={simulationError}
          type="error"
          showIcon
          closable
          onClose={() => setSimulationError(null)}
          className="mb-4"
        />
      )}

      {mode === 'simulation' && simulationRunning && liveData && (
        <Alert
          message="Live Simulation Active"
          description={`Connected to SUMO simulator - Last update: ${liveData.timestamp}`}
          type="success"
          showIcon
          className="mb-4"
        />
      )}

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Card className="metric-card border-cyan-500">
            <Statistic
              title={<span className="text-gray-300">Total Vehicles</span>}
              value={totalVehicles}
              prefix={<CarOutlined style={{ color: '#0891b2' }} />}
              valueStyle={{ color: '#0891b2', textShadow: '0 0 10px rgba(8, 145, 178, 0.8)' }}
              className="neon-number"
            />
            <div className="mt-2 text-xs text-gray-400">
              Live from {trafficData?.intersections?.length || 0} intersections
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card className="metric-card border-purple-500">
            <Statistic
              title={<span className="text-gray-300">Violations Today</span>}
              value={totalViolations}
              prefix={<ExclamationCircleOutlined style={{ color: '#8b5cf6' }} />}
              valueStyle={{ color: '#8b5cf6', textShadow: '0 0 10px rgba(139, 92, 246, 0.8)' }}
              className="neon-number-purple"
            />
            <div className="mt-2 text-xs text-gray-400">
              Violation rate: {((totalViolations / totalVehicles) * 100).toFixed(1)}%
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card className="metric-card border-cyan-500">
            <Statistic
              title={<span className="text-gray-300">Active Predictions</span>}
              value={activePredictions}
              prefix={<AlertOutlined style={{ color: '#0891b2' }} />}
              valueStyle={{ color: '#0891b2', textShadow: '0 0 10px rgba(8, 145, 178, 0.8)' }}
              className="neon-number"
            />
            <div className="mt-2 text-xs text-gray-400">
              High risk areas: {highRiskAreas}
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card className="metric-card border-purple-500">
            <Statistic
              title={<span className="text-gray-300">Signal Efficiency</span>}
              value={signalEfficiency}
              suffix="%"
              prefix={<CheckCircleOutlined style={{ color: '#8b5cf6' }} />}
              valueStyle={{ color: '#8b5cf6', textShadow: '0 0 10px rgba(139, 92, 246, 0.8)' }}
              className="neon-number-purple"
            />
            <Progress
              percent={signalEfficiency}
              showInfo={false}
              size="small"
              strokeColor={{
                '0%': '#0891b2',
                '100%': '#8b5cf6',
              }}
              className="mt-2"
            />
          </Card>
        </Col>
      </Row>

      {/* ML Prediction Section */}
      <MLPredictionCard location="downtown" vehicleType="car" mode={mode} liveData={liveData} />

      {/* Traffic Map Section */}
      <Row gutter={[16, 16]}>
        <Col xs={24}>
          <Card 
            title={<span className="text-white neon-text">Live Traffic Map</span>}
            className="chart-container border-cyan-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #0891b2',
                color: '#fff'
              }
            }}
          >
            <TrafficMap mode={mode} liveData={liveData} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        {/* Traffic Chart */}
        <Col xs={24} lg={12}>
          <Card 
            title={<span className="text-white neon-text">Traffic Flow Analysis</span>}
            className="chart-container border-cyan-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #0891b2',
                color: '#fff'
              }
            }}
          >
            <TrafficChart mode={mode} liveData={liveData} />
          </Card>
        </Col>

        {/* Violation Chart */}
        <Col xs={24} lg={12}>
          <Card 
            title={<span className="text-white neon-text-purple">Violation Trends</span>}
            className="chart-container border-purple-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #8b5cf6',
                color: '#fff'
              }
            }}
          >
            <ViolationChart data={analytics?.violation_by_type || {}} mode={mode} liveData={liveData} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} className="mt-4">
        {/* Peak Hours */}
        <Col xs={24} md={8}>
          <Card 
            title={<span className="text-white neon-text">Peak Violation Hours</span>}
            className="chart-container border-cyan-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #0891b2',
                color: '#fff'
              }
            }}
          >
            <List
              size="small"
              dataSource={getPeakHours()}
              renderItem={(hour, index) => (
                <List.Item>
                  {index % 2 === 0 ? (
                    <Tag className="border-cyan-500 text-cyan-400" style={{ 
                      background: 'rgba(8, 145, 178, 0.1)',
                      boxShadow: '0 0 10px rgba(8, 145, 178, 0.3)'
                    }}>{hour}</Tag>
                  ) : (
                    <span className="ml-2 text-gray-300">{hour}</span>
                  )}
                </List.Item>
              )}
            />
          </Card>
        </Col>

        {/* Weather Impact */}
        <Col xs={24} md={8}>
          <Card 
            title={<span className="text-white neon-text-purple">Weather Impact</span>}
            className="chart-container border-purple-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #8b5cf6',
                color: '#fff'
              }
            }}
          >
            {Object.entries(getWeatherImpact()).map(([weather, impact]) => (
              <div key={weather} className="mb-2">
                <div className="flex justify-between text-gray-300">
                  <span>{weather}</span>
                  <span className="neon-number-purple">{(impact * 100).toFixed(1)}%</span>
                </div>
                <Progress
                  percent={impact * 100}
                  size="small"
                  showInfo={false}
                  strokeColor={{
                    '0%': '#8b5cf6',
                    '100%': '#0891b2',
                  }}
                />
              </div>
            ))}
          </Card>
        </Col>

        {/* Recent Alerts */}
        <Col xs={24} md={8}>
          <Card 
            title={<span className="text-white neon-text">Recent Alerts</span>}
            className="chart-container border-cyan-500"
            styles={{
              header: { 
                background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
                borderBottom: '1px solid #0891b2',
                color: '#fff'
              }
            }}
          >
            <List
              size="small"
              dataSource={getRecentAlerts()}
              renderItem={(alert) => (
                <List.Item>
                  <div className="w-full">
                    <div className="font-bold text-xs text-cyan-400">
                      {alert.type}
                    </div>
                    <div className="text-xs text-gray-400">
                      {alert.location} • {alert.time}
                    </div>
                  </div>
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
