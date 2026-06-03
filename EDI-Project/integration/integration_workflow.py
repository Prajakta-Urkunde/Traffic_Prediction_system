"""
System Orchestrator - Integration Workflow

This module orchestrates the complete traffic prediction system workflow:
Data Generation → Feature Processing → Prediction → Heatmap → Signal Optimization → Alerts

It provides a unified interface for running the complete system and ensures
all components communicate through APIs.
"""

import asyncio
import logging
import json
import os
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all system components
from data_generation.traffic_data_simulator import TrafficDataSimulator
from ml_models.violation_predictor import predict_violation
from heatmap_generator.risk_heatmap import ViolationRiskHeatmapGenerator, IntersectionData, HeatmapConfig
from reinforcement_learning.traffic_signal_env import create_traffic_signal_env
from reinforcement_learning.q_learning_agent import create_q_learning_agent
from road_network.network_model import create_sample_network
from alert_system.violation_alerts import ViolationAlertSystem, AlertConfig
from alert_system.message_display import MessageDisplayManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('integration/logs/orchestrator.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class SystemOrchestrator:
    """
    Main orchestrator for the complete traffic prediction system
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the system orchestrator
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._get_default_config()
        self.is_running = False
        self.start_time = datetime.now()
        
        # System components
        self.traffic_simulator = None
        self.violation_predictor = None
        self.heatmap_generator = None
        self.signal_env = None
        self.signal_agent = None
        self.road_network = None
        self.alert_system = None
        self.message_display = None
        
        # Workflow state
        self.workflow_state = {
            'last_data_generation': None,
            'last_feature_processing': None,
            'last_prediction': None,
            'last_heatmap_update': None,
            'last_optimization': None,
            'last_alert_check': None,
            'last_message_display': None
        }
        
        # Statistics
        self.statistics = {
            'total_workflows': 0,
            'successful_workflows': 0,
            'failed_workflows': 0,
            'component_status': {},
            'data_points_generated': 0,
            'features_processed': 0,
            'predictions_made': 0,
            'heatmaps_generated': 0,
            'optimizations_run': 0,
            'alerts_triggered': 0,
            'messages_displayed': 0,
            'average_workflow_time': 0,
            'last_workflow_time': None
        }
        
        logger.info("System orchestrator initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'data_generation': {
                'enabled': True,
                'num_intersections': 20,
                'time_steps': 30,
                'include_weather': True,
                'include_special_events': True,
                'output_format': 'csv',
                'save_to_database': False
            },
            'feature_processing': {
                'enabled': True,
                'train_test_split': 0.8,
                'feature_engineering': True,
                'normalization': 'standard',
                'encoding': 'label',
                'target_type': 'probability'
            },
            'prediction': {
                'enabled': True,
                'model_type': 'random_forest',
                'retrain': False,
                'save_model': True,
                'batch_prediction': True
            },
            'heatmap': {
                'enabled': True,
                'grid_size': 50,
                'interpolation_method': 'cubic',
                'color_scheme': 'viridis',
                'opacity': 0.7
            },
            'signal_optimization': {
                'enabled': True,
                'episodes_per_workflow': 50,
                'auto_optimize': True,
                'save_model': True
            },
            'alerts': {
                'enabled': True,
                'violation_threshold': 0.7,
                'enable_email': False,
                'enable_dashboard': True,
                'enable_authority': False
            },
            'message_display': {
                'enabled': True,
                'channels': ['digital_signage', 'mobile_app'],
                'auto_display': True
            },
            'api': {
                'host': 'localhost',
                'port': 8000,
                'enable_api_server': True,
                'enable_websocket': True
            }
        }
    
    async def initialize(self) -> bool:
        """
        Initialize all system components
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("🚀 Initializing system components...")
            
            # Initialize road network
            self.road_network = create_sample_network()
            self.statistics['component_status']['road_network'] = 'initialized'
            logger.info("✅ Road network initialized")
            
            # Initialize traffic simulator
            if self.config['data_generation']['enabled']:
                self.traffic_simulator = TrafficDataSimulator()
                self.statistics['component_status']['traffic_simulator'] = 'initialized'
                logger.info("✅ Traffic simulator initialized")
            
            # Initialize violation predictor
            if self.config['prediction']['enabled']:
                from ml_models.violation_predictor import TrafficViolationPredictor
                self.violation_predictor = TrafficViolationPredictor(
                    model_type=self.config['prediction']['model_type']
                )
                self.statistics['component_status']['violation_predictor'] = 'initialized'
                logger.info("✅ Violation predictor initialized")
            
            # Initialize heatmap generator
            if self.config['heatmap']['enabled']:
                heatmap_config = HeatmapConfig(
                    grid_size=self.config['heatmap']['grid_size'],
                    interpolation_method=self.config['heatmap']['interpolation_method'],
                    color_scheme=self.config['heatmap']['color_scheme'],
                    opacity=self.config['heatmap']['opacity']
                )
                self.heatmap_generator = ViolationRiskHeatmapGenerator(heatmap_config)
                self.statistics['component_status']['heatmap_generator'] = 'initialized'
                logger.info("✅ Heatmap generator initialized")
            
            # Initialize signal optimization
            if self.config['signal_optimization']['enabled']:
                self.signal_env = create_traffic_signal_env(self.road_network, 'INT_001')
                # Initialize the environment state
                self.signal_env.reset()
                self.signal_agent = create_q_learning_agent(
                    state_size=self.signal_env.get_state_space_size(),
                    action_size=self.signal_env.get_action_space_size()
                )
                self.statistics['component_status']['signal_optimization'] = 'initialized'
                logger.info("✅ Signal optimization initialized")
            
            # Initialize alert system
            if self.config['alerts']['enabled']:
                alert_config = AlertConfig(
                    violation_threshold=self.config['alerts']['violation_threshold'],
                    enable_email_alerts=self.config['alerts']['enable_email'],
                    enable_dashboard_alerts=self.config['alerts']['enable_dashboard']
                )
                self.alert_system = ViolationAlertSystem(alert_config)
                self.statistics['component_status']['alert_system'] = 'initialized'
                logger.info("✅ Alert system initialized")
            
            # Initialize message display
            if self.config['message_display']['enabled']:
                self.message_display = MessageDisplayManager()
                self.statistics['component_status']['message_display'] = 'initialized'
                logger.info("✅ Message display initialized")
            
            logger.info("🎉 All components initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize components: {e}")
            return False
    
    async def run_complete_workflow(self) -> Dict[str, Any]:
        """
        Run the complete workflow once
        
        Returns:
            Workflow results
        """
        workflow_start = time.time()
        workflow_results = {
            'workflow_id': f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'start_time': datetime.now(),
            'steps': {},
            'errors': [],
            'success': False
        }
        
        try:
            logger.info("🔄 Starting complete workflow...")
            
            # Step 1: Data Generation
            if self.config['data_generation']['enabled']:
                workflow_results['steps']['data_generation'] = await self._step_data_generation()
            else:
                workflow_results['steps']['data_generation'] = {'status': 'skipped'}
            
            # Step 2: Feature Processing (simplified for demo)
            if self.config['feature_processing']['enabled']:
                workflow_results['steps']['feature_processing'] = await self._step_feature_processing()
            else:
                workflow_results['steps']['feature_processing'] = {'status': 'skipped'}
            
            # Step 3: Prediction
            if self.config['prediction']['enabled']:
                workflow_results['steps']['prediction'] = await self._step_prediction()
            else:
                workflow_results['steps']['prediction'] = {'status': 'skipped'}
            
            # Step 4: Heatmap Generation
            if self.config['heatmap']['enabled']:
                workflow_results['steps']['heatmap'] = await self._step_heatmap_generation()
            else:
                workflow_results['steps']['heatmap'] = {'status': 'skipped'}
            
            # Step 5: Signal Optimization
            if self.config['signal_optimization']['enabled']:
                workflow_results['steps']['signal_optimization'] = await self._step_signal_optimization()
            else:
                workflow_results['steps']['signal_optimization'] = {'status': 'skipped'}
            
            # Step 6: Alert Checking
            if self.config['alerts']['enabled']:
                workflow_results['steps']['alerts'] = await self._step_alert_checking()
            else:
                workflow_results['steps']['alerts'] = {'status': 'skipped'}
            
            # Step 7: Message Display
            if self.config['message_display']['enabled']:
                workflow_results['steps']['message_display'] = await self._step_message_display()
            else:
                workflow_results['steps']['message_display'] = {'status': 'skipped'}
            
            workflow_results['success'] = True
            self.statistics['successful_workflows'] += 1
            
        except Exception as e:
            workflow_results['success'] = False
            workflow_results['errors'].append(str(e))
            self.statistics['failed_workflows'] += 1
            logger.error(f"❌ Workflow failed: {e}")
        
        finally:
            # Update statistics
            workflow_time = time.time() - workflow_start
            self.statistics['total_workflows'] += 1
            self.statistics['last_workflow_time'] = workflow_time
            
            if self.statistics['total_workflows'] > 0:
                total_time = (self.statistics['average_workflow_time'] * (self.statistics['total_workflows'] - 1) + workflow_time)
                self.statistics['average_workflow_time'] = total_time / self.statistics['total_workflows']
            
            workflow_results['end_time'] = datetime.now()
            workflow_results['duration'] = workflow_time
            
            # Log completion
            status = "✅ SUCCESS" if workflow_results['success'] else "❌ FAILED"
            logger.info(f"{status} Complete workflow completed in {workflow_time:.2f}s")
            
            # Log step results
            for step, result in workflow_results['steps'].items():
                if result.get('status') != 'skipped':
                    logger.info(f"   {step}: {result.get('status', 'unknown')} - {result.get('message', '')}")
            
            return workflow_results
    
    async def _step_data_generation(self) -> Dict[str, Any]:
        """Step 1: Data Generation"""
        try:
            logger.info("📊 Step 1: Data Generation")
            
            # Generate traffic data
            data = self.traffic_simulator.generate_data(
                num_intersections=self.config['data_generation']['num_intersections'],
                time_steps=self.config['data_generation']['time_steps'],
                include_weather=self.config['data_generation']['include_weather'],
                include_special_events=self.config['data_generation']['include_special_events']
            )
            
            # Save data
            output_dir = Path('data_generation/output')
            output_dir.mkdir(parents=True, exist_ok=True)
            
            csv_file = output_dir / 'traffic_data.csv'
            data.to_csv(csv_file, index=False)
            
            # Update statistics
            self.statistics['data_points_generated'] = len(data)
            self.workflow_state['last_data_generation'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Generated {len(data)} data points for {len(self.road_network.nodes)} intersections',
                'data_file': str(csv_file),
                'data_points': len(data),
                'intersections': len(self.road_network.nodes)
            }
            
            logger.info(f"   ✅ Data generation completed: {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Data generation failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_feature_processing(self) -> Dict[str, Any]:
        """Step 2: Feature Processing"""
        try:
            logger.info("⚙️ Step 2: Feature Processing")
            
            # For demo purposes, we'll use the existing data directly
            # In a real system, this would run the full ML pipeline
            
            # Update statistics
            self.workflow_state['last_feature_processing'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': 'Feature processing completed (simplified for demo)',
                'processed_data': len(self.road_network.nodes)
            }
            
            logger.info(f"   ✅ Feature processing completed: {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Feature processing failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_prediction(self) -> Dict[str, Any]:
        """Step 3: Prediction"""
        try:
            logger.info("🎯 Step 3: Prediction")
            
            # Make predictions for each intersection
            predictions = []
            for node_id, node in self.road_network.nodes.items():
                features = {
                    'vehicle_count': node.vehicle_count,
                    'average_speed': node.average_speed,
                    'congestion_level': node.congestion_level.value,
                    'weather_condition': 'clear',
                    'hour_of_day': datetime.now().hour
                }
                
                try:
                    probability = predict_violation(features)
                    node.violation_probability = probability
                    node._calculate_risk_score()
                    predictions.append(probability)
                except Exception as e:
                    logger.warning(f"   Warning: Prediction failed for {node.name}: {e}")
                    predictions.append(node.violation_probability)
            
            # Update statistics
            self.statistics['predictions_made'] = len(predictions)
            self.workflow_state['last_prediction'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Made {len(predictions)} predictions',
                'predictions': predictions,
                'average_probability': sum(predictions) / len(predictions) if predictions else 0
            }
            
            logger.info(f"   ✅ Prediction completed: {result['message']}")
            logger.info(f"   📊 Average probability: {result['average_probability']:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Prediction failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_heatmap_generation(self) -> Dict[str, Any]:
        """Step 4: Heatmap Generation"""
        try:
            logger.info("🗺️ Step 4: Heatmap Generation")
            
            # Clear existing intersections
            self.heatmap_generator.intersections.clear()
            
            # Add current intersections
            for node_id, node in self.road_network.nodes.items():
                intersection = IntersectionData(
                    intersection_id=node_id,
                    name=node.name,
                    latitude=node.latitude,
                    longitude=node.longitude,
                    violation_probability=node.violation_probability,
                    traffic_density=node.traffic_density,
                    vehicle_count=node.vehicle_count,
                    average_speed=node.average_speed,
                    congestion_level=node.congestion_level.value,
                    timestamp=datetime.now()
                )
                self.heatmap_generator.add_intersection(intersection)
            
            # Generate heatmap data
            heatmap_data = self.heatmap_generator.generate_heatmap_data()
            
            # Save heatmap
            output_dir = Path('heatmap_generator/output')
            output_dir.mkdir(parents=True, exist_ok=True)
            
            heatmap_file = output_dir / 'violation_heatmap.json'
            with open(heatmap_file, 'w') as f:
                json.dump(heatmap_data, f, indent=2, default=str)
            
            # Update statistics
            self.statistics['heatmaps_generated'] += 1
            self.workflow_state['last_heatmap_update'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Generated heatmap with {len(self.heatmap_generator.intersections)} intersections',
                'heatmap_file': str(heatmap_file),
                'bounds': heatmap_data['metadata']['bounds'],
                'max_risk': heatmap_data['metadata']['risk_statistics']['max_risk'],
                'avg_risk': heatmap_data['metadata']['risk_statistics']['mean_risk']
            }
            
            logger.info(f"   ✅ Heatmap generation completed: {result['message']}")
            logger.info(f"   📊 Max risk: {result['max_risk']:.3f}, Avg risk: {result['avg_risk']:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Heatmap generation failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_signal_optimization(self) -> Dict[str, Any]:
        """Step 5: Signal Optimization"""
        try:
            logger.info("🚦 Step 5: Signal Optimization")
            
            # Get current intersection metrics
            node = self.road_network.nodes.get('INT_001')
            if not node:
                return {'status': 'failed', 'error': 'Intersection INT_001 not found'}
            
            # Update environment
            self.signal_env.update_intersection_metrics('INT_001', node.vehicle_count, node.average_speed)
            
            # Run optimization
            training_rewards = []
            for episode in range(self.config['signal_optimization']['episodes_per_workflow']):
                state = self.signal_env.reset()
                episode_reward = 0
                
                for step in range(100):
                    action = self.signal_agent.get_action(state, training=True)
                    next_state, reward, done, info = self.signal_env.step(action)
                    
                    # Learn from experience
                    self.signal_agent.learn(state, action, reward, next_state, done)
                    
                    episode_reward += reward
                    state = next_state
                    
                    if done:
                        break
                
                training_rewards.append(episode_reward)
            
            # Calculate results
            import numpy as np
            avg_reward = np.mean(training_rewards) if training_rewards else 0
            final_reward = training_rewards[-1] if training_rewards else 0
            improvement = final_reward - training_rewards[0] if len(training_rewards) > 1 else 0
            
            # Update statistics
            self.statistics['optimizations_run'] += 1
            self.workflow_state['last_optimization'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Optimized signal with {self.config["signal_optimization"]["episodes_per_workflow"]} episodes',
                'episodes': self.config['signal_optimization']['episodes_per_workflow'],
                'average_reward': float(avg_reward),
                'final_reward': float(final_reward),
                'improvement': float(improvement)
            }
            
            logger.info(f"   ✅ Signal optimization completed: {result['message']}")
            logger.info(f"   📊 Average reward: {result['average_reward']:.3f}")
            logger.info(f"   📈 Improvement: {result['improvement']:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Signal optimization failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_alert_checking(self) -> Dict[str, Any]:
        """Step 6: Alert Checking"""
        try:
            logger.info("🚨 Step 6: Alert Checking")
            
            # Check each intersection for alert conditions
            alerts_triggered = 0
            high_risk_intersections = []
            
            for node_id, node in self.road_network.nodes.items():
                metrics = {
                    'intersection_id': node_id,
                    'name': node.name,
                    'coordinates': {'latitude': node.latitude, 'longitude': node.longitude},
                    'vehicle_count': node.vehicle_count,
                    'average_speed': node.average_speed,
                    'congestion_level': node.congestion_level.value,
                    'weather_condition': 'clear',
                    'violation_probability': node.violation_probability,
                    'traffic_density': node.traffic_density,
                    'risk_score': node.risk_score
                }
                
                # Update metrics in alert system
                await self.alert_system.update_intersection_metrics(node_id, metrics)
                
                # Check for alerts
                active_alerts = self.alert_system.get_active_alerts(node_id)
                if active_alerts:
                    alerts_triggered += len(active_alerts)
                    high_risk_intersections.extend([node_id])
            
            # Update statistics
            self.statistics['alerts_triggered'] += alerts_triggered
            self.workflow_state['last_alert_check'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Checked {len(self.road_network.nodes)} intersections for alerts',
                'alerts_triggered': alerts_triggered,
                'high_risk_intersections': len(set(high_risk_intersections)),
                'total_active_alerts': len(self.alert_system.get_active_alerts()),
                'alert_statistics': self.alert_system.get_alert_statistics()
            }
            
            logger.info(f"   ✅ Alert checking completed: {result['message']}")
            logger.info(f"   🚨 Alerts triggered: {result['alerts_triggered']}")
            logger.info(f"   📊 High risk intersections: {result['high_risk_intersections']}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Alert checking failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _step_message_display(self) -> Dict[str, Any]:
        """Step 7: Message Display"""
        try:
            logger.info("📺 Step 7: Message Display")
        
            # Get active alerts to display
            active_alerts = self.alert_system.get_active_alerts()
            displays_updated = 0
            
            for alert in active_alerts[:5]:  # Limit to 5 most recent alerts
                try:
                    await self.message_display.display_alert(alert)
                    displays_updated += 1
                except Exception as e:
                    logger.warning(f"   Warning: Failed to display alert {alert.alert_id}: {e}")
            
            # Update statistics
            self.statistics['messages_displayed'] += displays_updated
            self.workflow_state['last_message_display'] = datetime.now()
            
            result = {
                'status': 'success',
                'message': f'Displays updated for {displays_updated} alerts',
                'displays_updated': displays_updated,
                'total_active_alerts': len(active_alerts),
                'display_statistics': self.message_display.get_display_statistics()
            }
            
            logger.info(f"   ✅ Message display completed: {result['message']}")
            logger.info(f"   📺 Displays updated: {displays_updated}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Message display failed: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        uptime = datetime.now() - self.start_time
        success_rate = (self.statistics['successful_workflows'] / max(1, self.statistics['total_workflows'])) * 100
        
        return {
            'uptime': str(uptime),
            'total_workflows': self.statistics['total_workflows'],
            'successful_workflows': self.statistics['successful_workflows'],
            'failed_workflows': self.statistics['failed_workflows'],
            'success_rate': f"{success_rate:.1f}%",
            'average_workflow_time': f"{self.statistics['average_workflow_time']:.2f}s",
            'component_status': self.statistics['component_status'],
            'workflow_state': self.workflow_state,
            'statistics': self.statistics
        }
    
    def print_system_status(self) -> None:
        """Print current system status"""
        status = self.get_system_status()
        
        print("\n" + "="*60)
        print("🚦 TRAFFIC PREDICTION SYSTEM STATUS")
        print("="*60)
        print(f"⏰️  Uptime: {status['uptime']}")
        print(f"🔄  Total Workflows: {status['total_workflows']}")
        print(f"✅ Successful: {status['successful_workflows']}")
        print(f"❌ Failed: {status['failed_workflows']}")
        print(f"📊 Success Rate: {status['success_rate']}")
        print(f"⚡ Avg Workflow Time: {status['average_workflow_time']}")
        
        print("\n📊 Component Status:")
        for component, comp_status in status['component_status'].items():
            status_icon = "✅" if comp_status == 'initialized' else "❌"
            print(f"   {status_icon} {component}: {comp_status}")
        
        print("\n🔄 Workflow State:")
        for step, timestamp in status['workflow_state'].items():
            if timestamp:
                time_ago = datetime.now() - timestamp
                time_str = f"{time_ago.seconds // 60}m {time_ago.seconds % 60}s ago"
            else:
                time_str = "Not run yet"
            print(f"   {step}: {time_str}")
        
        print("\n📈 Statistics:")
        stats = status['statistics']
        print(f"   Data Points Generated: {stats.get('data_points_generated', 0)}")
        print(f"   Predictions Made: {stats.get('predictions_made', 0)}")
        print(f"   Heatmaps Generated: {stats.get('heatmaps_generated', 0)}")
        print(f"   Optimizations Run: {stats.get('optimizations_run', 0)}")
        print(f"   Alerts Triggered: {stats.get('alerts_triggered', 0)}")
        print(f"   Messages Displayed: {stats.get('messages_displayed', 0)}")
        
        print("="*60)


def main():
    """Main function to demonstrate the integration"""
    print("🚦 Traffic Prediction System Integration")
    print("="*50)
    
    # Create orchestrator
    orchestrator = SystemOrchestrator()
    
    try:
        # Initialize system
        if not asyncio.run(orchestrator.initialize()):
            print("❌ Failed to initialize system")
            return
        
        # Run a few workflows
        print(f"🔄 Running 3 integration workflows...")
        for i in range(3):
            print(f"  Workflow {i+1}/3")
            result = asyncio.run(orchestrator.run_complete_workflow())
            print(f"    Status: {result['success']}")
            print(f"    Duration: {result['duration']:.2f}s")
            print(f"    Errors: {len(result['errors'])}")
            time.sleep(2)  # Small delay between workflows
        
        # Print final status
        orchestrator.print_system_status()
        
        print("\n✅ Integration demonstration completed!")
        
    except Exception as e:
        print(f"❌ Integration failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
