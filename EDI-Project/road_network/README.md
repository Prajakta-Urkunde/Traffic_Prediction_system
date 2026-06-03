# Road Network Model with Congestion Propagation

This module creates a comprehensive graph-based road network model using NetworkX, where intersections are nodes and roads are edges. It implements sophisticated congestion risk propagation algorithms that can predict how traffic congestion spreads through the network.

## 🚀 **Key Features**

### **Graph-Based Network Model**
- **Nodes**: Intersections with comprehensive traffic metrics
- **Edges**: Road connections with capacity and flow information
- **Directed Graph**: Models traffic flow directionality
- **Geospatial Support**: Real-world coordinate system

### **Intersection Node Properties**
- **Traffic Metrics**: Vehicle count, average speed, traffic density
- **Risk Assessment**: Violation probability, risk score
- **Signal State**: Traffic light states (Red/Yellow/Green)
- **Capacity Management**: Vehicle capacity and congestion levels
- **Dynamic Updates**: Real-time metric updates

### **Congestion Propagation**
- **Risk Propagation**: Spreads congestion risk across connected nodes
- **Decay Factor**: Risk diminishes with distance (configurable)
- **Threshold Control**: Minimum risk required for propagation
- **Distance Limit**: Maximum propagation distance (hops)
- **Edge Congestion**: Road congestion affects propagation

## 🛠️ **Installation & Setup**

```bash
# Navigate to road network directory
cd road_network

# Install dependencies
pip install -r requirements.txt

# Run demonstration
python usage_example.py
```

## 🚀 **Quick Start**

### **1. Create a Road Network**
```python
from road_network.network_model import RoadNetworkModel

# Initialize network
network = RoadNetworkModel()

# Add intersections
network.add_intersection('INT_001', 'Times Square', 40.7589, -73.9851, capacity=200)
network.add_intersection('INT_002', 'Grand Central', 40.7614, -73.9776, capacity=180)

# Add roads (connections)
network.add_road('INT_001', 'INT_002', distance=800, speed_limit=50)
```

### **2. Update Traffic Metrics**
```python
# Update intersection with real-time data
network.update_intersection_metrics(
    node_id='INT_001',
    vehicle_count=150,
    average_speed=35.5
)

# Access updated metrics
node = network.nodes['INT_001']
print(f"Traffic density: {node.traffic_density:.3f}")
print(f"Risk score: {node.risk_score:.3f}")
```

### **3. Propagate Congestion Risk**
```python
# Propagate congestion from a source intersection
result = network.propagate_congestion_risk('INT_001')

print(f"Nodes affected: {result['total_propagated']}")
print(f"Max distance: {result['max_distance_reached']}")

# Check affected nodes
for node_id in result['propagated_nodes']:
    node = network.nodes[node_id]
    print(f"{node_id}: {node.risk_score:.3f}")
```

## 🔄 **Congestion Propagation Algorithm**

### **Mathematical Model**
```
FinalRisk = BaseRisk × Decay^Distance × EdgeCongestionFactor

Where:
- BaseRisk: Source node risk score (0-1)
- Decay: Propagation decay factor (0-1, default 0.8)
- Distance: Number of hops from source
- EdgeCongestionFactor: 1 + (EdgeCongestion × 0.2)
```

### **Configuration Parameters**
```python
config = {
    'propagation_decay': 0.8,        # Risk decay per hop
    'propagation_threshold': 0.3,    # Minimum risk to propagate
    'max_propagation_distance': 5,  # Maximum hops
    'signal_cycle_time': 120,       # Signal cycle time (seconds)
    'update_interval': 300         # Update interval (seconds)
}
```

## 📈 **Advanced Features**

### **Temporal Analysis**
```python
from road_network.congestion_propagation import CongestionPropagationAnalyzer

# Initialize analyzer
analyzer = CongestionPropagationAnalyzer(network)

# Analyze propagation patterns over time
patterns = analyzer.analyze_propagation_patterns(
    source_nodes=['INT_001', 'INT_002'],
    time_steps=24
)
```

### **Scenario Testing**
```python
# Test different propagation scenarios
scenarios = ['baseline', 'aggressive', 'conservative', 'weather_impact']

for scenario in scenarios:
    impact = analyzer.predict_propagation_impact('INT_001', scenario)
    print(f"{scenario}: {impact['nodes_affected']} nodes affected")
```

### **Cluster Detection**
```python
# Identify high-risk intersection clusters
clusters = analyzer.identify_propagation_clusters(threshold=0.5)

for cluster in clusters:
    avg_risk = np.mean([network.nodes[node].risk_score for node in cluster])
    print(f"Cluster: {len(cluster)} nodes, avg risk: {avg_risk:.3f}")
```

## 🗺️ **Visualization**

### **Network Visualization**
```python
# Visualize network with risk-based coloring
network.visualize_network(
    save_path='network_visualization.png',
    highlight_nodes=['INT_001', 'INT_002']  # High-risk nodes
)
```

### **Risk Heatmap**
```python
# Create risk heatmap
analyzer.create_propagation_heatmap(time_step=0)
```

## 📊 **Network Statistics**

### **Basic Metrics**
```python
stats = network.get_network_statistics()

print(f"Total nodes: {stats['total_nodes']}")
print(f"Total edges: {stats['total_edges']}")
print(f"Average degree: {stats['average_degree']:.2f}")
print(f"Network density: {stats['network_density']:.3f}")
```

### **Risk Metrics**
```python
risk = stats['risk_metrics']
print(f"Average risk score: {risk['average_risk_score']:.3f}")
print(f"High-risk nodes: {risk['high_risk_nodes']}")
print(f"Max risk score: {risk['max_risk_score']:.3f}")
```

## 🔍 **Use Cases**

### **1. Traffic Management**
```python
# Identify high-risk intersections
high_risk = network.get_high_risk_intersections(threshold=0.7)

# Deploy resources to high-risk areas
for intersection in high_risk:
    if intersection['risk_score'] > 0.8:
        deploy_enforcement(intersection['node_id'])
        adjust_signal_timing(intersection['node_id'])
```

### **2. Incident Response**
```python
# Propagate impact of traffic incident
incident_location = 'INT_001'
network.update_intersection_metrics(incident_location, 250, 10.0)

# Predict spread of congestion
result = network.propagate_congestion_risk(incident_location)

# Alert nearby intersections
for node_id in result['propagated_nodes']:
    alert_intersection(node_id, result['risk_changes'][node_id]['new_risk'])
```

## 📁 **File Structure**

```
road_network/
├── network_model.py              # Core network model
├── congestion_propagation.py     # Advanced propagation analysis
├── usage_example.py              # Usage examples and demos
├── requirements.txt               # Python dependencies
├── README.md                     # This file
└── output/                       # Generated files
    ├── network_visualization.png
    ├── propagation_heatmap.png
    └── demo_report.html
```

## 🚨 **Error Handling**

### **Common Issues**
1. **Missing Nodes**: Ensure intersections exist before adding roads
2. **Invalid Coordinates**: Use valid latitude/longitude values
3. **Negative Capacity**: Capacity must be positive integer
4. **Propagation Limits**: Check max propagation distance

### **Troubleshooting**
```python
# Validate network connectivity
if not nx.is_weakly_connected(network.graph):
    print("Warning: Network is not fully connected")

# Check for isolated nodes
isolated = list(nx.isolates(network.graph))
if isolated:
    print(f"Warning: {len(isolated)} isolated nodes: {isolated}")
```

## 📖️ **API Reference**

### **RoadNetworkModel Class**
```python
class RoadNetworkModel:
    def add_intersection(self, node_id, name, latitude, longitude, capacity)
    def add_road(self, source, target, distance, speed_limit, road_type)
    def update_intersection_metrics(self, node_id, vehicle_count, average_speed)
    def propagate_congestion_risk(self, source_node, max_distance=None)
    def update_signal_states(self, time_step=1)
    def get_network_statistics(self)
    def get_high_risk_intersections(self, threshold=0.7)
    def get_shortest_path(self, source, target, weight='travel_time')
    def visualize_network(self, save_path=None, highlight_nodes=None)
```

### **CongestionPropagationAnalyzer Class**
```python
class CongestionPropagationAnalyzer:
    def analyze_propagation_patterns(self, source_nodes, time_steps=24)
    def identify_propagation_clusters(self, threshold=0.5)
    def predict_propagation_impact(self, source_node, scenario='baseline')
    def create_propagation_heatmap(self, time_step=None)
    def create_propagation_animation(self, time_steps=24)
    def generate_propagation_report(self, source_nodes, output_file)
```

## 📞 **Dependencies**

- **NetworkX**: Graph theory and network analysis
- **NumPy**: Numerical computations
- **Pandas**: Data manipulation
- **Matplotlib**: Visualization
- **Plotly**: Interactive visualizations (optional)

---

**Road Network Model** - Advanced congestion propagation analysis for intelligent traffic management systems.
