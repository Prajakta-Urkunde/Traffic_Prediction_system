import React, { useState, useEffect } from 'react';
import { Card, Tag, Tooltip, Button } from 'antd';
import { EnvironmentOutlined, ReloadOutlined } from '@ant-design/icons';
import { useQuery } from 'react-query';
import { fetchTrafficData, fetchPredictions } from '../services/api';

const TrafficMap = ({ mode, liveData }) => {
  const [selectedIntersection, setSelectedIntersection] = useState(null);
  
  const { data: trafficData, isLoading: trafficLoading } = useQuery(
    'trafficData',
    () => fetchTrafficData('New York', '24h'),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  const { data: predictions, isLoading: predictionsLoading } = useQuery(
    'predictions',
    () => fetchPredictions(),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000,
    }
  );

  // Combine traffic data with predictions
  const getMapMarkers = () => {
    const markers = [];
    
    // Handle live simulation mode
    if (mode === 'simulation' && liveData) {
      // Create a single marker for the simulation center
      markers.push({
        id: 'simulation-center',
        type: 'simulation',
        intersection: 'SUMO Simulation Center',
        latitude: 40.7580,
        longitude: -73.9855,
        vehicle_count: liveData.vehicle_count,
        average_speed: liveData.average_speed,
        violation_probability: liveData.congestion_level === 'high' ? 0.8 : 
                              liveData.congestion_level === 'medium' ? 0.5 : 0.2,
        riskLevel: liveData.congestion_level,
        hasPrediction: true,
        prediction: {
          predicted_probability: liveData.congestion_level === 'high' ? 0.8 : 
                              liveData.congestion_level === 'medium' ? 0.5 : 0.2,
          congestion_level: liveData.congestion_level,
          waiting_time: liveData.waiting_time
        }
      });
      return markers;
    }
    
    // Add traffic intersection markers
    if (trafficData?.intersections) {
      trafficData.intersections.forEach(intersection => {
        const riskLevel = getRiskLevel(intersection.violation_probability);
        const prediction = predictions?.find(p => 
          Math.abs(p.latitude - intersection.latitude) < 0.01 && 
          Math.abs(p.longitude - intersection.longitude) < 0.01
        );
        
        markers.push({
          id: `traffic-${intersection.id}`,
          type: 'intersection',
          ...intersection,
          riskLevel,
          hasPrediction: !!prediction,
          prediction
        });
      });
    }
    
    // Add standalone prediction markers
    if (predictions) {
      predictions.forEach(prediction => {
        const existingMarker = markers.find(m => 
          Math.abs(m.latitude - prediction.latitude) < 0.01 && 
          Math.abs(m.longitude - prediction.longitude) < 0.01
        );
        
        if (!existingMarker) {
          const riskLevel = getRiskLevel(prediction.predicted_probability);
          markers.push({
            id: `prediction-${prediction.id}`,
            type: 'prediction',
            ...prediction,
            riskLevel
          });
        }
      });
    }
    
    return markers;
  };

  const getRiskLevel = (probability) => {
    if (probability > 0.8) return { level: 'Critical', color: 'red', glow: 'shadow-[0_0_20px_rgba(239,68,68,0.8)]' };
    if (probability > 0.6) return { level: 'High', color: 'orange', glow: 'shadow-[0_0_20px_rgba(245,158,11,0.8)]' };
    if (probability > 0.4) return { level: 'Medium', color: 'yellow', glow: 'shadow-[0_0_20px_rgba(234,179,8,0.8)]' };
    return { level: 'Low', color: 'green', glow: 'shadow-[0_0_20px_rgba(34,197,94,0.8)]' };
  };

  const markers = getMapMarkers() || [];

  if (trafficLoading || predictionsLoading) {
    return (
      <div className="flex items-center justify-center h-[400px]">
        <div className="text-cyan-400">Loading traffic map...</div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-white text-lg font-semibold">Live Traffic Map</h3>
        <div className="flex items-center space-x-2">
          <Tag color="cyan">Live</Tag>
          <span className="text-gray-400 text-sm">
            {markers.length} locations
          </span>
        </div>
      </div>

      {/* Map Container */}
      <div className="relative bg-[#0f172a] border border-cyan-500 rounded-xl p-4 h-[400px] overflow-hidden">
        {/* Mock Map Background */}
        <div className="absolute inset-0 opacity-10">
          <div className="grid grid-cols-8 grid-rows-8 h-full">
            {Array.from({ length: 64 }).map((_, i) => (
              <div key={i} className="border border-cyan-500/20"></div>
            ))}
          </div>
        </div>

        {/* Map Markers */}
        <div className="relative h-full">
          {Array.isArray(markers) && markers.map((marker, index) => (
            <div
              key={marker.id}
              className={`absolute transform -translate-x-1/2 -translate-y-1/2 cursor-pointer transition-all duration-300 hover:scale-110 ${marker.riskLevel.glow}`}
              style={{
                left: `${20 + (index % 4) * 20}%`,
                top: `${20 + Math.floor(index / 4) * 20}%`,
              }}
              onClick={() => setSelectedIntersection(marker)}
            >
              {/* Marker */}
              <div className={`w-4 h-4 rounded-full bg-${marker.riskLevel.color}-500 border-2 border-white`}>
                {marker.hasPrediction && (
                  <div className="absolute -top-1 -right-1 w-2 h-2 bg-purple-500 rounded-full"></div>
                )}
              </div>
              
              {/* Label */}
              <div className="absolute top-5 left-1/2 transform -translate-x-1/2 bg-[#1f2937] px-2 py-1 rounded text-xs text-white whitespace-nowrap">
                {marker.intersection || marker.location}
              </div>
            </div>
          ))}
        </div>

        {/* Legend */}
        <div className="absolute bottom-4 left-4 bg-[#1f2937] border border-cyan-500 rounded-lg p-3">
          <div className="text-xs text-gray-300 mb-2">Risk Levels</div>
          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-red-500 rounded-full"></div>
              <span className="text-xs text-gray-300">Critical</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-orange-500 rounded-full"></div>
              <span className="text-xs text-gray-300">High</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
              <span className="text-xs text-gray-300">Medium</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-green-500 rounded-full"></div>
              <span className="text-xs text-gray-300">Low</span>
            </div>
          </div>
        </div>
      </div>

      {/* Selected Intersection Details */}
      {selectedIntersection && (
        <Card 
          className="mt-4 border-cyan-500 bg-[#0f172a]"
          size="small"
          title={
            <div className="flex justify-between items-center">
              <span className="text-white">
                {selectedIntersection.intersection || selectedIntersection.location}
              </span>
              <Button 
                type="text" 
                size="small" 
                onClick={() => setSelectedIntersection(null)}
                className="text-gray-400 hover:text-white"
              >
                ×
              </Button>
            </div>
          }
        >
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-gray-400 text-xs mb-1">Risk Level</div>
              <Tag color={selectedIntersection.riskLevel.color}>
                {selectedIntersection.riskLevel.level}
              </Tag>
            </div>
            <div>
              <div className="text-gray-400 text-xs mb-1">Vehicles</div>
              <div className="text-white font-semibold">
                {selectedIntersection.vehicle_count || 'N/A'}
              </div>
            </div>
            <div>
              <div className="text-gray-400 text-xs mb-1">Avg Speed</div>
              <div className="text-white font-semibold">
                {selectedIntersection.average_speed || 'N/A'} km/h
              </div>
            </div>
            <div>
              <div className="text-gray-400 text-xs mb-1">Violation Probability</div>
              <div className="text-white font-semibold">
                {((selectedIntersection.violation_probability || selectedIntersection.predicted_probability || 0) * 100).toFixed(1)}%
              </div>
            </div>
          </div>
          
          {selectedIntersection.prediction && (
            <div className="mt-3 pt-3 border-t border-gray-700">
              <div className="text-gray-400 text-xs mb-1">ML Prediction</div>
              <div className="text-cyan-400 text-sm">
                Risk: {selectedIntersection.prediction.risk_level} 
                ({(selectedIntersection.prediction.confidence * 100).toFixed(1)}% confidence)
              </div>
            </div>
          )}
        </Card>
      )}
    </div>
  );
};

export default TrafficMap;
