import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area } from 'recharts';

const TrafficTrendChart = ({ data = [] }) => {
  // Generate sample data if no data provided
  const chartData = data.length > 0 ? data : [
    { date: '2024-01-01', violations: 45, trend: 'increasing' },
    { date: '2024-01-02', violations: 52, trend: 'increasing' },
    { date: '2024-01-03', violations: 48, trend: 'decreasing' },
    { date: '2024-01-04', violations: 61, trend: 'increasing' },
    { date: '2024-01-05', violations: 58, trend: 'decreasing' },
    { date: '2024-01-06', violations: 72, trend: 'increasing' },
    { date: '2024-01-07', violations: 68, trend: 'decreasing' },
  ];

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div style={{
          backgroundColor: 'white',
          padding: '10px',
          border: '1px solid #ccc',
          borderRadius: '4px',
        }}>
          <p style={{ margin: 0, fontWeight: 'bold' }}>{label}</p>
          <p style={{ margin: 0, color: '#1890ff' }}>
            Violations: {payload[0].value}
          </p>
          <p style={{ margin: 0, color: '#52c41a' }}>
            Trend: {payload[0].payload.trend}
          </p>
        </div>
      );
    }
    return null;
  };

  const getTrendColor = (trend) => {
    switch (trend) {
      case 'increasing': return '#ff4d4f';
      case 'decreasing': return '#52c41a';
      default: return '#faad14';
    }
  };

  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={chartData}>
        <defs>
          <linearGradient id="colorViolations" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#1890ff" stopOpacity={0.8}/>
            <stop offset="95%" stopColor="#1890ff" stopOpacity={0.1}/>
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis 
          dataKey="date" 
          angle={-45}
          textAnchor="end"
          height={60}
          tick={{ fontSize: 12 }}
        />
        <YAxis />
        <Tooltip content={<CustomTooltip />} />
        <Legend />
        <Area
          type="monotone"
          dataKey="violations"
          stroke="#1890ff"
          fillOpacity={1}
          fill="url(#colorViolations)"
          size={2}
          name="Violations"
        />
      </AreaChart>
    </ResponsiveContainer>
  );
};

export default TrafficTrendChart;
