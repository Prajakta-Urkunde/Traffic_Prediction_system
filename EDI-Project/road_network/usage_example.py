"""
Usage Example for Road Network Model with Congestion Propagation

This example demonstrates how to use the road network model to:
1. Create a network of intersections
2. Update traffic metrics
3. Propagate congestion risk
4. Analyze propagation patterns
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from road_network.network_model import RoadNetworkModel, IntersectionNode, SignalState
from road_network.congestion_propagation import CongestionPropagationAnalyzer


def create_simple_network():
    """Create a simple road network for demonstration"""
    print("🚦 Creating Road Network")
    print("-" * 40)
    
    # Initialize network
    network = RoadNetworkModel()
    
    # Add intersections
    intersections = [
        ('A1', 'Main St & 1st Ave', 40.7128, -74.0060, 150),
        ('A2', 'Main St & 2nd Ave', 40.7130, -74.0050, 120),
        ('A3', 'Main St & 3rd Ave', 40.7140, -74.0040, 100),
        ('B1', 'Broadway & 1st St', 40.7489, -73.9857, 180),
        ('B2', 'Broadway & 2nd St', 40.7480, -73.9845, 160),
        ('C1', 'Park Ave & 1st St', 40.7614, -73.9776, 140),
        ('C2', 'Park Ave & 2nd St', 40.7620, -73.9760, 130),
        ('D1', '5th Ave & 1st St', 40.7489, -73.9685, 110),
        ('D2', '5th Ave & 2nd St', 40.7490, -73.9675, 100),
    ]
    
    for node_id, name, lat, lon, capacity in intersections:
        network.add_intersection(node_id, name, lat, lon, capacity)
    
    # Add roads (connections)
    roads = [
        ('A1', 'A2', 100, 50),  # Main St connections
        ('A2', 'A3', 100, 50),
        ('A3', 'B1', 200, 40),  # Main St to Broadway
        ('B1', 'B2', 150, 45),  # Broadway connections
        ('B2', 'C1', 300, 35),  # Broadway to Park Ave
        ('C1', 'C2', 100, 40),  # Park Ave connections
        ('A1', 'C1', 250, 45),  # Cross-town connection
        ('A2', 'D1', 200, 50),  # Cross-town connection
        ('B1', 'D1', 180, 40),  # Cross-town connection
        ('C2', 'D2', 150, 45),  # Cross-town connection
    ]
    
    for source, target, distance, speed_limit in roads:
        network.add_road(source, target, distance, speed_limit)
    
    print(f"✅ Created network with {len(network.nodes)} intersections and {len(network.edges)} roads")
    return network


def demonstrate_basic_usage():
    """Demonstrate basic network usage"""
    print("\n🎯 Basic Usage Demonstration")
    print("-" * 40)
    
    # Create network
    network = create_simple_network()
    
    # Update intersection metrics
    print("\n📊 Updating intersection metrics...")
    
    # Simulate different traffic conditions
    traffic_scenarios = [
        ('A1', 120, 35.0),  # Moderate congestion
        ('A2', 80, 45.0),   # Light congestion
        ('B1', 180, 25.0),  # Heavy congestion
        ('C1', 60, 55.0),   # Light traffic
    ]
    
    for node_id, vehicle_count, avg_speed in traffic_scenarios:
        network.update_intersection_metrics(node_id, vehicle_count, avg_speed)
        
        node = network.nodes[node_id]
        print(f"  {node_id} ({node.name}):")
        print(f"    Vehicles: {vehicle_count}, Speed: {avg_speed:.1f} km/h")
        print(f"    Density: {node.traffic_density:.3f}, Risk: {node.risk_score:.3f}")
        print(f"    Congestion: {node.congestion_level.value}, Signal: {node.signal_state.value}")
    
    return network


def demonstrate_propagation():
    """Demonstrate congestion propagation"""
    print("\n🔄 Congestion Propagation Demonstration")
    print("-" * 50)
    
    # Create network and update metrics
    network = create_simple_network()
    
    # Create congestion at intersection A1
    network.update_intersection_metrics('A1', 200, 15.0)  # Severe congestion
    
    print(f"\n🚨 Creating congestion at A1 (Main St & 1st Ave)")
    print(f"   Risk score: {network.nodes['A1'].risk_score:.3f}")
    
    # Propagate congestion
    print("\n📡 Propagating congestion risk...")
    result = network.propagate_congestion_risk('A1')
    
    print(f"\n📊 Propagation Results:")
    print(f"   Source: {result['source_node']}")
    print(f"   Source risk: {result['source_risk']:.3f}")
    print(f"   Nodes affected: {result['total_propagated']}")
    print(f"   Max distance: {result['max_distance_reached']} hops")
    
    print(f"\n📍 Affected intersections:")
    for node_id in result['propagated_nodes']:
        node = network.nodes[node_id]
        change = result['risk_changes'][node_id]
        print(f"   {node_id} ({node.name}):")
        print(f"     Risk: {change['old_risk']:.3f} → {change['new_risk']:.3f}")
        print(f"     Change: {change['change']:+.3f}")
        print(f"     Distance: {change['distance']} hops")
    
    return network, result


def demonstrate_advanced_propagation():
    """Demonstrate advanced propagation analysis"""
    print("\n🔍 Advanced Propagation Analysis")
    print("-" * 40)
    
    # Create network
    network = create_simple_network()
    
    # Create multiple congestion sources
    sources = ['A1', 'B1', 'D1']
    
    print(f"🚨 Creating congestion at multiple sources: {sources}")
    
    # Update metrics for sources
    network.update_intersection_metrics('A1', 180, 20.0)  # Severe
    network.update_intersection_metrics('B1', 150, 25.0)  # Heavy
    network.update_intersection_metrics('D1', 130, 30.0)  # Moderate
    
    # Initialize analyzer
    analyzer = CongestionPropagationAnalyzer(network)
    
    # Analyze propagation patterns over time
    print("\n📈 Analyzing propagation patterns over time...")
    patterns = analyzer.analyze_propagation_patterns(sources, time_steps=12)
    
    print(f"\n📊 Pattern Analysis Results:")
    print(f"   Time steps analyzed: {patterns['time_steps']}")
    print(f"   Average propagation velocity: {np.mean(list(patterns['propagation_velocity'].values())):.2f} nodes/hour")
    
    # Show peak times
    print(f"\n⏰ Peak Propagation Times:")
    for node_id, peak_info in patterns['peak_propagation_times'].items():
        if peak_info['peak_risk'] > 0.3:
            node = network.nodes[node_id]
            print(f"   {node.name}: Hour {peak_info['peak_hour']}, Risk: {peak_info['peak_risk']:.3f}")
    
    # Identify high-risk clusters
    print(f"\n🎯 High-Risk Clusters:")
    clusters = analyzer.identify_propagation_clusters(threshold=0.4)
    
    for i, cluster in enumerate(clusters):
        avg_risk = np.mean([network.nodes[node].risk_score for node in cluster])
        cluster_names = [network.nodes[node].name for node in cluster]
        print(f"   Cluster {i+1}: {len(cluster)} nodes, Avg Risk: {avg_risk:.3f}")
        print(f"   Nodes: {', '.join(cluster_names)}")
    
    # Predict impact under different scenarios
    print(f"\n📈 Scenario Analysis:")
    scenarios = ['baseline', 'aggressive', 'conservative']
    
    for scenario in scenarios:
        impact = analyzer.predict_propagation_impact('A1', scenario)
        print(f"   {scenario.title()}:")
        print(f"     Nodes affected: {impact['nodes_affected']}")
        print(f"     Max distance: {impact['max_distance_reached']}")
        print(f"     High-risk nodes: {impact['high_risk_nodes_created']}")
    
    return network, analyzer, patterns


def demonstrate_signal_optimization():
    """Demonstrate signal state optimization"""
    print("\n🚦 Signal State Optimization")
    print("-" * 40)
    
    # Create network
    network = create_simple_network()
    
    # Create congestion
    network.update_intersection_metrics('A1', 160, 25.0)
    network.update_intersection_metrics('B1', 140, 30.0)
    network.update_intersection_metrics('C1', 120, 35.0)
    
    print("📊 Initial State:")
    for node_id in ['A1', 'B1', 'C1']:
        node = network.nodes[node_id]
        print(f"   {node_id}: Risk={node.risk_score:.3f}, Signal={node.signal_state.value}")
    
    # Update signal states over time
    print(f"\n🔄 Simulating signal state changes...")
    
    for step in range(5):
        network.update_signal_states(step)
        
        print(f"\n   Time Step {step}:")
        for node_id in ['A1', 'B1', 'C1']:
            node = network.nodes[node_id]
            print(f"     {node_id}: {node.signal_state.value}")
            
            # Recalculate risk based on new signal state
            node._calculate_risk_score()
            print(f"     Risk: {node.risk_score:.3f}")
    
    return network


def visualize_network(network):
    """Visualize the network"""
    print("\n🗺️  Creating Network Visualization")
    print("-" * 40)
    
    # Create output directory
    os.makedirs('road_network/output', exist_ok=True)
    
    # Highlight high-risk nodes
    high_risk_nodes = [node_id for node_id, node in network.nodes.items() if node.risk_score > 0.5]
    
    # Create visualization
    network.visualize_network(
        save_path='road_network/output/network_visualization.png',
        highlight_nodes=high_risk_nodes
    )
    
    print("✅ Network visualization saved to: road_network/output/network_visualization.png")
    
    # Create risk heatmap
    analyzer = CongestionPropagationAnalyzer(network)
    heatmap_path = analyzer.create_propagation_heatmap()
    
    print("✅ Risk heatmap saved to: road_network/output/propagation_heatmap_step_0.png")


def main():
    """Main demonstration function"""
    print("🚦 Road Network Model - Congestion Propagation Demo")
    print("=" * 60)
    
    try:
        # Basic usage
        network = demonstrate_basic_usage()
        
        # Basic propagation
        network, result = demonstrate_propagation()
        
        # Advanced propagation
        network, analyzer, patterns = demonstrate_advanced_propagation()
        
        # Signal optimization
        network = demonstrate_signal_optimization()
        
        # Visualization
        visualize_network(network)
        
        # Generate comprehensive report
        print(f"\n📋 Generating comprehensive report...")
        report_path = analyzer.generate_propagation_report(['A1', 'B1'], 
                                                           'road_network/output/demo_report.html')
        print(f"✅ Report saved to: {report_path}")
        
        # Save network model
        network.save_model('road_network/output/demo_network_model.pkl')
        print(f"✅ Network model saved to: road_network/output/demo_network_model.pkl")
        
        print(f"\n🎉 Demonstration completed successfully!")
        print(f"📁 Generated files:")
        print(f"   - road_network/output/network_visualization.png")
        print(f"   - road_network/output/propagation_heatmap_step_0.png")
        print(f"   - road_network/output/demo_report.html")
        print(f"   - road_network/output/demo_network_model.pkl")
        
        # Show final statistics
        stats = network.get_network_statistics()
        print(f"\n📊 Final Network Statistics:")
        print(f"   Total intersections: {stats['total_nodes']}")
        print(f"   Total roads: {stats['total_edges']}")
        print(f"   Average risk score: {stats['risk_metrics']['average_risk_score']:.3f}")
        print(f"   High-risk intersections: {stats['risk_metrics']['high_risk_nodes']}")
        print(f"   Network density: {stats['network_density']:.3f}")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
