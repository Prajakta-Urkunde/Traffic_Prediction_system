import pandas as pd
import numpy as np
import geopandas as gpd
from shapely.geometry import Point, LineString
import networkx as nx
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import asyncio
from concurrent.futures import ThreadPoolExecutor
import requests
import json

from app.database.models import TrafficData, TrafficViolation, RoadNetwork
from app.schemas.traffic import TrafficData as TrafficDataSchema


class TrafficDataProcessor:
    """Process and analyze traffic data"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.road_network = nx.Graph()
        self.weather_api_key = None
        
    def process_real_time_data(self, raw_data: List[Dict[str, Any]]) -> List[TrafficDataSchema]:
        """Process real-time traffic data from sensors"""
        processed_data = []
        
        for data_point in raw_data:
            try:
                # Validate and clean data
                cleaned_data = self._clean_traffic_data(data_point)
                
                # Enrich with additional features
                enriched_data = self._enrich_traffic_data(cleaned_data)
                
                # Convert to schema
                traffic_data = TrafficDataSchema(**enriched_data)
                processed_data.append(traffic_data)
                
            except Exception as e:
                self.logger.error(f"Error processing data point: {e}")
                continue
        
        return processed_data
    
    def _clean_traffic_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate traffic data"""
        cleaned = data.copy()
        
        # Handle missing values
        if 'vehicle_count' not in cleaned or cleaned['vehicle_count'] is None:
            cleaned['vehicle_count'] = 0
        
        if 'average_speed' not in cleaned or cleaned['average_speed'] is None:
            cleaned['average_speed'] = 0.0
        
        if 'traffic_density' not in cleaned or cleaned['traffic_density'] is None:
            cleaned['traffic_density'] = 0.0
        
        # Validate ranges
        cleaned['vehicle_count'] = max(0, min(1000, cleaned['vehicle_count']))
        cleaned['average_speed'] = max(0, min(200, cleaned['average_speed']))
        cleaned['traffic_density'] = max(0, min(1, cleaned['traffic_density']))
        
        # Ensure timestamp
        if 'timestamp' not in cleaned:
            cleaned['timestamp'] = datetime.now()
        elif isinstance(cleaned['timestamp'], str):
            cleaned['timestamp'] = datetime.fromisoformat(cleaned['timestamp'])
        
        return cleaned
    
    def _enrich_traffic_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich traffic data with additional features"""
        enriched = data.copy()
        
        # Add time-based features
        timestamp = enriched['timestamp']
        enriched['hour'] = timestamp.hour
        enriched['day_of_week'] = timestamp.weekday()
        enriched['is_weekend'] = timestamp.weekday() >= 5
        enriched['is_rush_hour'] = self._is_rush_hour(timestamp.hour)
        
        # Add weather data if available
        if self.weather_api_key:
            weather_data = self._get_weather_data(
                enriched['latitude'], 
                enriched['longitude']
            )
            enriched.update(weather_data)
        
        # Add road network information
        road_info = self._get_road_network_info(
            enriched['latitude'], 
            enriched['longitude']
        )
        enriched.update(road_info)
        
        # Calculate derived metrics
        enriched['congestion_level'] = self._calculate_congestion_level(
            enriched['traffic_density'], 
            enriched['average_speed']
        )
        
        return enriched
    
    def _is_rush_hour(self, hour: int) -> bool:
        """Check if given hour is rush hour"""
        morning_rush = 7 <= hour <= 9
        evening_rush = 17 <= hour <= 19
        return morning_rush or evening_rush
    
    def _get_weather_data(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get weather data for location"""
        try:
            # This is a placeholder - implement actual weather API call
            return {
                'weather_condition': 'clear',
                'temperature': 20.0,
                'humidity': 60.0,
                'visibility': 10.0
            }
        except Exception as e:
            self.logger.error(f"Error getting weather data: {e}")
            return {'weather_condition': 'unknown'}
    
    def _get_road_network_info(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get road network information for location"""
        try:
            # This is a placeholder - implement actual road network query
            return {
                'road_type': 'urban',
                'speed_limit': 50,
                'lanes': 2,
                'road_name': 'Main Street'
            }
        except Exception as e:
            self.logger.error(f"Error getting road network info: {e}")
            return {'road_type': 'unknown'}
    
    def _calculate_congestion_level(self, density: float, speed: float) -> str:
        """Calculate congestion level based on density and speed"""
        if density < 0.3 and speed > 40:
            return "low"
        elif density < 0.6 and speed > 20:
            return "medium"
        else:
            return "high"
    
    def aggregate_traffic_data(self, data: List[TrafficDataSchema], 
                            time_window: str = "1h") -> Dict[str, Any]:
        """Aggregate traffic data over time window"""
        if not data:
            return {}
        
        df = pd.DataFrame([data.dict() for data in data])
        
        # Convert timestamp to datetime if needed
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Group by time window
        if time_window == "1h":
            df['time_group'] = df['timestamp'].dt.floor('H')
        elif time_window == "15m":
            df['time_group'] = df['timestamp'].dt.floor('15min')
        else:
            df['time_group'] = df['timestamp'].dt.floor('H')
        
        # Aggregate metrics
        aggregated = df.groupby('time_group').agg({
            'vehicle_count': ['mean', 'max', 'min'],
            'average_speed': ['mean', 'max', 'min'],
            'traffic_density': ['mean', 'max'],
            'location': 'count'
        }).round(2)
        
        # Flatten column names
        aggregated.columns = ['_'.join(col).strip() for col in aggregated.columns]
        
        return aggregated.to_dict('index')
    
    def detect_traffic_anomalies(self, data: List[TrafficDataSchema]) -> List[Dict[str, Any]]:
        """Detect anomalies in traffic data"""
        anomalies = []
        
        if len(data) < 10:
            return anomalies
        
        df = pd.DataFrame([data.dict() for data in data])
        
        # Calculate statistical thresholds
        speed_mean = df['average_speed'].mean()
        speed_std = df['average_speed'].std()
        density_mean = df['traffic_density'].mean()
        density_std = df['traffic_density'].std()
        
        # Detect anomalies
        for idx, row in df.iterrows():
            anomaly_score = 0
            reasons = []
            
            # Speed anomaly
            if abs(row['average_speed'] - speed_mean) > 2 * speed_std:
                anomaly_score += 1
                reasons.append("abnormal_speed")
            
            # Density anomaly
            if abs(row['traffic_density'] - density_mean) > 2 * density_std:
                anomaly_score += 1
                reasons.append("abnormal_density")
            
            # Zero speed with high density (possible jam)
            if row['average_speed'] < 5 and row['traffic_density'] > 0.7:
                anomaly_score += 2
                reasons.append("traffic_jam")
            
            if anomaly_score >= 2:
                anomalies.append({
                    'timestamp': row['timestamp'],
                    'location': row['location'],
                    'latitude': row['latitude'],
                    'longitude': row['longitude'],
                    'anomaly_score': anomaly_score,
                    'reasons': reasons,
                    'data': row.to_dict()
                })
        
        return anomalies
    
    def create_traffic_heatmap_data(self, data: List[TrafficDataSchema], 
                                  grid_size: float = 0.01) -> List[Dict[str, Any]]:
        """Create heatmap data from traffic data"""
        if not data:
            return []
        
        df = pd.DataFrame([data.dict() for data in data])
        
        # Create grid
        lat_min, lat_max = df['latitude'].min(), df['latitude'].max()
        lon_min, lon_max = df['longitude'].min(), df['longitude'].max()
        
        lat_bins = np.arange(lat_min, lat_max + grid_size, grid_size)
        lon_bins = np.arange(lon_min, lon_max + grid_size, grid_size)
        
        # Assign data points to grid cells
        df['lat_bin'] = pd.cut(df['latitude'], lat_bins, include_lowest=True)
        df['lon_bin'] = pd.cut(df['longitude'], lon_bins, include_lowest=True)
        
        # Aggregate by grid cells
        heatmap_data = df.groupby(['lat_bin', 'lon_bin']).agg({
            'vehicle_count': 'mean',
            'traffic_density': 'mean',
            'average_speed': 'mean',
            'latitude': 'mean',
            'longitude': 'mean'
        }).reset_index()
        
        # Convert to list of dictionaries
        heatmap_points = []
        for _, row in heatmap_data.iterrows():
            heatmap_points.append({
                'lat': row['latitude'],
                'lng': row['longitude'],
                'weight': row['traffic_density'],
                'vehicle_count': row['vehicle_count'],
                'average_speed': row['average_speed']
            })
        
        return heatmap_points


class ViolationDataProcessor:
    """Process and analyze traffic violation data"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_violation_data(self, raw_violations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process raw violation data"""
        processed = []
        
        for violation in raw_violations:
            try:
                # Clean and validate
                cleaned = self._clean_violation_data(violation)
                
                # Enrich with additional features
                enriched = self._enrich_violation_data(cleaned)
                
                processed.append(enriched)
                
            except Exception as e:
                self.logger.error(f"Error processing violation: {e}")
                continue
        
        return processed
    
    def _clean_violation_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate violation data"""
        cleaned = data.copy()
        
        # Validate confidence score
        if 'confidence_score' in cleaned:
            cleaned['confidence_score'] = max(0, min(1, cleaned['confidence_score']))
        
        # Ensure timestamp
        if 'timestamp' not in cleaned:
            cleaned['timestamp'] = datetime.now()
        elif isinstance(cleaned['timestamp'], str):
            cleaned['timestamp'] = datetime.fromisoformat(cleaned['timestamp'])
        
        return cleaned
    
    def _enrich_violation_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich violation data with additional features"""
        enriched = data.copy()
        
        # Add time-based features
        timestamp = enriched['timestamp']
        enriched['hour'] = timestamp.hour
        enriched['day_of_week'] = timestamp.weekday()
        enriched['is_weekend'] = timestamp.weekday() >= 5
        enriched['is_night'] = timestamp.hour < 6 or timestamp.hour > 22
        
        return enriched
    
    def identify_violation_hotspots(self, violations: List[Dict[str, Any]], 
                                  radius: float = 0.005) -> List[Dict[str, Any]]:
        """Identify violation hotspots using spatial clustering"""
        if len(violations) < 5:
            return []
        
        df = pd.DataFrame(violations)
        
        # Simple grid-based clustering
        df['lat_grid'] = (df['latitude'] / radius).round() * radius
        df['lon_grid'] = (df['longitude'] / radius).round() * radius
        
        # Count violations per grid cell
        hotspots = df.groupby(['lat_grid', 'lon_grid']).agg({
            'latitude': 'mean',
            'longitude': 'mean',
            'violation_type': lambda x: list(x),
            'confidence_score': 'mean',
            'timestamp': 'count'
        }).reset_index()
        
        # Filter for high-violation areas
        hotspots = hotspots[hotspots['timestamp'] >= 3]  # At least 3 violations
        
        # Calculate hotspot metrics
        hotspot_list = []
        for _, row in hotspots.iterrows():
            hotspot_list.append({
                'latitude': row['latitude'],
                'longitude': row['longitude'],
                'violation_count': row['timestamp'],
                'common_violation_types': list(set(row['violation_type'])),
                'average_confidence': row['confidence_score'],
                'risk_score': min(1.0, row['timestamp'] / 10.0)
            })
        
        # Sort by risk score
        hotspot_list.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return hotspot_list[:20]  # Return top 20 hotspots
