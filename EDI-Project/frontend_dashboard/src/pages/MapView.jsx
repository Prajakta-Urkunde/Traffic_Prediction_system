import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Slider,
  Button,
  Switch,
  FormControlLabel,
  Grid,
  Chip,
  CircularProgress,
  Alert,
  Tooltip,
} from '@mui/material';
import {
  Refresh as RefreshIcon,
  Settings as SettingsIcon,
  Traffic as TrafficIcon,
  Warning as WarningIcon,
} from '@mui/icons-material';
import { useQuery } from '@tanstack/react-query';
import L from 'leaflet';
import HeatmapOverlay from 'leaflet-heat';

// API service
import { trafficAPI } from '../services/api';

const MapView = () => {
  const mapRef = useRef(null);
  const heatmapLayerRef = useRef(null);
  const markersRef = useRef([]);
  const [map, setMap] = useState(null);
  const [selectedIntersection, setSelectedIntersection] = useState(null);
  const [heatmapOpacity, setHeatmapOpacity] = useState(0.7);
  const [showIntersections, setShowIntersections] = useState(true);
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(false);
  const [refreshInterval, setRefreshInterval] = useState(30000);
  const [optimizationInProgress, setOptimizationInProgress] = useState({});

  // Fetch heatmap data
  const { data: heatmapData, isLoading: heatmapLoading, error: heatmapError, refetch: refetchHeatmap } = useQuery({
    queryKey: ['heatmap'],
    queryFn: () => trafficAPI.getHeatmapData({
      grid_size: 50,
      color_scheme: 'viridis',
      include_intersections: true,
    }),
    refetchInterval: autoRefresh ? refreshInterval : false,
  });

  // Fetch intersections data
  const { data: intersectionsData, isLoading: intersectionsLoading, refetch: refetchIntersections } = useQuery({
    queryKey: ['intersections'],
    queryFn: () => trafficAPI.getIntersections(),
    refetchInterval: autoRefresh ? refreshInterval : false,
  });

  // Initialize map
  useEffect(() => {
    if (!mapRef.current) return;

    const leafletMap = L.map(mapRef.current).setView([40.7589, -73.9851], 12);
    
    // Add tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(leafletMap);

    setMap(leafletMap);

    return () => {
      leafletMap.remove();
    };
  }, []);

  // Update heatmap when data changes
  useEffect(() => {
    if (!map || !heatmapData) return;

    // Remove existing heatmap layer
    if (heatmapLayerRef.current) {
      map.removeLayer(heatmapLayerRef.current);
      heatmapLayerRef.current = null;
    }

    if (showHeatmap && heatmapData.heatmap_grid) {
      // Create heatmap data
      const heatData = [];
      const { latitude, longitude, risk_values } = heatmapData.heatmap_grid;
      
      for (let i = 0; i < latitude.length; i++) {
        for (let j = 0; j < longitude[i].length; j++) {
          if (risk_values[i][j] > 0.1) { // Only show significant risk values
            heatData.push([
              latitude[i][j],
              longitude[i][j],
              risk_values[i][j] * 100, // Scale for better visualization
            ]);
          }
        }
      }

      // Create heatmap layer
      const heatmap = L.heatLayer(heatData, {
        radius: 25,
        blur: 15,
        maxZoom: 17,
        gradient: {
          0.0: '#0000FF',    // Blue (low risk)
          0.25: '#00FF00',   // Green (low-medium risk)
          0.5: '#FFFF00',    // Yellow (medium risk)
          0.75: '#FFA500',   // Orange (medium-high risk)
          1.0: '#FF0000',    // Red (high risk)
        },
        opacity: heatmapOpacity,
      }).addTo(map);

      heatmapLayerRef.current = heatmap;
    }
  }, [map, heatmapData, showHeatmap, heatmapOpacity]);

  // Update intersection markers
  useEffect(() => {
    if (!map || !intersectionsData) return;

    // Remove existing markers
    markersRef.current.forEach(marker => {
      map.removeLayer(marker);
    });
    markersRef.current = [];

    if (showIntersections) {
      // Add markers for each intersection
      intersectionsData.forEach(intersection => {
        const riskScore = intersection.current_metrics.risk_score;
        const color = getRiskColor(riskScore);
        const radius = 8 + (riskScore * 7); // Size based on risk

        const marker = L.circleMarker(
          [intersection.latitude, intersection.longitude],
          {
            radius,
            fillColor: color,
            color: '#000',
            weight: 2,
            opacity: 0.8,
            fillOpacity: 0.6,
          }
        );

        // Create popup content
        const popupContent = `
          <div style="min-width: 250px; font-family: Arial, sans-serif;">
            <h3 style="margin: 0 0 10px 0; color: #1976d2;">
              ${intersection.name}
            </h3>
            <p style="margin: 5px 0;"><strong>ID:</strong> ${intersection.intersection_id}</p>
            <p style="margin: 5px 0;"><strong>Risk Score:</strong> 
              <span style="color: ${color}; font-weight: bold;">${riskScore.toFixed(3)}</span>
            </p>
            <p style="margin: 5px 0;"><strong>Violation Probability:</strong> ${intersection.current_metrics.violation_probability.toFixed(3)}</p>
            <p style="margin: 5px 0;"><strong>Traffic Density:</strong> ${intersection.current_metrics.traffic_density.toFixed(3)}</p>
            <p style="margin: 5px 0;"><strong>Vehicle Count:</strong> ${intersection.current_metrics.vehicle_count}</p>
            <p style="margin: 5px 0;"><strong>Average Speed:</strong> ${intersection.current_metrics.average_speed.toFixed(1)} km/h</p>
            <p style="margin: 5px 0;"><strong>Congestion Level:</strong> 
              <span style="padding: 2px 8px; border-radius: 12px; background: ${getCongestionColor(intersection.current_metrics.congestion_level)}; color: white; font-size: 12px;">
                ${intersection.current_metrics.congestion_level?.toUpperCase() || 'N/A'}
              </span>
            </p>
            <button 
              onclick="window.optimizeSignal('${intersection.intersection_id}')"
              style="margin-top: 10px; padding: 8px 16px; background: #1976d2; color: white; border: none; border-radius: 4px; cursor: pointer;"
            >
              Optimize Signal
            </button>
          </div>
        `;

        marker.bindPopup(popupContent);
        marker.on('click', () => {
          setSelectedIntersection(intersection);
        });

        marker.addTo(map);
        markersRef.current.push(marker);
      });
    }

    // Fit map to show all markers
    if (markersRef.current.length > 0) {
      const group = L.featureGroup(markersRef.current);
      map.fitBounds(group.getBounds().pad(0.1));
    }
  }, [map, intersectionsData, showIntersections]);

  // Make optimizeSignal available globally
  useEffect(() => {
    window.optimizeSignal = handleOptimizeSignal;
    return () => {
      delete window.optimizeSignal;
    };
  }, []);

  const getRiskColor = (riskScore) => {
    if (riskScore > 0.7) return '#d32f2f';      // Red
    if (riskScore > 0.5) return '#f57c00';      // Orange
    if (riskScore > 0.3) return '#fbc02d';      // Yellow
    return '#388e3c';                              // Green
  };

  const getCongestionColor = (level) => {
    const colors = {
      low: '#388e3c',
      medium: '#fbc02d',
      high: '#f57c00',
      severe: '#d32f2f',
    };
    return colors[level] || '#757575';
  };

  const handleOptimizeSignal = useCallback(async (intersectionId) => {
    setOptimizationInProgress(prev => ({ ...prev, [intersectionId]: true }));
    
    try {
      const result = await trafficAPI.optimizeSignal({
        intersection_id: intersectionId,
        optimization_episodes: 50,
        traffic_scenario: 'normal',
        optimization_target: 'balanced',
      });

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const status = await trafficAPI.getOptimizationStatus(result.optimization_id);
          
          if (status.status === 'completed') {
            clearInterval(pollInterval);
            setOptimizationInProgress(prev => ({ ...prev, [intersectionId]: false }));
            
            // Show success message
            alert(`Signal optimization completed for ${intersectionId}!\n\nRecommendations:\n${status.results.recommendations.join('\n')}`);
            
            // Refresh data
            refetchIntersections();
          } else if (status.status === 'failed') {
            clearInterval(pollInterval);
            setOptimizationInProgress(prev => ({ ...prev, [intersectionId]: false }));
            alert(`Optimization failed: ${status.error_message}`);
          }
        } catch (error) {
          console.error('Error polling optimization status:', error);
        }
      }, 2000);

      // Set timeout to prevent infinite polling
      setTimeout(() => {
        clearInterval(pollInterval);
        setOptimizationInProgress(prev => ({ ...prev, [intersectionId]: false }));
      }, 300000); // 5 minutes timeout

    } catch (error) {
      console.error('Error starting optimization:', error);
      setOptimizationInProgress(prev => ({ ...prev, [intersectionId]: false }));
      alert('Failed to start signal optimization');
    }
  }, []);

  const handleRefresh = () => {
    refetchHeatmap();
    refetchIntersections();
  };

  const handleOpacityChange = (event, newValue) => {
    setHeatmapOpacity(newValue);
  };

  if (heatmapError) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          Error loading heatmap data: {heatmapError.message}
        </Alert>
        <Button onClick={handleRefresh} startIcon={<RefreshIcon />}>
          Retry
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Map Container */}
      <Box sx={{ flex: 1, position: 'relative' }}>
        {(heatmapLoading || intersectionsLoading) && (
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              backgroundColor: 'rgba(255, 255, 255, 0.8)',
              zIndex: 1000,
            }}
          >
            <CircularProgress size={60} />
          </Box>
        )}
        
        <div
          ref={mapRef}
          style={{
            height: '100%',
            width: '100%',
            minHeight: '600px',
          }}
        />
      </Box>

      {/* Control Panel */}
      <Card sx={{ m: 2, minWidth: 300 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <TrafficIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Map Controls
          </Typography>

          {/* Refresh Controls */}
          <Box sx={{ mb: 3 }}>
            <Button
              fullWidth
              variant="outlined"
              startIcon={<RefreshIcon />}
              onClick={handleRefresh}
              sx={{ mb: 1 }}
            >
              Refresh Data
            </Button>
            
            <FormControlLabel
              control={
                <Switch
                  checked={autoRefresh}
                  onChange={(e) => setAutoRefresh(e.target.checked)}
                />
              }
              label="Auto Refresh"
            />
          </Box>

          {/* Display Controls */}
          <Box sx={{ mb: 3 }}>
            <FormControlLabel
              control={
                <Switch
                  checked={showHeatmap}
                  onChange={(e) => setShowHeatmap(e.target.checked)}
                />
              }
              label="Show Heatmap"
            />
            
            <FormControlLabel
              control={
                <Switch
                  checked={showIntersections}
                  onChange={(e) => setShowIntersections(e.target.checked)}
                />
              }
              label="Show Intersections"
            />
          </Box>

          {/* Heatmap Opacity */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="body2" gutterBottom>
              Heatmap Opacity: {heatmapOpacity.toFixed(2)}
            </Typography>
            <Slider
              value={heatmapOpacity}
              onChange={handleOpacityChange}
              min={0.1}
              max={1.0}
              step={0.1}
              marks={[
                { value: 0.1, label: '10%' },
                { value: 0.5, label: '50%' },
                { value: 1.0, label: '100%' },
              ]}
              valueLabelDisplay="auto"
            />
          </Box>

          {/* Selected Intersection Details */}
          {selectedIntersection && (
            <Box sx={{ mt: 2, p: 2, backgroundColor: '#f5f5f5', borderRadius: 1 }}>
              <Typography variant="subtitle2" gutterBottom>
                Selected Intersection
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                <strong>Name:</strong> {selectedIntersection.name}
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                <strong>ID:</strong> {selectedIntersection.intersection_id}
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                <strong>Risk Score:</strong> 
                <Chip
                  size="small"
                  label={selectedIntersection.current_metrics.risk_score.toFixed(3)}
                  color={selectedIntersection.current_metrics.risk_score > 0.7 ? 'error' : 
                         selectedIntersection.current_metrics.risk_score > 0.3 ? 'warning' : 'success'}
                  sx={{ ml: 1 }}
                />
              </Typography>
              <Button
                fullWidth
                variant="contained"
                startIcon={<SettingsIcon />}
                onClick={() => handleOptimizeSignal(selectedIntersection.intersection_id)}
                disabled={optimizationInProgress[selectedIntersection.intersection_id]}
                sx={{ mt: 2 }}
              >
                {optimizationInProgress[selectedIntersection.intersection_id] ? (
                  <>
                    <CircularProgress size={16} sx={{ mr: 1 }} />
                    Optimizing...
                  </>
                ) : (
                  'Optimize Signal'
                )}
              </Button>
            </Box>
          )}

          {/* Legend */}
          <Box sx={{ mt: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Risk Level Legend
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Box sx={{ width: 20, height: 20, backgroundColor: '#388e3c', mr: 1 }} />
                <Typography variant="body2">Low Risk (0.0 - 0.3)</Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Box sx={{ width: 20, height: 20, backgroundColor: '#fbc02d', mr: 1 }} />
                <Typography variant="body2">Medium Risk (0.3 - 0.5)</Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Box sx={{ width: 20, height: 20, backgroundColor: '#f57c00', mr: 1 }} />
                <Typography variant="body2">High Risk (0.5 - 0.7)</Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Box sx={{ width: 20, height: 20, backgroundColor: '#d32f2f', mr: 1 }} />
                <Typography variant="body2">Very High Risk (0.7 - 1.0)</Typography>
              </Box>
            </Box>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
};

export default MapView;
