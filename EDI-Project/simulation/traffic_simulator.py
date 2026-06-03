import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional, Any
import random
from datetime import datetime, timedelta
import json
import logging
from dataclasses import dataclass
from enum import Enum

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VehicleType(Enum):
    CAR = "car"
    TRUCK = "truck"
    BUS = "bus"
    MOTORCYCLE = "motorcycle"


class ViolationType(Enum):
    SPEEDING = "speeding"
    RED_LIGHT = "red_light"
    WRONG_LANE = "wrong_lane"
    ILLEGAL_PARKING = "illegal_parking"
    DANGEROUS_DRIVING = "dangerous_driving"


@dataclass
class Vehicle:
    id: str
    type: VehicleType
    position: Tuple[float, float]  # (lat, lon)
    speed: float  # km/h
    direction: float  # degrees
    destination: Tuple[float, float]
    departure_time: datetime
    violation_probability: float = 0.0


@dataclass
class TrafficSignal:
    id: str
    position: Tuple[float, float]
    current_phase: str
    phase_duration: int
    phases: List[str]
    last_updated: datetime


@dataclass
class RoadSegment:
    id: str
    start_point: Tuple[float, float]
    end_point: Tuple[float, float]
    speed_limit: float
    lanes: int
    length: float  # km
    traffic_capacity: int


class TrafficSimulator:
    """Advanced traffic simulation system for testing AI models"""
    
    def __init__(self, city_bounds: Dict[str, Tuple[float, float]]):
        self.city_bounds = city_bounds
        self.vehicles: List[Vehicle] = []
        self.traffic_signals: List[TrafficSignal] = []
        self.road_segments: List[RoadSegment] = []
        self.violations: List[Dict[str, Any]] = []
        self.simulation_time = datetime.now()
        self.time_step = timedelta(seconds=30)  # 30-second time steps
        
        # Simulation parameters
        self.vehicle_generation_rate = 0.1  # vehicles per time step
        self.violation_base_probability = 0.05
        self.weather_condition = "clear"
        self.traffic_density_factor = 1.0
        
        # Initialize city infrastructure
        self._initialize_infrastructure()
        
    def _initialize_infrastructure(self):
        """Initialize traffic signals and road segments"""
        # Create traffic signals at major intersections
        signal_positions = [
            (40.7589, -73.9851),  # Times Square
            (40.7614, -73.9776),  # Grand Central
            (40.7505, -73.9934),  # Empire State Building
            (40.7831, -73.9712),  # Central Park South
        ]
        
        for i, pos in enumerate(signal_positions):
            signal = TrafficSignal(
                id=f"signal_{i}",
                position=pos,
                current_phase="green",
                phase_duration=60,
                phases=["green", "yellow", "red"],
                last_updated=self.simulation_time
            )
            self.traffic_signals.append(signal)
        
        # Create road segments
        for i in range(20):
            start_lat = random.uniform(self.city_bounds['min_lat'], self.city_bounds['max_lat'])
            start_lon = random.uniform(self.city_bounds['min_lon'], self.city_bounds['max_lon'])
            end_lat = random.uniform(self.city_bounds['min_lat'], self.city_bounds['max_lat'])
            end_lon = random.uniform(self.city_bounds['min_lon'], self.city_bounds['max_lon'])
            
            segment = RoadSegment(
                id=f"road_{i}",
                start_point=(start_lat, start_lon),
                end_point=(end_lat, end_lon),
                speed_limit=random.choice([30, 40, 50, 60]),
                lanes=random.choice([2, 3, 4]),
                length=self._calculate_distance(start_lat, start_lon, end_lat, end_lon),
                traffic_capacity=random.randint(50, 200)
            )
            self.road_segments.append(segment)
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in km"""
        from math import radians, cos, sin, asin, sqrt
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371  # Earth radius in km
        return c * r
    
    def generate_vehicle(self) -> Vehicle:
        """Generate a new vehicle"""
        vehicle_id = f"vehicle_{len(self.vehicles) + 1}"
        vehicle_type = random.choices(
            list(VehicleType),
            weights=[0.7, 0.2, 0.05, 0.05]  # Car, Truck, Bus, Motorcycle
        )[0]
        
        # Random start and end positions
        start_lat = random.uniform(self.city_bounds['min_lat'], self.city_bounds['max_lat'])
        start_lon = random.uniform(self.city_bounds['min_lon'], self.city_bounds['max_lon'])
        end_lat = random.uniform(self.city_bounds['min_lat'], self.city_bounds['max_lat'])
        end_lon = random.uniform(self.city_bounds['min_lon'], self.city_bounds['max_lon'])
        
        # Calculate initial direction
        direction = np.degrees(np.arctan2(end_lon - start_lon, end_lat - start_lat))
        
        # Set initial speed based on vehicle type
        base_speeds = {
            VehicleType.CAR: 45,
            VehicleType.TRUCK: 35,
            VehicleType.BUS: 30,
            VehicleType.MOTORCYCLE: 50
        }
        
        speed = base_speeds[vehicle_type] + random.uniform(-10, 10)
        
        # Calculate violation probability based on various factors
        violation_prob = self._calculate_violation_probability(vehicle_type, speed)
        
        return Vehicle(
            id=vehicle_id,
            type=vehicle_type,
            position=(start_lat, start_lon),
            speed=speed,
            direction=direction,
            destination=(end_lat, end_lon),
            departure_time=self.simulation_time,
            violation_probability=violation_prob
        )
    
    def _calculate_violation_probability(self, vehicle_type: VehicleType, speed: float) -> float:
        """Calculate violation probability for a vehicle"""
        base_prob = self.violation_base_probability
        
        # Adjust based on vehicle type
        type_multipliers = {
            VehicleType.CAR: 1.0,
            VehicleType.TRUCK: 0.8,
            VehicleType.BUS: 0.6,
            VehicleType.MOTORCYCLE: 1.5
        }
        
        # Adjust based on speed
        speed_factor = min(2.0, speed / 40.0)  # Normalize to 40 km/h
        
        # Adjust based on weather
        weather_multipliers = {
            "clear": 1.0,
            "rain": 1.5,
            "snow": 2.0,
            "fog": 1.8
        }
        
        # Adjust based on traffic density
        density_factor = self.traffic_density_factor
        
        probability = base_prob * type_multipliers[vehicle_type] * speed_factor * \
                     weather_multipliers[self.weather_condition] * density_factor
        
        return min(1.0, probability)
    
    def update_traffic_signals(self):
        """Update traffic signal phases"""
        for signal in self.traffic_signals:
            if (self.simulation_time - signal.last_updated).total_seconds() >= signal.phase_duration:
                # Change to next phase
                current_index = signal.phases.index(signal.current_phase)
                next_index = (current_index + 1) % len(signal.phases)
                signal.current_phase = signal.phases[next_index]
                signal.last_updated = self.simulation_time
    
    def move_vehicles(self):
        """Move all vehicles and check for violations"""
        vehicles_to_remove = []
        
        for vehicle in self.vehicles:
            # Calculate movement
            distance_km = (vehicle.speed / 3600) * self.time_step.total_seconds() / 1000
            distance_deg = distance_km / 111  # Approximate conversion
            
            # Update position
            lat, lon = vehicle.position
            new_lat = lat + distance_deg * np.cos(np.radians(vehicle.direction))
            new_lon = lon + distance_deg * np.sin(np.radians(vehicle.direction))
            vehicle.position = (new_lat, new_lon)
            
            # Check if vehicle reached destination
            if self._calculate_distance(new_lat, new_lon, *vehicle.destination) < 0.01:
                vehicles_to_remove.append(vehicle)
                continue
            
            # Check for violations
            if random.random() < vehicle.violation_probability:
                violation = self._generate_violation(vehicle)
                self.violations.append(violation)
            
            # Adjust speed based on traffic conditions
            vehicle.speed = max(10, vehicle.speed + random.uniform(-5, 5))
        
        # Remove vehicles that reached destination
        for vehicle in vehicles_to_remove:
            self.vehicles.remove(vehicle)
    
    def _generate_violation(self, vehicle: Vehicle) -> Dict[str, Any]:
        """Generate a violation record"""
        violation_types = list(ViolationType)
        violation_type = random.choices(
            violation_types,
            weights=[0.4, 0.25, 0.15, 0.1, 0.1]  # Speeding, Red Light, Wrong Lane, etc.
        )[0]
        
        severity = random.choices(
            ["low", "medium", "high"],
            weights=[0.5, 0.3, 0.2]
        )[0]
        
        return {
            "id": f"violation_{len(self.violations) + 1}",
            "timestamp": self.simulation_time.isoformat(),
            "vehicle_id": vehicle.id,
            "vehicle_type": vehicle.type.value,
            "location": f"Lat: {vehicle.position[0]:.4f}, Lon: {vehicle.position[1]:.4f}",
            "latitude": vehicle.position[0],
            "longitude": vehicle.position[1],
            "violation_type": violation_type.value,
            "severity": severity,
            "speed": vehicle.speed,
            "weather_condition": self.weather_condition,
            "confidence_score": random.uniform(0.7, 1.0)
        }
    
    def step(self) -> Dict[str, Any]:
        """Execute one simulation step"""
        # Generate new vehicles
        if random.random() < self.vehicle_generation_rate:
            new_vehicle = self.generate_vehicle()
            self.vehicles.append(new_vehicle)
        
        # Update traffic signals
        self.update_traffic_signals()
        
        # Move vehicles and check violations
        self.move_vehicles()
        
        # Update simulation time
        self.simulation_time += self.time_step
        
        # Calculate metrics
        metrics = self._calculate_metrics()
        
        return {
            "timestamp": self.simulation_time.isoformat(),
            "vehicles_count": len(self.vehicles),
            "violations_count": len(self.violations),
            "active_signals": len(self.traffic_signals),
            "metrics": metrics
        }
    
    def _calculate_metrics(self) -> Dict[str, Any]:
        """Calculate simulation metrics"""
        if not self.vehicles:
            return {
                "average_speed": 0,
                "traffic_density": 0,
                "violation_rate": 0
            }
        
        speeds = [v.speed for v in self.vehicles]
        average_speed = np.mean(speeds)
        
        # Calculate traffic density (vehicles per km²)
        city_area = (self.city_bounds['max_lat'] - self.city_bounds['min_lat']) * \
                   (self.city_bounds['max_lon'] - self.city_bounds['min_lon']) * 111 * 111
        traffic_density = len(self.vehicles) / city_area
        
        # Calculate violation rate
        recent_violations = [v for v in self.violations 
                           if datetime.fromisoformat(v['timestamp']) > self.simulation_time - timedelta(hours=1)]
        violation_rate = len(recent_violations) / max(1, len(self.vehicles))
        
        return {
            "average_speed": average_speed,
            "traffic_density": traffic_density,
            "violation_rate": violation_rate
        }
    
    def run_simulation(self, duration_hours: int = 24) -> List[Dict[str, Any]]:
        """Run simulation for specified duration"""
        steps = int(duration_hours * 3600 / self.time_step.total_seconds())
        results = []
        
        logger.info(f"Starting simulation for {duration_hours} hours ({steps} steps)")
        
        for step in range(steps):
            if step % 100 == 0:
                logger.info(f"Simulation step {step}/{steps}")
            
            result = self.step()
            results.append(result)
        
        logger.info("Simulation completed")
        return results
    
    def export_data(self, filename: str = "simulation_data.json"):
        """Export simulation data to JSON file"""
        data = {
            "simulation_parameters": {
                "city_bounds": self.city_bounds,
                "duration_hours": 24,
                "time_step_seconds": self.time_step.total_seconds(),
                "vehicle_generation_rate": self.vehicle_generation_rate
            },
            "violations": self.violations,
            "final_metrics": self._calculate_metrics()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"Simulation data exported to {filename}")
    
    def visualize_results(self, results: List[Dict[str, Any]]):
        """Create visualizations of simulation results"""
        if not results:
            logger.warning("No results to visualize")
            return
        
        # Extract time series data
        timestamps = [r['timestamp'] for r in results]
        vehicle_counts = [r['vehicles_count'] for r in results]
        violation_counts = [r['violations_count'] for r in results]
        
        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Vehicle count over time
        axes[0, 0].plot(timestamps, vehicle_counts, 'b-', linewidth=2)
        axes[0, 0].set_title('Vehicle Count Over Time')
        axes[0, 0].set_xlabel('Time')
        axes[0, 0].set_ylabel('Number of Vehicles')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Violation count over time
        axes[0, 1].plot(timestamps, violation_counts, 'r-', linewidth=2)
        axes[0, 1].set_title('Cumulative Violations Over Time')
        axes[0, 1].set_xlabel('Time')
        axes[0, 1].set_ylabel('Number of Violations')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Violation types distribution
        if self.violations:
            violation_types = [v['violation_type'] for v in self.violations]
            type_counts = pd.Series(violation_types).value_counts()
            
            axes[1, 0].bar(type_counts.index, type_counts.values)
            axes[1, 0].set_title('Violation Types Distribution')
            axes[1, 0].set_xlabel('Violation Type')
            axes[1, 0].set_ylabel('Count')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Vehicle types distribution
        if self.vehicles:
            vehicle_types = [v.type.value for v in self.vehicles]
            type_counts = pd.Series(vehicle_types).value_counts()
            
            axes[1, 1].bar(type_counts.index, type_counts.values)
            axes[1, 1].set_title('Vehicle Types Distribution')
            axes[1, 1].set_xlabel('Vehicle Type')
            axes[1, 1].set_ylabel('Count')
            axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('simulation_results.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        logger.info("Visualization saved as simulation_results.png")


def main():
    """Main function to run the simulation"""
    # Define city bounds (New York City area)
    city_bounds = {
        'min_lat': 40.7000,
        'max_lat': 40.8000,
        'min_lon': -74.0200,
        'max_lon': -73.9300
    }
    
    # Create and run simulation
    simulator = TrafficSimulator(city_bounds)
    
    # Set weather condition
    simulator.weather_condition = "clear"
    simulator.traffic_density_factor = 1.2  # Slightly congested
    
    # Run simulation for 24 hours
    results = simulator.run_simulation(duration_hours=24)
    
    # Export data
    simulator.export_data()
    
    # Visualize results
    simulator.visualize_results(results)
    
    # Print summary statistics
    print(f"\nSimulation Summary:")
    print(f"Total violations: {len(simulator.violations)}")
    print(f"Final vehicle count: {len(simulator.vehicles)}")
    print(f"Average speed: {simulator._calculate_metrics()['average_speed']:.2f} km/h")
    print(f"Traffic density: {simulator._calculate_metrics()['traffic_density']:.4f} vehicles/km²")
    print(f"Violation rate: {simulator._calculate_metrics()['violation_rate']:.4f}")


if __name__ == "__main__":
    main()
