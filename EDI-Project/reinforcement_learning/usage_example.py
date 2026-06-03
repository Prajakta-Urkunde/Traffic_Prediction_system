"""
Usage Example for Traffic Signal Control Reinforcement Learning

This example demonstrates how to use the traffic signal control RL system
for training, evaluation, and deployment.
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Any

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from road_network.network_model import create_sample_network
from .traffic_signal_env import create_traffic_signal_env, TrafficAction
from .q_learning_agent import create_q_learning_agent, QLearningConfig
from .train_signal_agent import TrafficSignalTrainer


def example_basic_training():
    """Example of basic training"""
    print("🚦 Basic Training Example")
    print("=" * 50)
    
    # Create network and environment
    network = create_sample_network()
    env = create_traffic_signal_env(network, 'INT_001')
    
    print(f"Environment created:")
    print(f"  State space size: {env.get_state_space_size()}")
    print(f"  Action space size: {env.get_action_space_size()}")
    
    # Create agent
    agent_config = QLearningConfig(
        learning_rate=0.1,
        discount_factor=0.95,
        epsilon=1.0,
        epsilon_min=0.01,
        epsilon_decay=0.995,
        max_episodes=500  # Reduced for demo
    )
    
    agent = create_q_learning_agent(
        state_size=env.get_state_space_size(),
        action_size=env.get_action_space_size(),
        config=agent_config
    )
    
    print(f"Agent created with config:")
    print(f"  Learning rate: {agent_config.learning_rate}")
    print(f"  Discount factor: {agent_config.discount_factor}")
    print(f"  Initial epsilon: {agent_config.epsilon}")
    
    # Train for a few episodes
    print(f"\n🎯 Training for 100 episodes...")
    
    training_rewards = []
    for episode in range(100):
        state = env.reset()
        total_reward = 0
        
        for step in range(200):  # Shorter episodes for demo
            # Select action
            action = agent.get_action(state, training=True)
            
            # Execute action
            next_state, reward, done, info = env.step(action)
            
            # Learn
            agent.learn(state, action, reward, next_state, done)
            
            total_reward += reward
            state = next_state
            
            if done:
                break
        
        training_rewards.append(total_reward)
        
        if episode % 20 == 0:
            avg_reward = np.mean(training_rewards[-20:])
            print(f"  Episode {episode}: Avg reward (last 20): {avg_reward:.2f}")
    
    print(f"✅ Training completed!")
    print(f"  Final average reward: {np.mean(training_rewards[-20:]):.2f}")
    
    # Evaluate trained agent
    print(f"\n📊 Evaluating trained agent...")
    
    eval_rewards = []
    for episode in range(10):
        state = env.reset()
        total_reward = 0
        
        for step in range(200):
            action = agent.get_action(state, training=False)  # No exploration
            next_state, reward, done, info = env.step(action)
            total_reward += reward
            state = next_state
            
            if done:
                break
        
        eval_rewards.append(total_reward)
    
    print(f"  Evaluation average reward: {np.mean(eval_rewards):.2f}")
    print(f"  Evaluation std reward: {np.std(eval_rewards):.2f}")
    
    return agent, env


def example_advanced_training():
    """Example of advanced training with custom configuration"""
    print("\n🚀 Advanced Training Example")
    print("=" * 50)
    
    # Custom configuration
    config = {
        'intersection_id': 'INT_002',
        'agent_type': 'advanced',
        'max_episodes': 300,
        'evaluation_episodes': 20,
        
        'env_config': {
            'max_green_time': 90,
            'min_green_time': 10,
            'yellow_time': 4,
            'time_step_duration': 3,
            'congestion_weight': 0.7,
            'violation_weight': 0.3,
            'throughput_bonus': 0.3
        },
        
        'agent_config': {
            'learning_rate': 0.15,
            'discount_factor': 0.98,
            'epsilon': 0.9,
            'epsilon_min': 0.05,
            'epsilon_decay': 0.997,
            'double_q_learning': True,
            'prioritized_replay': True
        }
    }
    
    # Create trainer
    trainer = TrafficSignalTrainer(config)
    
    # Run training
    results = trainer.run_complete_pipeline()
    
    print(f"✅ Advanced training completed!")
    print(f"  Best reward: {results['training']['best_reward']:.2f}")
    print(f"  Training time: {results['training']['training_time']:.2f}s")
    print(f"  Evaluation avg reward: {results['evaluation']['average_reward']:.2f}")
    
    return trainer


def example_scenario_training():
    """Example of multi-scenario training"""
    print("\n🌍 Multi-Scenario Training Example")
    print("=" * 50)
    
    # Configuration with multiple scenarios
    config = {
        'intersection_id': 'INT_003',
        'max_episodes': 600,
        'training_scenarios': [
            {'name': 'light_traffic', 'traffic_multiplier': 0.5},
            {'name': 'normal', 'traffic_multiplier': 1.0},
            {'name': 'heavy_traffic', 'traffic_multiplier': 1.8},
            {'name': 'rush_hour', 'traffic_multiplier': 2.2}
        ]
    }
    
    # Create trainer
    trainer = TrafficSignalTrainer(config)
    
    # Run scenario training
    results = trainer.train_with_scenarios()
    
    print(f"✅ Scenario training completed!")
    print(f"  Total episodes: {results['total_episodes']}")
    print(f"  Best scenario: {results['best_scenario']}")
    
    for scenario, scenario_results in results['scenarios'].items():
        print(f"  {scenario}: Best reward = {scenario_results['best_reward']:.2f}")
    
    return trainer


def example_deployment():
    """Example of deploying trained agent"""
    print("\n🚀 Deployment Example")
    print("=" * 50)
    
    # Create environment
    network = create_sample_network()
    env = create_traffic_signal_env(network, 'INT_001')
    
    # Create and load trained agent
    agent = create_q_learning_agent(
        state_size=env.get_state_space_size(),
        action_size=env.get_action_space_size()
    )
    
    # Load trained model (if exists)
    model_path = 'reinforcement_learning/models/traffic_signal_agent.pkl'
    if os.path.exists(model_path):
        agent.load_model(model_path)
        print(f"✅ Loaded trained model from {model_path}")
    else:
        print(f"⚠️  No trained model found at {model_path}")
        print("Running with untrained agent...")
    
    # Simulate real-time deployment
    print(f"\n🔄 Simulating real-time deployment...")
    
    total_episodes = 5
    for episode in range(total_episodes):
        print(f"\n--- Episode {episode + 1} ---")
        
        state = env.reset()
        episode_reward = 0
        step_count = 0
        
        while step_count < 100:  # Simulate 100 time steps
            # Get current state info
            current_state = env.current_state
            if current_state:
                print(f"  Step {step_count}: "
                      f"Density={current_state.traffic_density:.2f}, "
                      f"Phase={current_state.current_phase.value}, "
                      f"Timer={current_state.phase_timer}s")
            
            # Agent selects action
            action = agent.get_action(state, training=False)
            
            # Execute action
            next_state, reward, done, info = env.step(action)
            
            print(f"    Action: {action.name}, Reward: {reward:.2f}")
            
            episode_reward += reward
            state = next_state
            step_count += 1
            
            if done:
                break
        
        print(f"  Episode {episode + 1} completed:")
        print(f"    Total reward: {episode_reward:.2f}")
        print(f"    Steps: {step_count}")
        
        if env.current_state:
            print(f"    Final density: {env.current_state.traffic_density:.3f}")
            print(f"    Final violation prob: {env.current_state.violation_probability:.3f}")
    
    print(f"\n✅ Deployment simulation completed!")


def example_policy_analysis():
    """Example of policy analysis and visualization"""
    print("\n📊 Policy Analysis Example")
    print("=" * 50)
    
    # Create and train agent
    network = create_sample_network()
    env = create_traffic_signal_env(network, 'INT_001')
    
    agent = create_q_learning_agent(
        state_size=env.get_state_space_size(),
        action_size=env.get_action_space_size()
    )
    
    # Quick training
    print("🎯 Quick training for analysis...")
    for episode in range(50):
        state = env.reset()
        for step in range(100):
            action = agent.get_action(state, training=True)
            next_state, reward, done, info = env.step(action)
            agent.learn(state, action, reward, next_state, done)
            state = next_state
            if done:
                break
    
    # Analyze learned policy
    print("\n📈 Analyzing learned policy...")
    policy_summary = agent.get_policy_summary()
    
    print("Policy Summary:")
    for key, value in policy_summary.items():
        print(f"  {key}: {value}")
    
    # Test policy in different states
    print("\n🧪 Testing policy in different states...")
    
    test_scenarios = [
        {'name': 'Low Congestion', 'density': 0.2, 'violation': 0.1},
        {'name': 'Medium Congestion', 'density': 0.5, 'violation': 0.3},
        {'name': 'High Congestion', 'density': 0.8, 'violation': 0.6},
        {'name': 'Severe Congestion', 'density': 0.95, 'violation': 0.9}
    ]
    
    for scenario in test_scenarios:
        # Create test state
        test_state = np.array([
            scenario['density'],  # traffic_density
            scenario['violation'],  # violation_probability
            0.5,  # phase_timer
            0.3,  # vehicle_count_ns
            0.3,  # vehicle_count_ew
            0.6,  # average_speed_ns
            0.6,  # average_speed_ew
            0.2,  # queue_length_ns
            0.2,  # queue_length_ew
            0.1,  # waiting_time_ns
            0.1,  # waiting_time_ew
            0.5,  # hour_of_day
            0.5,  # day_of_week
            1.0, 0, 0, 0, 0, 0  # phase_encoding (NS_GREEN)
        ])
        
        # Get Q-values
        q_values = agent.get_q_values(test_state)
        best_action = np.argmax(q_values)
        
        print(f"\n  {scenario['name']}:")
        print(f"    State: density={scenario['density']}, violation={scenario['violation']}")
        print(f"    Q-values: {q_values}")
        print(f"    Best action: {TrafficAction(best_action).name}")
    
    # Plot training progress
    print("\n📊 Plotting training progress...")
    agent.plot_training_progress('reinforcement_learning/plots/example_analysis.png')


def example_comparison():
    """Example comparing different agent configurations"""
    print("\n⚖️  Agent Comparison Example")
    print("=" * 50)
    
    # Different configurations to compare
    configs = [
        {
            'name': 'Conservative',
            'learning_rate': 0.05,
            'epsilon': 0.8,
            'epsilon_decay': 0.99
        },
        {
            'name': 'Balanced',
            'learning_rate': 0.1,
            'epsilon': 1.0,
            'epsilon_decay': 0.995
        },
        {
            'name': 'Aggressive',
            'learning_rate': 0.2,
            'epsilon': 1.0,
            'epsilon_decay': 0.998
        }
    ]
    
    results = {}
    
    for config in configs:
        print(f"\n🎯 Training {config['name']} agent...")
        
        # Create environment
        network = create_sample_network()
        env = create_traffic_signal_env(network, 'INT_001')
        
        # Create agent
        agent_config = QLearningConfig(**config)
        agent = create_q_learning_agent(
            state_size=env.get_state_space_size(),
            action_size=env.get_action_space_size(),
            config=agent_config
        )
        
        # Train
        episode_rewards = []
        for episode in range(100):
            state = env.reset()
            total_reward = 0
            
            for step in range(200):
                action = agent.get_action(state, training=True)
                next_state, reward, done, info = env.step(action)
                agent.learn(state, action, reward, next_state, done)
                total_reward += reward
                state = next_state
                
                if done:
                    break
            
            episode_rewards.append(total_reward)
        
        # Evaluate
        eval_rewards = []
        for episode in range(10):
            state = env.reset()
            total_reward = 0
            
            for step in range(200):
                action = agent.get_action(state, training=False)
                next_state, reward, done, info = env.step(action)
                total_reward += reward
                state = next_state
                
                if done:
                    break
            
            eval_rewards.append(total_reward)
        
        results[config['name']] = {
            'training_rewards': episode_rewards,
            'final_training_reward': np.mean(episode_rewards[-20:]),
            'evaluation_reward': np.mean(eval_rewards),
            'evaluation_std': np.std(eval_rewards)
        }
        
        print(f"  Final training reward: {results[config['name']]['final_training_reward']:.2f}")
        print(f"  Evaluation reward: {results[config['name']]['evaluation_reward']:.2f}")
    
    # Plot comparison
    print("\n📊 Plotting comparison...")
    
    plt.figure(figsize=(15, 5))
    
    # Training curves
    plt.subplot(1, 3, 1)
    for name, result in results.items():
        # Plot moving average
        rewards = result['training_rewards']
        window = min(20, len(rewards) // 5)
        moving_avg = pd.Series(rewards).rolling(window=window).mean()
        plt.plot(moving_avg, label=name, linewidth=2)
    
    plt.title('Training Progress (Moving Average)')
    plt.xlabel('Episode')
    plt.ylabel('Reward')
    plt.legend()
    plt.grid(True)
    
    # Final performance
    plt.subplot(1, 3, 2)
    names = list(results.keys())
    final_rewards = [results[name]['final_training_reward'] for name in names]
    eval_rewards = [results[name]['evaluation_reward'] for name in names]
    
    x = np.arange(len(names))
    width = 0.35
    
    plt.bar(x - width/2, final_rewards, width, label='Training', alpha=0.7)
    plt.bar(x + width/2, eval_rewards, width, label='Evaluation', alpha=0.7)
    
    plt.xlabel('Agent Configuration')
    plt.ylabel('Average Reward')
    plt.title('Final Performance Comparison')
    plt.xticks(x, names)
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Performance stability
    plt.subplot(1, 3, 3)
    eval_stds = [results[name]['evaluation_std'] for name in names]
    plt.bar(names, eval_stds, alpha=0.7, color='orange')
    plt.xlabel('Agent Configuration')
    plt.ylabel('Reward Standard Deviation')
    plt.title('Performance Stability')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('reinforcement_learning/plots/agent_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"✅ Comparison completed! Plot saved to reinforcement_learning/plots/agent_comparison.png")


def main():
    """Main function to run all examples"""
    print("🚦 Traffic Signal Control RL Examples")
    print("=" * 60)
    
    # Create output directories
    os.makedirs('reinforcement_learning/models', exist_ok=True)
    os.makedirs('reinforcement_learning/plots', exist_ok=True)
    os.makedirs('reinforcement_learning/logs', exist_ok=True)
    
    try:
        # Run examples
        example_basic_training()
        example_advanced_training()
        example_scenario_training()
        example_deployment()
        example_policy_analysis()
        example_comparison()
        
        print("\n🎉 All examples completed successfully!")
        print("\n📁 Generated files:")
        print("  - reinforcement_learning/models/ (trained agents)")
        print("  - reinforcement_learning/plots/ (visualizations)")
        print("  - reinforcement_learning/logs/ (training logs)")
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
