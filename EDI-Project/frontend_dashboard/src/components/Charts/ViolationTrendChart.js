import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ViolationTrendChart = ({ data = [] }) => {
  // Generate sample data if no data provided
  const chartData = data.length > 0 ? data : [
    { date: 'Mon', violations: 45, predicted: 42 },
    { date: 'Tue', violations: 52, predicted: 48 },
    { date: 'Wed', violations: 48, predicted: 50 },
    { date: 'Thu', violations: 61, predicted: 58 },
    { date: 'Fri', violations: 58, predicted: 60 },
    { date: 'Sat', violations: 72, predicted: 68 },
    { date: 'Sun', violations: 68, predicted: 65 },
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
            Actual: {payload[0]?.value || 0}
          </p>
          <p style={{ margin: 0, color: '#52c41a' }}>
            Predicted: {payload[1]?.value || 0}
          </p>
          {payload[0] && payload[1] && (
            <p style={{ margin: 0, fontSize: '11px', color: '#666' }}>
              Accuracy: {Math.max(0, 100 - Math.abs(payload[0].value - payload[1].value) / payload[0].value * 100).toFixed(1)}%
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" />
        <YAxis />
        <Tooltip content={<CustomTooltip />} />
        <Legend />
        <Bar 
          dataKey="violations" 
          fill="#1890ff" 
          name="Actual Violations"
          radius={[4, 4, 0, 0]}
        />
        <Bar 
          dataKey="predicted" 
          fill="#52c41a" 
          name="Predicted Violations"
          radius={[4, 4, 0, 0]}
        />
      </BarChart>
    </ResponsiveContainer>
  );
};

export default ViolationTrendChart;
