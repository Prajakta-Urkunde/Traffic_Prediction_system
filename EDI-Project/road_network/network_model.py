"""
Road Network Model using NetworkX

This module creates a graph-based representation of the road network where:
- Nodes represent intersections with traffic metrics
- Edges represent road connections
- Congestion risk propagates across connected intersections
"""

import networkx as nx
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import json
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
import pickle
import os

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SignalState(Enum):
    """Traffic signal states"""
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    FLASHING = "flashing"


class CongestionLevel(Enum):
    """Congestion levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    SEVERE = "severe"


@dataclass
class IntersectionNode:
    """Data class for intersection node properties"""
    node_id: str
    name: str
    latitude: float
    longitude: float
    traffic_density: float = 0.0  # 0-1 scale
    violation_probability: float = 0.0  # 0-1 scale
    signal_state: SignalState = SignalState.GREEN
    signal_timer: int = 60  # seconds
    vehicle_count: int = 0
    average_speed: float = 50.0  # km/h
    capacity: int = 100  # vehicles
    congestion_level: CongestionLevel = CongestionLevel.LOW
    risk_score: float = 0.0  # 0-1 scale
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now()
    
    def update_metrics(self, vehicle_count: int, average_speed: float):
        """Update traffic metrics and calculate derived values"""
        self.vehicle_count = vehicle_count
        self.average_speed = average_speed
        self.last_updated = datetime.now()
        
        # Calculate traffic density
        self.traffic_density = min(1.0, vehicle_count / self.capacity)
        
        # Update congestion level
        if self.traffic_density < 0.3:
            self.congestion_level = CongestionLevel.LOW
        elif self.traffic_density < 0.6:
            self.congestion_level = CongestionLevel.MEDIUM
        elif self.traffic_density < 0.8:
            self.congestion_level = CongestionLevel.HIGH
        else:
            self.congestion_level = CongestionLevel.SEVERE
        
        # Calculate risk score
        self._calculate_risk_score()
    
    def _calculate_risk_score(self):
        """Calculate comprehensive risk score"""
        # Base risk from traffic density
        density_risk = self.traffic_density
        
        # Speed risk (lower speed = higher risk)
        speed_risk = max(0, (50 - self.average_speed) / 50)
        
        # Signal state risk
        signal_risk = {
            SignalState.GREEN: 0.1,
            SignalState.YELLOW: 0.5,
            SignalState.RED: 0.3,
            SignalState.FLASHING: 0.7
        }.get(self.signal_state, 0.5)
        
        # Congestion level risk
        congestion_risk = {
            CongestionLevel.LOW: 0.1,
            CongestionLevel.MEDIUM: 0.3,
            CongestionLevel.HIGH: 0.6,
            CongestionLevel.SEVERE: 0.9
        }.get(self.congestion_level, 0.5)
        
        # Combined risk score (weighted average)
        self.risk_score = (
            density_risk * 0.4 +
            speed_risk * 0.3 +
            signal_risk * 0.2 +
            congestion_risk * 0.1
        )
        
        # Update violation probability based on risk score
        self.violation_probability = min(1.0, self.risk_score * 1.2)


@dataclass
class RoadEdge:
    """Data class for road edge properties"""
    source: str
    target: str
    distance: float  # meters
    travel_time: float  # minutes
    capacity: int  # vehicles
    current_flow: int = 0
    speed_limit: float = 50.0  # km/h
    road_type: str = "urban"  # highway, arterial, local
    congestion_factor: float = 1.0  # 1.0 = normal, >1.0 = congested
    
    def update_flow(self, vehicle_count: int):
        """Update traffic flow on road"""
        self.current_flow = vehicle_count
        # Update congestion factor based on flow vs capacity
        if self.capacity > 0:
            self.congestion_factor = min(3.0, vehicle_count / self.capacity)
        
        # Update travel time based on congestion
        base_time = self.distance / (self.speed_limit * 1000 / 60)  # minutes
        self.travel_time = base_time * self.congestion_factor


class RoadNetworkModel:
    """Graph-based road network model with congestion propagation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._get_default_config()
        self.graph = nx.DiGraph()  # Directed graph for traffic flow
        self.nodes: Dict[str, IntersectionNode] = {}
        self.edges: Dict[Tuple[str, str], RoadEdge] = {}
        self.propagation_history: List[Dict[str, Any]] = []
        
        # Propagation parameters
        self.propagation_decay = self.config.get('propagation_decay', 0.8)
        self.propagation_threshold = self.config.get('propagation_threshold', 0.3)
        self.max_propagation_distance = self.config.get('max_propagation_distance', 5)
        
        logger.info("Road network model initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'propagation_decay': 0.8,  # Risk decay factor per hop
            'propagation_threshold': 0.3,  # Minimum risk to propagate
            'max_propagation_distance': 5,  # Maximum hops for propagation
            'signal_cycle_time': 120,  # Signal cycle time in seconds
            'update_interval': 300,  # Update interval in seconds
            'visualization': {
                'node_size': 300,
                'edge_width': 2,
                'layout': 'spring'
            }
        }
    
    def add_intersection(self, node_id: str, name: str, latitude: float, 
                        longitude: float, capacity: int = 100) -> None:
        """Add an intersection node to the network"""
        node = IntersectionNode(
            node_id=node_id,
            name=name,
            latitude=latitude,
            longitude=longitude,
            capacity=capacity
        )
        
        self.nodes[node_id] = node
        self.graph.add_node(node_id, **asdict(node))
        
        logger.info(f"Added intersection: {node_id} ({name})")
    
    def add_road(self, source: str, target: str, distance: float, 
                 speed_limit: float = 50.0, road_type: str = "urban", 
                 capacity: int = 200) -> None:
        """Add a road edge between two intersections"""
        if source not in self.nodes or target not in self.nodes:
            raise ValueError(f"Source or target node not found: {source} -> {target}")
        
        edge = RoadEdge(
            source=source,
            target=target,
            distance=distance,
            travel_time=distance / (speed_limit * 1000 / 60),  # Convert to minutes
            speed_limit=speed_limit,
            road_type=road_type,
            capacity=capacity
        )
        
        self.edges[(source, target)] = edge
        self.graph.add_edge(source, target, **asdict(edge))
        
        logger.info(f"Added road: {source} -> {target} ({distance:.0f}m)")
    
    def update_intersection_metrics(self, node_id: str, vehicle_count: int, 
                                 average_speed: float) -> None:
        """Update metrics for a specific intersection"""
        if node_id not in self.nodes:
            raise ValueError(f"Intersection not found: {node_id}")
        
        self.nodes[node_id].update_metrics(vehicle_count, average_speed)
        
        # Update graph node attributes
        node = self.nodes[node_id]
        self.graph.nodes[node_id].update({
            'traffic_density': node.traffic_density,
            'violation_probability': node.violation_probability,
            'signal_state': node.signal_state.value,
            'congestion_level': node.congestion_level.value,
            'risk_score': node.risk_score,
            'vehicle_count': node.vehicle_count,
            'average_speed': node.average_speed,
            'last_updated': node.last_updated.isoformat()
        })
    
    def propagate_congestion_risk(self, source_node: str, max_distance: Optional[int] = None) -> Dict[str, Any]:
        """
        Propagate congestion risk from a source node to connected intersections
        
        Args:
            source_node: Node ID of the congestion source
            max_distance: Maximum propagation distance (hops)
        
        Returns:
            Dictionary containing propagation results
        """
        if source_node not in self.nodes:
            raise ValueError(f"Source node not found: {source_node}")
        
        max_distance = max_distance or self.max_propagation_distance
        source_risk = self.nodes[source_node].risk_score
        
        if source_risk < self.propagation_threshold:
            logger.info(f"Source risk {source_risk:.3f} below threshold {self.propagation_threshold}")
            return {'propagated': False, 'reason': 'Risk below threshold'}
        
        logger.info(f"Propagating congestion risk from {source_node} (risk: {source_risk:.3f})")
        
        # Initialize propagation tracking
        propagation_results = {
            'source_node': source_node,
            'source_risk': source_risk,
            'propagated_nodes': [],
            'risk_changes': {},
            'propagation_paths': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Use BFS to find nodes within propagation distance
        visited = set()
        queue = [(source_node, 0, source_risk)]  # (node, distance, risk)
        
        while queue:
            current_node, distance, propagated_risk = queue.pop(0)
            
            if current_node in visited or distance >= max_distance:
                continue
            
            visited.add(current_node)
            
            # Skip source node itself
            if current_node != source_node:
                # Calculate propagated risk with decay
                decay_factor = self.propagation_decay ** distance
                final_risk = propagated_risk * decay_factor
                
                # Only propagate if risk is significant
                if final_risk > 0.1:
                    old_risk = self.nodes[current_node].risk_score
                    new_risk = min(1.0, old_risk + final_risk)
                    
                    # Update node risk
                    self.nodes[current_node].risk_score = new_risk
                    self.nodes[current_node].violation_probability = min(1.0, new_risk * 1.2)
                    
                    # Update graph
                    self.graph.nodes[current_node]['risk_score'] = new_risk
                    self.graph.nodes[current_node]['violation_probability'] = self.nodes[current_node].violation_probability
                    
                    # Record propagation
                    propagation_results['propagated_nodes'].append(current_node)
                    propagation_results['risk_changes'][current_node] = {
                        'old_risk': old_risk,
                        'new_risk': new_risk,
                        'change': new_risk - old_risk,
                        'distance': distance,
                        'decay_factor': decay_factor
                    }
                    
                    logger.info(f"Propagated risk to {current_node}: {old_risk:.3f} -> {new_risk:.3f} (distance: {distance})")
            
            # Add neighbors to queue
            for neighbor in self.graph.successors(current_node):
                if neighbor not in visited:
                    # Consider edge congestion in propagation
                    edge_key = (current_node, neighbor)
                    if edge_key in self.edges:
                        edge_congestion = self.edges[edge_key].congestion_factor
                        adjusted_risk = propagated_risk * (1 + edge_congestion * 0.2)  # Edge congestion amplifies risk
                        queue.append((neighbor, distance + 1, adjusted_risk))
                    else:
                        queue.append((neighbor, distance + 1, propagated_risk))
        
        propagation_results['total_propagated'] = len(propagation_results['propagated_nodes'])
        propagation_results['max_distance_reached'] = max([r['distance'] for r in propagation_results['risk_changes'].values()], default=0)
        
        # Store propagation history
        self.propagation_history.append(propagation_results)
        
        logger.info(f"Propagation completed: {propagation_results['total_propagated']} nodes affected")
        
        return propagation_results
    
    def propagate_multiple_sources(self, source_nodes: List[str], 
                                 max_distance: Optional[int] = None) -> Dict[str, Any]:
        """Propagate congestion risk from multiple source nodes"""
        logger.info(f"Propagating congestion from {len(source_nodes)} source nodes")
        
        combined_results = {
            'source_nodes': source_nodes,
            'individual_results': {},
            'combined_risk_changes': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Reset all node risks to baseline before propagation
        baseline_risks = {node_id: node.risk_score for node_id, node in self.nodes.items()}
        
        # Propagate from each source
        for source in source_nodes:
            result = self.propagate_congestion_risk(source, max_distance)
            combined_results['individual_results'][source] = result
        
        # Calculate combined effects
        for node_id in self.nodes:
            if node_id not in source_nodes:
                baseline = baseline_risks[node_id]
                current = self.nodes[node_id].risk_score
                combined_results['combined_risk_changes'][node_id] = {
                    'baseline_risk': baseline,
                    'final_risk': current,
                    'total_change': current - baseline
                }
        
        return combined_results
    
    def update_signal_states(self, time_step: int = 1) -> None:
        """Update traffic signal states across the network"""
        cycle_time = self.config['signal_cycle_time']
        
        for node_id, node in self.nodes.items():
            # Simple signal cycle logic
            cycle_position = (time_step * time_step) % cycle_time
            
            if cycle_position < cycle_time * 0.4:  # 40% green
                node.signal_state = SignalState.GREEN
            elif cycle_position < cycle_time * 0.5:  # 10% yellow
                node.signal_state = SignalState.YELLOW
            else:  # 50% red
                node.signal_state = SignalState.RED
            
            # Update graph
            self.graph.nodes[node_id]['signal_state'] = node.signal_state.value
            
            # Recalculate risk based on new signal state
            node._calculate_risk_score()
            self.graph.nodes[node_id]['risk_score'] = node.risk_score
    
    def get_network_statistics(self) -> Dict[str, Any]:
        """Get comprehensive network statistics"""
        stats = {
            'total_nodes': len(self.nodes),
            'total_edges': len(self.edges),
            'average_degree': sum(dict(self.graph.degree()).values()) / len(self.nodes) if self.nodes else 0,
            'network_density': nx.density(self.graph),
            'is_strongly_connected': nx.is_strongly_connected(self.graph),
            'weakly_connected_components': nx.number_weakly_connected_components(self.graph),
            'average_clustering': nx.average_clustering(self.graph.to_undirected()),
            'traffic_metrics': {
                'total_vehicles': sum(node.vehicle_count for node in self.nodes.values()),
                'average_traffic_density': np.mean([node.traffic_density for node in self.nodes.values()]),
                'average_speed': np.mean([node.average_speed for node in self.nodes.values()]),
                'total_capacity': sum(node.capacity for node in self.nodes.values())
            },
            'risk_metrics': {
                'average_risk_score': np.mean([node.risk_score for node in self.nodes.values()]),
                'high_risk_nodes': len([n for n in self.nodes.values() if n.risk_score > 0.7]),
                'medium_risk_nodes': len([n for n in self.nodes.values() if 0.3 < n.risk_score <= 0.7]),
                'low_risk_nodes': len([n for n in self.nodes.values() if n.risk_score <= 0.3]),
                'max_risk_score': max([n.risk_score for n in self.nodes.values()], default=0),
                'min_risk_score': min([n.risk_score for n in self.nodes.values()], default=0)
            },
            'congestion_distribution': {
                level.value: len([n for n in self.nodes.values() if n.congestion_level == level])
                for level in CongestionLevel
            },
            'signal_distribution': {
                state.value: len([n for n in self.nodes.values() if n.signal_state == state])
                for state in SignalState
            }
        }
        
        return stats
    
    def get_high_risk_intersections(self, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Get intersections with risk score above threshold"""
        high_risk_nodes = []
        
        for node_id, node in self.nodes.items():
            if node.risk_score >= threshold:
                high_risk_nodes.append({
                    'node_id': node_id,
                    'name': node.name,
                    'latitude': node.latitude,
                    'longitude': node.longitude,
                    'risk_score': node.risk_score,
                    'violation_probability': node.violation_probability,
                    'traffic_density': node.traffic_density,
                    'congestion_level': node.congestion_level.value,
                    'signal_state': node.signal_state.value,
                    'vehicle_count': node.vehicle_count,
                    'average_speed': node.average_speed
                })
        
        # Sort by risk score (descending)
        high_risk_nodes.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return high_risk_nodes
    
    def get_shortest_path(self, source: str, target: str, 
                         weight: str = 'travel_time') -> Optional[List[str]]:
        """Find shortest path between two intersections"""
        try:
            if weight == 'travel_time':
                # Use edge travel times as weights
                edge_weights = {}
                for (u, v), edge in self.edges.items():
                    edge_weights[(u, v)] = edge.travel_time
                path = nx.shortest_path(self.graph, source, target, weight=edge_weights)
            else:
                path = nx.shortest_path(self.graph, source, target)
            
            return path
            
        except nx.NetworkXNoPath:
            logger.warning(f"No path found between {source} and {target}")
            return None
    
    def analyze_network_centrality(self) -> Dict[str, Dict[str, float]]:
        """Analyze network centrality measures"""
        centrality_measures = {
            'degree_centrality': nx.degree_centrality(self.graph),
            'betweenness_centrality': nx.betweenness_centrality(self.graph),
            'closeness_centrality': nx.closeness_centrality(self.graph),
            'eigenvector_centrality': nx.eigenvector_centrality(self.graph, max_iter=1000)
        }
        
        # Combine centrality scores for each node
        node_centrality = {}
        for node_id in self.nodes:
            node_centrality[node_id] = {
                measure: scores[node_id] 
                for measure, scores in centrality_measures.items()
                if node_id in scores
            }
        
        return node_centrality
    
    def visualize_network(self, save_path: Optional[str] = None, 
                         highlight_nodes: Optional[List[str]] = None) -> None:
        """Visualize the road network"""
        plt.figure(figsize=(15, 10))
        
        # Create layout
        layout = self.config['visualization']['layout']
        if layout == 'spring':
            pos = nx.spring_layout(self.graph, k=1, iterations=50)
        elif layout == 'circular':
            pos = nx.circular_layout(self.graph)
        else:
            # Use geographic coordinates if available
            pos = {node_id: (node.longitude, node.latitude) 
                   for node_id, node in self.nodes.items()}
        
        # Node colors based on risk score
        node_colors = []
        node_sizes = []
        for node_id in self.graph.nodes():
            node = self.nodes[node_id]
            risk = node.risk_score
            
            # Color based on risk level
            if risk > 0.7:
                color = 'red'
            elif risk > 0.3:
                color = 'orange'
            else:
                color = 'green'
            
            # Highlight specific nodes
            if highlight_nodes and node_id in highlight_nodes:
                color = 'purple'
                size = 500
            else:
                size = self.config['visualization']['node_size']
            
            node_colors.append(color)
            node_sizes.append(size)
        
        # Edge colors based on congestion
        edge_colors = []
        edge_widths = []
        for u, v in self.graph.edges():
            edge_key = (u, v)
            if edge_key in self.edges:
                congestion = self.edges[edge_key].congestion_factor
                if congestion > 1.5:
                    color = 'red'
                    width = 3
                elif congestion > 1.0:
                    color = 'orange'
                    width = 2
                else:
                    color = 'gray'
                    width = 1
            else:
                color = 'gray'
                width = 1
            
            edge_colors.append(color)
            edge_widths.append(width)
        
        # Draw the network
        nx.draw_networkx_nodes(
            self.graph, pos,
            node_color=node_colors,
            node_size=node_sizes,
            alpha=0.7,
            with_labels=True,
            font_size=8,
            font_weight='bold'
        )
        
        nx.draw_networkx_edges(
            self.graph, pos,
            edge_color=edge_colors,
            width=edge_widths,
            alpha=0.6,
            arrows=True,
            arrowsize=20
        )
        
        plt.title("Road Network - Congestion Risk Visualization", fontsize=16, fontweight='bold')
        
        # Add legend
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='green', 
                        markersize=10, label='Low Risk (<0.3)'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='orange', 
                        markersize=10, label='Medium Risk (0.3-0.7)'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='red', 
                        markersize=10, label='High Risk (>0.7)'),
            plt.Line2D([0], [0], color='gray', linewidth=2, label='Normal Flow'),
            plt.Line2D([0], [0], color='orange', linewidth=3, label='Congested'),
            plt.Line2D([0], [0], color='red', linewidth=3, label='Severe Congestion')
        ]
        
        plt.legend(handles=legend_elements, loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Network visualization saved to {save_path}")
        
        plt.show()
    
    def export_network_data(self, file_path: str, format: str = 'json') -> None:
        """Export network data to file"""
        export_data = {
            'metadata': {
                'created_at': datetime.now().isoformat(),
                'total_nodes': len(self.nodes),
                'total_edges': len(self.edges),
                'config': self.config
            },
            'nodes': {
                node_id: asdict(node) for node_id, node in self.nodes.items()
            },
            'edges': {
                f"{source}_{target}": asdict(edge) 
                for (source, target), edge in self.edges.items()
            },
            'statistics': self.get_network_statistics(),
            'propagation_history': self.propagation_history[-10:] if self.propagation_history else []
        }
        
        if format.lower() == 'json':
            with open(file_path, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
        elif format.lower() == 'pickle':
            with open(file_path, 'wb') as f:
                pickle.dump(export_data, f)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Network data exported to {file_path}")
    
    def import_network_data(self, file_path: str, format: str = 'json') -> None:
        """Import network data from file"""
        if format.lower() == 'json':
            with open(file_path, 'r') as f:
                data = json.load(f)
        elif format.lower() == 'pickle':
            with open(file_path, 'rb') as f:
                data = pickle.load(f)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        # Reconstruct nodes
        for node_id, node_data in data['nodes'].items():
            node = IntersectionNode(**node_data)
            self.nodes[node_id] = node
            self.graph.add_node(node_id, **asdict(node))
        
        # Reconstruct edges
        for edge_key, edge_data in data['edges'].items():
            source, target = edge_key.split('_', 1)
            edge = RoadEdge(**edge_data)
            self.edges[(source, target)] = edge
            self.graph.add_edge(source, target, **asdict(edge))
        
        logger.info(f"Network data imported from {file_path}")
    
    def save_model(self, file_path: str) -> None:
        """Save the road network model"""
        model_data = {
            'graph': self.graph,
            'nodes': self.nodes,
            'edges': self.edges,
            'config': self.config,
            'propagation_history': self.propagation_history
        }
        
        with open(file_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Road network model saved to {file_path}")
    
    def load_model(self, file_path: str) -> None:
        """Load the road network model"""
        with open(file_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.graph = model_data['graph']
        self.nodes = model_data['nodes']
        self.edges = model_data['edges']
        self.config = model_data['config']
        self.propagation_history = model_data.get('propagation_history', [])
        
        logger.info(f"Road network model loaded from {file_path}")


def create_sample_network() -> RoadNetworkModel:
    """Create a sample road network for demonstration"""
    network = RoadNetworkModel()
    
    # Add intersections (NYC area)
    intersections = [
        ('INT_001', 'Times Square', 40.7589, -73.9851, 200),
        ('INT_002', 'Grand Central', 40.7614, -73.9776, 180),
        ('INT_003', 'Empire State', 40.7505, -73.9934, 150),
        ('INT_004', 'Central Park S', 40.7831, -73.9712, 120),
        ('INT_005', 'Union Square', 40.7359, -73.9911, 140),
        ('INT_006', 'Brooklyn Bridge', 40.7061, -73.9969, 160),
        ('INT_007', 'Downtown BK', 40.6928, -73.9902, 170),
        ('INT_008', 'Williamsburg', 40.7081, -73.9571, 130),
    ]
    
    for node_id, name, lat, lon, capacity in intersections:
        network.add_intersection(node_id, name, lat, lon, capacity)
    
    # Add roads (connections)
    roads = [
        ('INT_001', 'INT_002', 800, 50),  # Times Square to Grand Central
        ('INT_002', 'INT_003', 600, 45),  # Grand Central to Empire State
        ('INT_003', 'INT_004', 1200, 40),  # Empire State to Central Park
        ('INT_004', 'INT_005', 900, 35),  # Central Park to Union Square
        ('INT_005', 'INT_001', 700, 40),  # Union Square to Times Square
        ('INT_001', 'INT_006', 2000, 60),  # Times Square to Brooklyn Bridge
        ('INT_006', 'INT_007', 1500, 50),  # Brooklyn Bridge to Downtown BK
        ('INT_007', 'INT_008', 1000, 45),  # Downtown BK to Williamsburg
        ('INT_008', 'INT_006', 1200, 40),  # Williamsburg to Brooklyn Bridge
        ('INT_002', 'INT_007', 2500, 55),  # Grand Central to Downtown BK
        ('INT_003', 'INT_008', 3000, 50),  # Empire State to Williamsburg
    ]
    
    for source, target, distance, speed_limit in roads:
        network.add_road(source, target, distance, speed_limit)
    
    # Add some bidirectional roads
    bidirectional_roads = [
        ('INT_002', 'INT_001', 800, 50),
        ('INT_003', 'INT_002', 600, 45),
        ('INT_007', 'INT_002', 2500, 55),
        ('INT_008', 'INT_003', 3000, 50),
    ]
    
    for source, target, distance, speed_limit in bidirectional_roads:
        if (target, source) not in network.edges:
            network.add_road(source, target, distance, speed_limit)
    
    return network


def main():
    """Demonstration of the road network model"""
    print("🚦 Road Network Model Demonstration")
    print("=" * 50)
    
    # Create sample network
    network = create_sample_network()
    
    # Update some intersection metrics
    print("\n📊 Updating intersection metrics...")
    network.update_intersection_metrics('INT_001', 150, 25.0)  # High congestion
    network.update_intersection_metrics('INT_002', 80, 45.0)   # Medium congestion
    network.update_intersection_metrics('INT_003', 30, 55.0)   # Low congestion
    
    # Display network statistics
    stats = network.get_network_statistics()
    print(f"\n📈 Network Statistics:")
    print(f"  Total intersections: {stats['total_nodes']}")
    print(f"  Total roads: {stats['total_edges']}")
    print(f"  Average degree: {stats['average_degree']:.2f}")
    print(f"  Network density: {stats['network_density']:.3f}")
    print(f"  Total vehicles: {stats['traffic_metrics']['total_vehicles']}")
    print(f"  Average risk score: {stats['risk_metrics']['average_risk_score']:.3f}")
    
    # Demonstrate congestion propagation
    print(f"\n🔄 Demonstrating congestion propagation...")
    result = network.propagate_congestion_risk('INT_001')
    print(f"  Source: {result['source_node']}")
    print(f"  Source risk: {result['source_risk']:.3f}")
    print(f"  Nodes affected: {result['total_propagated']}")
    print(f"  Max distance: {result['max_distance_reached']}")
    
    # Show high-risk intersections
    high_risk = network.get_high_risk_intersections(threshold=0.5)
    print(f"\n⚠️  High-risk intersections (risk > 0.5):")
    for node in high_risk[:5]:  # Show top 5
        print(f"  {node['name']}: {node['risk_score']:.3f} ({node['congestion_level']})")
    
    # Analyze network centrality
    centrality = network.analyze_network_centrality()
    print(f"\n🎯 Top 5 intersections by betweenness centrality:")
    betweenness = {k: v['betweenness_centrality'] for k, v in centrality.items()}
    for node_id, score in sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:5]:
        node = network.nodes[node_id]
        print(f"  {node.name}: {score:.3f}")
    
    # Update signal states
    print(f"\n🚦 Updating signal states...")
    network.update_signal_states()
    
    signal_dist = network.get_network_statistics()['signal_distribution']
    print(f"  Green lights: {signal_dist.get('green', 0)}")
    print(f"  Yellow lights: {signal_dist.get('yellow', 0)}")
    print(f"  Red lights: {signal_dist.get('red', 0)}")
    
    # Save network data
    os.makedirs('road_network/output', exist_ok=True)
    network.export_network_data('road_network/output/network_data.json')
    
    # Visualize network
    print(f"\n🗺️  Visualizing network...")
    network.visualize_network('road_network/output/network_visualization.png')
    
    # Save model
    network.save_model('road_network/output/road_network_model.pkl')
    
    print(f"\n✅ Demonstration completed!")
    print(f"📁 Files created:")
    print(f"  - road_network/output/network_data.json")
    print(f"  - road_network/output/network_visualization.png")
    print(f"  - road_network/output/road_network_model.pkl")


if __name__ == "__main__":
    main()
