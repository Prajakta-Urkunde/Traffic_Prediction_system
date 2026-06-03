"""
Training Script for Traffic Signal Control Agent

This script provides a complete training pipeline for the traffic signal
control reinforcement learning agent, including training, evaluation,
and visualization.
"""

import os
import sys
import logging
import argparse
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from road_network.network_model import create_sample_network
from .traffic_signal_env import create_traffic_signal_env, TrafficAction
from .q_learning_agent import create_q_learning_agent, QLearningConfig


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reinforcement_learning/logs/training.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class TrafficSignalTrainer:
    """Training pipeline for traffic signal control agent"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize trainer
        
        Args:
            config: Training configuration
        """
        self.config = config or self._get_default_config()
        
        # Create output directories
        os.makedirs('reinforcement_learning/models', exist_ok=True)
        os.makedirs('reinforcement_learning/results', exist_ok=True)
        os.makedirs('reinforcement_learning/logs', exist_ok=True)
        os.makedirs('reinforcement_learning/plots', exist_ok=True)
        
        # Initialize components
        self.network = None
        self.env = None
        self.agent = None
        
        # Training results
        self.training_results = {}
        self.evaluation_results = {}
        
        logger.info("Traffic signal trainer initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default training configuration"""
        return {
            'intersection_id': 'INT_001',
            'agent_type': 'standard',  # 'standard' or 'advanced'
            'max_episodes': 2000,
            'evaluation_episodes': 50,
            'save_freq': 100,
            'plot_freq': 50,
            
            # Environment config
            'env_config': {
                'max_green_time': 60,
                'min_green_time': 15,
                'yellow_time': 3,
                'all_red_time': 2,
                'time_step_duration': 5,
                'max_episode_steps': 1000,
                'congestion_weight': 0.6,
                'violation_weight': 0.4,
                'waiting_time_penalty': 0.1,
                'throughput_bonus': 0.2
            },
            
            # Agent config
            'agent_config': {
                'learning_rate': 0.1,
                'discount_factor': 0.95,
                'epsilon': 1.0,
                'epsilon_min': 0.01,
                'epsilon_decay': 0.995,
                'memory_size': 10000,
                'batch_size': 32,
                'double_q_learning': False,
                'prioritized_replay': False
            },
            
            # Training scenarios
            'training_scenarios': [
                {'name': 'normal', 'traffic_multiplier': 1.0},
                {'name': 'rush_hour', 'traffic_multiplier': 1.5},
                {'name': 'light_traffic', 'traffic_multiplier': 0.7}
            ]
        }
    
    def setup(self) -> None:
        """Setup training environment and agent"""
        logger.info("Setting up training environment...")
        
        # Create road network
        self.network = create_sample_network()
        
        # Create traffic signal environment
        self.env = create_traffic_signal_env(
            self.network,
            self.config['intersection_id'],
            self.config['env_config']
        )
        
        # Create Q-learning agent
        agent_config = QLearningConfig(**self.config['agent_config'])
        self.agent = create_q_learning_agent(
            state_size=self.env.get_state_space_size(),
            action_size=self.env.get_action_space_size(),
            agent_type=self.config['agent_type'],
            config=agent_config
        )
        
        logger.info(f"Setup complete: state_size={self.env.get_state_space_size()}, "
                   f"action_size={self.env.get_action_space_size()}")
    
    def train(self) -> Dict[str, Any]:
        """
        Train the traffic signal control agent
        
        Returns:
            Training results
        """
        logger.info("Starting training...")
        
        # Setup if not already done
        if self.env is None or self.agent is None:
            self.setup()
        
        # Training loop
        start_time = time.time()
        
        # Train agent
        training_results = self.agent.train(
            env=self.env,
            num_episodes=self.config['max_episodes'],
            save_path=f'reinforcement_learning/models/traffic_signal_agent'
        )
        
        training_results['training_time'] = time.time() - start_time
        self.training_results = training_results
        
        logger.info(f"Training completed in {training_results['training_time']:.2f} seconds")
        
        return training_results
    
    def evaluate(self, model_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate the trained agent
        
        Args:
            model_path: Path to trained model (uses latest if None)
            
        Returns:
            Evaluation results
        """
        logger.info("Starting evaluation...")
        
        # Setup if not already done
        if self.env is None or self.agent is None:
            self.setup()
        
        # Load trained model if provided
        if model_path and os.path.exists(model_path):
            self.agent.load_model(model_path)
            logger.info(f"Loaded model from {model_path}")
        elif os.path.exists('reinforcement_learning/models/traffic_signal_agent.pkl'):
            self.agent.load_model('reinforcement_learning/models/traffic_signal_agent.pkl')
            logger.info("Loaded latest trained model")
        
        # Evaluate agent
        evaluation_results = self.agent.evaluate(
            env=self.env,
            num_episodes=self.config['evaluation_episodes']
        )
        
        self.evaluation_results = evaluation_results
        
        logger.info(f"Evaluation completed. Average reward: {evaluation_results['average_reward']:.2f}")
        
        return evaluation_results
    
    def train_with_scenarios(self) -> Dict[str, Any]:
        """
        Train agent with multiple traffic scenarios
        
        Returns:
            Combined training results
        """
        logger.info("Starting multi-scenario training...")
        
        scenario_results = {}
        
        for scenario in self.config['training_scenarios']:
            logger.info(f"Training with scenario: {scenario['name']}")
            
            # Update environment config for scenario
            scenario_env_config = self.config['env_config'].copy()
            scenario_env_config['traffic_variation'] = scenario['traffic_multiplier']
            
            # Create scenario-specific environment
            scenario_env = create_traffic_signal_env(
                self.network,
                self.config['intersection_id'],
                scenario_env_config
            )
            
            # Train for this scenario
            episodes_per_scenario = self.config['max_episodes'] // len(self.config['training_scenarios'])
            
            scenario_training_results = self.agent.train(
                env=scenario_env,
                num_episodes=episodes_per_scenario,
                save_path=f"reinforcement_learning/models/agent_{scenario['name']}"
            )
            
            scenario_results[scenario['name']] = scenario_training_results
        
        # Combine results
        combined_results = {
            'scenarios': scenario_results,
            'total_episodes': sum(r['episodes'] for r in scenario_results.values()),
            'best_scenario': max(scenario_results.keys(), 
                               key=lambda k: scenario_results[k]['best_reward'])
        }
        
        self.training_results = combined_results
        
        return combined_results
    
    def visualize_results(self, save_plots: bool = True) -> None:
        """Visualize training and evaluation results"""
        logger.info("Creating visualizations...")
        
        # Create subplots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # Training rewards
        if hasattr(self.agent, 'episode_rewards') and self.agent.episode_rewards:
            axes[0, 0].plot(self.agent.episode_rewards)
            axes[0, 0].set_title('Training Rewards')
            axes[0, 0].set_xlabel('Episode')
            axes[0, 0].set_ylabel('Total Reward')
            axes[0, 0].grid(True)
            
            # Moving average
            if len(self.agent.episode_rewards) > 10:
                window = min(100, len(self.agent.episode_rewards) // 10)
                moving_avg = pd.Series(self.agent.episode_rewards).rolling(window=window).mean()
                axes[0, 0].plot(moving_avg, label='Moving Average', linewidth=2)
                axes[0, 0].legend()
        
        # Epsilon decay
        if hasattr(self.agent, 'epsilon_history') and self.agent.epsilon_history:
            axes[0, 1].plot(self.agent.epsilon_history)
            axes[0, 1].set_title('Epsilon (Exploration Rate)')
            axes[0, 1].set_xlabel('Episode')
            axes[0, 1].set_ylabel('Epsilon')
            axes[0, 1].grid(True)
        
        # Episode lengths
        if hasattr(self.agent, 'episode_lengths') and self.agent.episode_lengths:
            axes[0, 2].plot(self.agent.episode_lengths)
            axes[0, 2].set_title('Episode Lengths')
            axes[0, 2].set_xlabel('Episode')
            axes[0, 2].set_ylabel('Steps')
            axes[0, 2].grid(True)
        
        # Evaluation results
        if self.evaluation_results:
            eval_rewards = self.evaluation_results['total_rewards']
            axes[1, 0].hist(eval_rewards, bins=20, alpha=0.7)
            axes[1, 0].set_title('Evaluation Rewards Distribution')
            axes[1, 0].set_xlabel('Total Reward')
            axes[1, 0].set_ylabel('Frequency')
            axes[1, 0].grid(True)
            
            # Evaluation metrics
            metrics = ['average_reward', 'std_reward', 'average_length', 
                      'average_density', 'average_violation']
            values = [self.evaluation_results.get(m, 0) for m in metrics]
            
            bars = axes[1, 1].bar(metrics, values)
            axes[1, 1].set_title('Evaluation Metrics')
            axes[1, 1].set_ylabel('Value')
            axes[1, 1].tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                axes[1, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                               f'{value:.3f}', ha='center', va='bottom')
        
        # Policy analysis
        if hasattr(self.agent, 'get_policy_summary'):
            policy_summary = self.agent.get_policy_summary()
            if policy_summary and 'action_distribution' in policy_summary:
                actions = list(policy_summary['action_distribution'].keys())
                counts = list(policy_summary['action_distribution'].values())
                
                axes[1, 2].pie(counts, labels=actions, autopct='%1.1f%%')
                axes[1, 2].set_title('Learned Policy Distribution')
        
        plt.tight_layout()
        
        if save_plots:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            plot_path = f'reinforcement_learning/plots/training_results_{timestamp}.png'
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            logger.info(f"Results plot saved to {plot_path}")
        
        plt.show()
    
    def generate_report(self) -> str:
        """Generate comprehensive training report"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        report = f"""
# Traffic Signal Control Agent Training Report

**Generated:** {timestamp}

## Training Configuration

- **Intersection ID:** {self.config['intersection_id']}
- **Agent Type:** {self.config['agent_type']}
- **Max Episodes:** {self.config['max_episodes']}
- **Evaluation Episodes:** {self.config['evaluation_episodes']}

## Environment Configuration

- **Max Green Time:** {self.config['env_config']['max_green_time']}s
- **Min Green Time:** {self.config['env_config']['min_green_time']}s
- **Yellow Time:** {self.config['env_config']['yellow_time']}s
- **Time Step Duration:** {self.config['env_config']['time_step_duration']}s
- **Congestion Weight:** {self.config['env_config']['congestion_weight']}
- **Violation Weight:** {self.config['env_config']['violation_weight']}

## Agent Configuration

- **Learning Rate:** {self.config['agent_config']['learning_rate']}
- **Discount Factor:** {self.config['agent_config']['discount_factor']}
- **Initial Epsilon:** {self.config['agent_config']['epsilon']}
- **Final Epsilon:** {self.config['agent_config']['epsilon_min']}
- **Epsilon Decay:** {self.config['agent_config']['epsilon_decay']}
- **Double Q-Learning:** {self.config['agent_config']['double_q_learning']}

## Training Results

"""
        
        if self.training_results:
            if 'best_reward' in self.training_results:
                report += f"- **Best Reward:** {self.training_results['best_reward']:.2f}\n"
            if 'training_time' in self.training_results:
                report += f"- **Training Time:** {self.training_results['training_time']:.2f} seconds\n"
            if 'convergence_episode' in self.training_results:
                report += f"- **Convergence Episode:** {self.training_results['convergence_episode']}\n"
        
        report += "\n## Evaluation Results\n\n"
        
        if self.evaluation_results:
            report += f"- **Average Reward:** {self.evaluation_results['average_reward']:.2f}\n"
            report += f"- **Reward Standard Deviation:** {self.evaluation_results['std_reward']:.2f}\n"
            report += f"- **Average Episode Length:** {self.evaluation_results['average_length']:.2f}\n"
            report += f"- **Average Traffic Density:** {self.evaluation_results['average_density']:.3f}\n"
            report += f"- **Average Violation Probability:** {self.evaluation_results['average_violation']:.3f}\n"
        
        report += "\n## Policy Analysis\n\n"
        
        if hasattr(self.agent, 'get_policy_summary'):
            policy_summary = self.agent.get_policy_summary()
            if policy_summary:
                report += f"- **Total States Explored:** {policy_summary.get('total_states', 0)}\n"
                report += f"- **Average Q-Value:** {policy_summary.get('average_q_value', 0):.3f}\n"
                report += f"- **Max Q-Value:** {policy_summary.get('max_q_value', 0):.3f}\n"
                
                if 'action_distribution' in policy_summary:
                    report += "\n### Action Distribution\n"
                    for action, count in policy_summary['action_distribution'].items():
                        report += f"- **{action}:** {count}\n"
        
        report += "\n## Recommendations\n\n"
        
        if self.evaluation_results:
            avg_reward = self.evaluation_results['average_reward']
            if avg_reward > 10:
                report += "- ✅ **Excellent Performance:** Agent is performing well above baseline\n"
            elif avg_reward > 5:
                report += "- ⚠️ **Good Performance:** Agent shows promising results\n"
            else:
                report += "- ❌ **Poor Performance:** Consider adjusting hyperparameters\n"
            
            if self.evaluation_results['average_density'] < 0.3:
                report += "- ✅ **Low Congestion:** Agent effectively manages traffic flow\n"
            elif self.evaluation_results['average_density'] < 0.6:
                report += "- ⚠️ **Moderate Congestion:** Some optimization needed\n"
            else:
                report += "- ❌ **High Congestion:** Significant improvement required\n"
        
        # Save report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = f'reinforcement_learning/results/training_report_{timestamp}.md'
        
        with open(report_path, 'w') as f:
            f.write(report)
        
        logger.info(f"Training report saved to {report_path}")
        
        return report_path
    
    def run_complete_pipeline(self) -> Dict[str, Any]:
        """Run complete training and evaluation pipeline"""
        logger.info("Starting complete training pipeline...")
        
        # Setup
        self.setup()
        
        # Train
        training_results = self.train()
        
        # Evaluate
        evaluation_results = self.evaluate()
        
        # Visualize
        self.visualize_results()
        
        # Generate report
        report_path = self.generate_report()
        
        # Combine all results
        pipeline_results = {
            'training': training_results,
            'evaluation': evaluation_results,
            'report_path': report_path,
            'model_path': 'reinforcement_learning/models/traffic_signal_agent.pkl'
        }
        
        logger.info("Complete pipeline finished successfully!")
        
        return pipeline_results


def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train Traffic Signal Control Agent')
    parser.add_argument('--config', type=str, help='Path to configuration file')
    parser.add_argument('--episodes', type=int, default=2000, help='Number of training episodes')
    parser.add_argument('--agent-type', type=str, default='standard', 
                       choices=['standard', 'advanced'], help='Agent type')
    parser.add_argument('--scenario-training', action='store_true', 
                       help='Train with multiple scenarios')
    parser.add_argument('--evaluate-only', action='store_true', 
                       help='Only evaluate existing model')
    parser.add_argument('--model-path', type=str, 
                       help='Path to trained model for evaluation')
    
    args = parser.parse_args()
    
    # Load configuration
    config = None
    if args.config and os.path.exists(args.config):
        with open(args.config, 'r') as f:
            config = json.load(f)
    
    # Override config with command line arguments
    if config is None:
        config = {}
    
    config.update({
        'max_episodes': args.episodes,
        'agent_type': args.agent_type
    })
    
    # Create trainer
    trainer = TrafficSignalTrainer(config)
    
    try:
        if args.evaluate_only:
            # Evaluation only
            results = trainer.evaluate(args.model_path)
            print(f"Evaluation Results: {results}")
        else:
            # Complete training pipeline
            if args.scenario_training:
                results = trainer.train_with_scenarios()
            else:
                results = trainer.run_complete_pipeline()
            
            print(f"Training completed successfully!")
            print(f"Results: {results}")
    
    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise


if __name__ == "__main__":
    main()
