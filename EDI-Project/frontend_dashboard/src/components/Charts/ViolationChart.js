import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { useQuery } from 'react-query';
import { fetchPredictions } from '../../services/api';

const COLORS = ['#0891b2', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

const ViolationChart = ({ data = {}, mode, liveData }) => {
  const [chartData, setChartData] = useState([]);
  
  const { data: predictions, isLoading } = useQuery(
    'predictions',
    () => fetchPredictions(),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  // Update chart data when live simulation data changes
  useEffect(() => {
    if (mode === 'simulation' && liveData) {
      // Generate violation data from live simulation metrics
      const congestionLevel = liveData.congestion_level;
      const waitingTime = liveData.waiting_time;
      
      // Simulate violation distribution based on congestion
      const baseViolations = Math.round(waitingTime / 5);
      const violationDistribution = [
        { name: 'Speeding', value: Math.round(baseViolations * 0.35) },
        { name: 'Red Light', value: Math.round(baseViolations * 0.25) },
        { name: 'Wrong Lane', value: Math.round(baseViolations * 0.20) },
        { name: 'Illegal Parking', value: Math.round(baseViolations * 0.15) },
        { name: 'Other', value: Math.round(baseViolations * 0.05) },
      ];
      
      setChartData(violationDistribution);
    }
  }, [mode, liveData]);

  // Process real prediction data
  const getViolationData = () => {
    if (mode === 'simulation') {
      return chartData.length > 0 ? chartData : [
        { name: 'Speeding', value: 0 },
        { name: 'Red Light', value: 0 },
        { name: 'Wrong Lane', value: 0 },
        { name: 'Illegal Parking', value: 0 },
        { name: 'Other', value: 0 },
      ];
    }
    
    if (predictions && predictions.length > 0) {
      // Count violation types from predictions
      const violationCounts = {};
      
      predictions.forEach(prediction => {
        const type = prediction.prediction_type || 'unknown';
        violationCounts[type] = (violationCounts[type] || 0) + 1;
      });
      
      // Convert to chart format
      return Object.entries(violationCounts).map(([type, count]) => ({
        name: type?.replace('_', ' ').replace(/\b\w/g, l => l?.toUpperCase()) || 'Unknown',
        value: count || 0,
      }));
    }
    
    // Fallback to provided data or sample data
    const fallbackData = Object.entries(data || {}).map(([type, count]) => ({
      name: type?.replace('_', ' ').replace(/\b\w/g, l => l?.toUpperCase()) || 'Unknown',
      value: count || 0,
    }));
    
    return fallbackData.length > 0 ? fallbackData : [
      { name: 'Speeding', value: 35 },
      { name: 'Red Light', value: 25 },
      { name: 'Wrong Lane', value: 20 },
      { name: 'Illegal Parking', value: 15 },
      { name: 'Other', value: 5 },
    ];
  };

  const finalChartData = getViolationData();

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const total = chartData.reduce((sum, item) => sum + item.value, 0);
      const percentage = ((payload[0].value / total) * 100).toFixed(1);
      
      return (
        <div style={{
          backgroundColor: '#1f2937',
          padding: '10px',
          border: '1px solid #0891b2',
          borderRadius: '4px',
          color: '#e5e7eb'
        }}>
          <p style={{ margin: 0, fontWeight: 'bold' }}>{payload[0].name}</p>
          <p style={{ margin: 0 }}>Count: {payload[0].value}</p>
          <p style={{ margin: 0 }}>Percentage: {percentage}%</p>
        </div>
      );
    }
    return null;
  };

  const renderCustomizedLabel = ({
    cx, cy, midAngle, innerRadius, outerRadius, percent
  }) => {
    const RADIAN = Math.PI / 180;
    const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + radius * Math.cos(-midAngle * RADIAN);
    const y = cy + radius * Math.sin(-midAngle * RADIAN);

    if (percent < 0.05) return null; // Don't show label for very small slices

    return (
      <text 
        x={x} 
        y={y} 
        fill="white" 
        textAnchor={x > cx ? 'start' : 'end'} 
        dominantBaseline="central"
        fontSize="12"
        fontWeight="bold"
      >
        {`${(percent * 100).toFixed(0)}%`}
      </text>
    );
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-[300px]">
        <div className="text-purple-400">Loading violation data...</div>
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          labelLine={false}
          label={renderCustomizedLabel}
          outerRadius={80}
          fill="#8884d8"
          dataKey="value"
        >
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend 
          verticalAlign="bottom" 
          height={36}
          formatter={(value, entry) => (
            <span style={{ fontSize: '12px', color: '#e5e7eb' }}>
              {value} ({entry.payload.value})
            </span>
          )}
          wrapperStyle={{ color: '#e5e7eb' }}
        />
      </PieChart>
    </ResponsiveContainer>
  );
};

export default ViolationChart;
