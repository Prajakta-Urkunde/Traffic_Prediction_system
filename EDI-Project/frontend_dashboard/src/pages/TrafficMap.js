import React, { useState } from 'react';
import { Switch, Select, Button, Space, Tag } from 'antd';
import { MapContainer, TileLayer, Marker, Popup, CircleMarker } from 'react-leaflet';
import { useQuery } from 'react-query';
import L from 'leaflet';
import { fetchTrafficHeatmap, fetchViolationHotspots } from '../services/api';
import { useSimulation } from '../context/SimulationContext';

// Fix for default markers in Leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: '/images/marker-icon-2x.png',
  iconUrl: '/images/marker-icon.png',
  shadowUrl: '/images/marker-shadow.png',
});

const { Option } = Select;

const TrafficMap = () => {
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [showViolations, setShowViolations] = useState(true);
  const [selectedCity, setSelectedCity] = useState('New York');
  const mapCenter = [40.7128, -74.0060];
  const { mode, liveData } = useSimulation();

  const { data: heatmapData } = useQuery(
    ['trafficHeatmap', selectedCity],
    () => fetchTrafficHeatmap({ city: selectedCity, timeRange: '1h' }),
    {
      enabled: mode === 'dataset',
      refetchInterval: 60000, // Refresh every minute
    }
  );

  const { data: violationHotspots } = useQuery(
    ['violationHotspots', selectedCity],
    () => fetchViolationHotspots({ city: selectedCity, timeRange: '24h' }),
    {
      enabled: mode === 'dataset',
      refetchInterval: 300000, // Refresh every 5 minutes
    }
  );

  // Mock data for demonstration
  const mockHeatmapData = [
    { lat: 40.7589, lng: -73.9851, weight: 0.85, vehicle_count: 145, average_speed: 25.3 },
    { lat: 40.7489, lng: -73.9680, weight: 0.72, vehicle_count: 112, average_speed: 32.1 },
    { lat: 40.7614, lng: -73.9776, weight: 0.45, vehicle_count: 78, average_speed: 41.7 },
    { lat: 40.7505, lng: -73.9867, weight: 0.91, vehicle_count: 167, average_speed: 18.9 },
    { lat: 40.7685, lng: -73.9635, weight: 0.38, vehicle_count: 65, average_speed: 45.2 },
    { lat: 40.7489, lng: -73.9849, weight: 0.63, vehicle_count: 98, average_speed: 35.8 },
  ];

  const mockViolationHotspots = [
    { latitude: 40.7589, longitude: -73.9851, name: "Times Square", risk_score: 0.87, violation_probability: 0.92, traffic_density: 0.85, congestion_level: "Critical" },
    { latitude: 40.7489, longitude: -73.9680, name: "Herald Square", risk_score: 0.73, violation_probability: 0.78, traffic_density: 0.72, congestion_level: "High" },
    { latitude: 40.7614, longitude: -73.9776, name: "Central Park South", risk_score: 0.45, violation_probability: 0.51, traffic_density: 0.45, congestion_level: "Medium" },
    { latitude: 40.7505, longitude: -73.9867, name: "Bryant Park", risk_score: 0.91, violation_probability: 0.95, traffic_density: 0.91, congestion_level: "Critical" },
    { latitude: 40.7685, longitude: -73.9635, name: "Grand Central", risk_score: 0.38, violation_probability: 0.42, traffic_density: 0.38, congestion_level: "Low" },
    { latitude: 40.7489, longitude: -73.9849, name: "Madison Square", risk_score: 0.63, violation_probability: 0.68, traffic_density: 0.63, congestion_level: "Medium" },
  ];

  let displayHeatmapData = Array.isArray(heatmapData?.heatmap_grid) ? heatmapData.heatmap_grid : mockHeatmapData;
  let displayViolationHotspots = Array.isArray(violationHotspots?.intersections) ? violationHotspots.intersections : mockViolationHotspots;

  // Adapt data for simulation mode
  if (mode === 'simulation' && liveData) {
    const scaleFactor = Math.max(0.1, liveData.vehicle_count / 100);
    displayHeatmapData = mockHeatmapData.map(d => ({
      ...d,
      vehicle_count: Math.round(d.vehicle_count * scaleFactor),
      average_speed: liveData.average_speed || d.average_speed
    }));
    
    displayViolationHotspots = mockViolationHotspots.map(d => ({
      ...d,
      congestion_level: liveData.congestion_level,
      traffic_density: scaleFactor
    }));
  }

  const getHeatmapColor = (weight) => {
    if (weight > 0.8) return '#ef4444';  // Red - High traffic
    if (weight > 0.6) return '#f59e0b';  // Orange - Medium-high
    if (weight > 0.4) return '#eab308';  // Yellow - Medium
    if (weight > 0.2) return '#22c55e';  // Green - Low
    return '#3b82f6';  // Blue - Very low
  };

  const getRiskColor = (riskScore) => {
    if (riskScore > 0.8) return '#ef4444';  // Red - Critical
    if (riskScore > 0.6) return '#f59e0b';  // Orange - High
    if (riskScore > 0.4) return '#22c55e';  // Green - Medium
    return '#3b82f6';  // Blue - Low
  };

  return (
    <div className="w-full p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white neon-text">Traffic Map</h1>
        <Space>
          <Select
            value={selectedCity}
            onChange={setSelectedCity}
            className="bg-[#0f172a] border-cyan-500 text-cyan-400"
            style={{ width: 150 }}
          >
            <Option value="New York">New York</Option>
            <Option value="Los Angeles">Los Angeles</Option>
            <Option value="Chicago">Chicago</Option>
            <Option value="Houston">Houston</Option>
          </Select>
          
          <Switch
            checked={showHeatmap}
            onChange={setShowHeatmap}
            checkedChildren={<span className="text-cyan-400">Heatmap</span>}
            unCheckedChildren={<span className="text-gray-400">Heatmap</span>}
            className="bg-cyan-500 border-cyan-500"
          />
          
          <Switch
            checked={showViolations}
            onChange={setShowViolations}
            checkedChildren={<span className="text-purple-400">Violations</span>}
            unCheckedChildren={<span className="text-gray-400">Violations</span>}
            className="bg-purple-500 border-purple-500"
          />
          
          <Button 
            type="primary" 
            size="small" 
            className="bg-gradient-to-r from-cyan-500 to-purple-500 border-cyan-500 text-white hover:from-cyan-600 hover:to-purple-600"
          >
            Refresh
          </Button>
        </Space>
      </div>

      {/* Map Controls */}
      <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
        <h2 className="text-white text-xl font-semibold mb-4 neon-text">Live Traffic Map</h2>
        
        {/* Legend */}
        <div className="flex flex-wrap gap-6 mb-4">
          <div className="flex items-center">
            <div className="w-3 h-3 bg-red-500 rounded-full mr-2 shadow-[0_0_10px_rgba(239,68,68,0.5)]"></div>
            <span className="text-gray-400 text-sm">High Traffic</span>
          </div>
          <div className="flex items-center">
            <div className="w-3 h-3 bg-yellow-500 rounded-full mr-2 shadow-[0_0_10px_rgba(234,179,8,0.5)]"></div>
            <span className="text-gray-400 text-sm">Medium Traffic</span>
          </div>
          <div className="flex items-center">
            <div className="w-3 h-3 bg-green-500 rounded-full mr-2 shadow-[0_0_10px_rgba(34,197,94,0.5)]"></div>
            <span className="text-gray-400 text-sm">Low Traffic</span>
          </div>
          <div className="flex items-center">
            <div className="w-3 h-3 bg-red-500 rounded-full mr-2 shadow-[0_0_10px_rgba(239,68,68,0.5)]"></div>
            <span className="text-gray-400 text-sm">High Risk</span>
          </div>
        </div>

        {/* Real-time Status */}
        <div className="flex items-center">
          <Tag className="bg-green-500 border-green-500 text-white shadow-[0_0_10px_rgba(34,197,94,0.5)]">
            Live Data
          </Tag>
          <div className="text-gray-500 text-xs ml-3">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>

      {/* Map Container */}
      <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(168,85,247,0.5)]">
        <div className="w-full h-[500px] rounded-lg overflow-hidden border border-purple-500">
          <MapContainer
            center={mapCenter}
            zoom={12}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            />
            
            {/* Traffic Heatmap */}
            {showHeatmap && displayHeatmapData.map((point, index) => (
              <CircleMarker
                key={`heatmap-${index}`}
                center={[point.lat, point.lng]}
                radius={20 + point.weight * 30}
                fillColor={getHeatmapColor(point.weight)}
                color={getHeatmapColor(point.weight)}
                weight={1}
                opacity={0.6}
                fillOpacity={0.4}
              >
                <Popup>
                  <div className="text-gray-300">
                    <strong className="text-cyan-400">Traffic Density</strong><br />
                    <span className="text-gray-400">Density: </span>
                    <span className="text-cyan-400 font-bold">{(point.weight * 100).toFixed(1)}%</span><br />
                    <span className="text-gray-400">Vehicle Count: </span>
                    <span className="text-purple-400 font-bold">{point.vehicle_count || 'N/A'}</span><br />
                    <span className="text-gray-400">Avg Speed: </span>
                    <span className="text-green-400 font-bold">{point.average_speed?.toFixed(1) || 'N/A'} km/h</span>
                  </div>
                </Popup>
              </CircleMarker>
            ))}
            
            {/* Violation Hotspots */}
            {showViolations && displayViolationHotspots.map((hotspot, index) => (
              <Marker
                key={`hotspot-${index}`}
                position={[hotspot.latitude, hotspot.longitude]}
                icon={L.divIcon({
                  className: 'custom-marker',
                  html: `<div style="background-color: ${getRiskColor(hotspot.risk_score)}; 
                         width: 24px; height: 24px; border-radius: 50%; 
                         border: 3px solid white; box-shadow: 0 0 15px rgba(${hotspot.risk_score > 0.8 ? '239,68,68' : hotspot.risk_score > 0.6 ? '245,158,11' : '34,197,94'}, 0.8);"></div>`,
                  iconSize: [24, 24],
                  iconAnchor: [12, 12],
                })}
              >
                <Popup>
                  <div className="text-gray-300">
                    <strong className="text-red-400">Violation Hotspot: {hotspot.name}</strong><br />
                    <span className="text-gray-400">Risk Score: </span>
                    <span className="text-red-400 font-bold">{(hotspot.risk_score * 100).toFixed(1)}%</span><br />
                    <span className="text-gray-400">Violation Probability: </span>
                    <span className="text-orange-400 font-bold">{(hotspot.violation_probability * 100).toFixed(1)}%</span><br />
                    <span className="text-gray-400">Traffic Density: </span>
                    <span className="text-yellow-400 font-bold">{(hotspot.traffic_density * 100).toFixed(1)}%</span><br />
                    <span className="text-gray-400">Congestion Level: </span>
                    <span className="text-cyan-400 font-bold">{hotspot.congestion_level}</span>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
      </div>

      {/* Map Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Active Heatmaps</div>
          <div className="text-cyan-400 text-2xl font-bold neon-number">{displayHeatmapData.length}</div>
          <div className="text-green-400 text-xs mt-2">Real-time data</div>
        </div>
        <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(168,85,247,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Violation Hotspots</div>
          <div className="text-purple-400 text-2xl font-bold neon-number-purple">{displayViolationHotspots.length}</div>
          <div className="text-yellow-400 text-xs mt-2">Monitored areas</div>
        </div>
        <div className="bg-[#0f172a] border border-green-500 rounded-xl p-6 shadow-[0_0_15px_rgba(34,197,94,0.4)]">
          <div className="text-gray-400 text-sm mb-2">Avg Traffic Density</div>
          <div className="text-green-400 text-2xl font-bold">67%</div>
          <div className="text-orange-400 text-xs mt-2">Moderate flow</div>
        </div>
        <div className="bg-[#0f172a] border border-yellow-500 rounded-xl p-6 shadow-[0_0_15px_rgba(234,179,8,0.4)]">
          <div className="text-gray-400 text-sm mb-2">High Risk Zones</div>
          <div className="text-yellow-400 text-2xl font-bold neon-number-yellow">3</div>
          <div className="text-red-400 text-xs mt-2">Requires attention</div>
        </div>
      </div>
    </div>
  );
};

export default TrafficMap;
