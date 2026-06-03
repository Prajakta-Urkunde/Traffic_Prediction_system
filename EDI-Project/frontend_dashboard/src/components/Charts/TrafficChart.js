import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { useQuery } from 'react-query';
import { fetchTrafficData } from '../../services/api';

const TrafficChart = ({ mode, liveData }) => {
  const [chartData, setChartData] = useState([]);
  
  const { data: trafficData, isLoading } = useQuery(
    'trafficData',
    () => fetchTrafficData('New York', '24h'),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  // Update chart data when live simulation data changes
  useEffect(() => {
    if (mode === 'simulation' && liveData) {
      setChartData(prev => {
        const newData = {
          hour: new Date().toLocaleTimeString(),
          traffic: liveData.vehicle_count,
          speed: liveData.average_speed,
          violations: Math.round(liveData.waiting_time / 10),
        };
        // Keep last 20 data points
        return [...prev.slice(-19), newData];
      });
    }
  }, [mode, liveData]);

  // Transform API data to chart format
  const getChartData = () => {
    if (mode === 'simulation') {
      return chartData.length > 0 ? chartData : [{ hour: '00:00', traffic: 0, speed: 0, violations: 0 }];
    }
    
    if (!trafficData?.intersections) {
      // Fallback to generated data if API data not available
      return generateFallbackData();
    }

    const intersections = trafficData.intersections;
    
    // Create hourly data from intersection data
    const hourlyData = [];
    const currentHour = new Date().getHours();
    
    for (let i = 23; i >= 0; i--) {
      const hour = (currentHour - i + 24) % 24;
      
      // Calculate metrics based on intersection data
      const totalVehicles = intersections.reduce((sum, i) => sum + i.vehicle_count, 0);
      const avgSpeed = intersections.reduce((sum, i) => sum + i.average_speed, 0) / intersections.length;
      const totalViolations = intersections.reduce((sum, i) => sum + (i.violation_probability * i.vehicle_count), 0);
      
      // Add time-based variation
      const timeMultiplier = 0.5 + Math.sin((hour - 6) * Math.PI / 12) * 0.5;
      const traffic = Math.round(totalVehicles * timeMultiplier);
      const speed = Math.round(avgSpeed * (1 + Math.random() * 0.2 - 0.1));
      const violations = Math.round(totalViolations * timeMultiplier / 10);
      
      hourlyData.push({
        hour: `${hour}:00`,
        traffic: Math.max(10, traffic),
        speed: Math.max(10, speed),
        violations: Math.max(0, violations),
      });
    }
    
    return hourlyData;
  };

  // Fallback data generation
  const generateFallbackData = () => {
    const data = [];
    const currentHour = new Date().getHours();
    
    for (let i = 23; i >= 0; i--) {
      const hour = (currentHour - i + 24) % 24;
      const baseTraffic = 50 + Math.sin((hour - 6) * Math.PI / 12) * 30;
      const traffic = Math.max(10, baseTraffic + (Math.random() - 0.5) * 20);
      
      data.push({
        hour: `${hour}:00`,
        traffic: Math.round(traffic),
        speed: Math.round(40 + Math.random() * 30),
        violations: Math.round(Math.random() * 10),
      });
    }
    
    return data;
  };

  const data = getChartData();

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-[300px]">
        <div className="text-cyan-400">Loading traffic data...</div>
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis 
          dataKey="hour" 
          angle={-45}
          textAnchor="end"
          height={60}
          stroke="#9ca3af"
        />
        <YAxis yAxisId="left" stroke="#9ca3af" />
        <YAxis yAxisId="right" orientation="right" stroke="#9ca3af" />
        <Tooltip 
          contentStyle={{ 
            backgroundColor: '#1f2937', 
            border: '1px solid #0891b2',
            borderRadius: '4px'
          }}
          labelStyle={{ color: '#e5e7eb' }}
        />
        <Legend 
          wrapperStyle={{ color: '#e5e7eb' }}
        />
        <Line
          yAxisId="left"
          type="monotone"
          dataKey="traffic"
          stroke="#0891b2"
          size={2}
          name="Traffic Volume"
          dot={{ fill: '#0891b2', r: 3 }}
        />
        <Line
          yAxisId="right"
          type="monotone"
          dataKey="speed"
          stroke="#10b981"
          size={2}
          name="Average Speed (km/h)"
          dot={{ fill: '#10b981', r: 3 }}
        />
        <Line
          yAxisId="left"
          type="monotone"
          dataKey="violations"
          stroke="#ef4444"
          size={2}
          name="Violations"
          dot={{ fill: '#ef4444', r: 3 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
};

export default TrafficChart;
