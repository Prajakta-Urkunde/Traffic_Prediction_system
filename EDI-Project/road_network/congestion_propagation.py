"""
Advanced Congestion Propagation Analysis for Road Networks

This module provides sophisticated algorithms for analyzing and predicting
how congestion spreads through road networks, including temporal patterns and
risk assessment.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import logging
from collections import defaultdict, deque

from road_network.network_model import RoadNetworkModel, IntersectionNode, CongestionLevel

logger = logging.getLogger(__name__)


class CongestionPropagationAnalyzer:
    """Advanced analyzer for congestion propagation patterns"""
    
    def __init__(self, network: RoadNetworkModel):
        self.network = network
        self.propagation_cache = {}
        self.temporal_patterns = {}
        self.propagation_thresholds = {
            'low': 0.3,
            'medium': 0.5,
            'high': 0.7,
            'severe': 0.9
        }
    
    def analyze_propagation_patterns(self, source_nodes: List[str], 
                                   time_steps: int = 24) -> Dict[str, Any]:
        """Analyze propagation patterns over time"""
        logger.info(f"Analyzing propagation patterns for {len(source_nodes)} sources")
        
        results = {
            'source_nodes': source_nodes,
            'time_steps': time_steps,
            'propagation_timeline': [],
            'cumulative_effects': {},
            'peak_propagation_times': {},
            'propagation_velocity': {},
            'risk_evolution': {}
        }
        
        # Initialize tracking
        initial_risks = {node_id: node.risk_score for node_id, node in self.network.nodes.items()}
        risk_evolution = {node_id: [initial_risks[node_id]] for node_id in self.network.nodes}
        
        # Simulate propagation over time
        for step in range(time_steps):
            step_results = {
                'time_step': step,
                'timestamp': datetime.now() + timedelta(hours=step),
                'source_propagations': {},
                'cumulative_risks': {},
                'newly_affected': []
            }
            
            # Propagate from each source
            for source in source_nodes:
                # Decay factor based on time
                time_decay = 0.95 ** step
                adjusted_threshold = self.propagation_thresholds['medium'] * time_decay
                
                # Temporarily adjust source risk
                original_risk = self.network.nodes[source].risk_score
                self.network.nodes[source].risk_score = original_risk * time_decay
                
                # Propagate
                result = self.network.propagate_congestion_risk(source, max_distance=3)
                
                # Restore original risk
                self.network.nodes[source].risk_score = original_risk
                
                step_results['source_propagations'][source] = result
                
                # Track newly affected nodes
                for node_id in result['propagated_nodes']:
                    if node_id not in [r.get('node_id', '') for r in results['propagation_timeline'][-5:] if 'propagated_nodes' in r]:
                        step_results['newly_affected'].append(node_id)
            
            # Record current state
            current_risks = {node_id: node.risk_score for node_id, node in self.network.nodes.items()}
            step_results['cumulative_risks'] = current_risks
            
            # Update risk evolution
            for node_id, risk in current_risks.items():
                risk_evolution[node_id].append(risk)
            
            results['propagation_timeline'].append(step_results)
        
        # Analyze results
        results['cumulative_effects'] = self._analyze_cumulative_effects(risk_evolution)
        results['peak_propagation_times'] = self._find_peak_times(risk_evolution)
        results['propagation_velocity'] = self._calculate_propagation_velocity(results['propagation_timeline'])
        results['risk_evolution'] = risk_evolution
        
        return results
    
    def _analyze_cumulative_effects(self, risk_evolution: Dict[str, List[float]]) -> Dict[str, Any]:
        """Analyze cumulative effects of propagation"""
        cumulative_effects = {}
        
        for node_id, risk_history in risk_evolution.items():
            if len(risk_history) > 1:
                initial_risk = risk_history[0]
                final_risk = risk_history[-1]
                max_risk = max(risk_history)
                
                # Calculate metrics
                total_increase = final_risk - initial_risk
                max_increase = max_risk - initial_risk
                avg_risk = np.mean(risk_history)
                risk_volatility = np.std(risk_history)
                
                cumulative_effects[node_id] = {
                    'initial_risk': initial_risk,
                    'final_risk': final_risk,
                    'max_risk': max_risk,
                    'total_increase': total_increase,
                    'max_increase': max_increase,
                    'average_risk': avg_risk,
                    'volatility': risk_volatility,
                    'risk_trend': 'increasing' if risk_history[-1] > risk_history[0] else 'decreasing'
                }
        
        return cumulative_effects
    
    def _find_peak_times(self, risk_evolution: Dict[str, List[float]]) -> Dict[str, Any]:
        """Find peak risk times for each node"""
        peak_times = {}
        
        for node_id, risk_history in risk_evolution.items():
            if len(risk_history) > 0:
                max_risk = max(risk_history)
                peak_time = risk_history.index(max_risk)
                
                peak_times[node_id] = {
                    'peak_risk': max_risk,
                    'peak_time': peak_time,
                    'peak_hour': peak_time,  # Assuming hourly steps
                    'time_to_peak': peak_time,
                    'duration_at_peak': sum(1 for r in risk_history[peak_time:] if r >= max_risk * 0.9)
                }
        
        return peak_times
    
    def _calculate_propagation_velocity(self, timeline: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate propagation velocity (nodes affected per time step)"""
        velocity = {}
        
        for step_data in timeline:
            if 'newly_affected' in step_data:
                newly_affected = len(step_data['newly_affected'])
                step = step_data['time_step']
                
                # Calculate velocity as nodes affected per hour
                velocity[step] = newly_affected
        
        return velocity
    
    def identify_propagation_clusters(self, threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Identify clusters of high-risk intersections"""
        high_risk_nodes = [
            node_id for node_id, node in self.network.nodes.items()
            if node.risk_score >= threshold
        ]
        
        clusters = []
        visited = set()
        
        for node_id in high_risk_nodes:
            if node_id not in visited:
                # Find connected component using BFS
                cluster = self._find_risk_cluster(node_id, threshold, visited)
                if len(cluster) > 1:  # Only include clusters with multiple nodes
                    clusters.append(cluster)
        
        return clusters
    
    def _find_risk_cluster(self, start_node: str, threshold: float, visited: set) -> List[str]:
        """Find connected component of high-risk nodes"""
        cluster = []
        queue = deque([start_node])
        visited.add(start_node)
        
        while queue:
            current = queue.popleft()
            cluster.append(current)
            
            # Check neighbors
            for neighbor in self.network.graph.successors(current):
                if (neighbor not in visited and 
                    self.network.nodes[neighbor].risk_score >= threshold):
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return cluster
    
    def predict_propagation_impact(self, source_node: str, 
                                 scenario: str = 'baseline') -> Dict[str, Any]:
        """Predict propagation impact under different scenarios"""
        # Store current state
        original_risks = {node_id: node.risk_score for node_id, node in self.network.nodes.items()}
        
        # Scenario parameters
        scenarios = {
            'baseline': {'decay': 0.8, 'threshold': 0.3, 'max_distance': 5},
            'aggressive': {'decay': 0.9, 'threshold': 0.2, 'max_distance': 7},
            'conservative': {'decay': 0.7, 'threshold': 0.4, 'max_distance': 3},
            'weather_impact': {'decay': 0.85, 'threshold': 0.25, 'max_distance': 6}
        }
        
        if scenario not in scenarios:
            scenario = 'baseline'
        
        params = scenarios[scenario]
        
        # Temporarily adjust network configuration
        original_decay = self.network.propagation_decay
        original_threshold = self.network.propagation_threshold
        original_max_distance = self.network.max_propagation_distance
        
        self.network.propagation_decay = params['decay']
        self.network.propagation_threshold = params['threshold']
        self.network.max_propagation_distance = params['max_distance']
        
        # Run propagation
        result = self.network.propagate_congestion_risk(source_node)
        
        # Restore original configuration
        self.network.propagation_decay = original_decay
        self.network.max_propagation_distance = original_max_distance
        
        # Calculate impact metrics
        impact = {
            'scenario': scenario,
            'source_node': source_node,
            'source_risk': original_risks[source_node],
            'nodes_affected': len(result['propagated_nodes']),
            'max_distance_reached': result['max_distance_reached'],
            'avg_risk_increase': np.mean([
                result['risk_changes'][node]['change'] 
                for node in result['risk_changes']
            ]) if result['risk_changes'] else 0,
            'high_risk_nodes_created': len([
                node for node in result['propagated_nodes']
                if self.network.nodes[node].risk_score > 0.7
            ]),
            'parameters': params
        }
        
        return impact
    
    def create_propagation_heatmap(self, time_step: Optional[int] = None) -> str:
        """Create heatmap visualization of propagation"""
        if not time_step:
            # Use the latest step from propagation history
            if self.network.propagation_history:
                time_step = len(self.network.propagation_history) - 1
            else:
                time_step = 0
        
        # Extract risk data for heatmap
        risk_data = []
        for node_id, node in self.network.nodes.items():
            risk_data.append({
                'node_id': node_id,
                'name': node.name,
                'latitude': node.latitude,
                'longitude': node.longitude,
                'risk_score': node.risk_score,
                'traffic_density': node.traffic_density,
                'congestion_level': node.congestion_level.value
            })
        
        # Create DataFrame
        df = pd.DataFrame(risk_data)
        
        # Create heatmap
        plt.figure(figsize=(12, 8))
        
        # Scatter plot with risk as color and size
        scatter = plt.scatter(
            df['longitude'], df['latitude'],
            c=df['risk_score'],
            s=df['traffic_density'] * 100,
            cmap='Reds',
            alpha=0.7,
            edgecolors='black',
            linewidth=0.5
        )
        
        # Add colorbar
        cbar = plt.colorbar(scatter)
        cbar.set_label('Risk Score', rotation=270, labelpad=15)
        
        # Add labels for high-risk nodes
        high_risk = df[df['risk_score'] > 0.7]
        for _, row in high_risk.iterrows():
            plt.annotate(
                row['name'],
                (row['longitude'], row['latitude']),
                fontsize=8,
                fontweight='bold',
                ha='center'
            )
        
        plt.title(f'Congestion Risk Heatmap (Time Step: {time_step})', fontsize=16, fontweight='bold')
        plt.xlabel('Longitude')
        plt.ylabel('Latitude')
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_path = f'road_network/output/propagation_heatmap_step_{time_step}.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Propagation heatmap saved to {output_path}")
        return output_path
    
    def create_propagation_animation(self, time_steps: int = 24) -> str:
        """Create animated visualization of propagation over time"""
        try:
            import plotly.graph_objects as go
            import plotly.express as px
            from plotly.subplots import make_subplots
        except ImportError:
            logger.warning("Plotly not available. Static visualizations only.")
            return self.create_propagation_heatmap()
        
        # Simulate propagation over time
        frames = []
        
        # Store initial state
        initial_risks = {node_id: node.risk_score for node_id, node in self.network.nodes.items()}
        
        for step in range(time_steps):
            # Simulate some propagation (simplified)
            for node_id, node in self.network.nodes.items():
                # Add some time-based variation
                time_factor = 1 + 0.1 * np.sin(step * 0.5)
                node.risk_score = min(1.0, initial_risks[node_id] * time_factor)
            
            # Create frame data
            frame_data = {
                'node_id': list(self.network.nodes.keys()),
                'name': [node.name for node in self.network.nodes.values()],
                'latitude': [node.latitude for node in self.network.nodes.values()],
                'longitude': [node.longitude for node in self.network.nodes.values()],
                'risk_score': [node.risk_score for node in self.network.nodes.values()],
                'traffic_density': [node.traffic_density for node in self.network.nodes.values()],
                'time_step': [step] * len(self.network.nodes)
            }
            
            frames.append(pd.DataFrame(frame_data))
        
        # Create animation
        fig = px.scatter_mapbox(
            pd.concat(frames),
            lat="latitude",
            lon="longitude",
            color="risk_score",
            size="traffic_density",
            animation_frame="time_step",
            color_continuous_scale="Reds",
            size_max=50,
            zoom=10,
            mapbox_style="open-street-map",
            title="Congestion Propagation Animation"
        )
        
        # Save animation
        output_path = 'road_network/output/propagation_animation.html'
        fig.write_html(output_path)
        
        logger.info(f"Propagation animation saved to {output_path}")
        return output_path
    
    def generate_propagation_report(self, source_nodes: List[str], 
                                 output_file: str = 'road_network/output/propagation_report.html') -> str:
        """Generate comprehensive propagation analysis report"""
        
        # Run analysis
        patterns = self.analyze_propagation_patterns(source_nodes, time_steps=24)
        clusters = self.identify_propagation_clusters()
        
        # Create HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Congestion Propagation Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric {{ display: inline-block; margin: 10px; padding: 10px; background-color: #ecf0f1; border-radius: 3px; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .high-risk {{ color: #d32f2f; }}
                .medium-risk {{ color: #f57c00; }}
                .low-risk {{ color: #388e3c; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Congestion Propagation Analysis Report</h1>
                <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="section">
                <h2>Executive Summary</h2>
                <div class="metric">
                    <strong>Source Nodes:</strong> {len(source_nodes)}
                </div>
                <div class="metric">
                    <strong>Total Intersections:</strong> {len(self.network.nodes)}
                </div>
                <div class="metric">
                    <strong>High-Risk Clusters:</strong> {len(clusters)}
                </div>
                <div class="metric">
                    <strong>Average Propagation Distance:</strong> {patterns.get('max_distance_reached', 0):.1f} hops
                </div>
            </div>
            
            <div class="section">
                <h2>Source Nodes</h2>
                <table>
                    <tr>
                        <th>Node ID</th>
                        <th>Name</th>
                        <th>Initial Risk</th>
                        <th>Nodes Affected</th>
                        <th>Max Distance</th>
                    </tr>
        """
        
        # Add source nodes table
        for source in source_nodes:
            if source in self.network.nodes:
                node = self.network.nodes[source]
                source_result = patterns['individual_results'].get(source, {})
                html_content += f"""
                    <tr>
                        <td>{source}</td>
                        <td>{node.name}</td>
                        <td>{node.risk_score:.3f}</td>
                        <td>{source_result.get('total_propagated', 0)}</td>
                        <td>{source_result.get('max_distance_reached', 0)}</td>
                    </tr>
        """
        
        html_content += """
                </table>
            </div>
            
            <div class="section">
                <h2>High-Risk Clusters</h2>
                <table>
                    <tr>
                        <th>Cluster ID</th>
                        <th>Size</th>
                        <th>Average Risk</th>
                        <th>Nodes</th>
                    </tr>
        """
        
        # Add clusters table
        for i, cluster in enumerate(clusters):
            avg_risk = np.mean([self.network.nodes[node].risk_score for node in cluster])
            html_content += f"""
                    <tr>
                        <td>Cluster {i+1}</td>
                        <td>{len(cluster)}</td>
                        <td class="high-risk">{avg_risk:.3f}</td>
                        <td>{', '.join(cluster)}</td>
                    </tr>
        """
        
        html_content += """
                </table>
            </div>
            
            <div class="section">
                <h2>Risk Evolution</h2>
                <p>The following chart shows how risk scores evolved over time:</p>
                <img src="propagation_evolution.png" alt="Risk Evolution Chart" style="max-width: 100%;">
            </div>
            
            <div class="section">
                <h2>Recommendations</h2>
                <ul>
                    <li>Monitor high-risk clusters closely during peak hours</li>
                    <li>Implement adaptive signal timing in affected areas</li>
                    <li>Consider temporary traffic restrictions during severe congestion</li>
                    <li>Deploy additional enforcement resources in high-risk zones</li>
                </ul>
            </div>
            
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html_content)
        
        logger.info(f"Propagation report saved to {output_file}")
        return output_file


def main():
    """Demonstration of congestion propagation analysis"""
    print("🔄 Congestion Propagation Analysis")
    print("=" * 50)
    
    # Create sample network
    from road_network.network_model import create_sample_network
    network = create_sample_network()
    
    # Initialize analyzer
    analyzer = CongestionPropagationAnalyzer(network)
    
    # Update some metrics
    print("📊 Updating intersection metrics...")
    network.update_intersection_metrics('INT_001', 180, 20.0)  # High congestion
    network.update_intersection_metrics('INT_002', 90, 40.0)   # Medium congestion
    network.update_intersection_metrics('INT_003', 40, 55.0)   # Low congestion
    network.update_intersection_metrics('INT_006', 160, 25.0)  # High congestion
    
    # Analyze propagation patterns
    print("🔍 Analyzing propagation patterns...")
    source_nodes = ['INT_001', 'INT_006']  # High congestion sources
    patterns = analyzer.analyze_propagation_patterns(source_nodes, time_steps=12)
    
    print(f"  Source nodes: {patterns['source_nodes']}")
    print(f"  Time steps: {patterns['time_steps']}")
    print(f"  Average propagation velocity: {np.mean(list(patterns['propagation_velocity'].values())):.2f} nodes/hour")
    
    # Identify high-risk clusters
    print("🎯 Identifying high-risk clusters...")
    clusters = analyzer.identify_propagation_clusters(threshold=0.5)
    print(f"  High-risk clusters found: {len(clusters)}")
    
    for i, cluster in enumerate(clusters):
        avg_risk = np.mean([network.nodes[node].risk_score for node in cluster])
        print(f"  Cluster {i+1}: {len(cluster)} nodes, avg risk: {avg_risk:.3f}")
    
    # Predict propagation impact
    print("📈 Predicting propagation impact...")
    impact = analyzer.predict_propagation_impact('INT_001', 'aggressive')
    print(f"  Scenario: {impact['scenario']}")
    print(f"  Nodes affected: {impact['nodes_affected']}")
    print(f"  Max distance: {impact['max_distance_reached']}")
    print(f"  High-risk nodes created: {impact['high_risk_nodes_created']}")
    
    # Create visualizations
    print("🗺️  Creating visualizations...")
    os.makedirs('road_network/output', exist_ok=True)
    
    # Heatmap
    heatmap_path = analyzer.create_propagation_heatmap()
    print(f"  Heatmap saved: {heatmap_path}")
    
    # Generate report
    report_path = analyzer.generate_propagation_report(source_nodes)
    print(f"  Report saved: {report_path}")
    
    print("\n✅ Congestion propagation analysis completed!")
    print(f"📁 Files created:")
    print(f"  - {heatmap_path}")
    print(f"  - {report_path}")


if __name__ == "__main__":
    main()
