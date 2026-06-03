import networkx as nx
import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import nearest_points
import osmnx as ox
import pickle
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import json

from app.database.models import RoadNetwork


class RoadNetworkModeler:
    """Graph-based road network modeling and analysis"""
    
    def __init__(self, cache_path: str = "./cache"):
        self.logger = logging.getLogger(__name__)
        self.cache_path = cache_path
        self.road_graph = None
        self.intersections = []
        self.roads = []
        
    def build_road_network(self, city: str, network_type: str = "drive") -> nx.MultiDiGraph:
        """Build road network graph using OSMnx"""
        try:
            self.logger.info(f"Building road network for {city}")
            
            # Download road network from OpenStreetMap
            G = ox.graph_from_place(city, network_type=network_type)
            
            # Add edge attributes for traffic analysis
            G = self._enhance_graph_attributes(G)
            
            # Store the graph
            self.road_graph = G
            
            # Cache the graph
            self._cache_graph(G, f"{city}_{network_type}")
            
            self.logger.info(f"Road network built with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
            
            return G
            
        except Exception as e:
            self.logger.error(f"Error building road network: {e}")
            raise
    
    def _enhance_graph_attributes(self, G: nx.MultiDiGraph) -> nx.MultiDiGraph:
        """Enhance graph with additional attributes for traffic analysis"""
        # Calculate edge lengths if not present
        for u, v, data in G.edges(data=True):
            if 'length' not in data:
                # Calculate length from node coordinates
                u_node = G.nodes[u]
                v_node = G.nodes[v]
                data['length'] = self._calculate_distance(
                    u_node['y'], u_node['x'], 
                    v_node['y'], v_node['x']
                )
            
            # Add traffic capacity based on road type
            data['capacity'] = self._estimate_road_capacity(data)
            
            # Add free flow travel time
            if 'maxspeed' in data:
                speed = self._parse_speed(data['maxspeed'])
                data['free_flow_time'] = data['length'] / (speed * 1000 / 3600)  # Convert to hours
            else:
                data['free_flow_time'] = data['length'] / 50  # Default 50 km/h
        
        # Add node attributes
        for node, data in G.nodes(data=True):
            data['traffic_volume'] = 0
            data['congestion_level'] = 0.0
            data['intersection_type'] = self._classify_intersection(G, node)
        
        return G
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in meters"""
        from math import radians, cos, sin, asin, sqrt
        
        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371000  # Earth radius in meters
        
        return c * r
    
    def _estimate_road_capacity(self, edge_data: Dict[str, Any]) -> int:
        """Estimate road capacity based on road attributes"""
        highway_type = edge_data.get('highway', 'unclassified')
        lanes = edge_data.get('lanes', 1)
        
        if isinstance(lanes, list):
            lanes = len(lanes)
        elif isinstance(lanes, str):
            lanes = int(lanes) if lanes.isdigit() else 1
        
        # Capacity per lane (vehicles per hour)
        capacity_per_lane = {
            'motorway': 2000,
            'trunk': 1800,
            'primary': 1600,
            'secondary': 1400,
            'tertiary': 1200,
            'residential': 800,
            'service': 500
        }
        
        base_capacity = capacity_per_lane.get(highway_type, 1000)
        return int(base_capacity * lanes)
    
    def _parse_speed(self, speed_data) -> float:
        """Parse speed data from OSM"""
        if isinstance(speed_data, str):
            try:
                return float(speed_data.split()[0])
            except:
                return 50.0
        elif isinstance(speed_data, list):
            try:
                return float(speed_data[0])
            except:
                return 50.0
        elif isinstance(speed_data, (int, float)):
            return float(speed_data)
        else:
            return 50.0
    
    def _classify_intersection(self, G: nx.MultiDiGraph, node: int) -> str:
        """Classify intersection type based on connectivity"""
        degree = G.degree(node)
        
        if degree == 1:
            return "dead_end"
        elif degree == 2:
            return "through_road"
        elif degree == 3:
            return "t_intersection"
        elif degree == 4:
            return "cross_intersection"
        else:
            return "complex_intersection"
    
    def find_shortest_path(self, origin: Tuple[float, float], 
                          destination: Tuple[float, float],
                          weight: str = 'length') -> Optional[List[int]]:
        """Find shortest path between two points"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded")
        
        try:
            # Find nearest nodes to origin and destination
            origin_node = ox.nearest_nodes(self.road_graph, origin[1], origin[0])
            dest_node = ox.nearest_nodes(self.road_graph, destination[1], destination[0])
            
            # Find shortest path
            path = nx.shortest_path(
                self.road_graph, 
                origin_node, 
                dest_node, 
                weight=weight
            )
            
            return path
            
        except nx.NetworkXNoPath:
            self.logger.warning("No path found between origin and destination")
            return None
        except Exception as e:
            self.logger.error(f"Error finding shortest path: {e}")
            return None
    
    def calculate_traffic_flow(self, traffic_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate traffic flow on road network"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded")
        
        # Reset traffic volumes
        for node in self.road_graph.nodes():
            self.road_graph.nodes[node]['traffic_volume'] = 0
            self.road_graph.nodes[node]['congestion_level'] = 0.0
        
        # Process traffic data
        for data_point in traffic_data:
            try:
                # Find nearest node
                lat, lon = data_point['latitude'], data_point['longitude']
                nearest_node = ox.nearest_nodes(self.road_graph, lon, lat)
                
                # Update node traffic volume
                self.road_graph.nodes[nearest_node]['traffic_volume'] += data_point.get('vehicle_count', 0)
                
            except Exception as e:
                self.logger.error(f"Error processing traffic data point: {e}")
                continue
        
        # Calculate congestion levels
        max_volume = max([self.road_graph.nodes[n]['traffic_volume'] for n in self.road_graph.nodes()])
        
        for node in self.road_graph.nodes():
            volume = self.road_graph.nodes[node]['traffic_volume']
            if max_volume > 0:
                self.road_graph.nodes[node]['congestion_level'] = volume / max_volume
        
        # Calculate network metrics
        metrics = self._calculate_network_metrics()
        
        return metrics
    
    def _calculate_network_metrics(self) -> Dict[str, Any]:
        """Calculate network-wide traffic metrics"""
        total_nodes = self.road_graph.number_of_nodes()
        total_edges = self.road_graph.number_of_edges()
        
        # Congestion metrics
        congestion_levels = [self.road_graph.nodes[n]['congestion_level'] for n in self.road_graph.nodes()]
        avg_congestion = np.mean(congestion_levels)
        max_congestion = np.max(congestion_levels)
        
        # Traffic volume metrics
        traffic_volumes = [self.road_graph.nodes[n]['traffic_volume'] for n in self.road_graph.nodes()]
        total_traffic = sum(traffic_volumes)
        avg_traffic_per_node = np.mean(traffic_volumes)
        
        # Network connectivity metrics
        avg_clustering = nx.average_clustering(self.road_graph.to_undirected())
        avg_degree = sum(dict(self.road_graph.degree()).values()) / total_nodes
        
        return {
            'total_nodes': total_nodes,
            'total_edges': total_edges,
            'average_congestion': avg_congestion,
            'max_congestion': max_congestion,
            'total_traffic_volume': total_traffic,
            'average_traffic_per_node': avg_traffic_per_node,
            'network_clustering': avg_clustering,
            'average_degree': avg_degree,
            'timestamp': datetime.now()
        }
    
    def identify_bottlenecks(self, threshold: float = 0.8) -> List[Dict[str, Any]]:
        """Identify traffic bottlenecks in the network"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded")
        
        bottlenecks = []
        
        for node in self.road_graph.nodes():
            congestion = self.road_graph.nodes[node]['congestion_level']
            
            if congestion >= threshold:
                # Get node coordinates
                node_data = self.road_graph.nodes[node]
                
                bottlenecks.append({
                    'node_id': node,
                    'latitude': node_data['y'],
                    'longitude': node_data['x'],
                    'congestion_level': congestion,
                    'traffic_volume': node_data['traffic_volume'],
                    'intersection_type': node_data['intersection_type'],
                    'degree': self.road_graph.degree(node)
                })
        
        # Sort by congestion level
        bottlenecks.sort(key=lambda x: x['congestion_level'], reverse=True)
        
        return bottlenecks
    
    def optimize_signal_placement(self, num_signals: int = 10) -> List[Dict[str, Any]]:
        """Optimize traffic signal placement using network analysis"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded")
        
        # Calculate centrality measures
        betweenness = nx.betweenness_centrality(self.road_graph)
        closeness = nx.closeness_centrality(self.road_graph)
        
        # Combine centrality scores
        node_scores = {}
        for node in self.road_graph.nodes():
            congestion = self.road_graph.nodes[node]['congestion_level']
            score = (
                0.4 * betweenness[node] +
                0.3 * closeness[node] +
                0.3 * congestion
            )
            node_scores[node] = score
        
        # Select top nodes for signal placement
        top_nodes = sorted(node_scores.items(), key=lambda x: x[1], reverse=True)[:num_signals]
        
        signal_locations = []
        for node, score in top_nodes:
            node_data = self.road_graph.nodes[node]
            
            signal_locations.append({
                'node_id': node,
                'latitude': node_data['y'],
                'longitude': node_data['x'],
                'placement_score': score,
                'intersection_type': node_data['intersection_type'],
                'current_congestion': node_data['congestion_level'],
                'degree': self.road_graph.degree(node)
            })
        
        return signal_locations
    
    def export_network_to_geojson(self, filename: str = "road_network.geojson"):
        """Export road network to GeoJSON format"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded")
        
        # Convert edges to GeoDataFrame
        edges_gdf = ox.graph_to_gdfs(self.road_graph, nodes=False, edges=True)
        
        # Add traffic data to edges
        for u, v, data in self.road_graph.edges(data=True):
            # Calculate average congestion of connected nodes
            u_congestion = self.road_graph.nodes[u]['congestion_level']
            v_congestion = self.road_graph.nodes[v]['congestion_level']
            avg_congestion = (u_congestion + v_congestion) / 2
            
            # Update edge data
            if 'congestion_level' not in data:
                data['congestion_level'] = avg_congestion
        
        # Save to GeoJSON
        edges_gdf.to_file(filename, driver='GeoJSON')
        
        self.logger.info(f"Road network exported to {filename}")
    
    def _cache_graph(self, G: nx.MultiDiGraph, cache_key: str):
        """Cache the road network graph"""
        try:
            import os
            os.makedirs(self.cache_path, exist_ok=True)
            
            cache_file = f"{self.cache_path}/{cache_key}.pkl"
            with open(cache_file, 'wb') as f:
                pickle.dump(G, f)
                
            self.logger.info(f"Graph cached to {cache_file}")
            
        except Exception as e:
            self.logger.error(f"Error caching graph: {e}")
    
    def load_cached_graph(self, cache_key: str) -> Optional[nx.MultiDiGraph]:
        """Load cached road network graph"""
        try:
            cache_file = f"{self.cache_path}/{cache_key}.pkl"
            
            if os.path.exists(cache_file):
                with open(cache_file, 'rb') as f:
                    G = pickle.load(f)
                
                self.road_graph = G
                self.logger.info(f"Graph loaded from cache: {cache_file}")
                return G
            else:
                self.logger.warning(f"Cache file not found: {cache_file}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error loading cached graph: {e}")
            return None
