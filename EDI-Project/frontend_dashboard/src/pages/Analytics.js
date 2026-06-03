import React, { useState } from 'react';
import { Select, Button, Space, Table, Tag, Progress } from 'antd';
import { DownloadOutlined, ReloadOutlined, BarChartOutlined, LineChartOutlined, PieChartOutlined } from '@ant-design/icons';
import { useQuery } from 'react-query';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell, AreaChart, Area } from 'recharts';
import { fetchAnalyticsData } from '../services/api';
import { useSimulation } from '../context/SimulationContext';

const { Option } = Select;

// AI Traffic Intelligence Dashboard - Fixed Ant Design Deprecations
const Analytics = () => {
  const [selectedCity, setSelectedCity] = useState('New York');
  const [timeRange, setTimeRange] = useState('7d');
  const [selectedMetric, setSelectedMetric] = useState('violations');
  const { mode, liveData } = useSimulation();

  const { data: analyticsData, isLoading, refetch } = useQuery(
    ['analytics', selectedCity, timeRange],
    () => fetchAnalyticsData(selectedCity, timeRange),
    {
      enabled: mode === 'dataset',
      refetchInterval: 60000, // Refresh every minute
    }
  );

  // Violation Trend Data - Updated with values between 5-30 for proper chart variation
  const violationTrendData = analyticsData?.violation_trends || [
    { date: 'Mon', violation_count: 12 },
    { date: 'Tue', violation_count: 18 },
    { date: 'Wed', violation_count: 8 },
    { date: 'Thu', violation_count: 25 },
    { date: 'Fri', violation_count: 30 },
    { date: 'Sat', violation_count: 22 },
    { date: 'Sun', violation_count: 15 },
  ];
  const correlations = analyticsData?.correlations || [];

  // Neon color palette
  const CHART_COLORS = {
    primary: '#0891b2',
    secondary: '#8b5cf6',
    success: '#10b981',
    warning: '#f59e0b',
    danger: '#ef4444',
    info: '#ec4899'
  };

  const violationTypeData = [
    { name: 'Speeding', value: 35, color: CHART_COLORS.danger },
    { name: 'Red Light', value: 25, color: CHART_COLORS.primary },
    { name: 'Wrong Lane', value: 20, color: CHART_COLORS.success },
    { name: 'Illegal Parking', value: 15, color: CHART_COLORS.warning },
    { name: 'Other', value: 5, color: CHART_COLORS.secondary },
  ];

  const peakHourData = [
    { hour: '06:00', violations: 45, traffic: 120, congestion: 25 },
    { hour: '08:00', violations: 89, traffic: 280, congestion: 78 },
    { hour: '12:00', violations: 67, traffic: 220, congestion: 45 },
    { hour: '18:00', violations: 95, traffic: 310, congestion: 82 },
    { hour: '21:00', violations: 52, traffic: 180, congestion: 35 },
    { hour: '23:00', violations: 28, traffic: 90, congestion: 15 },
  ];

  const aiAccuracyData = [
    { model: 'Traffic Flow', accuracy: 94.5, precision: 92.3, recall: 96.1 },
    { model: 'Violation Prediction', accuracy: 89.2, precision: 87.8, recall: 91.5 },
    { model: 'Congestion Detection', accuracy: 91.8, precision: 90.2, recall: 93.4 },
    { model: 'Signal Optimization', accuracy: 96.3, precision: 95.1, recall: 97.2 },
  ];

  const correlationColumns = [
    {
      title: 'Factor',
      dataIndex: 'factor',
      key: 'factor',
      render: (text) => <span className="text-gray-300">{text}</span>
    },
    {
      title: 'Correlation',
      dataIndex: 'correlation_coefficient',
      key: 'correlation_coefficient',
      render: (value) => {
        const num = typeof value === 'number' ? value : 0;
        const color = Math.abs(num) > 0.7 ? 'text-red-400' : Math.abs(num) > 0.4 ? 'text-yellow-400' : 'text-green-400';
        return (
          <Tag 
            className={`border-current ${color}`}
            style={{
              backgroundColor: 'rgba(8, 145, 178, 0.1)',
              boxShadow: `0 0 10px rgba(${Math.abs(num) > 0.7 ? '239,68,68' : Math.abs(num) > 0.4 ? '245,158,11' : '34,197,94'}, 0.5)`
            }}
          >
            {num.toFixed(3)}
          </Tag>
        );
      },
    },
    {
      title: 'Significance',
      dataIndex: 'significance',
      key: 'significance',
      render: (significance) => (
        <Tag 
          className={`border-current ${
            significance === 'high' ? 'text-red-400' : 
            significance === 'moderate' ? 'text-yellow-400' : 'text-green-400'
          }`}
          style={{
            backgroundColor: 'rgba(8, 145, 178, 0.1)',
            boxShadow: `0 0 10px rgba(${
              significance === 'high' ? '239,68,68' : 
              significance === 'moderate' ? '245,158,11' : '34,197,94'
            }, 0.5)`
          }}
        >
          {significance}
        </Tag>
      ),
    },
    {
      title: 'Description',
      dataIndex: 'description',
      key: 'description',
      render: (text) => <span className="text-gray-400 text-sm">{text}</span>
    },
  ];

  const mockAnalyticsData = {
    total_violations: 1247,
    violation_rate: 0.087,
    hotspots_count: 23,
    ai_accuracy: 94.5,
    system_uptime: 99.8,
    avg_response_time: 1.2,
    traffic_efficiency: 76.3,
    prediction_accuracy: 91.2
  };

  let displayData = analyticsData || mockAnalyticsData;

  // Use live SUMO simulation data if in simulation mode
  if (mode === 'simulation' && liveData) {
    displayData = {
      ...displayData,
      total_violations: liveData.vehicle_count,
      traffic_efficiency: liveData.average_speed > 25 ? 85.2 : 62.4,
      avg_response_time: (liveData.waiting_time / 10).toFixed(1)
    };
  }

  return (
    <div className="w-full p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white neon-text">AI Analytics</h1>
        <Space>
          <Button
            icon={<ReloadOutlined />}
            onClick={() => refetch()}
            loading={isLoading}
            className="bg-cyan-500 border-cyan-500 text-white hover:bg-cyan-600"
          >
            Refresh
          </Button>
          <Button
            icon={<DownloadOutlined />}
            onClick={() => console.log('Export data')}
            className="bg-purple-500 border-purple-500 text-white hover:bg-purple-600"
          >
            Export
          </Button>
        </Space>
      </div>

      {/* Controls */}
      <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
        <h2 className="text-white text-xl font-semibold mb-4 neon-text">Analytics Controls</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="text-gray-400 text-sm block mb-2">City</label>
            <Select
              value={selectedCity}
              onChange={setSelectedCity}
              className="w-full bg-[#0f172a] border-cyan-500"
            >
              <Option value="New York">New York</Option>
              <Option value="Los Angeles">Los Angeles</Option>
              <Option value="Chicago">Chicago</Option>
              <Option value="Houston">Houston</Option>
            </Select>
          </div>
          <div>
            <label className="text-gray-400 text-sm block mb-2">Time Range</label>
            <Select
              value={timeRange}
              onChange={setTimeRange}
              className="w-full bg-[#0f172a] border-cyan-500"
            >
              <Option value="1h">Last Hour</Option>
              <Option value="6h">Last 6 Hours</Option>
              <Option value="24h">Last 24 Hours</Option>
              <Option value="7d">Last 7 Days</Option>
              <Option value="30d">Last 30 Days</Option>
            </Select>
          </div>
          <div>
            <label className="text-gray-400 text-sm block mb-2">Primary Metric</label>
            <Select
              value={selectedMetric}
              onChange={setSelectedMetric}
              className="w-full bg-[#0f172a] border-cyan-500"
            >
              <Option value="violations">Violations</Option>
              <Option value="traffic">Traffic Flow</Option>
              <Option value="congestion">Congestion</Option>
              <Option value="accuracy">AI Accuracy</Option>
            </Select>
          </div>
        </div>
      </div>

      {/* Key Metrics Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Total Violations</div>
          <div className="text-cyan-400 text-2xl font-bold neon-number">{displayData.total_violations}</div>
          <div className="text-green-400 text-xs mt-2">↑ 12% from last period</div>
        </div>
        <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(139,92,246,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Violation Rate</div>
          <div className="text-purple-400 text-2xl font-bold neon-number-purple">{(displayData.violation_rate * 100).toFixed(1)}%</div>
          <div className="text-red-400 text-xs mt-2">↑ 2.3% from last period</div>
        </div>
        <div className="bg-[#0f172a] border border-green-500 rounded-xl p-6 shadow-[0_0_15px_rgba(34,197,94,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Active Hotspots</div>
          <div className="text-green-400 text-2xl font-bold">{displayData.hotspots_count}</div>
          <div className="text-yellow-400 text-xs mt-2">→ Stable</div>
        </div>
        <div className="bg-[#0f172a] border border-yellow-500 rounded-xl p-6 shadow-[0_0_15px_rgba(234,179,8,0.4)]">
          <div className="text-gray-400 text-sm mb-2">AI Accuracy</div>
          <div className="text-yellow-400 text-2xl font-bold">{displayData.ai_accuracy}%</div>
          <div className="text-green-400 text-xs mt-2">↑ 1.2% improvement</div>
        </div>
      </div>

      {/* Traffic Flow Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-[#020617] border border-purple-500 rounded-xl p-6 shadow-[0_0_20px_rgba(168,85,247,0.5)]">
          <h3 className="text-white text-xl font-semibold mb-4 neon-text-purple flex items-center">
            <LineChartOutlined className="mr-2" />
            Traffic Flow Analytics
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={peakHourData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(139, 92, 246, 0.1)" />
              <XAxis dataKey="hour" stroke="#8b5cf6" />
              <YAxis stroke="#8b5cf6" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#0f172a', 
                  border: '1px solid #8b5cf6',
                  borderRadius: '8px'
                }} 
              />
              <Legend />
              <Area
                type="monotone"
                dataKey="traffic"
                stackId="1"
                stroke="#0891b2"
                fill="#0891b2"
                fillOpacity={0.6}
                name="Traffic Volume"
              />
              <Area
                type="monotone"
                dataKey="congestion"
                stackId="2"
                stroke="#ef4444"
                fill="#ef4444"
                fillOpacity={0.4}
                name="Congestion Level"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-[#020617] border border-cyan-500 rounded-xl p-6 shadow-[0_0_20px_rgba(0,255,255,0.5)]">
          <h3 className="text-white text-xl font-semibold mb-4 neon-text flex items-center">
            <BarChartOutlined className="mr-2" />
            Peak Hour Analysis
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={peakHourData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(8, 145, 178, 0.1)" />
              <XAxis dataKey="hour" stroke="#0891b2" />
              <YAxis stroke="#0891b2" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#0f172a', 
                  border: '1px solid #0891b2',
                  borderRadius: '8px'
                }} 
              />
              <Legend />
              <Bar dataKey="violations" fill="#ef4444" name="Violations" />
              <Bar dataKey="traffic" fill="#0891b2" name="Traffic Volume" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Violation Trend Analysis - Fixed with bright neon color and visible data points */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-[#020617] border border-cyan-500 rounded-xl p-6 shadow-[0_0_20px_rgba(0,255,255,0.5)]">
          <h3 className="text-white text-xl font-semibold mb-4 neon-text flex items-center">
            <LineChartOutlined className="mr-2" />
            Violation Trend Analysis
          </h3>
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={violationTrendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(34, 211, 238, 0.1)" />
              <XAxis dataKey="date" stroke="#22d3ee" />
              <YAxis stroke="#22d3ee" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#0f172a', 
                  border: '1px solid #22d3ee',
                  borderRadius: '8px'
                }} 
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="violation_count"
                stroke="#22d3ee"
                size={4}
                dot={{ 
                  fill: '#22d3ee', 
                  r: 6,
                  size: 2,
                  stroke: '#22d3ee'
                }}
                activeDot={{ 
                  r: 10,
                  fill: '#22d3ee',
                  stroke: '#ffffff',
                  size: 2
                }}
                name="Violations"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-[#020617] border border-purple-500 rounded-xl p-6 shadow-[0_0_20px_rgba(168,85,247,0.5)]">
          <h3 className="text-white text-xl font-semibold mb-4 neon-text-purple flex items-center">
            <PieChartOutlined className="mr-2" />
            Violation Types Distribution
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={violationTypeData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {violationTypeData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#0f172a', 
                  border: '1px solid #8b5cf6',
                  borderRadius: '8px'
                }} 
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Congestion Patterns */}
      <div className="bg-[#020617] border border-yellow-500 rounded-xl p-6 shadow-[0_0_20px_rgba(234,179,8,0.5)]">
        <h3 className="text-white text-xl font-semibold mb-4 neon-text-yellow">Congestion Patterns Analysis</h3>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div>
            <div className="text-gray-400 text-sm mb-2">Current Congestion</div>
            <div className="text-yellow-400 text-2xl font-bold neon-number-yellow">67%</div>
            <Progress
              percent={67}
              size={[8, 8]}
              strokeColor={{
                '0%': '#10b981',
                '50%': '#f59e0b',
                '100%': '#ef4444',
              }}
              trailColor="rgba(234, 179, 8, 0.1)"
              className="mt-2"
            />
          </div>
          <div>
            <div className="text-gray-400 text-sm mb-2">Peak Congestion Hours</div>
            <div className="text-yellow-400 text-lg font-semibold">08:00 - 09:30</div>
            <div className="text-yellow-400 text-lg font-semibold">17:30 - 19:00</div>
          </div>
          <div>
            <div className="text-gray-400 text-sm mb-2">Avg Delay Time</div>
            <div className="text-yellow-400 text-2xl font-bold">4.2 min</div>
            <div className="text-red-400 text-xs mt-2">↑ 0.8 min from yesterday</div>
          </div>
        </div>
      </div>

      {/* AI Prediction Accuracy */}
      <div className="bg-[#020617] border border-green-500 rounded-xl p-6 shadow-[0_0_20px_rgba(34,197,94,0.5)]">
        <h3 className="text-white text-xl font-semibold mb-4 neon-text-green">AI Prediction Accuracy</h3>
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {aiAccuracyData.map((model, index) => (
            <div key={index} className="text-center">
              <div className="text-gray-400 text-sm mb-2">{model.model}</div>
              <div className="text-green-400 text-2xl font-bold neon-number-green">{model.accuracy}%</div>
              <div className="space-y-1 mt-2">
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Precision:</span>
                  <span className="text-cyan-400">{model.precision}%</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Recall:</span>
                  <span className="text-purple-400">{model.recall}%</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Correlation Analysis */}
      <div className="bg-[#020617] border border-cyan-500 rounded-xl p-6 shadow-[0_0_20px_rgba(0,255,255,0.5)]">
        <h3 className="text-white text-xl font-semibold mb-4 neon-text">Correlation Analysis</h3>
        <Table
          columns={correlationColumns}
          dataSource={correlations}
          rowKey="factor"
          pagination={false}
          size="small"
          className="bg-[#0f172a] border border-cyan-500 rounded-lg"
          style={{
            backgroundColor: '#0f172a',
          }}
          styles={{
            header: {
              backgroundColor: '#0f172a',
              borderBottom: '1px solid #0891b2',
            }
          }}
          rowClassName={(record, index) => 
            index % 2 === 0 ? 'bg-[#0f172a]' : 'bg-[#020617]'
          }
        />
      </div>

      {/* System Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
          <h4 className="text-white text-lg font-semibold mb-4 neon-text">System Performance</h4>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400 text-sm">System Uptime</span>
                <span className="text-cyan-400 font-bold">{displayData.system_uptime}%</span>
              </div>
              <Progress
                percent={displayData.system_uptime}
                size={[6, 6]}
                strokeColor="#0891b2"
                trailColor="rgba(8, 145, 178, 0.1)"
              />
            </div>
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400 text-sm">Response Time</span>
                <span className="text-purple-400 font-bold">{displayData.avg_response_time}s</span>
              </div>
              <Progress
                percent={(1 - displayData.avg_response_time / 5) * 100}
                size={[6, 6]}
                strokeColor="#8b5cf6"
                trailColor="rgba(139, 92, 246, 0.1)"
              />
            </div>
          </div>
        </div>

        <div className="bg-[#0f172a] border border-green-500 rounded-xl p-6 shadow-[0_0_15px_rgba(34,197,94,0.4)]">
          <h4 className="text-white text-lg font-semibold mb-4 neon-text-green">Traffic Efficiency</h4>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400 text-sm">Overall Efficiency</span>
                <span className="text-green-400 font-bold">{displayData.traffic_efficiency}%</span>
              </div>
              <Progress
                percent={displayData.traffic_efficiency}
                size={[6, 6]}
                strokeColor="#10b981"
                trailColor="rgba(16, 185, 129, 0.1)"
              />
            </div>
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400 text-sm">Prediction Accuracy</span>
                <span className="text-yellow-400 font-bold">{displayData.prediction_accuracy}%</span>
              </div>
              <Progress
                percent={displayData.prediction_accuracy}
                size={[6, 6]}
                strokeColor="#f59e0b"
                trailColor="rgba(245, 158, 11, 0.1)"
              />
            </div>
          </div>
        </div>

        <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(139,92,246,0.4)]">
          <h4 className="text-white text-lg font-semibold mb-4 neon-text-purple">AI Model Status</h4>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-400 text-sm">Traffic Flow Model</span>
              <span className="text-green-400 text-sm">Active</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-400 text-sm">Violation Predictor</span>
              <span className="text-green-400 text-sm">Active</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-400 text-sm">Congestion Detector</span>
              <span className="text-yellow-400 text-sm">Training</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-400 text-sm">Signal Optimizer</span>
              <span className="text-green-400 text-sm">Active</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
