import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO, A2C, DQN
from stable_baselines3.common.vec_env import DummyVecEnv
import torch
import torch.nn as nn
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import pandas as pd
from collections import deque
import random

from app.schemas.signals import SignalControlRequest, SignalOptimizationResult, SignalPhase


class TrafficSignalEnv(gym.Env):
    """Custom environment for traffic signal control using reinforcement learning"""
    
    def __init__(self, intersection_config: Dict[str, Any]):
        super().__init__()
        
        self.intersection_config = intersection_config
        self.max_vehicles = intersection_config.get('max_vehicles', 100)
        self.num_phases = intersection_config.get('num_phases', 4)
        self.phase_duration = intersection_config.get('phase_duration', 60)
        self.yellow_duration = intersection_config.get('yellow_duration', 3)
        
        # Action space: select next phase (0 to num_phases-1)
        self.action_space = spaces.Discrete(self.num_phases)
        
        # Observation space: traffic state
        self.observation_space = spaces.Box(
            low=0,
            high=self.max_vehicles,
            shape=(self.num_phases * 2 + 4,),  # queue_length + waiting_time per phase + time_features
            dtype=np.float32
        )
        
        # State variables
        self.current_phase = 0
        self.phase_timer = 0
        self.traffic_queues = np.zeros(self.num_phases)
        self.waiting_times = np.zeros(self.num_phases)
        self.total_vehicles_served = 0
        self.total_waiting_time = 0
        self.episode_step = 0
        self.max_episode_steps = 1000
        
        # Traffic generation parameters
        self.traffic_rate = intersection_config.get('traffic_rate', 0.5)
        self.peak_hours = intersection_config.get('peak_hours', [(7, 9), (17, 19)])
        
    def reset(self, seed=None, options=None):
        """Reset the environment to initial state"""
        super().reset(seed=seed)
        
        self.current_phase = 0
        self.phase_timer = 0
        self.traffic_queues = np.random.poisson(10, self.num_phases)
        self.waiting_times = np.zeros(self.num_phases)
        self.total_vehicles_served = 0
        self.total_waiting_time = 0
        self.episode_step = 0
        
        return self._get_observation(), {}
    
    def step(self, action):
        """Execute one time step"""
        self.episode_step += 1
        
        # Change phase if action is different from current phase
        if action != self.current_phase:
            # Yellow transition
            self.phase_timer += self.yellow_duration
            self.current_phase = action
        else:
            self.phase_timer += 1
        
        # Update traffic dynamics
        self._update_traffic()
        
        # Calculate reward
        reward = self._calculate_reward()
        
        # Check if episode is done
        done = self.episode_step >= self.max_episode_steps
        
        # Get observation
        observation = self._get_observation()
        
        info = {
            'total_vehicles_served': self.total_vehicles_served,
            'average_waiting_time': self.total_waiting_time / max(1, self.total_vehicles_served),
            'current_phase': self.current_phase,
            'phase_timer': self.phase_timer
        }
        
        return observation, reward, done, False, info
    
    def _get_observation(self):
        """Get current observation"""
        # Time features
        hour = datetime.now().hour
        day_of_week = datetime.now().weekday()
        is_weekend = 1 if day_of_week >= 5 else 0
        is_peak_hour = 1 if self._is_peak_hour(hour) else 0
        
        # Combine all features
        observation = np.concatenate([
            self.traffic_queues / self.max_vehicles,  # Normalize queue lengths
            self.waiting_times / 300,  # Normalize waiting times (max 5 minutes)
            [hour / 24, day_of_week / 7, is_weekend, is_peak_hour]  # Time features
        ])
        
        return observation.astype(np.float32)
    
    def _update_traffic(self):
        """Update traffic queues and waiting times"""
        # Generate new vehicles based on traffic rate
        for phase in range(self.num_phases):
            # Poisson arrival process
            arrivals = np.random.poisson(self.traffic_rate * 5)  # 5-second interval
            self.traffic_queues[phase] += arrivals
        
        # Service vehicles in current phase
        if self.phase_timer >= self.yellow_duration:
            # Green phase - service vehicles
            service_rate = 2.0  # vehicles per second during green
            vehicles_served = min(
                int(service_rate * (self.phase_timer - self.yellow_duration)),
                self.traffic_queues[self.current_phase]
            )
            
            self.traffic_queues[self.current_phase] -= vehicles_served
            self.total_vehicles_served += vehicles_served
        
        # Update waiting times
        for phase in range(self.num_phases):
            if phase == self.current_phase and self.phase_timer >= self.yellow_duration:
                # Vehicles in green phase are being served
                self.waiting_times[phase] = max(0, self.waiting_times[phase] - 5)
            else:
                # Vehicles in red/yellow phases wait
                self.waiting_times[phase] += 5
        
        self.total_waiting_time += np.sum(self.waiting_times)
    
    def _calculate_reward(self):
        """Calculate reward based on current state"""
        # Primary reward: minimize total waiting time
        waiting_penalty = -np.sum(self.waiting_times) / 100
        
        # Secondary reward: balance queue lengths
        queue_balance_penalty = -np.std(self.traffic_queues) / 10
        
        # Tertiary reward: penalize frequent phase changes
        phase_change_penalty = 0
        if self.phase_timer < self.yellow_duration:
            phase_change_penalty = -5
        
        total_reward = waiting_penalty + queue_balance_penalty + phase_change_penalty
        
        return total_reward
    
    def _is_peak_hour(self, hour):
        """Check if current hour is peak hour"""
        for start, end in self.peak_hours:
            if start <= hour <= end:
                return True
        return False


class SignalControlAgent:
    """Reinforcement learning agent for traffic signal control"""
    
    def __init__(self, model_path: str = "./models"):
        self.model_path = model_path
        self.env = None
        self.model = None
        self.logger = logging.getLogger(__name__)
        
    def create_environment(self, intersection_config: Dict[str, Any]) -> TrafficSignalEnv:
        """Create traffic signal environment"""
        self.env = TrafficSignalEnv(intersection_config)
        return self.env
    
    def train_agent(self, intersection_config: Dict[str, Any], 
                   total_timesteps: int = 100000) -> Dict[str, Any]:
        """Train the RL agent"""
        try:
            self.logger.info("Starting RL agent training...")
            
            # Create environment
            env = self.create_environment(intersection_config)
            env = DummyVecEnv([lambda: env])
            
            # Create and train model
            self.model = PPO(
                "MlpPolicy",
                env,
                learning_rate=0.0003,
                n_steps=2048,
                batch_size=64,
                n_epochs=10,
                gamma=0.99,
                verbose=1,
                tensorboard_log="./tensorboard/"
            )
            
            # Train the model
            self.model.learn(total_timesteps=total_timesteps)
            
            # Save the model
            self._save_model()
            
            self.logger.info("RL agent training completed")
            
            return {
                'status': 'success',
                'total_timesteps': total_timesteps,
                'model_path': f"{self.model_path}/signal_control_model"
            }
            
        except Exception as e:
            self.logger.error(f"Error training RL agent: {e}")
            raise
    
    def optimize_signal_timing(self, request: SignalControlRequest) -> SignalOptimizationResult:
        """Optimize signal timing using trained RL agent"""
        try:
            if self.model is None:
                self.load_model()
            
            # Create environment with current traffic conditions
            intersection_config = {
                'max_vehicles': 100,
                'num_phases': 4,
                'phase_duration': 60,
                'yellow_duration': 3,
                'traffic_rate': request.traffic_conditions.get('traffic_rate', 0.5)
            }
            
            env = self.create_environment(intersection_config)
            
            # Get current state
            observation = env.reset()[0]
            
            # Run simulation for multiple steps to find optimal policy
            total_reward = 0
            phase_actions = []
            
            for step in range(100):  # Simulate 100 steps
                action, _ = self.model.predict(observation, deterministic=True)
                phase_actions.append(int(action))
                
                observation, reward, done, _, info = env.step(action)
                total_reward += reward
                
                if done:
                    break
            
            # Analyze results
            optimal_phases = self._analyze_phase_sequence(phase_actions)
            expected_improvement = self._calculate_expected_improvement(total_reward)
            
            return SignalOptimizationResult(
                intersection_id=request.intersection_id,
                optimization_id=f"opt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                recommended_phases=optimal_phases,
                expected_improvement=expected_improvement,
                optimization_score=float(total_reward / 100),
                confidence=0.85,
                execution_time=0.5,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            self.logger.error(f"Error optimizing signal timing: {e}")
            raise
    
    def _analyze_phase_sequence(self, phase_actions: List[int]) -> List[Dict[str, Any]]:
        """Analyze the optimal phase sequence"""
        from collections import Counter
        
        phase_counts = Counter(phase_actions)
        total_phases = len(phase_actions)
        
        recommended_phases = []
        for phase_id, count in phase_counts.items():
            recommended_phases.append({
                'phase_id': phase_id,
                'phase_name': f"Phase_{phase_id}",
                'duration': int((count / total_phases) * 240),  # Total cycle time
                'frequency': count / total_phases
            })
        
        return recommended_phases
    
    def _calculate_expected_improvement(self, total_reward: float) -> Dict[str, float]:
        """Calculate expected improvement metrics"""
        # Normalize reward to improvement percentage
        improvement_score = max(0, min(100, (total_reward + 1000) / 20))
        
        return {
            'delay_reduction': improvement_score * 0.3,
            'queue_reduction': improvement_score * 0.4,
            'throughput_increase': improvement_score * 0.3,
            'fuel_savings': improvement_score * 0.2
        }
    
    def _save_model(self):
        """Save the trained RL model"""
        try:
            import os
            os.makedirs(self.model_path, exist_ok=True)
            
            if self.model is not None:
                self.model.save(f"{self.model_path}/signal_control_model")
                
            self.logger.info("RL model saved successfully")
        except Exception as e:
            self.logger.error(f"Error saving RL model: {e}")
    
    def load_model(self):
        """Load a pre-trained RL model"""
        try:
            self.model = PPO.load(f"{self.model_path}/signal_control_model")
            self.logger.info("RL model loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading RL model: {e}")
            raise
