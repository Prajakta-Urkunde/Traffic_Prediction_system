# Reinforcement Learning for Adaptive Traffic Signal Control

This module implements a comprehensive reinforcement learning system for optimizing traffic signal timings in real-time. It uses Q-learning algorithms to learn optimal signal control policies that minimize congestion and traffic violations.

## 🚦 **System Overview**

### **Core Components**
- **Traffic Signal Environment**: Gym-like environment simulating intersection dynamics
- **Q-Learning Agent**: Tabular Q-learning with advanced features
- **Training Pipeline**: Complete training and evaluation framework
- **Policy Analysis**: Tools for analyzing learned policies

### **Key Features**
- **Adaptive Signal Control**: Dynamic green time optimization
- **Multi-Objective Rewards**: Balance congestion reduction and violation prevention
- **Real-Time Simulation**: Realistic traffic flow modeling
- **Scenario Training**: Train under various traffic conditions
- **Policy Visualization**: Analyze learned decision-making

## 🎯 **Reinforcement Learning Problem**

### **State Space**
The agent observes the following traffic metrics:
- **Traffic Density**: Current congestion level (0-1)
- **Violation Probability**: Predicted violation risk (0-1)
- **Signal Phase**: Current traffic light phase
- **Phase Timer**: Time remaining in current phase
- **Vehicle Counts**: North-South and East-West vehicle counts
- **Average Speeds**: Directional average speeds
- **Queue Lengths**: Waiting queue lengths
- **Waiting Times**: Average waiting times
- **Temporal Features**: Hour of day, day of week

### **Action Space**
The agent can perform 5 actions:
1. **INCREASE_GREEN**: Increase green time by 5 seconds
2. **DECREASE_GREEN**: Decrease green time by 5 seconds
3. **MAINTAIN_TIMING**: Maintain current timing
4. **EXTEND_GREEN**: Extend current green by 3 seconds
5. **SKIP_PHASE**: Skip to next phase

### **Reward Function**
Multi-objective reward combining:
- **Congestion Reduction**: Reward for decreasing traffic density
- **Violation Reduction**: Reward for lowering violation probability
- **Waiting Time Penalty**: Penalty for vehicle waiting times
- **Throughput Bonus**: Bonus for vehicle throughput
- **Queue Balance**: Reward for balanced queue lengths

## 🛠️ **Installation & Setup**

```bash
# Navigate to reinforcement learning directory
cd reinforcement_learning

# Install dependencies
pip install -r requirements.txt

# Run basic example
python usage_example.py
```

## 🚀 **Quick Start**

### **1. Basic Training**
```python
from traffic_signal_env import create_traffic_signal_env
from q_learning_agent import create_q_learning_agent
from road_network.network_model import create_sample_network

# Create environment
network = create_sample_network()
env = create_traffic_signal_env(network, 'INT_001')

# Create agent
agent = create_q_learning_agent(
    state_size=env.get_state_space_size(),
    action_size=env.get_action_space_size()
)

# Train agent
training_results = agent.train(env, num_episodes=1000)

# Evaluate
evaluation_results = agent.evaluate(env, num_episodes=50)
```

### **2. Advanced Training with Custom Config**
```python
from q_learning_agent import QLearningConfig

# Custom configuration
config = QLearningConfig(
    learning_rate=0.15,
    discount_factor=0.98,
    epsilon=1.0,
    epsilon_min=0.01,
    epsilon_decay=0.995,
    double_q_learning=True
)

# Create advanced agent
agent = create_q_learning_agent(
    state_size=env.get_state_space_size(),
    action_size=env.get_action_space_size(),
    agent_type='advanced',
    config=config
)
```

### **3. Complete Training Pipeline**
```python
from train_signal_agent import TrafficSignalTrainer

# Create trainer
trainer = TrafficSignalTrainer({
    'max_episodes': 2000,
    'agent_type': 'advanced',
    'evaluation_episodes': 100
})

# Run complete pipeline
results = trainer.run_complete_pipeline()
```

## 📊 **Training Configuration**

### **Environment Parameters**
```python
env_config = {
    'max_green_time': 60,      # Maximum green time (seconds)
    'min_green_time': 15,      # Minimum green time (seconds)
    'yellow_time': 3,          # Yellow phase duration
    'all_red_time': 2,         # All red phase duration
    'time_step_duration': 5,    # RL time step (seconds)
    'congestion_weight': 0.6,   # Congestion reward weight
    'violation_weight': 0.4,    # Violation reward weight
    'waiting_time_penalty': 0.1, # Waiting time penalty
    'throughput_bonus': 0.2     # Throughput bonus
}
```

### **Agent Parameters**
```python
agent_config = {
    'learning_rate': 0.1,       # Learning rate α
    'discount_factor': 0.95,     # Discount factor γ
    'epsilon': 1.0,            # Initial exploration rate
    'epsilon_min': 0.01,       # Minimum exploration rate
    'epsilon_decay': 0.995,     # Exploration decay
    'double_q_learning': False,   # Use Double Q-learning
    'prioritized_replay': False   # Use prioritized replay
}
```

## 🎯 **Training Strategies**

### **1. Standard Training**
```bash
python train_signal_agent.py --episodes 2000 --agent-type standard
```

### **2. Advanced Training**
```bash
python train_signal_agent.py --episodes 2000 --agent-type advanced
```

### **3. Multi-Scenario Training**
```bash
python train_signal_agent.py --scenario-training --episodes 2000
```

### **4. Evaluation Only**
```bash
python train_signal_agent.py --evaluate-only --model-path models/traffic_signal_agent.pkl
```

## 📈 **Performance Metrics**

### **Training Metrics**
- **Episode Rewards**: Total reward per episode
- **Moving Average**: Smoothed reward trend
- **Epsilon Decay**: Exploration rate over time
- **Convergence**: Learning stability

### **Evaluation Metrics**
- **Average Reward**: Mean evaluation reward
- **Reward Variance**: Performance consistency
- **Traffic Density**: Average congestion level
- **Violation Probability**: Average violation risk
- **Episode Length**: Average episode duration

### **Policy Analysis**
- **Action Distribution**: Frequency of each action
- **State Coverage**: Number of states explored
- **Q-Value Statistics**: Value function analysis
- **Decision Patterns**: Learned decision-making

## 🔄 **Q-Learning Algorithm**

### **Update Rule**
```
Q(s,a) = Q(s,a) + α * [r + γ * max(Q(s',a')) - Q(s,a)]
```

Where:
- **Q(s,a)**: Q-value for state-action pair
- **α**: Learning rate
- **r**: Reward received
- **γ**: Discount factor
- **s'**: Next state
- **a'**: Next action

### **State Discretization**
Continuous states are discretized using bins:
- Traffic density: 10 bins
- Violation probability: 10 bins
- Phase timer: 5 bins
- Vehicle counts: 5 bins each
- Speeds: 5 bins each
- Queue lengths: 5 bins each
- Waiting times: 5 bins each
- Temporal features: 4-6 bins

### **Exploration Strategy**
- **Epsilon-Greedy**: Balance exploration and exploitation
- **Decay Schedule**: Gradually reduce exploration
- **Minimum Epsilon**: Ensure some exploration remains

## 🧪 **Usage Examples**

### **Basic Training and Evaluation**
```python
# Train agent
agent.train(env, num_episodes=1000)

# Save model
agent.save_model('models/my_agent.pkl')

# Load and evaluate
agent.load_model('models/my_agent.pkl')
results = agent.evaluate(env, num_episodes=50)
```

### **Real-Time Deployment**
```python
# Load trained agent
agent.load_model('models/traffic_signal_agent.pkl')

# Real-time control loop
while True:
    state = env.get_state_vector()
    action = agent.get_action(state, training=False)
    
    # Execute action in real system
    execute_signal_action(action)
    
    # Update environment
    env.step(action)
```

### **Policy Analysis**
```python
# Get policy summary
policy = agent.get_policy_summary()
print(f"Action distribution: {policy['action_distribution']}")

# Test specific states
test_state = create_test_state(density=0.8, violation=0.6)
q_values = agent.get_q_values(test_state)
best_action = np.argmax(q_values)
```

## 📊 **Visualization**

### **Training Progress**
```python
# Plot training metrics
agent.plot_training_progress('plots/training_progress.png')
```

### **Policy Visualization**
```python
# Analyze learned policy
trainer.visualize_results(save_plots=True)
```

### **Comparison Plots**
```python
# Compare different agents
compare_agents([agent1, agent2, agent3])
```

## 🔧 **Advanced Features**

### **Double Q-Learning**
```python
config = QLearningConfig(double_q_learning=True)
agent = create_q_learning_agent(state_size, action_size, config=config)
```

### **Eligibility Traces**
```python
from q_learning_agent import AdvancedQLearningAgent

agent = AdvancedQLearningAgent(state_size, action_size)
```

### **Multi-Scenario Training**
```python
scenarios = [
    {'name': 'light', 'traffic_multiplier': 0.5},
    {'name': 'normal', 'traffic_multiplier': 1.0},
    {'name': 'heavy', 'traffic_multiplier': 1.5}
]

trainer.train_with_scenarios()
```

## 📁 **File Structure**

```
reinforcement_learning/
├── traffic_signal_env.py          # Traffic signal environment
├── q_learning_agent.py           # Q-learning agent
├── train_signal_agent.py         # Training pipeline
├── usage_example.py              # Usage examples
├── requirements.txt               # Dependencies
├── README.md                     # This file
├── models/                       # Trained models
│   ├── traffic_signal_agent.pkl
│   └── agent_*.pkl
├── results/                      # Training results
│   └── training_report_*.md
├── plots/                        # Visualizations
│   ├── training_progress.png
│   └── agent_comparison.png
└── logs/                         # Training logs
    └── training.log
```

## 🚨 **Best Practices**

### **Hyperparameter Tuning**
1. **Learning Rate**: Start with 0.1, adjust based on convergence
2. **Discount Factor**: Use 0.95-0.99 for long-term planning
3. **Epsilon Decay**: Ensure sufficient exploration before exploitation
4. **Episode Length**: Balance between learning and computation

### **Training Tips**
1. **Monitor Convergence**: Watch reward moving average
2. **Early Stopping**: Stop when performance plateaus
3. **Regular Evaluation**: Evaluate every 100 episodes
4. **Save Checkpoints**: Save models periodically

### **Deployment Considerations**
1. **Safety Validation**: Test thoroughly before deployment
2. **Fallback Mechanism**: Have manual override ready
3. **Performance Monitoring**: Track real-time metrics
4. **Continuous Learning**: Update models with new data

## 🔍 **Troubleshooting**

### **Common Issues**
1. **No Convergence**: Adjust learning rate or exploration
2. **High Variance**: Increase exploration or adjust rewards
3. **Poor Performance**: Check reward function design
4. **Slow Training**: Reduce state space or episodes

### **Debugging Tools**
```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Monitor Q-values
agent.monitor_q_values = True

# Visualize state visits
agent.track_state_visits = True
```

## 📚 **Integration Examples**

### **With Traffic Prediction Models**
```python
from ml_models.violation_predictor import predict_violation

# Update environment with ML predictions
def update_environment_with_ml(env):
    state = env.get_current_state()
    features = extract_features(state)
    violation_prob = predict_violation(features)
    env.update_violation_probability(violation_prob)
```

### **With Road Network Model**
```python
# Integrate with congestion propagation
def integrated_control(network, agent):
    # Get network state
    network_state = analyze_network(network)
    
    # Update environment
    env.update_from_network(network_state)
    
    # Get agent action
    action = agent.get_action(env.get_state_vector())
    
    # Apply to network
    apply_signal_control(network, action)
```

## 🎯 **Research Extensions**

### **Deep Reinforcement Learning**
```python
# Replace tabular Q-learning with DQN
from stable_baselines3 import DQN

model = DQN('MlpPolicy', env, learning_rate=0.001)
model.learn(total_timesteps=100000)
```

### **Multi-Agent Systems**
```python
# Coordinate multiple intersections
class MultiAgentSystem:
    def __init__(self, intersections):
        self.agents = [create_agent() for _ in intersections]
    
    def coordinated_step(self):
        actions = []
        for agent in self.agents:
            action = agent.get_action(shared_state)
            actions.append(action)
        return actions
```

### **Curriculum Learning**
```python
# Progressive difficulty training
def curriculum_training():
    for difficulty in ['easy', 'medium', 'hard']:
        env = create_environment(difficulty)
        agent.train(env, episodes=get_episodes(difficulty))
```

## 📄 **License**

This module is part of the Intelligent Urban Traffic Violation Prediction & Prevention Platform.

## 🤝 **Contributing**

To contribute to the reinforcement learning module:

1. Fork the repository
2. Create a feature branch
3. Add your improvements
4. Include comprehensive tests
5. Update documentation
6. Submit a pull request

## 📞 **Dependencies**

- **NumPy**: Numerical computations
- **Pandas**: Data manipulation
- **Matplotlib**: Visualization
- **NetworkX**: Graph operations
- **Gymnasium**: RL environment interface
- **Stable-Baselines3**: Advanced RL algorithms (optional)

---

**Reinforcement Learning for Traffic Signal Control** - Intelligent adaptive traffic management through machine learning.
