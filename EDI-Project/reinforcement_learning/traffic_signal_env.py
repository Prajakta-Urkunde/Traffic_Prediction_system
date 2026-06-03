"""
Reinforcement Learning Environment for Adaptive Traffic Signal Control

This module implements a gym-like environment for training RL agents
to optimize traffic signal timings based on real-time traffic conditions.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import logging
import random
from collections import defaultdict, deque
import pickle
import os

# Add parent directory to path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from road_network.network_model import RoadNetworkModel, IntersectionNode, SignalState

logger = logging.getLogger(__name__)


class SignalPhase(Enum):
    """Traffic signal phases"""
    NS_GREEN = "ns_green"      # North-South Green
    NS_YELLOW = "ns_yellow"    # North-South Yellow
    EW_GREEN = "ew_green"      # East-West Green
    EW_YELLOW = "ew_yellow"    # East-West Yellow
    ALL_RED = "all_red"        # All Red (transition)


class TrafficAction(Enum):
    """Traffic signal control actions"""
    INCREASE_GREEN = 0    # Increase green time by 5 seconds
    DECREASE_GREEN = 1    # Decrease green time by 5 seconds
    MAINTAIN_TIMING = 2   # Maintain current timing
    EXTEND_GREEN = 3       # Extend current green by 3 seconds
    SKIP_PHASE = 4         # Skip to next phase


@dataclass
class TrafficState:
    """Traffic state representation"""
    intersection_id: str
    traffic_density: float          # 0-1 scale
    violation_probability: float     # 0-1 scale
    current_phase: SignalPhase
    phase_timer: int               # seconds remaining in current phase
    vehicle_count_ns: int          # North-South vehicle count
    vehicle_count_ew: int          # East-West vehicle count
    average_speed_ns: float        # North-South average speed
    average_speed_ew: float        # East-West average speed
    queue_length_ns: int           # North-South queue length
    queue_length_ew: int           # East-West queue length
    waiting_time_ns: float         # North-South average waiting time
    waiting_time_ew: float         # East-West average waiting time
    hour_of_day: int              # 0-23
    day_of_week: int               # 0-6 (Monday=0)


@dataclass
class TrafficMetrics:
    """Traffic performance metrics"""
    total_vehicles: int
    average_speed: float
    total_waiting_time: float
    total_violations: int
    congestion_level: float
    throughput: float              # vehicles per minute
    efficiency_score: float        # 0-1 scale


class TrafficSignalEnvironment:
    """
    Reinforcement Learning Environment for Traffic Signal Control
    
    State Space: Multi-dimensional traffic state
    Action Space: Signal timing adjustments
    Reward: Combination of congestion reduction and violation reduction
    """
    
    def __init__(self, 
                 network: RoadNetworkModel,
                 intersection_id: str,
                 config: Optional[Dict[str, Any]] = None):
        """
        Initialize the traffic signal environment
        
        Args:
            network: Road network model
            intersection_id: Target intersection for control
            config: Environment configuration
        """
        self.network = network
        self.intersection_id = intersection_id
        self.config = config or self._get_default_config()
        
        # Environment parameters
        self.max_green_time = self.config['max_green_time']
        self.min_green_time = self.config['min_green_time']
        self.yellow_time = self.config['yellow_time']
        self.all_red_time = self.config['all_red_time']
        self.time_step_duration = self.config['time_step_duration']
        
        # Current state
        self.current_state: Optional[TrafficState] = None
        self.current_phase = SignalPhase.NS_GREEN
        self.phase_timer = 30  # seconds
        self.green_time_ns = 30  # seconds
        self.green_time_ew = 30  # seconds
        
        # Episode tracking
        self.episode_step = 0
        self.episode_reward = 0.0
        self.step_history = []
        self.reward_history = []
        
        # Traffic simulation
        self.traffic_generator = TrafficDataGenerator(self.config)
        self.metrics_calculator = TrafficMetricsCalculator()
        
        # Validation
        if intersection_id not in network.nodes:
            raise ValueError(f"Intersection {intersection_id} not found in network")
        
        logger.info(f"Traffic signal environment initialized for {intersection_id}")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default environment configuration"""
        return {
            'max_green_time': 60,      # Maximum green time in seconds
            'min_green_time': 15,      # Minimum green time in seconds
            'yellow_time': 3,          # Yellow phase duration
            'all_red_time': 2,         # All red phase duration
            'time_step_duration': 5,    # RL time step in seconds
            'max_episode_steps': 1000,   # Maximum steps per episode
            'congestion_weight': 0.6,   # Weight for congestion in reward
            'violation_weight': 0.4,    # Weight for violations in reward
            'waiting_time_penalty': 0.1, # Penalty for waiting time
            'throughput_bonus': 0.2,    # Bonus for throughput
            'traffic_variation': 0.3,    # Traffic flow variation
            'rush_hour_multiplier': 1.5, # Rush hour traffic multiplier
            'weather_impact': 0.2       # Weather impact on traffic
        }
    
    def reset(self) -> TrafficState:
        """
        Reset the environment to initial state
        
        Returns:
            Initial traffic state
        """
        # Reset episode tracking
        self.episode_step = 0
        self.episode_reward = 0.0
        self.step_history = []
        self.reward_history = []
        
        # Reset signal timing
        self.current_phase = SignalPhase.NS_GREEN
        self.phase_timer = self.green_time_ns
        self.green_time_ns = 30
        self.green_time_ew = 30
        
        # Generate initial traffic state
        self.current_state = self._generate_traffic_state()
        
        logger.info(f"Environment reset for {self.intersection_id}")
        return self.current_state
    
    def step(self, action: TrafficAction) -> Tuple[TrafficState, float, bool, Dict[str, Any]]:
        """
        Execute one step in the environment
        
        Args:
            action: Traffic signal control action
            
        Returns:
            Tuple of (next_state, reward, done, info)
        """
        if self.current_state is None:
            raise ValueError("Environment not reset. Call reset() first.")
        
        # Execute action
        self._execute_action(action)
        
        # Update traffic simulation
        self._update_traffic_simulation()
        
        # Generate new state
        next_state = self._generate_traffic_state()
        
        # Calculate reward
        reward = self._calculate_reward(self.current_state, next_state, action)
        
        # Check if episode is done
        done = self._is_episode_done()
        
        # Update tracking
        self.episode_step += 1
        self.episode_reward += reward
        self.step_history.append({
            'step': self.episode_step,
            'action': action,
            'state': self.current_state,
            'reward': reward,
            'next_state': next_state
        })
        self.reward_history.append(reward)
        
        # Info dictionary
        info = {
            'episode_step': self.episode_step,
            'episode_reward': self.episode_reward,
            'current_phase': self.current_phase.value,
            'phase_timer': self.phase_timer,
            'green_time_ns': self.green_time_ns,
            'green_time_ew': self.green_time_ew
        }
        
        # Update current state
        self.current_state = next_state
        
        return next_state, reward, done, info
    
    def _execute_action(self, action: TrafficAction) -> None:
        """Execute the traffic signal control action"""
        if action == TrafficAction.INCREASE_GREEN:
            if self.current_phase in [SignalPhase.NS_GREEN, SignalPhase.EW_GREEN]:
                if self.current_phase == SignalPhase.NS_GREEN:
                    self.green_time_ns = min(self.max_green_time, self.green_time_ns + 5)
                else:
                    self.green_time_ew = min(self.max_green_time, self.green_time_ew + 5)
                self.phase_timer += 5
        
        elif action == TrafficAction.DECREASE_GREEN:
            if self.current_phase in [SignalPhase.NS_GREEN, SignalPhase.EW_GREEN]:
                if self.current_phase == SignalPhase.NS_GREEN:
                    self.green_time_ns = max(self.min_green_time, self.green_time_ns - 5)
                else:
                    self.green_time_ew = max(self.min_green_time, self.green_time_ew - 5)
                self.phase_timer = max(0, self.phase_timer - 5)
        
        elif action == TrafficAction.MAINTAIN_TIMING:
            # No change to timing
            pass
        
        elif action == TrafficAction.EXTEND_GREEN:
            if self.current_phase in [SignalPhase.NS_GREEN, SignalPhase.EW_GREEN]:
                self.phase_timer += 3
        
        elif action == TrafficAction.SKIP_PHASE:
            # Skip to next phase
            self.phase_timer = 0
    
    def _update_traffic_simulation(self) -> None:
        """Update traffic simulation for one time step"""
        # Update phase timer
        self.phase_timer -= self.time_step_duration
        
        # Phase transition logic
        if self.phase_timer <= 0:
            self._transition_phase()
        
        # Update network traffic metrics
        self._update_network_metrics()
    
    def _transition_phase(self) -> None:
        """Transition to next signal phase"""
        phase_sequence = [
            SignalPhase.NS_GREEN,
            SignalPhase.NS_YELLOW,
            SignalPhase.ALL_RED,
            SignalPhase.EW_GREEN,
            SignalPhase.EW_YELLOW,
            SignalPhase.ALL_RED
        ]
        
        current_index = phase_sequence.index(self.current_phase)
        next_index = (current_index + 1) % len(phase_sequence)
        self.current_phase = phase_sequence[next_index]
        
        # Set phase timer based on new phase
        if self.current_phase == SignalPhase.NS_GREEN:
            self.phase_timer = self.green_time_ns
        elif self.current_phase == SignalPhase.EW_GREEN:
            self.phase_timer = self.green_time_ew
        elif self.current_phase in [SignalPhase.NS_YELLOW, SignalPhase.EW_YELLOW]:
            self.phase_timer = self.yellow_time
        else:  # ALL_RED
            self.phase_timer = self.all_red_time
    
    def _update_network_metrics(self) -> None:
        """Update traffic metrics in the network"""
        # Generate traffic flow based on current conditions
        traffic_data = self.traffic_generator.generate_traffic_step(
            self.current_state, self.current_phase, self.episode_step
        )
        
        # Update intersection metrics
        self.network.update_intersection_metrics(
            self.intersection_id,
            traffic_data['vehicle_count'],
            traffic_data['average_speed']
        )
    
    def _generate_traffic_state(self) -> TrafficState:
        """Generate current traffic state"""
        node = self.network.nodes[self.intersection_id]
        
        # Generate directional traffic data
        traffic_data = self.traffic_generator.generate_directional_traffic(
            node, self.current_phase, self.episode_step
        )
        
        return TrafficState(
            intersection_id=self.intersection_id,
            traffic_density=node.traffic_density,
            violation_probability=node.violation_probability,
            current_phase=self.current_phase,
            phase_timer=self.phase_timer,
            vehicle_count_ns=traffic_data['vehicle_count_ns'],
            vehicle_count_ew=traffic_data['vehicle_count_ew'],
            average_speed_ns=traffic_data['average_speed_ns'],
            average_speed_ew=traffic_data['average_speed_ew'],
            queue_length_ns=traffic_data['queue_length_ns'],
            queue_length_ew=traffic_data['queue_length_ew'],
            waiting_time_ns=traffic_data['waiting_time_ns'],
            waiting_time_ew=traffic_data['waiting_time_ew'],
            hour_of_day=traffic_data['hour_of_day'],
            day_of_week=traffic_data['day_of_week']
        )
    
    def _calculate_reward(self, 
                        prev_state: TrafficState, 
                        next_state: TrafficState, 
                        action: TrafficAction) -> float:
        """
        Calculate reward for the current action
        
        Reward components:
        1. Congestion reduction (negative reward for high congestion)
        2. Violation probability reduction
        3. Waiting time penalty
        4. Throughput bonus
        5. Action penalty for frequent changes
        """
        # Congestion reduction reward
        congestion_change = prev_state.traffic_density - next_state.traffic_density
        congestion_reward = congestion_change * self.config['congestion_weight']
        
        # Violation probability reduction reward
        violation_change = prev_state.violation_probability - next_state.violation_probability
        violation_reward = violation_change * self.config['violation_weight']
        
        # Waiting time penalty
        total_waiting = next_state.waiting_time_ns + next_state.waiting_time_ew
        waiting_penalty = -total_waiting * self.config['waiting_time_penalty']
        
        # Throughput bonus
        total_vehicles = next_state.vehicle_count_ns + next_state.vehicle_count_ew
        throughput_bonus = total_vehicles * self.config['throughput_bonus'] / 100
        
        # Action penalty (discourage frequent changes)
        action_penalty = 0
        if action in [TrafficAction.INCREASE_GREEN, TrafficAction.DECREASE_GREEN]:
            action_penalty = -0.1  # Small penalty for timing changes
        
        # Queue balance reward (encourage balanced queues)
        queue_diff = abs(next_state.queue_length_ns - next_state.queue_length_ew)
        queue_balance_reward = -queue_diff * 0.01
        
        # Total reward
        total_reward = (congestion_reward + violation_reward + 
                        waiting_penalty + throughput_bonus + 
                        action_penalty + queue_balance_reward)
        
        return total_reward
    
    def _is_episode_done(self) -> bool:
        """Check if the episode is done"""
        return self.episode_step >= self.config['max_episode_steps']
    
    def get_state_vector(self, state: Optional[TrafficState] = None) -> np.ndarray:
        """
        Convert traffic state to numerical vector for RL agent
        
        Args:
            state: Traffic state (uses current state if None)
            
        Returns:
            Numerical state vector
        """
        if state is None:
            state = self.current_state
        
        if state is None:
            raise ValueError("No state available")
        
        # One-hot encode signal phase
        phase_encoding = np.zeros(len(SignalPhase))
        phase_encoding[list(SignalPhase).index(state.current_phase)] = 1
        
        # Create state vector
        state_vector = np.array([
            state.traffic_density,
            state.violation_probability,
            state.phase_timer / 60.0,  # Normalize to 0-1
            state.vehicle_count_ns / 100.0,  # Normalize
            state.vehicle_count_ew / 100.0,
            state.average_speed_ns / 60.0,  # Normalize to 0-1
            state.average_speed_ew / 60.0,
            state.queue_length_ns / 50.0,  # Normalize
            state.queue_length_ew / 50.0,
            state.waiting_time_ns / 300.0,  # Normalize (5 minutes max)
            state.waiting_time_ew / 300.0,
            state.hour_of_day / 23.0,  # Normalize to 0-1
            state.day_of_week / 6.0,  # Normalize to 0-1
        ])
        
        # Combine with phase encoding
        full_state_vector = np.concatenate([state_vector, phase_encoding])
        
        return full_state_vector
    
    def get_action_space_size(self) -> int:
        """Get the size of the action space"""
        return len(TrafficAction)
    
    def get_state_space_size(self) -> int:
        """Get the size of the state space"""
        return len(self.get_state_vector())
    
    def render(self, mode: str = 'human') -> None:
        """Render the environment state"""
        if mode == 'human':
            print(f"\n=== Traffic Signal Environment ===")
            print(f"Intersection: {self.intersection_id}")
            print(f"Episode Step: {self.episode_step}")
            print(f"Episode Reward: {self.episode_reward:.2f}")
            
            if self.current_state:
                print(f"\nCurrent State:")
                print(f"  Traffic Density: {self.current_state.traffic_density:.3f}")
                print(f"  Violation Probability: {self.current_state.violation_probability:.3f}")
                print(f"  Current Phase: {self.current_state.current_phase.value}")
                print(f"  Phase Timer: {self.current_state.phase_timer}s")
                print(f"  NS Vehicles: {self.current_state.vehicle_count_ns}")
                print(f"  EW Vehicles: {self.current_state.vehicle_count_ew}")
                print(f"  NS Queue: {self.current_state.queue_length_ns}")
                print(f"  EW Queue: {self.current_state.queue_length_ew}")
                print(f"  NS Waiting Time: {self.current_state.waiting_time_ns:.1f}s")
                print(f"  EW Waiting Time: {self.current_state.waiting_time_ew:.1f}s")
            
            print(f"\nSignal Timing:")
            print(f"  NS Green Time: {self.green_time_ns}s")
            print(f"  EW Green Time: {self.green_time_ew}s")
            print("=" * 40)
    
    def get_episode_metrics(self) -> Dict[str, float]:
        """Get metrics for the current episode"""
        if not self.reward_history:
            return {}
        
        return {
            'total_reward': self.episode_reward,
            'average_reward': np.mean(self.reward_history),
            'min_reward': np.min(self.reward_history),
            'max_reward': np.max(self.reward_history),
            'reward_std': np.std(self.reward_history),
            'episode_length': self.episode_step,
            'final_traffic_density': self.current_state.traffic_density if self.current_state else 0,
            'final_violation_probability': self.current_state.violation_probability if self.current_state else 0
        }


class TrafficDataGenerator:
    """Generate realistic traffic data for simulation"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.rng = np.random.RandomState(42)
    
    def generate_traffic_step(self, 
                           prev_state: Optional[TrafficState], 
                           current_phase: SignalPhase, 
                           step: int) -> Dict[str, Any]:
        """Generate traffic data for one time step"""
        # Base traffic flow
        base_flow = self.rng.poisson(20)  # Average 20 vehicles per time step
        
        # Time-based variation
        hour = (step // 12) % 24  # Convert step to hour
        time_multiplier = self._get_time_multiplier(hour)
        
        # Phase-based flow
        phase_multiplier = self._get_phase_multiplier(current_phase)
        
        # Generate vehicle count
        vehicle_count = int(base_flow * time_multiplier * phase_multiplier)
        
        # Generate average speed based on congestion
        if prev_state:
            congestion_factor = 1 - prev_state.traffic_density
            base_speed = 50 * congestion_factor  # Max 50 km/h
        else:
            base_speed = 40
        
        average_speed = max(10, base_speed + self.rng.normal(0, 5))
        
        return {
            'vehicle_count': max(0, vehicle_count),
            'average_speed': min(60, max(5, average_speed)),
            'hour_of_day': hour,
            'day_of_week': (step // 288) % 7  # 288 steps per day
        }
    
    def generate_directional_traffic(self, 
                                 node: IntersectionNode, 
                                 current_phase: SignalPhase, 
                                 step: int) -> Dict[str, Any]:
        """Generate directional traffic data"""
        hour = (step // 12) % 24
        
        # Base traffic for each direction
        base_ns = self.rng.poisson(15)  # North-South
        base_ew = self.rng.poisson(12)  # East-West
        
        # Rush hour effects
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
            base_ns = int(base_ns * 1.8)
            base_ew = int(base_ew * 1.6)
        
        # Phase-based effects
        if current_phase == SignalPhase.NS_GREEN:
            # North-South gets green, vehicles move faster
            speed_ns = min(50, node.average_speed + 10)
            speed_ew = max(5, node.average_speed - 15)
            queue_ns = max(0, self.rng.poisson(2))
            queue_ew = max(0, self.rng.poisson(8))
        elif current_phase == SignalPhase.EW_GREEN:
            # East-West gets green
            speed_ns = max(5, node.average_speed - 15)
            speed_ew = min(50, node.average_speed + 10)
            queue_ns = max(0, self.rng.poisson(8))
            queue_ew = max(0, self.rng.poisson(2))
        else:
            # Yellow or Red - both directions slow
            speed_ns = max(5, node.average_speed - 20)
            speed_ew = max(5, node.average_speed - 20)
            queue_ns = max(0, self.rng.poisson(10))
            queue_ew = max(0, self.rng.poisson(10))
        
        # Calculate waiting times
        waiting_ns = queue_ns * 2.5  # 2.5 seconds per vehicle
        waiting_ew = queue_ew * 2.5
        
        return {
            'vehicle_count_ns': base_ns,
            'vehicle_count_ew': base_ew,
            'average_speed_ns': speed_ns,
            'average_speed_ew': speed_ew,
            'queue_length_ns': queue_ns,
            'queue_length_ew': queue_ew,
            'waiting_time_ns': waiting_ns,
            'waiting_time_ew': waiting_ew,
            'hour_of_day': hour,
            'day_of_week': (step // 288) % 7
        }
    
    def _get_time_multiplier(self, hour: int) -> float:
        """Get traffic multiplier based on time of day"""
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
            return 1.8
        elif 10 <= hour <= 16:  # Business hours
            return 1.2
        elif 20 <= hour <= 23:  # Evening
            return 0.8
        else:  # Night
            return 0.4
    
    def _get_phase_multiplier(self, phase: SignalPhase) -> float:
        """Get traffic multiplier based on signal phase"""
        if phase in [SignalPhase.NS_GREEN, SignalPhase.EW_GREEN]:
            return 1.2  # Vehicles move during green
        elif phase in [SignalPhase.NS_YELLOW, SignalPhase.EW_YELLOW]:
            return 0.6  # Some movement during yellow
        else:  # ALL_RED
            return 0.1  # Minimal movement during red


class TrafficMetricsCalculator:
    """Calculate traffic performance metrics"""
    
    def calculate_metrics(self, state: TrafficState) -> TrafficMetrics:
        """Calculate comprehensive traffic metrics"""
        total_vehicles = state.vehicle_count_ns + state.vehicle_count_ew
        avg_speed = (state.average_speed_ns + state.average_speed_ew) / 2
        total_waiting = state.waiting_time_ns + state.waiting_time_ew
        
        # Calculate congestion level
        congestion = max(0, min(1, state.traffic_density))
        
        # Calculate throughput (vehicles per minute)
        throughput = total_vehicles / 5  # 5-second time steps
        
        # Calculate efficiency score
        efficiency = self._calculate_efficiency(state)
        
        return TrafficMetrics(
            total_vehicles=total_vehicles,
            average_speed=avg_speed,
            total_waiting_time=total_waiting,
            total_violations=int(state.violation_probability * total_vehicles),
            congestion_level=congestion,
            throughput=throughput,
            efficiency_score=efficiency
        )
    
    def _calculate_efficiency(self, state: TrafficState) -> float:
        """Calculate traffic efficiency score (0-1)"""
        # Speed efficiency
        speed_efficiency = min(1, state.average_speed_ns / 50) * 0.3 + \
                          min(1, state.average_speed_ew / 50) * 0.3
        
        # Queue efficiency (lower is better)
        queue_efficiency = max(0, 1 - (state.queue_length_ns + state.queue_length_ew) / 100) * 0.2
        
        # Waiting time efficiency (lower is better)
        waiting_efficiency = max(0, 1 - (state.waiting_time_ns + state.waiting_time_ew) / 600) * 0.2
        
        return speed_efficiency + queue_efficiency + waiting_efficiency


# Environment factory function
def create_traffic_signal_env(network: RoadNetworkModel, 
                           intersection_id: str,
                           config: Optional[Dict[str, Any]] = None) -> TrafficSignalEnvironment:
    """
    Factory function to create traffic signal environment
    
    Args:
        network: Road network model
        intersection_id: Target intersection
        config: Environment configuration
        
    Returns:
        Configured traffic signal environment
    """
    return TrafficSignalEnvironment(network, intersection_id, config)


# Utility functions for environment testing
def test_environment():
    """Test the traffic signal environment"""
    from road_network.network_model import create_sample_network
    
    print("🚦 Testing Traffic Signal Environment")
    print("=" * 50)
    
    # Create sample network
    network = create_sample_network()
    
    # Create environment
    env = create_traffic_signal_env(network, 'INT_001')
    
    print(f"State space size: {env.get_state_space_size()}")
    print(f"Action space size: {env.get_action_space_size()}")
    
    # Test episode
    state = env.reset()
    total_reward = 0
    
    for step in range(10):
        # Random action
        action = random.choice(list(TrafficAction))
        
        # Step environment
        next_state, reward, done, info = env.step(action)
        total_reward += reward
        
        print(f"Step {step}: Action={action.name}, Reward={reward:.2f}")
        
        if done:
            break
        
        state = next_state
    
    # Get episode metrics
    metrics = env.get_episode_metrics()
    print(f"\nEpisode Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value:.3f}")
    
    print(f"\nTotal Reward: {total_reward:.2f}")
    
    return env


if __name__ == "__main__":
    test_environment()
