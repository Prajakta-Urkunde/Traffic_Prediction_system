"""
Traffic Simulation Loop

This module runs a continuous simulation loop that updates traffic data,
predicts violations, updates heatmaps, optimizes signals, and triggers alerts.
Runs every 5 minutes with comprehensive logging.
"""

import asyncio
import logging
import time
import json
import os
import sys
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import traceback

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_generation.traffic_data_simulator import TrafficDataSimulator
from ml_models.violation_predictor import predict_violation
from heatmap_generator.risk_heatmap import ViolationRiskHeatmapGenerator, IntersectionData, HeatmapConfig
from reinforcement_learning.traffic_signal_env import create_traffic_signal_env
from reinforcement_learning.q_learning_agent import create_q_learning_agent
from road_network.network_model import create_sample_network
from alert_system.violation_alerts import ViolationAlertSystem, AlertConfig, AlertSeverity
from alert_system.message_display import MessageDisplayManager

# Setup logging
import os
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'simulation.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class TrafficSimulationLoop:
    """
    Main simulation loop for traffic prediction system
    """
    
    def __init__(self, simulation_interval: int = 300):
        """
        Initialize simulation loop
        
        Args:
            simulation_interval: Interval in seconds (default: 300 = 5 minutes)
        """
        self.simulation_interval = simulation_interval
        self.is_running = False
        self.cycle_count = 0
        self.start_time = datetime.now()
        
        # System components
        self.traffic_simulator = None
        self.heatmap_generator = None
        self.signal_env = None
        self.signal_agent = None
        self.alert_system = None
        self.message_display = None
        self.road_network = None
        
        # Simulation statistics
        self.statistics = {
            'total_cycles': 0,
            'successful_cycles': 0,
            'failed_cycles': 0,
            'total_alerts': 0,
            'total_optimizations': 0,
            'average_processing_time': 0,
            'last_cycle_time': None,
            'error_count': 0,
            'component_status': {}
        }
        
        # Simulation configuration
        self.config = {
            'enable_traffic_simulation': True,
            'enable_violation_prediction': True,
            'enable_heatmap_generation': True,
            'enable_signal_optimization': True,
            'enable_alert_system': True,
            'enable_message_display': True,
            'save_data': True,
            'verbose_logging': True,
            'max_concurrent_optimizations': 3,
            'alert_threshold': 0.7,
            'optimization_episodes': 50,
            'data_variation': 0.3  # Random variation in data
        }
        
        logger.info(f"Traffic simulation loop initialized (interval: {simulation_interval}s)")
    
    async def initialize(self) -> bool:
        """
        Initialize all system components
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("🚀 Initializing simulation components...")
            
            # Initialize traffic simulator
            if self.config['enable_traffic_simulation']:
                self.traffic_simulator = TrafficDataSimulator()
                self.statistics['component_status']['traffic_simulator'] = 'initialized'
                logger.info("✅ Traffic simulator initialized")
            
            # Initialize road network
            self.road_network = create_sample_network()
            self.statistics['component_status']['road_network'] = 'initialized'
            logger.info("✅ Road network initialized")
            
            # Initialize heatmap generator
            if self.config['enable_heatmap_generation']:
                heatmap_config = HeatmapConfig(
                    grid_size=40,
                    interpolation_method='cubic',
                    color_scheme='viridis',
                    opacity=0.7
                )
                self.heatmap_generator = ViolationRiskHeatmapGenerator(heatmap_config)
                self.statistics['component_status']['heatmap_generator'] = 'initialized'
                logger.info("✅ Heatmap generator initialized")
            
            # Initialize signal optimization
            if self.config['enable_signal_optimization']:
                self.signal_env = create_traffic_signal_env(self.road_network, 'INT_001')
                self.signal_agent = create_q_learning_agent(
                    state_size=self.signal_env.get_state_space_size(),
                    action_size=self.signal_env.get_action_space_size()
                )
                self.statistics['component_status']['signal_optimization'] = 'initialized'
                logger.info("✅ Signal optimization initialized")
            
            # Initialize alert system
            if self.config['enable_alert_system']:
                alert_config = AlertConfig(
                    violation_threshold=self.config['alert_threshold'],
                    enable_email_alerts=False,  # Disable emails in simulation
                    enable_dashboard_alerts=True
                )
                self.alert_system = ViolationAlertSystem(alert_config)
                self.statistics['component_status']['alert_system'] = 'initialized'
                logger.info("✅ Alert system initialized")
            
            # Initialize message display
            if self.config['enable_message_display']:
                self.message_display = MessageDisplayManager()
                self.statistics['component_status']['message_display'] = 'initialized'
                logger.info("✅ Message display initialized")
            
            logger.info("🎉 All components initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize components: {e}")
            traceback.print_exc()
            return False
    
    async def run_cycle(self) -> Dict[str, Any]:
        """
        Run one complete simulation cycle
        
        Returns:
            Cycle results
        """
        cycle_start = time.time()
        cycle_results = {
            'cycle_number': self.cycle_count + 1,
            'start_time': datetime.now(),
            'steps': {},
            'errors': [],
            'success': False
        }
        
        try:
            logger.info(f"🔄 Starting simulation cycle {cycle_results['cycle_number']}")
            
            # Step 1: Update traffic data
            if self.config['enable_traffic_simulation'] and self.traffic_simulator:
                cycle_results['steps']['traffic_simulation'] = await self._update_traffic_data()
            else:
                cycle_results['steps']['traffic_simulation'] = {'status': 'skipped'}
            
            # Step 2: Predict violation probabilities
            if self.config['enable_violation_prediction']:
                cycle_results['steps']['violation_prediction'] = await self._predict_violations()
            else:
                cycle_results['steps']['violation_prediction'] = {'status': 'skipped'}
            
            # Step 3: Update heatmap
            if self.config['enable_heatmap_generation'] and self.heatmap_generator:
                cycle_results['steps']['heatmap_generation'] = await self._update_heatmap()
            else:
                cycle_results['steps']['heatmap_generation'] = {'status': 'skipped'}
            
            # Step 4: Run signal optimization
            if self.config['enable_signal_optimization'] and self.signal_env and self.signal_agent:
                cycle_results['steps']['signal_optimization'] = await self._run_signal_optimization()
            else:
                cycle_results['steps']['signal_optimization'] = {'status': 'skipped'}
            
            # Step 5: Check for alerts
            if self.config['enable_alert_system'] and self.alert_system:
                cycle_results['steps']['alert_checking'] = await self._check_for_alerts()
            else:
                cycle_results['steps']['alert_checking'] = {'status': 'skipped'}
            
            # Step 6: Update message displays
            if self.config['enable_message_display'] and self.message_display:
                cycle_results['steps']['message_display'] = await self._update_message_displays()
            else:
                cycle_results['steps']['message_display'] = {'status': 'skipped'}
            
            # Step 7: Save data
            if self.config['save_data']:
                cycle_results['steps']['data_saving'] = await self._save_cycle_data(cycle_results)
            else:
                cycle_results['steps']['data_saving'] = {'status': 'skipped'}
            
            cycle_results['success'] = True
            self.statistics['successful_cycles'] += 1
            
        except Exception as e:
            cycle_results['success'] = False
            cycle_results['errors'].append(str(e))
            self.statistics['failed_cycles'] += 1
            self.statistics['error_count'] += 1
            logger.error(f"❌ Cycle {cycle_results['cycle_number']} failed: {e}")
            traceback.print_exc()
        
        finally:
            # Update statistics
            cycle_time = time.time() - cycle_start
            self.statistics['total_cycles'] += 1
            self.statistics['last_cycle_time'] = cycle_time
            
            # Update average processing time
            if self.statistics['total_cycles'] > 0:
                total_time = (self.statistics['average_processing_time'] * (self.statistics['total_cycles'] - 1) + cycle_time)
                self.statistics['average_processing_time'] = total_time / self.statistics['total_cycles']
            
            cycle_results['end_time'] = datetime.now()
            cycle_results['duration'] = cycle_time
            
            # Log cycle completion
            status = "✅ SUCCESS" if cycle_results['success'] else "❌ FAILED"
            logger.info(f"{status} Cycle {cycle_results['cycle_number']} completed in {cycle_time:.2f}s")
            
            # Log step results
            if self.config['verbose_logging']:
                for step, result in cycle_results['steps'].items():
                    if result.get('status') != 'skipped':
                        logger.info(f"   {step}: {result.get('status', 'unknown')} - {result.get('message', '')}")
            
            self.cycle_count += 1
        
        return cycle_results
    
    async def _update_traffic_data(self) -> Dict[str, Any]:
        """Step 1: Update traffic data"""
        try:
            logger.info("📊 Updating traffic data...")
            
            # Generate new traffic data
            data = self.traffic_simulator.generate_data(
                num_intersections=len(self.road_network.nodes),
                time_steps=1,
                include_weather=True,
                include_special_events=True
            )
            
            # Update road network with new data
            updated_intersections = 0
            for node_id, node_data in data.items():
                if node_id in self.road_network.nodes:
                    node = self.road_network.nodes[node_id]
                    node.vehicle_count = node_data['vehicle_count']
                    node.average_speed = node_data['average_speed']
                    node.traffic_density = min(1.0, node_data['vehicle_count'] / node.capacity)
                    node.violation_probability = node_data['violation_probability']
                    node._calculate_risk_score()
                    updated_intersections += 1
            
            result = {
                'status': 'success',
                'message': f'Updated {updated_intersections} intersections',
                'updated_intersections': updated_intersections,
                'total_intersections': len(self.road_network.nodes),
                'data_points': len(data)
            }
            
            logger.info(f"   ✅ Traffic data updated: {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to update traffic data: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _predict_violations(self) -> Dict[str, Any]:
        """Step 2: Predict violation probabilities"""
        try:
            logger.info("🎯 Predicting violation probabilities...")
            
            predictions = {}
            high_risk_count = 0
            
            for node_id, node in self.road_network.nodes.items():
                try:
                    # Prepare features for prediction
                    features = {
                        'vehicle_count': node.vehicle_count,
                        'average_speed': node.average_speed,
                        'congestion_level': node.congestion_level.value,
                        'weather_condition': 'clear',  # Would get from data
                        'hour_of_day': datetime.now().hour
                    }
                    
                    # Add some random variation to simulate changing conditions
                    if self.config['data_variation'] > 0:
                        variation = random.uniform(-self.config['data_variation'], self.config['data_variation'])
                        features['vehicle_count'] = max(0, int(features['vehicle_count'] * (1 + variation)))
                        features['average_speed'] = max(5, features['average_speed'] * (1 - variation))
                    
                    # Predict violation probability
                    try:
                        violation_prob = predict_violation(features)
                    except:
                        # Fallback to current probability
                        violation_prob = node.violation_probability
                    
                    # Update node with prediction
                    node.violation_probability = violation_prob
                    node._calculate_risk_score()
                    
                    predictions[node_id] = {
                        'intersection_id': node_id,
                        'name': node.name,
                        'violation_probability': violation_prob,
                        'risk_score': node.risk_score,
                        'congestion_level': node.congestion_level.value
                    }
                    
                    if violation_prob >= self.config['alert_threshold']:
                        high_risk_count += 1
                    
                except Exception as e:
                    logger.warning(f"   Warning: Failed to predict for {node_id}: {e}")
                    predictions[node_id] = {
                        'intersection_id': node_id,
                        'name': node.name,
                        'violation_probability': node.violation_probability,
                        'error': str(e)
                    }
            
            result = {
                'status': 'success',
                'message': f'Predicted violations for {len(predictions)} intersections',
                'predictions': predictions,
                'high_risk_count': high_risk_count,
                'average_probability': sum(p.get('violation_probability', 0) for p in predictions.values()) / len(predictions)
            }
            
            logger.info(f"   ✅ Violations predicted: {result['message']}")
            logger.info(f"   📊 High risk intersections: {high_risk_count}")
            logger.info(f"   📈 Average probability: {result['average_probability']:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to predict violations: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _update_heatmap(self) -> Dict[str, Any]:
        """Step 3: Update heatmap"""
        try:
            logger.info("🗺️ Updating heatmap...")
            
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
            
            # Get high-risk intersections
            high_risk_intersections = self.heatmap_generator.get_high_risk_intersections(
                threshold=self.config['alert_threshold']
            )
            
            result = {
                'status': 'success',
                'message': f'Heatmap updated with {len(self.heatmap_generator.intersections)} intersections',
                'heatmap_bounds': heatmap_data['metadata']['bounds'],
                'high_risk_intersections': len(high_risk_intersections),
                'max_risk': heatmap_data['metadata']['risk_statistics']['max_risk'],
                'avg_risk': heatmap_data['metadata']['risk_statistics']['mean_risk']
            }
            
            logger.info(f"   ✅ Heatmap updated: {result['message']}")
            logger.info(f"   📊 High risk intersections: {result['high_risk_intersections']}")
            logger.info(f"   📈 Max risk: {result['max_risk']:.3f}, Avg risk: {result['avg_risk']:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to update heatmap: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _run_signal_optimization(self) -> Dict[str, Any]:
        """Step 4: Run signal optimization"""
        try:
            logger.info("🚦 Running signal optimization...")
            
            # Get current intersection metrics
            node = self.road_network.nodes.get('INT_001')
            if not node:
                return {'status': 'failed', 'error': 'Intersection INT_001 not found'}
            
            # Update environment with current metrics
            self.signal_env.update_intersection_metrics('INT_001', node.vehicle_count, node.average_speed)
            
            # Run optimization episodes
            training_rewards = []
            for episode in range(self.config['optimization_episodes']):
                state = self.signal_env.reset()
                episode_reward = 0
                
                for step in range(100):  # Short episodes for simulation
                    action = self.signal_agent.get_action(state, training=True)
                    next_state, reward, done, info = self.signal_env.step(action)
                    
                    # Learn from experience
                    self.signal_agent.learn(state, action, reward, next_state, done)
                    
                    episode_reward += reward
                    state = next_state
                    
                    if done:
                        break
                
                training_rewards.append(episode_reward)
            
            # Calculate optimization results
            avg_reward = np.mean(training_rewards) if training_rewards else 0
            final_reward = training_rewards[-1] if training_rewards else 0
            improvement = final_reward - training_rewards[0] if len(training_rewards) > 1 else 0
            
            # Get final state
            final_state = self.signal_env.get_state_vector()
            q_values = self.signal_agent.get_q_values(final_state)
            best_action = np.argmax(q_values)
            
            # Update statistics
            self.statistics['total_optimizations'] += 1
            
            result = {
                'status': 'success',
                'message': f'Optimization completed with {self.config["optimization_episodes"]} episodes',
                'episodes': self.config['optimization_episodes'],
                'average_reward': float(avg_reward),
                'final_reward': float(final_reward),
                'improvement': float(improvement),
                'best_action': int(best_action),
                'final_state_metrics': {
                    'traffic_density': float(self.signal_env.current_state.traffic_density) if self.signal_env.current_state else 0,
                    'violation_probability': float(self.signal_env.current_state.violation_probability) if self.signal_env.current_state else 0,
                    'congestion_level': self.signal_env.current_state.congestion_level.value if self.signal_env.current_state else 'unknown'
                },
                'q_values': [float(q) for q in q_values]
            }
            
            logger.info(f"   ✅ Signal optimization completed: {result['message']}")
            logger.info(f"   📊 Average reward: {result['average_reward']:.3f}")
            logger.info(f"   📈 Improvement: {result['improvement']:.3f}")
            logger.info(f"   🎯 Best action: {result['best_action']}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to run signal optimization: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _check_for_alerts(self) -> Dict[str, Any]:
        """Step 5: Check for alerts"""
        try:
            logger.info("🚨 Checking for alerts...")
            
            alerts_triggered = 0
            high_risk_intersections = []
            
            # Check each intersection for alert conditions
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
                
                # Check if alert was triggered
                active_alerts = self.alert_system.get_active_alerts(node_id)
                if active_alerts:
                    alerts_triggered += len(active_alerts)
                    high_risk_intersections.extend([node_id])
            
            # Get alert statistics
            alert_stats = self.alert_system.get_alert_statistics()
            self.statistics['total_alerts'] = alert_stats['total_alerts']
            
            result = {
                'status': 'success',
                'message': f'Alert checking completed for {len(self.road_network.nodes)} intersections',
                'alerts_triggered': alerts_triggered,
                'high_risk_intersections': len(set(high_risk_intersections)),
                'total_active_alerts': len(self.alert_system.get_active_alerts()),
                'alert_statistics': alert_stats
            }
            
            logger.info(f"   ✅ Alert checking completed: {result['message']}")
            logger.info(f"   🚨 Alerts triggered: {result['alerts_triggered']}")
            logger.info(f"   📊 High risk intersections: {result['high_risk_intersections']}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to check alerts: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _update_message_displays(self) -> Dict[str, Any]:
        """Step 6: Update message displays"""
        try:
            logger.info("📺 Updating message displays...")
            
            # Get active alerts to display
            active_alerts = self.alert_system.get_active_alerts()
            displays_updated = 0
            
            for alert in active_alerts[:5]:  # Limit to 5 most recent alerts
                try:
                    await self.message_display.display_alert(alert)
                    displays_updated += 1
                except Exception as e:
                    logger.warning(f"   Warning: Failed to display alert {alert.alert_id}: {e}")
            
            # Get display statistics
            display_stats = self.message_display.get_display_statistics()
            
            result = {
                'status': 'success',
                'message': f'Message displays updated for {displays_updated} alerts',
                'displays_updated': displays_updated,
                'total_active_alerts': len(active_alerts),
                'display_statistics': display_stats
            }
            
            logger.info(f"   ✅ Message displays updated: {result['message']}")
            logger.info(f"   📺 Displays updated: {displays_updated}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to update message displays: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    async def _save_cycle_data(self, cycle_results: Dict[str, Any]) -> Dict[str, Any]:
        """Step 7: Save cycle data"""
        try:
            logger.info("💾 Saving cycle data...")
            
            # Create output directory
            os.makedirs('simulation/data', exist_ok=True)
            
            # Save cycle results
            cycle_file = f"simulation/data/cycle_{cycle_results['cycle_number']:06d}.json"
            with open(cycle_file, 'w') as f:
                json.dump(cycle_results, f, indent=2, default=str)
            
            # Save current statistics
            stats_file = f"simulation/data/statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(stats_file, 'w') as f:
                json.dump(self.statistics, f, indent=2, default=str)
            
            # Save current road network state
            network_data = {
                'timestamp': datetime.now().isoformat(),
                'intersections': {}
            }
            
            for node_id, node in self.road_network.nodes.items():
                network_data['intersections'][node_id] = {
                    'name': node.name,
                    'latitude': node.latitude,
                    'longitude': node.longitude,
                    'vehicle_count': node.vehicle_count,
                    'average_speed': node.average_speed,
                    'traffic_density': node.traffic_density,
                    'violation_probability': node.violation_probability,
                    'risk_score': node.risk_score,
                    'congestion_level': node.congestion_level.value,
                    'signal_state': node.signal_state.value
                }
            
            network_file = f"simulation/data/network_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(network_file, 'w') as f:
                json.dump(network_data, f, indent=2, default=str)
            
            result = {
                'status': 'success',
                'message': f'Data saved for cycle {cycle_results['cycle_number']}',
                'files_saved': [cycle_file, stats_file, network_file]
            }
            
            logger.info(f"   ✅ Data saved: {result['message']}")
            
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to save data: {e}")
            return {'status': 'failed', 'error': str(e)}
    
    def print_system_status(self) -> None:
        """Print current system status"""
        uptime = datetime.now() - self.start_time
        success_rate = (self.statistics['successful_cycles'] / max(1, self.statistics['total_cycles'])) * 100
        
        print("\n" + "="*60)
        print("🚦 TRAFFIC SIMULATION SYSTEM STATUS")
        print("="*60)
        print(f"⏰️  Uptime: {uptime}")
        print(f"🔄  Total Cycles: {self.statistics['total_cycles']}")
        print(f"✅ Successful: {self.statistics['successful_cycles']}")
        print(f"❌ Failed: {self.statistics['failed_cycles']}")
        print(f"📊 Success Rate: {success_rate:.1f}%")
        print(f"⚡ Avg Cycle Time: {self.statistics['average_processing_time']:.2f}s")
        print(f"🚨 Total Alerts: {self.statistics['total_alerts']}")
        print(f"🚦 Optimizations: {self.statistics['total_optimizations']}")
        print(f"📈 Errors: {self.statistics['error_count']}")
        
        print("\n📊 Component Status:")
        for component, status in self.statistics['component_status'].items():
            status_icon = "✅" if status == "initialized" else "❌"
            print(f"   {status_icon} {component}: {status}")
        
        print("\n📈 Configuration:")
        for key, value in self.config.items():
            enabled_icon = "✅" if value else "❌"
            print(f"   {enabled_icon} {key}: {value}")
        
        print("="*60)
    
    async def run_simulation(self, max_cycles: Optional[int] = None) -> None:
        """
        Run the simulation loop
        
        Args:
            max_cycles: Maximum number of cycles to run (None for infinite)
        """
        try:
            # Initialize components
            if not await self.initialize():
                logger.error("Failed to initialize components. Exiting simulation.")
                return
            
            self.is_running = True
            logger.info(f"🚀 Starting simulation loop (interval: {self.simulation_interval}s)")
            
            while self.is_running and (max_cycles is None or self.cycle_count < max_cycles):
                cycle_start = time.time()
                
                try:
                    # Run one cycle
                    cycle_results = await self.run_cycle()
                    
                    # Print cycle summary
                    if self.cycle_count % 10 == 0:  # Every 10 cycles
                        self.print_system_status()
                    
                    # Check if we should continue
                    if max_cycles and self.cycle_count >= max_cycles:
                        logger.info(f"🏁 Reached maximum cycles ({max_cycles}). Stopping simulation.")
                        break
                    
                    # Wait for next cycle
                    elapsed = time.time() - cycle_start
                    wait_time = max(0, self.simulation_interval - elapsed)
                    
                    if wait_time > 0:
                        logger.info(f"⏳ Waiting {wait_time:.1f}s for next cycle...")
                        await asyncio.sleep(wait_time)
                    
                except KeyboardInterrupt:
                    logger.info("🛑 Simulation stopped by user")
                    break
                except Exception as e:
                    logger.error(f"❌ Unexpected error in simulation loop: {e}")
                    traceback.print_exc()
                    # Wait before retrying
                    await asyncio.sleep(10)
            
        except KeyboardInterrupt:
            logger.info("🛑 Simulation stopped by user")
        finally:
            self.is_running = False
            logger.info("🏁 Simulation loop ended")
            self.print_system_status()


async def main():
    """Main function to run the simulation"""
    print("🚦 Traffic Simulation Loop")
    print("="*50)
    
    # Create and run simulation
    simulation = TrafficSimulationLoop(simulation_interval=300)  # 5 minutes
    
    try:
        # Run for 24 hours (288 cycles at 5-minute intervals)
        await simulation.run_simulation(max_cycles=288)
    except KeyboardInterrupt:
        print("\n🛑 Simulation interrupted by user")
    except Exception as e:
        print(f"\n❌ Simulation failed: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    # Import numpy for calculations
    import numpy as np
    import asyncio
    
    # Run the main async function
    asyncio.run(main())
