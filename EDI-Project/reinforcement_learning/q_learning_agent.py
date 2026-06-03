"""
Q-Learning Agent for Traffic Signal Control

This module implements a Q-learning agent that learns to optimize
traffic signal timings through reinforcement learning.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any, Optional, Union
from collections import defaultdict, deque
import pickle
import os
import logging
import random
from dataclasses import dataclass
import json

from .traffic_signal_env import TrafficSignalEnvironment, TrafficAction, TrafficState

logger = logging.getLogger(__name__)


@dataclass
class QLearningConfig:
    """Configuration for Q-learning agent"""
    learning_rate: float = 0.1
    discount_factor: float = 0.95
    epsilon: float = 1.0
    epsilon_min: float = 0.01
    epsilon_decay: float = 0.995
    memory_size: int = 10000
    batch_size: int = 32
    target_update_freq: int = 100
    save_freq: int = 500
    max_episodes: int = 2000
    max_steps_per_episode: int = 1000
    double_q_learning: bool = False
    prioritized_replay: bool = False


class QLearningAgent:
    """
    Q-Learning Agent for Traffic Signal Control
    
    Uses tabular Q-learning to learn optimal signal timing policies
    that minimize congestion and violation probabilities.
    """
    
    def __init__(self, 
                 state_size: int,
                 action_size: int,
                 config: Optional[QLearningConfig] = None):
        """
        Initialize Q-learning agent
        
        Args:
            state_size: Dimension of state space
            action_size: Number of possible actions
            config: Agent configuration
        """
        self.state_size = state_size
        self.action_size = action_size
        self.config = config or QLearningConfig()
        
        # Q-table: Use dictionary for sparse representation
        self.q_table = defaultdict(lambda: np.zeros(action_size))
        
        # Training metrics
        self.training_history = []
        self.episode_rewards = []
        self.episode_lengths = []
        self.epsilon_history = []
        self.loss_history = []
        
        # Experience replay
        self.memory = deque(maxlen=self.config.memory_size)
        
        # Performance tracking
        self.best_reward = float('-inf')
        self.convergence_episodes = []
        
        logger.info(f"Q-learning agent initialized: state_size={state_size}, action_size={action_size}")
    
    def get_action(self, state: np.ndarray, training: bool = True) -> TrafficAction:
        """
        Select action using epsilon-greedy policy
        
        Args:
            state: Current state vector
            training: Whether agent is training
            
        Returns:
            Selected action
        """
        # Convert state to discrete representation
        state_key = self._discretize_state(state)
        
        # Epsilon-greedy action selection
        if training and random.random() <= self.epsilon:
            # Explore: random action
            action = random.randint(0, self.action_size - 1)
        else:
            # Exploit: best action from Q-table
            q_values = self.q_table[state_key]
            action = np.argmax(q_values)
        
        return TrafficAction(action)
    
    def learn(self, 
              state: np.ndarray, 
              action: TrafficAction, 
              reward: float, 
              next_state: np.ndarray, 
              done: bool) -> float:
        """
        Update Q-table using Q-learning update rule
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state
            done: Whether episode is done
            
        Returns:
            TD error (loss)
        """
        # Convert states to discrete representation
        state_key = self._discretize_state(state)
        next_state_key = self._discretize_state(next_state)
        
        # Get current Q-value
        current_q = self.q_table[state_key][action.value]
        
        # Calculate target Q-value
        if done:
            target_q = reward
        else:
            if self.config.double_q_learning:
                # Double Q-learning
                next_action = np.argmax(self.q_table[next_state_key])
                target_q = reward + self.config.discount_factor * self.q_table[next_state_key][next_action]
            else:
                # Standard Q-learning
                max_next_q = np.max(self.q_table[next_state_key])
                target_q = reward + self.config.discount_factor * max_next_q
        
        # Update Q-value
        td_error = target_q - current_q
        self.q_table[state_key][action.value] += self.config.learning_rate * td_error
        
        # Store experience
        if self.config.prioritized_replay:
            priority = abs(td_error)
            self.memory.append((state, action, reward, next_state, done, priority))
        else:
            self.memory.append((state, action, reward, next_state, done))
        
        return td_error
    
    def train_episode(self, env: TrafficSignalEnvironment) -> Dict[str, float]:
        """
        Train agent for one episode
        
        Args:
            env: Traffic signal environment
            
        Returns:
            Episode metrics
        """
        state = env.reset()
        total_reward = 0
        steps = 0
        losses = []
        
        for step in range(self.config.max_steps_per_episode):
            # Select action
            action = self.get_action(state, training=True)
            
            # Execute action
            next_state, reward, done, info = env.step(action)
            
            # Learn from experience
            loss = self.learn(state, action, reward, next_state, done)
            losses.append(abs(loss))
            
            total_reward += reward
            steps += 1
            state = next_state
            
            if done:
                break
        
        # Update epsilon
        self.epsilon = max(self.config.epsilon_min, 
                         self.epsilon * self.config.epsilon_decay)
        
        # Record episode metrics
        episode_metrics = {
            'episode': len(self.episode_rewards),
            'total_reward': total_reward,
            'average_reward': total_reward / steps if steps > 0 else 0,
            'steps': steps,
            'epsilon': self.epsilon,
            'average_loss': np.mean(losses) if losses else 0,
            'final_traffic_density': env.current_state.traffic_density if env.current_state else 0,
            'final_violation_probability': env.current_state.violation_probability if env.current_state else 0
        }
        
        self.episode_rewards.append(total_reward)
        self.episode_lengths.append(steps)
        self.epsilon_history.append(self.epsilon)
        self.loss_history.append(np.mean(losses) if losses else 0)
        
        # Track best performance
        if total_reward > self.best_reward:
            self.best_reward = total_reward
        
        return episode_metrics
    
    def train(self, 
              env: TrafficSignalEnvironment, 
              num_episodes: Optional[int] = None,
              save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Train the Q-learning agent
        
        Args:
            env: Traffic signal environment
            num_episodes: Number of training episodes
            save_path: Path to save trained model
            
        Returns:
            Training results
        """
        num_episodes = num_episodes or self.config.max_episodes
        
        logger.info(f"Starting Q-learning training for {num_episodes} episodes")
        
        training_results = {
            'episodes': num_episodes,
            'best_reward': self.best_reward,
            'final_epsilon': self.epsilon,
            'convergence_episode': None,
            'training_time': 0
        }
        
        import time
        start_time = time.time()
        
        for episode in range(num_episodes):
            # Train one episode
            metrics = self.train_episode(env)
            self.training_history.append(metrics)
            
            # Log progress
            if episode % 100 == 0:
                avg_reward = np.mean(self.episode_rewards[-100:])
                logger.info(f"Episode {episode}: Avg Reward (last 100): {avg_reward:.2f}, "
                          f"Epsilon: {self.epsilon:.3f}")
            
            # Save model periodically
            if save_path and episode % self.config.save_freq == 0:
                self.save_model(f"{save_path}_episode_{episode}.pkl")
            
            # Check for convergence
            if episode > 1000:
                recent_rewards = self.episode_rewards[-100:]
                if np.std(recent_rewards) < 0.1:  # Low variance indicates convergence
                    training_results['convergence_episode'] = episode
                    logger.info(f"Convergence detected at episode {episode}")
                    break
        
        training_results['training_time'] = time.time() - start_time
        
        # Save final model
        if save_path:
            self.save_model(save_path)
        
        logger.info(f"Training completed. Best reward: {self.best_reward:.2f}")
        
        return training_results
    
    def evaluate(self, 
                env: TrafficSignalEnvironment, 
                num_episodes: int = 10) -> Dict[str, float]:
        """
        Evaluate the trained agent
        
        Args:
            env: Traffic signal environment
            num_episodes: Number of evaluation episodes
            
        Returns:
            Evaluation metrics
        """
        logger.info(f"Evaluating agent for {num_episodes} episodes")
        
        evaluation_results = {
            'episodes': num_episodes,
            'total_rewards': [],
            'episode_lengths': [],
            'final_densities': [],
            'final_violations': []
        }
        
        for episode in range(num_episodes):
            state = env.reset()
            total_reward = 0
            steps = 0
            
            for step in range(self.config.max_steps_per_episode):
                # Select action (no exploration)
                action = self.get_action(state, training=False)
                
                # Execute action
                next_state, reward, done, info = env.step(action)
                
                total_reward += reward
                steps += 1
                state = next_state
                
                if done:
                    break
            
            # Record episode results
            evaluation_results['total_rewards'].append(total_reward)
            evaluation_results['episode_lengths'].append(steps)
            evaluation_results['final_densities'].append(env.current_state.traffic_density if env.current_state else 0)
            evaluation_results['final_violations'].append(env.current_state.violation_probability if env.current_state else 0)
        
        # Calculate summary statistics
        evaluation_results.update({
            'average_reward': np.mean(evaluation_results['total_rewards']),
            'std_reward': np.std(evaluation_results['total_rewards']),
            'average_length': np.mean(evaluation_results['episode_lengths']),
            'average_density': np.mean(evaluation_results['final_densities']),
            'average_violation': np.mean(evaluation_results['final_violations'])
        })
        
        logger.info(f"Evaluation completed. Avg reward: {evaluation_results['average_reward']:.2f}")
        
        return evaluation_results
    
    def _discretize_state(self, state: np.ndarray) -> Tuple:
        """
        Discretize continuous state for tabular Q-learning
        
        Args:
            state: Continuous state vector
            
        Returns:
            Discrete state key (tuple)
        """
        # Define discretization bins
        bins = [
            np.linspace(0, 1, 10),      # traffic_density
            np.linspace(0, 1, 10),      # violation_probability
            np.linspace(0, 1, 5),       # phase_timer
            np.linspace(0, 1, 5),       # vehicle_count_ns
            np.linspace(0, 1, 5),       # vehicle_count_ew
            np.linspace(0, 1, 5),       # average_speed_ns
            np.linspace(0, 1, 5),       # average_speed_ew
            np.linspace(0, 1, 5),       # queue_length_ns
            np.linspace(0, 1, 5),       # queue_length_ew
            np.linspace(0, 1, 5),       # waiting_time_ns
            np.linspace(0, 1, 5),       # waiting_time_ew
            np.linspace(0, 1, 4),       # hour_of_day
            np.linspace(0, 1, 3),       # day_of_week
            np.linspace(0, 1, 6),       # phase_encoding (6 phases)
        ]
        
        # Discretize each state component
        discrete_state = []
        for i, (value, bin_edges) in enumerate(zip(state, bins)):
            if i < len(state):
                discretized = np.digitize(value, bin_edges) - 1
                discretized = max(0, min(len(bin_edges) - 1, discretized))
                discrete_state.append(discretized)
        
        return tuple(discrete_state)
    
    def get_q_values(self, state: np.ndarray) -> np.ndarray:
        """Get Q-values for all actions in given state"""
        state_key = self._discretize_state(state)
        return self.q_table[state_key].copy()
    
    def save_model(self, file_path: str) -> None:
        """Save the trained Q-learning model"""
        model_data = {
            'q_table': dict(self.q_table),
            'config': self.config.__dict__,
            'state_size': self.state_size,
            'action_size': self.action_size,
            'epsilon': self.epsilon,
            'best_reward': self.best_reward,
            'training_history': self.training_history,
            'episode_rewards': self.episode_rewards,
            'episode_lengths': self.episode_lengths,
            'epsilon_history': self.epsilon_history
        }
        
        with open(file_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {file_path}")
    
    def load_model(self, file_path: str) -> None:
        """Load a trained Q-learning model"""
        with open(file_path, 'rb') as f:
            model_data = pickle.load(f)
        
        # Restore model state
        self.q_table = defaultdict(lambda: np.zeros(self.action_size))
        self.q_table.update(model_data['q_table'])
        
        if 'config' in model_data:
            self.config = QLearningConfig(**model_data['config'])
        
        self.epsilon = model_data.get('epsilon', 0.01)
        self.best_reward = model_data.get('best_reward', float('-inf'))
        self.training_history = model_data.get('training_history', [])
        self.episode_rewards = model_data.get('episode_rewards', [])
        self.episode_lengths = model_data.get('episode_lengths', [])
        self.epsilon_history = model_data.get('epsilon_history', [])
        
        logger.info(f"Model loaded from {file_path}")
    
    def plot_training_progress(self, save_path: Optional[str] = None) -> None:
        """Plot training progress"""
        if not self.episode_rewards:
            logger.warning("No training history to plot")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Episode rewards
        axes[0, 0].plot(self.episode_rewards)
        axes[0, 0].set_title('Episode Rewards')
        axes[0, 0].set_xlabel('Episode')
        axes[0, 0].set_ylabel('Total Reward')
        axes[0, 0].grid(True)
        
        # Moving average of rewards
        if len(self.episode_rewards) > 10:
            window = min(100, len(self.episode_rewards) // 10)
            moving_avg = pd.Series(self.episode_rewards).rolling(window=window).mean()
            axes[0, 1].plot(moving_avg)
            axes[0, 1].set_title(f'Moving Average Reward (window={window})')
            axes[0, 1].set_xlabel('Episode')
            axes[0, 1].set_ylabel('Average Reward')
            axes[0, 1].grid(True)
        
        # Epsilon decay
        axes[1, 0].plot(self.epsilon_history)
        axes[1, 0].set_title('Epsilon (Exploration Rate)')
        axes[1, 0].set_xlabel('Episode')
        axes[1, 0].set_ylabel('Epsilon')
        axes[1, 0].grid(True)
        
        # Episode lengths
        axes[1, 1].plot(self.episode_lengths)
        axes[1, 1].set_title('Episode Lengths')
        axes[1, 1].set_xlabel('Episode')
        axes[1, 1].set_ylabel('Steps')
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Training progress plot saved to {save_path}")
        
        plt.show()
    
    def get_policy_summary(self) -> Dict[str, Any]:
        """Get summary of learned policy"""
        if not self.q_table:
            return {}
        
        # Analyze Q-values
        all_q_values = []
        action_counts = [0] * self.action_size
        
        for state_key, q_values in self.q_table.items():
            all_q_values.extend(q_values)
            best_action = np.argmax(q_values)
            action_counts[best_action] += 1
        
        policy_summary = {
            'total_states': len(self.q_table),
            'action_distribution': {
                TrafficAction(i).name: count 
                for i, count in enumerate(action_counts)
            },
            'average_q_value': np.mean(all_q_values),
            'max_q_value': np.max(all_q_values),
            'min_q_value': np.min(all_q_values),
            'std_q_value': np.std(all_q_values)
        }
        
        return policy_summary


class AdvancedQLearningAgent(QLearningAgent):
    """Advanced Q-learning agent with additional features"""
    
    def __init__(self, 
                 state_size: int,
                 action_size: int,
                 config: Optional[QLearningConfig] = None):
        super().__init__(state_size, action_size, config)
        
        # Additional features for advanced agent
        self.eligibility_traces = defaultdict(lambda: np.zeros(action_size))
        self.replacing_traces = True
        self.trace_decay = 0.9
        self.alpha_decay = 0.999  # Learning rate decay
        
        # Adaptive learning rate
        self.adaptive_lr = True
        self.base_lr = self.config.learning_rate
        
        # Experience replay for off-policy learning
        self.replay_batch_size = 32
        
    def learn_sarsa(self, 
                   state: np.ndarray, 
                   action: TrafficAction, 
                   reward: float, 
                   next_state: np.ndarray, 
                   next_action: TrafficAction,
                   done: bool) -> float:
        """
        SARSA update with eligibility traces
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state
            next_action: Next action (for SARSA)
            done: Whether episode is done
            
        Returns:
            TD error
        """
        # Convert states to discrete representation
        state_key = self._discretize_state(state)
        next_state_key = self._discretize_state(next_state)
        
        # Get current Q-value
        current_q = self.q_table[state_key][action.value]
        
        # Calculate target Q-value (SARSA)
        if done:
            target_q = reward
        else:
            next_q = self.q_table[next_state_key][next_action.value]
            target_q = reward + self.config.discount_factor * next_q
        
        # Calculate TD error
        td_error = target_q - current_q
        
        # Adaptive learning rate
        if self.adaptive_lr:
            lr = self.base_lr * (self.alpha_decay ** len(self.episode_rewards))
        else:
            lr = self.config.learning_rate
        
        # Update eligibility traces
        self.eligibility_traces[state_key][action.value] += 1
        
        # Update all eligible states and actions
        for trace_state_key, trace_q_values in self.eligibility_traces.items():
            for trace_action, trace_value in enumerate(trace_q_values):
                if trace_value > 0:
                    self.q_table[trace_state_key][trace_action] += lr * td_error * trace_value
                    # Decay traces
                    self.eligibility_traces[trace_state_key][trace_action] *= self.config.discount_factor * self.trace_decay
        
        return td_error
    
    def clear_traces(self) -> None:
        """Clear eligibility traces (for new episodes)"""
        self.eligibility_traces.clear()


# Factory function for creating agents
def create_q_learning_agent(state_size: int, 
                          action_size: int,
                          agent_type: str = 'standard',
                          config: Optional[QLearningConfig] = None) -> QLearningAgent:
    """
    Factory function to create Q-learning agents
    
    Args:
        state_size: Dimension of state space
        action_size: Number of possible actions
        agent_type: Type of agent ('standard' or 'advanced')
        config: Agent configuration
        
    Returns:
        Configured Q-learning agent
    """
    if agent_type == 'advanced':
        return AdvancedQLearningAgent(state_size, action_size, config)
    else:
        return QLearningAgent(state_size, action_size, config)


# Utility functions for agent testing
def test_agent():
    """Test the Q-learning agent"""
    from traffic_signal_env import test_environment
    
    print("🤖 Testing Q-Learning Agent")
    print("=" * 50)
    
    # Create environment
    env = test_environment()
    
    # Create agent
    agent = create_q_learning_agent(
        state_size=env.get_state_space_size(),
        action_size=env.get_action_space_size()
    )
    
    print(f"Agent created with state_size={agent.state_size}, action_size={agent.action_size}")
    
    # Test action selection
    state = env.get_state_vector()
    action = agent.get_action(state, training=True)
    print(f"Selected action: {action.name}")
    
    # Test learning step
    next_state = env.get_state_vector()
    reward = 1.0
    loss = agent.learn(state, action, reward, next_state, False)
    print(f"Learning step completed. TD error: {loss:.4f}")
    
    # Test policy summary
    policy = agent.get_policy_summary()
    print(f"Policy summary: {policy}")
    
    return agent


if __name__ == "__main__":
    test_agent()
