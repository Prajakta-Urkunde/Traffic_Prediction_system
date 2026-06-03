"""
Frontend Integration for Violation Risk Heatmap

This module provides frontend-ready components and utilities for displaying
violation risk heatmaps in web applications.
"""

import json
import os
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import base64
from dataclasses import dataclass

from risk_heatmap import ViolationRiskHeatmapGenerator, IntersectionData


@dataclass
class FrontendConfig:
    """Configuration for frontend integration"""
    map_provider: str = 'openstreetmap'  # openstreetmap, mapbox, google
    map_style: str = 'streets'
    initial_zoom: int = 12
    auto_refresh: bool = False
    refresh_interval: int = 300  # seconds
    show_intersections: bool = True
    show_labels: bool = True
    color_scheme: str = 'viridis'
    animation_enabled: bool = True
    clustering_enabled: bool = True


class HeatmapFrontendIntegration:
    """Integration layer for frontend heatmap visualization"""
    
    def __init__(self, 
                 generator: ViolationRiskHeatmapGenerator,
                 config: Optional[FrontendConfig] = None):
        """
        Initialize frontend integration
        
        Args:
            generator: Heatmap generator instance
            config: Frontend configuration
        """
        self.generator = generator
        self.config = config or FrontendConfig()
        
    def generate_frontend_json(self, 
                           output_path: str,
                           include_metadata: bool = True) -> str:
        """
        Generate JSON optimized for frontend consumption
        
        Args:
            output_path: Path to save JSON file
            include_metadata: Whether to include metadata
            
        Returns:
            Path to saved JSON file
        """
        # Generate heatmap data
        heatmap_data = self.generator.generate_heatmap_data()
        
        # Optimize for frontend
        frontend_data = {
            'version': '1.0',
            'generated_at': datetime.now().isoformat(),
            'config': {
                'map_provider': self.config.map_provider,
                'initial_zoom': self.config.initial_zoom,
                'show_intersections': self.config.show_intersections,
                'show_labels': self.config.show_labels,
                'color_scheme': self.config.color_scheme,
                'animation_enabled': self.config.animation_enabled,
                'auto_refresh': self.config.auto_refresh,
                'refresh_interval': self.config.refresh_interval
            },
            'map_bounds': heatmap_data['metadata']['bounds'],
            'heatmap_grid': heatmap_data['heatmap_grid'],
            'intersections': self._optimize_intersections_for_frontend(
                heatmap_data['intersections']
            )
        }
        
        if include_metadata:
            frontend_data['metadata'] = {
                'total_intersections': heatmap_data['metadata']['total_intersections'],
                'risk_statistics': heatmap_data['metadata']['risk_statistics'],
                'grid_size': heatmap_data['metadata']['grid_size']
            }
        
        # Save to file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(frontend_data, f, indent=2)
        
        return output_path
    
    def _optimize_intersections_for_frontend(self, 
                                       intersections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Optimize intersection data for frontend performance"""
        optimized = []
        
        for intersection in intersections:
            # Convert timestamp to string if needed
            if 'timestamp' in intersection and not isinstance(intersection['timestamp'], str):
                intersection['timestamp'] = str(intersection['timestamp'])
            
            # Round coordinates for precision
            intersection['latitude'] = round(intersection['latitude'], 6)
            intersection['longitude'] = round(intersection['longitude'], 6)
            
            # Round numerical values
            for key in ['violation_probability', 'traffic_density', 'risk_score', 'average_speed']:
                if key in intersection:
                    intersection[key] = round(intersection[key], 3)
            
            optimized.append(intersection)
        
        return optimized
    
    def generate_leaflet_config(self, output_path: str) -> str:
        """
        Generate Leaflet.js configuration for heatmap display
        
        Args:
            output_path: Path to save JavaScript file
            
        Returns:
            Path to saved JavaScript file
        """
        heatmap_data = self.generator.generate_heatmap_data()
        
        # Generate JavaScript configuration
        js_config = f"""
// Leaflet Heatmap Configuration
// Generated: {datetime.now().isoformat()}

const heatmapConfig = {{
    version: '1.0',
    map: {{
        center: [{(heatmap_data['metadata']['bounds']['lat_min'] + heatmap_data['metadata']['bounds']['lat_max']) / 2}, 
                 {(heatmap_data['metadata']['bounds']['lon_min'] + heatmap_data['metadata']['bounds']['lon_max']) / 2}],
        zoom: {self.config.initial_zoom},
        provider: '{self.config.map_provider}',
        style: '{self.config.map_style}'
    }},
    heatmap: {{
        data: {json.dumps(heatmap_data['heatmap_grid'])},
        bounds: {json.dumps(heatmap_data['metadata']['bounds'])},
        options: {{
            radius: {self.generator.config.radius},
            blur: {self.generator.config.blur},
            maxZoom: {self.generator.config.max_zoom},
            max: 1.0,
            gradient: {json.dumps(self.generator.config.gradient)},
            opacity: {self.generator.config.opacity}
        }}
    }},
    intersections: {{
        enabled: {str(self.config.show_intersections).lower()},
        showLabels: {str(self.config.show_labels).lower()},
        data: {json.dumps(self._optimize_intersections_for_frontend(heatmap_data['intersections']))}
    }},
    animation: {{
        enabled: {str(self.config.animation_enabled).lower()},
        autoPlay: true,
        speed: 1000
    }},
    refresh: {{
        enabled: {str(self.config.auto_refresh).lower()},
        interval: {self.config.refresh_interval * 1000}
    }}
}};

// Export for use in frontend
if (typeof module !== 'undefined' && module.exports) {{
    module.exports = heatmapConfig;
}}
"""
        
        # Save JavaScript file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(js_config)
        
        return output_path
    
    def generate_react_component(self, output_path: str) -> str:
        """
        Generate React component for heatmap display
        
        Args:
            output_path: Path to save React component file
            
        Returns:
            Path to saved React component file
        """
        react_component = f"""
import React, {{ useEffect, useRef, useState }} from 'react';
import L from 'leaflet';
import 'leaflet.heat';
import 'leaflet/dist/leaflet.css';

// Heatmap data generated on {datetime.now().isoformat()}
const heatmapData = require('./violation_heatmap.json');

const ViolationRiskHeatmap = () => {{
  const mapRef = useRef(null);
  const [map, setMap] = useState(null);
  const [heatmapLayer, setHeatmapLayer] = useState(null);
  const [intersectionMarkers, setIntersectionMarkers] = useState([]);
  const [selectedIntersection, setSelectedIntersection] = useState(null);

  useEffect(() => {{
    if (!mapRef.current) return;

    // Initialize map
    const leafletMap = L.map(mapRef.current).setView(
      [heatmapData.config.initial_zoom],
      {self.config.initial_zoom}
    );

    // Add tile layer
    L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      attribution: '© OpenStreetMap contributors'
    }}).addTo(leafletMap);

    setMap(leafletMap);

    return () => {{
      leafletMap.remove();
    }};
  }}, []);

  useEffect(() => {{
    if (!map) return;

    // Add heatmap layer
    const heat = L.heatLayer(heatmapData.heatmap_grid.risk_values, {{
      radius: {self.generator.config.radius},
      blur: {self.generator.config.blur},
      maxZoom: {self.generator.config.max_zoom},
      gradient: {json.dumps(self.generator.config.gradient)},
      opacity: {self.generator.config.opacity}
    }}).addTo(map);

    setHeatmapLayer(heat);

    // Add intersection markers
    const markers = [];
    heatmapData.intersections.forEach(intersection => {{
      const marker = L.circleMarker([intersection.latitude, intersection.longitude], {{
        radius: 8,
        fillColor: getRiskColor(intersection.risk_score),
        color: '#000',
        weight: 1,
        opacity: 1,
        fillOpacity: 0.8
      }});

      // Add popup
      const popupContent = `
        <div style="min-width: 200px;">
          <h4>${{intersection.name}}</h4>
          <p><strong>ID:</strong> ${{intersection.intersection_id}}</p>
          <p><strong>Risk Score:</strong> ${{intersection.risk_score.toFixed(3)}}</p>
          <p><strong>Violation Probability:</strong> ${{intersection.violation_probability.toFixed(3)}}</p>
          <p><strong>Traffic Density:</strong> ${{intersection.traffic_density.toFixed(3)}}</p>
          <p><strong>Vehicle Count:</strong> ${{intersection.vehicle_count}}</p>
          <p><strong>Average Speed:</strong> ${{intersection.average_speed.toFixed(1)}} km/h</p>
          <p><strong>Congestion:</strong> ${{intersection.congestion_level}}</p>
        </div>
      `;

      marker.bindPopup(popupContent);
      marker.on('click', () => setSelectedIntersection(intersection));
      
      markers.push(marker);
    }});

    const markerGroup = L.layerGroup(markers).addTo(map);
    setIntersectionMarkers(markers);

    // Fit map to bounds
    if (heatmapData.map_bounds) {{
      const bounds = [
        [heatmapData.map_bounds.lat_min, heatmapData.map_bounds.lon_min],
        [heatmapData.map_bounds.lat_max, heatmapData.map_bounds.lon_max]
      ];
      map.fitBounds(bounds);
    }}

    return () => {{
      if (heatmapLayer) {{
        map.removeLayer(heatmapLayer);
      }}
      markerGroup.clearLayers();
    }};
  }}, [map]);

  const getRiskColor = (riskScore) => {{
    if (riskScore > 0.7) return '#ff0000';      // Red
    if (riskScore > 0.5) return '#ff8800';      // Orange
    if (riskScore > 0.3) return '#ffff00';      // Yellow
    if (riskScore > 0.1) return '#00ff00';      // Green
    return '#0088ff';                              // Blue
  }};

  const refreshHeatmap = async () => {{
    // Fetch updated data
    const response = await fetch('/api/violation-heatmap');
    const newData = await response.json();
    
    // Update heatmap
    if (heatmapLayer) {{
      heatmapLayer.setLatLngs(newData.heatmap_grid.risk_values);
    }}
    
    // Update markers
    // ... update intersection markers
  }};

  return (
    <div className="violation-heatmap-container">
      <div className="map-controls">
        <button onClick={refreshHeatmap}>
          Refresh Data
        </button>
        {selectedIntersection && (
          <div className="intersection-details">
            <h4>Selected Intersection</h4>
            <p><strong>Name:</strong> {{selectedIntersection.name}}</p>
            <p><strong>Risk Score:</strong> {{selectedIntersection.risk_score.toFixed(3)}}</p>
            <p><strong>Violation Probability:</strong> {{selectedIntersection.violation_probability.toFixed(3)}}</p>
          </div>
        )}
      </div>
      
      <div 
        ref={{mapRef}} 
        style={{ height: '600px', width: '100%' }}
        className="violation-heatmap"
      />
      
      <div className="heatmap-legend">
        <h4>Risk Level</h4>
        <div className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#0088ff'}}></span>
          <span>Very Low (0.0 - 0.1)</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#00ff00'}}></span>
          <span>Low (0.1 - 0.3)</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#ffff00'}}></span>
          <span>Medium (0.3 - 0.5)</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#ff8800'}}></span>
          <span>High (0.5 - 0.7)</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#ff0000'}}></span>
          <span>Very High (0.7 - 1.0)</span>
        </div>
      </div>
    </div>
  );
}};

export default ViolationRiskHeatmap;
"""
        
        # Save React component
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(react_component)
        
        return output_path
    
    def generate_vue_component(self, output_path: str) -> str:
        """
        Generate Vue.js component for heatmap display
        
        Args:
            output_path: Path to save Vue component file
            
        Returns:
            Path to saved Vue component file
        """
        vue_component = f"""
<template>
  <div class="violation-heatmap-container">
    <div class="map-controls">
      <button @click="refreshHeatmap" :disabled="loading">
        {{ loading ? 'Refreshing...' : 'Refresh Data' }}
      </button>
      
      <div v-if="selectedIntersection" class="intersection-details">
        <h4>Selected Intersection</h4>
        <p><strong>Name:</strong> {{{{ selectedIntersection.name }}}}</p>
        <p><strong>Risk Score:</strong> {{{{ selectedIntersection.risk_score.toFixed(3) }}}}</p>
        <p><strong>Violation Probability:</strong> {{{{ selectedIntersection.violation_probability.toFixed(3) }}}}</p>
      </div>
    </div>
    
    <div 
      ref="mapContainer" 
      class="violation-heatmap"
      style="height: 600px; width: 100%;"
    ></div>
    
    <div class="heatmap-legend">
      <h4>Risk Level</h4>
      <div class="legend-item" v-for="level in riskLevels" :key="level.label">
        <span 
          class="legend-color" 
          :style="`{{ backgroundColor: level.color }}`"
        ></span>
        <span>{{{{ level.label }}}</span>
      </div>
    </div>
  </div>
</template>

<script>
import L from 'leaflet';
import 'leaflet.heat';
import 'leaflet/dist/leaflet.css';

// Heatmap data generated on {datetime.now().isoformat()}
const heatmapData = require('./violation_heatmap.json');

export default {{
  name: 'ViolationRiskHeatmap',
  data() {{
    return {{
      map: null,
      heatmapLayer: null,
      intersectionMarkers: [],
      selectedIntersection: null,
      loading: false,
      riskLevels: [
        {{ label: 'Very Low (0.0 - 0.1)', color: '#0088ff' }},
        {{ label: 'Low (0.1 - 0.3)', color: '#00ff00' }},
        {{ label: 'Medium (0.3 - 0.5)', color: '#ffff00' }},
        {{ label: 'High (0.5 - 0.7)', color: '#ff8800' }},
        {{ label: 'Very High (0.7 - 1.0)', color: '#ff0000' }}
      ]
    }};
  }},
  
  mounted() {{
    this.initializeMap();
  }},
  
  methods: {{
    initializeMap() {{
      // Initialize map
      this.map = L.map(this.$refs.mapContainer).setView(
        [heatmapData.config.initial_zoom],
        {self.config.initial_zoom}
      );

      // Add tile layer
      L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
        attribution: '© OpenStreetMap contributors'
      }}).addTo(this.map);

      // Add heatmap
      this.addHeatmap();
      
      // Add intersection markers
      this.addIntersectionMarkers();
      
      // Fit map to bounds
      if (heatmapData.map_bounds) {{
        const bounds = [
          [heatmapData.map_bounds.lat_min, heatmapData.map_bounds.lon_min],
          [heatmapData.map_bounds.lat_max, heatmapData.map_bounds.lon_max]
        ];
        this.map.fitBounds(bounds);
      }}
    }},
    
    addHeatmap() {{
      const heat = L.heatLayer(heatmapData.heatmap_grid.risk_values, {{
        radius: {self.generator.config.radius},
        blur: {self.generator.config.blur},
        maxZoom: {self.generator.config.max_zoom},
        gradient: {json.dumps(self.generator.config.gradient)},
        opacity: {self.generator.config.opacity}
      }}).addTo(this.map);
      
      this.heatmapLayer = heat;
    }},
    
    addIntersectionMarkers() {{
      heatmapData.intersections.forEach(intersection => {{
        const marker = L.circleMarker([intersection.latitude, intersection.longitude], {{
          radius: 8,
          fillColor: this.getRiskColor(intersection.risk_score),
          color: '#000',
          weight: 1,
          opacity: 1,
          fillOpacity: 0.8
        }});

        // Add popup
        const popupContent = `
          <div style="min-width: 200px;">
            <h4>${{intersection.name}}</h4>
            <p><strong>ID:</strong> ${{intersection.intersection_id}}</p>
            <p><strong>Risk Score:</strong> ${{intersection.risk_score.toFixed(3)}}</p>
            <p><strong>Violation Probability:</strong> ${{intersection.violation_probability.toFixed(3)}}</p>
            <p><strong>Traffic Density:</strong> ${{intersection.traffic_density.toFixed(3)}}</p>
            <p><strong>Vehicle Count:</strong> ${{intersection.vehicle_count}}</p>
            <p><strong>Average Speed:</strong> ${{intersection.average_speed.toFixed(1)}} km/h</p>
            <p><strong>Congestion:</strong> ${{intersection.congestion_level}}</p>
          </div>
        `;

        marker.bindPopup(popupContent);
        marker.on('click', () => {{
          this.selectedIntersection = intersection;
        }});
        
        this.intersectionMarkers.push(marker);
      }});
    }},
    
    getRiskColor(riskScore) {{
      if (riskScore > 0.7) return '#ff0000';      // Red
      if (riskScore > 0.5) return '#ff8800';      // Orange
      if (riskScore > 0.3) return '#ffff00';      // Yellow
      if (riskScore > 0.1) return '#00ff00';      // Green
      return '#0088ff';                              // Blue
    }},
    
    async refreshHeatmap() {{
      this.loading = true;
      
      try {{
        // Fetch updated data
        const response = await fetch('/api/violation-heatmap');
        const newData = await response.json();
        
        // Update heatmap
        if (this.heatmapLayer) {{
          this.heatmapLayer.setLatLngs(newData.heatmap_grid.risk_values);
        }}
        
        // Update intersection markers
        this.updateIntersectionMarkers(newData.intersections);
        
      }} catch (error) {{
        console.error('Error refreshing heatmap:', error);
      }} finally {{
        this.loading = false;
      }}
    }},
    
    updateIntersectionMarkers(newIntersections) {{
      // Clear existing markers
      this.intersectionMarkers.forEach(marker => {{
        this.map.removeLayer(marker);
      }});
      this.intersectionMarkers = [];
      
      // Add new markers
      newIntersections.forEach(intersection => {{
        const marker = L.circleMarker([intersection.latitude, intersection.longitude], {{
          radius: 8,
          fillColor: this.getRiskColor(intersection.risk_score),
          color: '#000',
          weight: 1,
          opacity: 1,
          fillOpacity: 0.8
        }});

        // Add popup
        const popupContent = `
          <div style="min-width: 200px;">
            <h4>${{intersection.name}}</h4>
            <p><strong>ID:</strong> ${{intersection.intersection_id}}</p>
            <p><strong>Risk Score:</strong> ${{intersection.risk_score.toFixed(3)}}</p>
            <p><strong>Violation Probability:</strong> ${{intersection.violation_probability.toFixed(3)}}</p>
          </div>
        `;

        marker.bindPopup(popupContent);
        marker.on('click', () => {{
          this.selectedIntersection = intersection;
        }});
        
        this.intersectionMarkers.push(marker);
      }});
    }}
  }},
  
  beforeDestroy() {{
    if (this.map) {{
      this.map.remove();
    }}
  }}
}};
</script>

<style scoped>
.violation-heatmap-container {{
  position: relative;
}}

.map-controls {{
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 1000;
  background: white;
  padding: 10px;
  border-radius: 5px;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
}}

.intersection-details {{
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #eee;
}}

.heatmap-legend {{
  position: absolute;
  bottom: 20px;
  right: 20px;
  background: white;
  padding: 10px;
  border-radius: 5px;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
}}

.legend-item {{
  display: flex;
  align-items: center;
  margin-bottom: 5px;
}}

.legend-color {{
  width: 20px;
  height: 20px;
  margin-right: 8px;
  border: 1px solid #ccc;
}}
</style>
"""
        
        # Save Vue component
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(vue_component)
        
        return output_path
    
    def generate_api_endpoints(self, output_path: str) -> str:
        """
        Generate API endpoints documentation and examples
        
        Args:
            output_path: Path to save API documentation
            
        Returns:
            Path to saved API documentation
        """
        api_docs = f"""
# Violation Risk Heatmap API Documentation

Generated: {datetime.now().isoformat()}

## Endpoints

### GET /api/violation-heatmap
Get current violation risk heatmap data.

**Response:**
```json
{{
  "version": "1.0",
  "generated_at": "2024-01-15T10:30:00Z",
  "config": {{
    "map_provider": "openstreetmap",
    "initial_zoom": 12,
    "show_intersections": true,
    "color_scheme": "viridis"
  }},
  "map_bounds": {{
    "lat_min": 40.70,
    "lat_max": 40.80,
    "lon_min": -74.00,
    "lon_max": -73.95
  }},
  "heatmap_grid": {{
    "latitude": [[...]],
    "longitude": [[...]],
    "risk_values": [[...]]
  }},
  "intersections": [
    {{
      "intersection_id": "INT_001",
      "name": "Times Square",
      "latitude": 40.7589,
      "longitude": -73.9851,
      "violation_probability": 0.75,
      "risk_score": 0.82,
      "traffic_density": 0.8,
      "vehicle_count": 150,
      "average_speed": 25.0,
      "congestion_level": "high",
      "timestamp": "2024-01-15T10:30:00Z"
    }}
  ]
}}
```

### GET /api/violation-heatmap/:intersection_id
Get detailed information for a specific intersection.

**Parameters:**
- `intersection_id`: ID of the intersection

**Response:**
```json
{{
  "intersection_id": "INT_001",
  "name": "Times Square",
  "latitude": 40.7589,
  "longitude": -73.9851,
  "violation_probability": 0.75,
  "risk_score": 0.82,
  "traffic_density": 0.8,
  "vehicle_count": 150,
  "average_speed": 25.0,
  "congestion_level": "high",
  "timestamp": "2024-01-15T10:30:00Z",
  "historical_data": [
    {{
      "timestamp": "2024-01-15T09:30:00Z",
      "risk_score": 0.78,
      "violation_probability": 0.72
    }}
  ]
}}
```

### GET /api/violation-heatmap/high-risk
Get list of high-risk intersections.

**Parameters:**
- `threshold`: Risk threshold (default: 0.7)
- `limit`: Maximum number of results (default: 50)

**Response:**
```json
{{
  "high_risk_intersections": [
    {{
      "intersection_id": "INT_001",
      "name": "Times Square",
      "latitude": 40.7589,
      "longitude": -73.9851,
      "risk_score": 0.82,
      "violation_probability": 0.75,
      "congestion_level": "high"
    }}
  ],
  "total_count": 5,
  "threshold": 0.7
}}
```

### GET /api/violation-heatmap/clusters
Get clusters of high-risk intersections.

**Parameters:**
- `distance_threshold`: Distance threshold in degrees (default: 0.01)

**Response:**
```json
{{
  "clusters": [
    {{
      "cluster_id": 1,
      "intersections": [
        {{
          "intersection_id": "INT_001",
          "name": "Times Square",
          "latitude": 40.7589,
          "longitude": -73.9851,
          "risk_score": 0.82
        }},
        {{
          "intersection_id": "INT_002",
          "name": "Grand Central",
          "latitude": 40.7614,
          "longitude": -73.9776,
          "risk_score": 0.75
        }}
      ],
      "center_lat": 40.76015,
      "center_lon": -73.98135,
      "avg_risk_score": 0.785,
      "size": 2
    }}
  ],
  "total_clusters": 2
}}
```

## WebSocket Connection

For real-time updates, connect to WebSocket:

```
ws://localhost:8000/ws/violation-heatmap
```

**Message Format:**
```json
{{
  "type": "heatmap_update",
  "timestamp": "2024-01-15T10:30:00Z",
  "data": {{
    "intersections": [...],
    "heatmap_grid": {{...}}
  }}
}}
```

## Error Responses

All endpoints return appropriate HTTP status codes:

- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

Error response format:
```json
{{
  "error": "Invalid intersection ID",
  "message": "The specified intersection ID does not exist",
  "status": 400
}}
```

## Rate Limiting

API endpoints are rate-limited to 100 requests per minute per IP address.

## Authentication

If authentication is enabled, include API key in headers:

```
Authorization: Bearer YOUR_API_KEY
```
"""
        
        # Save API documentation
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(api_docs)
        
        return output_path
    
    def generate_complete_frontend_package(self, output_dir: str) -> Dict[str, str]:
        """
        Generate complete frontend package with all components
        
        Args:
            output_dir: Directory to save all frontend files
            
        Returns:
            Dictionary mapping file types to their paths
        """
        os.makedirs(output_dir, exist_ok=True)
        
        generated_files = {}
        
        # Generate frontend JSON
        json_path = self.generate_frontend_json(
            os.path.join(output_dir, 'violation_heatmap.json')
        )
        generated_files['json'] = json_path
        
        # Generate Leaflet config
        js_path = self.generate_leaflet_config(
            os.path.join(output_dir, 'heatmap-config.js')
        )
        generated_files['javascript'] = js_path
        
        # Generate React component
        react_path = self.generate_react_component(
            os.path.join(output_dir, 'ViolationRiskHeatmap.jsx')
        )
        generated_files['react'] = react_path
        
        # Generate Vue component
        vue_path = self.generate_vue_component(
            os.path.join(output_dir, 'ViolationRiskHeatmap.vue')
        )
        generated_files['vue'] = vue_path
        
        # Generate API documentation
        api_path = self.generate_api_endpoints(
            os.path.join(output_dir, 'API.md')
        )
        generated_files['api_docs'] = api_path
        
        # Generate HTML demo
        html_path = self._generate_html_demo(
            os.path.join(output_dir, 'index.html')
        )
        generated_files['html_demo'] = html_path
        
        return generated_files
    
    def _generate_html_demo(self, output_path: str) -> str:
        """Generate HTML demo page"""
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Violation Risk Heatmap Demo</title>
    
    <!-- Leaflet CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    
    <!-- Leaflet Heat Plugin -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.css" />
    
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
        }}
        
        #map {{
            height: 100vh;
            width: 100%;
        }}
        
        .controls {{
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 1000;
            background: white;
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            min-width: 250px;
        }}
        
        .controls h3 {{
            margin: 0 0 10px 0;
            color: #333;
        }}
        
        .control-group {{
            margin-bottom: 15px;
        }}
        
        .control-group label {{
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }}
        
        .control-group input, .control-group select {{
            width: 100%;
            padding: 5px;
            border: 1px solid #ddd;
            border-radius: 3px;
        }}
        
        .control-group button {{
            width: 100%;
            padding: 8px;
            background: #007cba;
            color: white;
            border: none;
            border-radius: 3px;
            cursor: pointer;
        }}
        
        .control-group button:hover {{
            background: #005a87;
        }}
        
        .legend {{
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }}
        
        .legend h4 {{
            margin: 0 0 10px 0;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            margin-bottom: 5px;
        }}
        
        .legend-color {{
            width: 20px;
            height: 20px;
            margin-right: 8px;
            border: 1px solid #ccc;
        }}
        
        .info-panel {{
            position: absolute;
            top: 10px;
            left: 10px;
            background: white;
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            max-width: 300px;
        }}
        
        .loading {{
            display: none;
            text-align: center;
            padding: 10px;
        }}
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div class="info-panel">
        <h3>Violation Risk Heatmap</h3>
        <div id="stats">
            <p>Loading data...</p>
        </div>
        <div id="loading" class="loading">
            <p>Updating heatmap...</p>
        </div>
    </div>
    
    <div class="controls">
        <h3>Controls</h3>
        
        <div class="control-group">
            <label for="autoRefresh">Auto Refresh</label>
            <input type="checkbox" id="autoRefresh" checked>
        </div>
        
        <div class="control-group">
            <label for="refreshInterval">Refresh Interval (seconds)</label>
            <input type="number" id="refreshInterval" value="300" min="60" max="3600">
        </div>
        
        <div class="control-group">
            <label for="showIntersections">Show Intersections</label>
            <input type="checkbox" id="showIntersections" checked>
        </div>
        
        <div class="control-group">
            <label for="heatmapOpacity">Heatmap Opacity</label>
            <input type="range" id="heatmapOpacity" min="0.1" max="1.0" step="0.1" value="0.7">
        </div>
        
        <div class="control-group">
            <button onclick="refreshHeatmap()">Refresh Now</button>
        </div>
    </div>
    
    <div class="legend">
        <h4>Risk Level</h4>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #0088ff;"></span>
            <span>Very Low (0.0 - 0.1)</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #00ff00;"></span>
            <span>Low (0.1 - 0.3)</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #ffff00;"></span>
            <span>Medium (0.3 - 0.5)</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #ff8800;"></span>
            <span>High (0.5 - 0.7)</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #ff0000;"></span>
            <span>Very High (0.7 - 1.0)</span>
        </div>
    </div>
    
    <!-- Leaflet JS -->
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    
    <!-- Leaflet Heat Plugin -->
    <script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
    
    <script>
        let map;
        let heatmapLayer;
        let intersectionMarkers = [];
        let autoRefreshInterval;
        let heatmapData;
        
        // Initialize map
        function initMap() {{
            map = L.map('map').setView([40.7589, -73.9851], 12);
            
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '© OpenStreetMap contributors'
            }}).addTo(map);
            
            loadHeatmapData();
        }}
        
        // Load heatmap data
        async function loadHeatmapData() {{
            try {{
                const response = await fetch('./violation_heatmap.json');
                heatmapData = await response.json();
                
                displayHeatmap();
                displayStats();
                setupAutoRefresh();
                
            }} catch (error) {{
                console.error('Error loading heatmap data:', error);
                document.getElementById('stats').innerHTML = '<p>Error loading data</p>';
            }}
        }}
        
        // Display heatmap
        function displayHeatmap() {{
            if (!heatmapData) return;
            
            // Remove existing layers
            if (heatmapLayer) {{
                map.removeLayer(heatmapLayer);
            }}
            
            intersectionMarkers.forEach(marker => {{
                map.removeLayer(marker);
            }});
            intersectionMarkers = [];
            
            // Add heatmap layer
            const heatData = [];
            heatmapData.intersections.forEach(intersection => {{
                heatData.push([
                    intersection.latitude,
                    intersection.longitude,
                    intersection.risk_score * 100
                ]);
            }});
            
            heatmapLayer = L.heatLayer(heatData, {{
                radius: 15,
                blur: 10,
                maxZoom: 18,
                gradient: {{
                    0.0: '#0000FF',
                    0.25: '#00FF00',
                    0.5: '#FFFF00',
                    0.75: '#FFA500',
                    1.0: '#FF0000'
                }},
                opacity: 0.7
            }}).addTo(map);
            
            // Add intersection markers
            if (document.getElementById('showIntersections').checked) {{
                addIntersectionMarkers();
            }}
            
            // Fit map to bounds
            if (heatmapData.map_bounds) {{
                const bounds = [
                    [heatmapData.map_bounds.lat_min, heatmapData.map_bounds.lon_min],
                    [heatmapData.map_bounds.lat_max, heatmapData.map_bounds.lon_max]
                ];
                map.fitBounds(bounds);
            }}
        }}
        
        // Add intersection markers
        function addIntersectionMarkers() {{
            if (!heatmapData || !heatmapData.intersections) return;
            
            heatmapData.intersections.forEach(intersection => {{
                const color = getRiskColor(intersection.risk_score);
                
                const marker = L.circleMarker([intersection.latitude, intersection.longitude], {{
                    radius: 8,
                    fillColor: color,
                    color: '#000',
                    weight: 1,
                    opacity: 1,
                    fillOpacity: 0.8
                }});
                
                // Add popup
                const popupContent = `
                    <div style="min-width: 200px;">
                        <h4>${{intersection.name}}</h4>
                        <p><strong>ID:</strong> ${{intersection.intersection_id}}</p>
                        <p><strong>Risk Score:</strong> ${{intersection.risk_score.toFixed(3)}}</p>
                        <p><strong>Violation Probability:</strong> ${{intersection.violation_probability.toFixed(3)}}</p>
                        <p><strong>Traffic Density:</strong> ${{intersection.traffic_density.toFixed(3)}}</p>
                        <p><strong>Vehicle Count:</strong> ${{intersection.vehicle_count}}</p>
                        <p><strong>Average Speed:</strong> ${{intersection.average_speed.toFixed(1)}} km/h</p>
                        <p><strong>Congestion:</strong> ${{intersection.congestion_level}}</p>
                    </div>
                `;
                
                marker.bindPopup(popupContent);
                marker.addTo(map);
                intersectionMarkers.push(marker);
            }});
        }}
        
        // Get risk color
        function getRiskColor(riskScore) {{
            if (riskScore > 0.7) return '#ff0000';
            if (riskScore > 0.5) return '#ff8800';
            if (riskScore > 0.3) return '#ffff00';
            if (riskScore > 0.1) return '#00ff00';
            return '#0088ff';
        }}
        
        // Display statistics
        function displayStats() {{
            if (!heatmapData || !heatmapData.metadata) return;
            
            const stats = heatmapData.metadata.risk_statistics;
            const statsHtml = `
                <p><strong>Total Intersections:</strong> ${{heatmapData.metadata.total_intersections}}</p>
                <p><strong>Average Risk:</strong> ${{stats.mean_risk.toFixed(3)}}</p>
                <p><strong>Max Risk:</strong> ${{stats.max_risk.toFixed(3)}}</p>
                <p><strong>Min Risk:</strong> ${{stats.min_risk.toFixed(3)}}</p>
                <p><strong>High Risk Count:</strong> ${{stats.high_risk_count}}</p>
                <p><strong>Generated:</strong> ${{new Date(heatmapData.generated_at).toLocaleString()}}</p>
            `;
            
            document.getElementById('stats').innerHTML = statsHtml;
        }}
        
        // Setup auto refresh
        function setupAutoRefresh() {{
            const autoRefresh = document.getElementById('autoRefresh');
            const refreshInterval = document.getElementById('refreshInterval');
            
            if (autoRefresh.checked) {{
                const interval = parseInt(refreshInterval.value) * 1000;
                autoRefreshInterval = setInterval(refreshHeatmap, interval);
            }}
        }}
        
        // Refresh heatmap
        async function refreshHeatmap() {{
            const loading = document.getElementById('loading');
            loading.style.display = 'block';
            
            try {{
                await loadHeatmapData();
            }} finally {{
                loading.style.display = 'none';
            }}
        }}
        
        // Event listeners
        document.getElementById('autoRefresh').addEventListener('change', function() {{
            if (autoRefreshInterval) {{
                clearInterval(autoRefreshInterval);
                autoRefreshInterval = null;
            }}
            
            if (this.checked) {{
                setupAutoRefresh();
            }}
        }});
        
        document.getElementById('refreshInterval').addEventListener('change', function() {{
            if (document.getElementById('autoRefresh').checked) {{
                if (autoRefreshInterval) {{
                    clearInterval(autoRefreshInterval);
                }}
                setupAutoRefresh();
            }}
        }});
        
        document.getElementById('showIntersections').addEventListener('change', function() {{
            if (this.checked) {{
                addIntersectionMarkers();
            }} else {{
                intersectionMarkers.forEach(marker => {{
                    map.removeLayer(marker);
                }});
                intersectionMarkers = [];
            }}
        }});
        
        document.getElementById('heatmapOpacity').addEventListener('input', function() {{
            if (heatmapLayer) {{
                heatmapLayer.setOptions({{ opacity: parseFloat(this.value) }});
            }}
        }});
        
        // Initialize on load
        document.addEventListener('DOMContentLoaded', initMap);
    </script>
</body>
</html>
"""
        
        # Save HTML demo
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        return output_path


def main():
    """Demonstration of frontend integration"""
    print("🌐 Frontend Integration Demo")
    print("=" * 50)
    
    # Create sample data
    from risk_heatmap import create_sample_intersection_data
    intersections = create_sample_intersection_data()
    
    # Initialize generator
    from risk_heatmap import HeatmapConfig, ViolationRiskHeatmapGenerator
    
    config = HeatmapConfig(
        grid_size=30,
        interpolation_method='cubic',
        color_scheme='viridis'
    )
    
    generator = ViolationRiskHeatmapGenerator(config)
    generator.add_intersections_from_list(intersections)
    
    # Initialize frontend integration
    frontend_config = FrontendConfig(
        map_provider='openstreetmap',
        initial_zoom=12,
        auto_refresh=True,
        show_intersections=True
    )
    
    frontend = HeatmapFrontendIntegration(generator, frontend_config)
    
    # Generate complete frontend package
    print("📦 Generating complete frontend package...")
    generated_files = frontend.generate_complete_frontend_package('heatmap_generator/frontend_package')
    
    print(f"✅ Frontend package generated successfully!")
    print(f"📁 Generated files:")
    for file_type, file_path in generated_files.items():
        print(f"  - {file_type}: {file_path}")
    
    print(f"\n🌐 Open {generated_files['html_demo']} in your browser to view the demo!")


if __name__ == "__main__":
    main()
