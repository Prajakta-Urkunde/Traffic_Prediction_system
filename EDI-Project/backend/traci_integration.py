"""
Minimal TraCI Integration for SUMO Traffic Simulator
ONLY connects to running SUMO instance - does not start simulator
"""

import sys
import os
import time
import logging
from typing import Dict
from dataclasses import dataclass

# Add SUMO tools to Python path
if os.name == 'nt':  # Windows
    sumo_home = os.environ.get('SUMO_HOME', 'C:\\Program Files (x86)\\Eclipse\\Sumo')
    if 'SUMO_HOME' not in os.environ:
        os.environ['SUMO_HOME'] = sumo_home
    sys.path.append(os.path.join(sumo_home, 'tools'))
else:  # Linux/Mac
    sumo_home = os.environ.get('SUMO_HOME', '/usr/share/sumo')
    if 'SUMO_HOME' not in os.environ:
        os.environ['SUMO_HOME'] = sumo_home
    sys.path.append(os.path.join(sumo_home, 'tools'))

import traci

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info(f"SUMO_HOME: {os.environ.get('SUMO_HOME')}")

@dataclass
class TrafficMetrics:
    """Traffic metrics data structure"""
    vehicle_count: int
    traffic_density: float
    congestion_level: str
    average_speed: float
    waiting_time: float
    signal_status: Dict[str, str]
    timestamp: str

class TraCISimulationManager:
    """Minimal TraCI manager - ONLY connects to running SUMO instance"""
    
    def __init__(self):
        self.is_connected = False
        logger.info("TraCI Manager initialized - connects to running SUMO on port 8813")
    
    def connect(self) -> bool:
        """Connect to running SUMO simulator on port 8813"""
        try:
            if self.is_connected:
                logger.info("Already connected to SUMO")
                return True
            
            logger.info("Connecting to SUMO on port 8813...")
            traci.connect(port=8813)
            self.is_connected = True
            logger.info("Connected to SUMO successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to SUMO: {e}")
            logger.error("Make sure SUMO is running with: sumo-gui -c <config> --remote-port 8813")
            return False
    
    def disconnect(self) -> bool:
        """Disconnect from SUMO"""
        try:
            if not self.is_connected:
                return True
            traci.close()
            self.is_connected = False
            logger.info("Disconnected from SUMO")
            return True
        except Exception as e:
            logger.error(f"Failed to disconnect: {e}")
            return False
    
    def step_simulation(self) -> bool:
        """Advance simulation by one step"""
        try:
            if not self.is_connected:
                logger.warning("Not connected to SUMO")
                return False
            traci.simulationStep()
            return True
        except Exception as e:
            logger.error(f"Failed to step simulation: {e}")
            return False
    
    def get_traffic_metrics(self) -> TrafficMetrics:
        """Read traffic metrics from running SUMO simulation"""
        if not self.is_connected:
            raise Exception("Not connected to SUMO")
        
        # Get vehicle count
        vehicle_count = traci.vehicle.getIDCount()
        vehicle_ids = traci.vehicle.getIDList()
        
        # Calculate traffic density
        lanes = traci.lane.getIDList()
        total_vehicles = 0
        total_length = 0
        for lane in lanes:
            total_vehicles += traci.lane.getLastStepVehicleNumber(lane)
            total_length += traci.lane.getLength(lane)
        
        traffic_density = (total_vehicles / total_length * 1000) if total_length > 0 else 0
        
        # Calculate congestion level
        if traffic_density < 20:
            congestion_level = "low"
        elif traffic_density < 50:
            congestion_level = "medium"
        else:
            congestion_level = "high"
        
        # Calculate average speed
        total_speed = sum(traci.vehicle.getSpeed(vid) for vid in vehicle_ids)
        average_speed = (total_speed / len(vehicle_ids)) if vehicle_ids else 0
        
        # Calculate average waiting time
        total_wait = sum(traci.vehicle.getWaitingTime(vid) for vid in vehicle_ids)
        waiting_time = (total_wait / len(vehicle_ids)) if vehicle_ids else 0
        
        # Get signal status
        signal_status = {}
        for tls_id in traci.trafficlight.getIDList():
            signal_status[tls_id] = f"phase_{traci.trafficlight.getPhase(tls_id)}"
        
        return TrafficMetrics(
            vehicle_count=vehicle_count,
            traffic_density=round(traffic_density, 2),
            congestion_level=congestion_level,
            average_speed=round(average_speed, 2),
            waiting_time=round(waiting_time, 2),
            signal_status=signal_status,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )

# Global instance
simulation_manager = TraCISimulationManager()

def get_simulation_manager() -> TraCISimulationManager:
    return simulation_manager
