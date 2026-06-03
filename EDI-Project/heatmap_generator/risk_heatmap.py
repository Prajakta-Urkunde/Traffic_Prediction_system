"""
Violation Risk Heatmap Generator

This module creates comprehensive violation risk heatmaps for traffic intersections,
supporting multiple visualization formats and frontend integration.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime
import geojson
import folium
from folium.plugins import HeatMap, HeatMapWithTime
from scipy.interpolate import griddata
from scipy.spatial.distance import cdist
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class IntersectionData:
    """Data class for intersection information"""
    intersection_id: str
    name: str
    latitude: float
    longitude: float
    violation_probability: float
    traffic_density: float
    vehicle_count: int
    average_speed: float
    congestion_level: str
    timestamp: datetime
    risk_score: float = 0.0
    
    def __post_init__(self):
        if self.risk_score == 0.0:
            # Calculate comprehensive risk score
            self.risk_score = self._calculate_risk_score()
    
    def _calculate_risk_score(self) -> float:
        """Calculate comprehensive risk score"""
        # Weighted combination of factors
        violation_weight = 0.5
        density_weight = 0.3
        speed_weight = 0.2
        
        # Normalize factors
        normalized_violation = min(1.0, self.violation_probability)
        normalized_density = min(1.0, self.traffic_density)
        normalized_speed = max(0.0, (60 - self.average_speed) / 60)  # Lower speed = higher risk
        
        risk_score = (
            normalized_violation * violation_weight +
            normalized_density * density_weight +
            normalized_speed * speed_weight
        )
        
        return min(1.0, risk_score)


@dataclass
class HeatmapConfig:
    """Configuration for heatmap generation"""
    grid_size: int = 50
    interpolation_method: str = 'cubic'
    color_scheme: str = 'viridis'
    opacity: float = 0.7
    radius: int = 15
    blur: int = 10
    max_zoom: int = 18
    min_opacity: float = 0.4
    gradient: Dict[str, str] = None
    
    def __post_init__(self):
        if self.gradient is None:
            self.gradient = {
                '0.0': '#0000FF',    # Blue (low risk)
                '0.25': '#00FF00',   # Green (low-medium risk)
                '0.5': '#FFFF00',    # Yellow (medium risk)
                '0.75': '#FFA500',   # Orange (medium-high risk)
                '1.0': '#FF0000'     # Red (high risk)
            }


class ViolationRiskHeatmapGenerator:
    """
    Generates violation risk heatmaps from intersection data
    """
    
    def __init__(self, config: Optional[HeatmapConfig] = None):
        """
        Initialize heatmap generator
        
        Args:
            config: Heatmap configuration
        """
        self.config = config or HeatmapConfig()
        self.intersections: List[IntersectionData] = []
        self.heatmap_data: Optional[np.ndarray] = None
        self.grid_coordinates: Optional[Tuple[np.ndarray, np.ndarray]] = None
        
        logger.info("Violation risk heatmap generator initialized")
    
    def add_intersection(self, intersection: IntersectionData) -> None:
        """Add intersection data to the generator"""
        self.intersections.append(intersection)
        logger.debug(f"Added intersection: {intersection.intersection_id}")
    
    def add_intersections_from_list(self, intersections: List[IntersectionData]) -> None:
        """Add multiple intersections from a list"""
        self.intersections.extend(intersections)
        logger.info(f"Added {len(intersections)} intersections")
    
    def load_intersections_from_dataframe(self, df: pd.DataFrame) -> None:
        """
        Load intersections from pandas DataFrame
        
        Expected columns:
        - intersection_id, name, latitude, longitude
        - violation_probability, traffic_density, vehicle_count
        - average_speed, congestion_level, timestamp
        """
        required_columns = [
            'intersection_id', 'name', 'latitude', 'longitude',
            'violation_probability', 'traffic_density', 'vehicle_count',
            'average_speed', 'congestion_level', 'timestamp'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        for _, row in df.iterrows():
            intersection = IntersectionData(
                intersection_id=row['intersection_id'],
                name=row['name'],
                latitude=row['latitude'],
                longitude=row['longitude'],
                violation_probability=row['violation_probability'],
                traffic_density=row['traffic_density'],
                vehicle_count=int(row['vehicle_count']),
                average_speed=row['average_speed'],
                congestion_level=row['congestion_level'],
                timestamp=pd.to_datetime(row['timestamp'])
            )
            self.add_intersection(intersection)
        
        logger.info(f"Loaded {len(self.intersections)} intersections from DataFrame")
    
    def generate_heatmap_data(self) -> Dict[str, Any]:
        """
        Generate heatmap data from intersection points
        
        Returns:
            Dictionary containing heatmap data and metadata
        """
        if not self.intersections:
            raise ValueError("No intersection data available")
        
        logger.info("Generating heatmap data...")
        
        # Extract coordinates and risk values
        coordinates = np.array([[int.latitude, int.longitude] for int in self.intersections])
        risk_values = np.array([int.risk_score for int in self.intersections])
        
        # Create grid for interpolation
        lat_min, lat_max = coordinates[:, 0].min(), coordinates[:, 0].max()
        lon_min, lon_max = coordinates[:, 1].min(), coordinates[:, 1].max()
        
        # Add padding to grid
        lat_padding = (lat_max - lat_min) * 0.1
        lon_padding = (lon_max - lon_min) * 0.1
        
        lat_grid = np.linspace(lat_min - lat_padding, lat_max + lat_padding, self.config.grid_size)
        lon_grid = np.linspace(lon_min - lon_padding, lon_max + lon_padding, self.config.grid_size)
        
        self.grid_coordinates = np.meshgrid(lat_grid, lon_grid)
        
        # Interpolate risk values to grid
        grid_points = np.column_stack([self.grid_coordinates[0].ravel(), 
                                     self.grid_coordinates[1].ravel()])
        
        try:
            self.heatmap_data = griddata(
                coordinates, risk_values, grid_points,
                method=self.config.interpolation_method,
                fill_value=0.0
            )
            self.heatmap_data = self.heatmap_data.reshape(self.config.grid_size, self.config.grid_size)
        except Exception as e:
            logger.warning(f"Interpolation failed: {e}. Using nearest neighbor.")
            self.heatmap_data = griddata(
                coordinates, risk_values, grid_points,
                method='nearest',
                fill_value=0.0
            )
            self.heatmap_data = self.heatmap_data.reshape(self.config.grid_size, self.config.grid_size)
        
        # Create result dictionary
        heatmap_result = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_intersections': len(self.intersections),
                'grid_size': self.config.grid_size,
                'interpolation_method': self.config.interpolation_method,
                'bounds': {
                    'lat_min': float(lat_min - lat_padding),
                    'lat_max': float(lat_max + lat_padding),
                    'lon_min': float(lon_min - lon_padding),
                    'lon_max': float(lon_max + lon_padding)
                },
                'risk_statistics': {
                    'min_risk': float(risk_values.min()),
                    'max_risk': float(risk_values.max()),
                    'mean_risk': float(risk_values.mean()),
                    'std_risk': float(risk_values.std())
                }
            },
            'heatmap_grid': {
                'latitude': self.grid_coordinates[0].tolist(),
                'longitude': self.grid_coordinates[1].tolist(),
                'risk_values': self.heatmap_data.tolist()
            },
            'intersections': [asdict(int) for int in self.intersections],
            'config': asdict(self.config)
        }
        
        logger.info("Heatmap data generated successfully")
        return heatmap_result
    
    def export_to_json(self, output_path: str, include_intersections: bool = True) -> str:
        """
        Export heatmap data to JSON for frontend visualization
        
        Args:
            output_path: Path to save JSON file
            include_intersections: Whether to include individual intersection data
            
        Returns:
            Path to saved JSON file
        """
        if self.heatmap_data is None:
            self.generate_heatmap_data()
        
        # Prepare JSON data
        json_data = self.generate_heatmap_data()
        
        # Optionally remove intersection data for smaller file size
        if not include_intersections:
            json_data['intersections'] = []
        
        # Convert datetime objects to strings
        for intersection in json_data['intersections']:
            if 'timestamp' in intersection:
                intersection['timestamp'] = str(intersection['timestamp'])
        
        # Save to file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(json_data, f, indent=2)
        
        logger.info(f"Heatmap data exported to {output_path}")
        return output_path
    
    def create_folium_heatmap(self, 
                            output_path: str,
                            map_center: Optional[Tuple[float, float]] = None,
                            zoom_start: int = 12) -> str:
        """
        Create interactive Folium heatmap
        
        Args:
            output_path: Path to save HTML file
            map_center: Center coordinates for the map
            zoom_start: Initial zoom level
            
        Returns:
            Path to saved HTML file
        """
        if not self.intersections:
            raise ValueError("No intersection data available")
        
        # Determine map center
        if map_center is None:
            latitudes = [int.latitude for int in self.intersections]
            longitudes = [int.longitude for int in self.intersections]
            map_center = (np.mean(latitudes), np.mean(longitudes))
        
        # Create base map
        m = folium.Map(
            location=map_center,
            zoom_start=zoom_start,
            tiles='OpenStreetMap'
        )
        
        # Prepare heat data
        heat_data = []
        for intersection in self.intersections:
            heat_data.append([
                intersection.latitude,
                intersection.longitude,
                intersection.risk_score * 100  # Scale for better visualization
            ])
        
        # Add heatmap layer
        HeatMap(
            heat_data,
            min_opacity=self.config.min_opacity,
            radius=self.config.radius,
            blur=self.config.blur,
            gradient=self.config.gradient,
            overlay=True,
            control=True,
            show=True
        ).add_to(m)
        
        # Add intersection markers
        for intersection in self.intersections:
            # Determine marker color based on risk level
            if intersection.risk_score > 0.7:
                color = 'red'
            elif intersection.risk_score > 0.4:
                color = 'orange'
            else:
                color = 'green'
            
            # Create popup content
            popup_content = f"""
            <b>{intersection.name}</b><br>
            ID: {intersection.intersection_id}<br>
            Risk Score: {intersection.risk_score:.3f}<br>
            Violation Probability: {intersection.violation_probability:.3f}<br>
            Traffic Density: {intersection.traffic_density:.3f}<br>
            Vehicle Count: {intersection.vehicle_count}<br>
            Average Speed: {intersection.average_speed:.1f} km/h<br>
            Congestion: {intersection.congestion_level}
            """
            
            folium.CircleMarker(
                location=[intersection.latitude, intersection.longitude],
                radius=8,
                popup=folium.Popup(popup_content, max_width=300),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7
            ).add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Save map
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        m.save(output_path)
        
        logger.info(f"Folium heatmap saved to {output_path}")
        return output_path
    
    def create_time_series_heatmap(self, 
                                output_path: str,
                                time_series_data: List[List[IntersectionData]],
                                timestamps: List[datetime]) -> str:
        """
        Create time-series heatmap animation
        
        Args:
            output_path: Path to save HTML file
            time_series_data: List of intersection data for each time step
            timestamps: List of timestamps for each time step
            
        Returns:
            Path to saved HTML file
        """
        if not time_series_data or not timestamps:
            raise ValueError("Time series data and timestamps required")
        
        # Determine map center
        all_intersections = [int for step_data in time_series_data for int in step_data]
        latitudes = [int.latitude for int in all_intersections]
        longitudes = [int.longitude for int in all_intersections]
        map_center = (np.mean(latitudes), np.mean(longitudes))
        
        # Create base map
        m = folium.Map(
            location=map_center,
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Prepare time series heat data
        heat_data_with_time = []
        for i, (step_data, timestamp) in enumerate(zip(time_series_data, timestamps)):
            step_heat_data = []
            for intersection in step_data:
                step_heat_data.append([
                    intersection.latitude,
                    intersection.longitude,
                    intersection.risk_score * 100
                ])
            heat_data_with_time.append(step_heat_data)
        
        # Add time-series heatmap
        HeatMapWithTime(
            heat_data_with_time,
            index=[ts.strftime('%Y-%m-%d %H:%M:%S') for ts in timestamps],
            auto_play=True,
            max_opacity=0.8,
            radius=self.config.radius,
            blur=self.config.blur,
            gradient=self.config.gradient
        ).add_to(m)
        
        # Save map
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        m.save(output_path)
        
        logger.info(f"Time-series heatmap saved to {output_path}")
        return output_path
    
    def create_matplotlib_heatmap(self, 
                                output_path: str,
                                figsize: Tuple[int, int] = (12, 8),
                                dpi: int = 300) -> str:
        """
        Create static matplotlib heatmap
        
        Args:
            output_path: Path to save PNG file
            figsize: Figure size
            dpi: Resolution
            
        Returns:
            Path to saved PNG file
        """
        if self.heatmap_data is None:
            self.generate_heatmap_data()
        
        # Create figure
        fig, ax = plt.subplots(figsize=figsize)
        
        # Create heatmap
        im = ax.imshow(
            self.heatmap_data,
            extent=[
                self.grid_coordinates[1].min(),
                self.grid_coordinates[1].max(),
                self.grid_coordinates[0].min(),
                self.grid_coordinates[0].max()
            ],
            origin='lower',
            cmap=self.config.color_scheme,
            alpha=self.config.opacity,
            aspect='auto'
        )
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Violation Risk Score', rotation=270, labelpad=15)
        
        # Plot intersection points
        for intersection in self.intersections:
            ax.scatter(
                intersection.longitude,
                intersection.latitude,
                c='black',
                s=50,
                marker='o',
                edgecolors='white',
                linewidth=1,
                zorder=5
            )
            
            # Add intersection labels
            ax.annotate(
                intersection.name,
                (intersection.longitude, intersection.latitude),
                xytext=(5, 5),
                textcoords='offset points',
                fontsize=8,
                fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7)
            )
        
        # Set labels and title
        ax.set_xlabel('Longitude')
        ax.set_ylabel('Latitude')
        ax.set_title('Traffic Violation Risk Heatmap', fontsize=16, fontweight='bold')
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Save figure
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Matplotlib heatmap saved to {output_path}")
        return output_path
    
    def create_geojson_heatmap(self, output_path: str) -> str:
        """
        Create GeoJSON format for frontend visualization
        
        Args:
            output_path: Path to save GeoJSON file
            
        Returns:
            Path to saved GeoJSON file
        """
        if not self.intersections:
            raise ValueError("No intersection data available")
        
        # Create features for each intersection
        features = []
        for intersection in self.intersections:
            # Create point feature
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [intersection.longitude, intersection.latitude]
                },
                "properties": {
                    "id": intersection.intersection_id,
                    "name": intersection.name,
                    "violation_probability": intersection.violation_probability,
                    "risk_score": intersection.risk_score,
                    "traffic_density": intersection.traffic_density,
                    "vehicle_count": intersection.vehicle_count,
                    "average_speed": intersection.average_speed,
                    "congestion_level": intersection.congestion_level,
                    "timestamp": intersection.timestamp.isoformat(),
                    "risk_category": self._get_risk_category(intersection.risk_score)
                }
            }
            features.append(feature)
        
        # Create GeoJSON object
        geojson_data = {
            "type": "FeatureCollection",
            "features": features,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_features": len(features),
                "risk_statistics": self._calculate_risk_statistics()
            }
        }
        
        # Save GeoJSON
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(geojson_data, f, indent=2)
        
        logger.info(f"GeoJSON heatmap saved to {output_path}")
        return output_path
    
    def _get_risk_category(self, risk_score: float) -> str:
        """Get risk category based on risk score"""
        if risk_score > 0.8:
            return "Very High"
        elif risk_score > 0.6:
            return "High"
        elif risk_score > 0.4:
            return "Medium"
        elif risk_score > 0.2:
            return "Low"
        else:
            return "Very Low"
    
    def _calculate_risk_statistics(self) -> Dict[str, Any]:
        """Calculate risk statistics for all intersections"""
        if not self.intersections:
            return {}
        
        risk_scores = [int.risk_score for int in self.intersections]
        
        return {
            "min_risk": float(min(risk_scores)),
            "max_risk": float(max(risk_scores)),
            "mean_risk": float(np.mean(risk_scores)),
            "median_risk": float(np.median(risk_scores)),
            "std_risk": float(np.std(risk_scores)),
            "high_risk_count": len([r for r in risk_scores if r > 0.7]),
            "medium_risk_count": len([r for r in risk_scores if 0.3 < r <= 0.7]),
            "low_risk_count": len([r for r in risk_scores if r <= 0.3])
        }
    
    def get_high_risk_intersections(self, threshold: float = 0.7) -> List[IntersectionData]:
        """Get intersections with risk score above threshold"""
        return [int for int in self.intersections if int.risk_score >= threshold]
    
    def get_risk_clusters(self, distance_threshold: float = 0.01) -> List[List[IntersectionData]]:
        """
        Identify clusters of high-risk intersections
        
        Args:
            distance_threshold: Distance threshold for clustering (in degrees)
            
        Returns:
            List of clusters (each cluster is a list of intersections)
        """
        high_risk = self.get_high_risk_intersections()
        
        if not high_risk:
            return []
        
        # Extract coordinates
        coordinates = np.array([[int.latitude, int.longitude] for int in high_risk])
        
        # Calculate distance matrix
        distances = cdist(coordinates, coordinates)
        
        # Find clusters using simple distance-based clustering
        clusters = []
        visited = set()
        
        for i, intersection in enumerate(high_risk):
            if i in visited:
                continue
            
            # Find all intersections within threshold distance
            cluster_indices = np.where(distances[i] <= distance_threshold)[0]
            cluster = [high_risk[j] for j in cluster_indices]
            
            # Mark as visited
            visited.update(cluster_indices)
            
            if len(cluster) > 1:
                clusters.append(cluster)
        
        return clusters


# Utility functions for creating sample data
def create_sample_intersection_data() -> List[IntersectionData]:
    """Create sample intersection data for testing"""
    sample_data = [
        IntersectionData(
            intersection_id="INT_001",
            name="Times Square",
            latitude=40.7589,
            longitude=-73.9851,
            violation_probability=0.75,
            traffic_density=0.8,
            vehicle_count=150,
            average_speed=25.0,
            congestion_level="high",
            timestamp=datetime.now()
        ),
        IntersectionData(
            intersection_id="INT_002",
            name="Grand Central",
            latitude=40.7614,
            longitude=-73.9776,
            violation_probability=0.45,
            traffic_density=0.5,
            vehicle_count=90,
            average_speed=35.0,
            congestion_level="medium",
            timestamp=datetime.now()
        ),
        IntersectionData(
            intersection_id="INT_003",
            name="Empire State",
            latitude=40.7505,
            longitude=-73.9934,
            violation_probability=0.25,
            traffic_density=0.3,
            vehicle_count=45,
            average_speed=45.0,
            congestion_level="low",
            timestamp=datetime.now()
        ),
        IntersectionData(
            intersection_id="INT_004",
            name="Central Park",
            latitude=40.7831,
            longitude=-73.9712,
            violation_probability=0.15,
            traffic_density=0.2,
            vehicle_count=30,
            average_speed=50.0,
            congestion_level="low",
            timestamp=datetime.now()
        ),
        IntersectionData(
            intersection_id="INT_005",
            name="Union Square",
            latitude=40.7359,
            longitude=-73.9911,
            violation_probability=0.55,
            traffic_density=0.6,
            vehicle_count=110,
            average_speed=30.0,
            congestion_level="medium",
            timestamp=datetime.now()
        )
    ]
    
    return sample_data


def main():
    """Demonstration of heatmap generation"""
    print("🗺️  Violation Risk Heatmap Generator Demo")
    print("=" * 50)
    
    # Create sample data
    intersections = create_sample_intersection_data()
    
    # Initialize generator
    config = HeatmapConfig(
        grid_size=30,
        interpolation_method='cubic',
        color_scheme='viridis',
        opacity=0.7
    )
    
    generator = ViolationRiskHeatmapGenerator(config)
    generator.add_intersections_from_list(intersections)
    
    print(f"📊 Loaded {len(intersections)} intersections")
    
    # Generate heatmap data
    print("🔥 Generating heatmap data...")
    heatmap_data = generator.generate_heatmap_data()
    
    # Export to JSON
    print("📄 Exporting to JSON...")
    json_path = generator.export_to_json('heatmap_generator/output/violation_heatmap.json')
    
    # Create Folium heatmap
    print("🗺️  Creating interactive map...")
    folium_path = generator.create_folium_heatmap('heatmap_generator/output/interactive_heatmap.html')
    
    # Create matplotlib heatmap
    print("📈 Creating static heatmap...")
    matplotlib_path = generator.create_matplotlib_heatmap('heatmap_generator/output/static_heatmap.png')
    
    # Create GeoJSON
    print("🌐 Creating GeoJSON...")
    geojson_path = generator.create_geojson_heatmap('heatmap_generator/output/violation_heatmap.geojson')
    
    # Analyze high-risk areas
    print("🔍 Analyzing high-risk areas...")
    high_risk = generator.get_high_risk_intersections(threshold=0.5)
    clusters = generator.get_risk_clusters()
    
    print(f"  High-risk intersections: {len(high_risk)}")
    for intersection in high_risk:
        print(f"    - {intersection.name}: {intersection.risk_score:.3f}")
    
    print(f"  Risk clusters: {len(clusters)}")
    for i, cluster in enumerate(clusters):
        print(f"    Cluster {i+1}: {len(cluster)} intersections")
    
    # Display statistics
    stats = heatmap_data['metadata']['risk_statistics']
    print(f"\n📊 Risk Statistics:")
    print(f"  Min Risk: {stats['min_risk']:.3f}")
    print(f"  Max Risk: {stats['max_risk']:.3f}")
    print(f"  Mean Risk: {stats['mean_risk']:.3f}")
    print(f"  Std Risk: {stats['std_risk']:.3f}")
    
    print(f"\n✅ Heatmap generation completed!")
    print(f"📁 Generated files:")
    print(f"  - {json_path}")
    print(f"  - {folium_path}")
    print(f"  - {matplotlib_path}")
    print(f"  - {geojson_path}")


if __name__ == "__main__":
    main()
