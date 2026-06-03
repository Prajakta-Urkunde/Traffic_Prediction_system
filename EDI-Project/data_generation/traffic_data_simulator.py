import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import psycopg2
from psycopg2.extras import execute_values
import logging
import json
import os
from dataclasses import dataclass
from enum import Enum
import matplotlib.pyplot as plt
import seaborn as sns

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherCondition(Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    RAIN = "rain"
    SNOW = "snow"
    FOG = "fog"


class CongestionLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    SEVERE = "severe"


@dataclass
class Intersection:
    id: str
    name: str
    latitude: float
    longitude: float
    traffic_capacity: int
    base_violation_rate: float
    rush_hour_multiplier: float
    weather_sensitivity: float


class TrafficDataSimulator:
    """Advanced traffic data simulator for urban intersections"""
    
    def __init__(self):
        self.intersections: List[Intersection] = []
        self.weather_patterns: List[WeatherCondition] = []
        self.special_events: List[Dict[str, Any]] = []
        self.historical_data: pd.DataFrame = pd.DataFrame()
        
        # Simulation parameters
        self.base_vehicle_count = 50
        self.base_speed = 45  # km/h
        self.congestion_thresholds = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8,
            'severe': 0.9
        }
        
        # Initialize intersections
        self._initialize_intersections()
        
        # Initialize weather patterns
        self._initialize_weather_patterns()
        
        # Initialize special events
        self._initialize_special_events()
    
    def _initialize_intersections(self):
        """Initialize 20 urban intersections with realistic characteristics"""
        intersection_configs = [
            # Manhattan intersections
            {"id": "INT_001", "name": "Times Square", "lat": 40.7589, "lon": -73.9851, "capacity": 200, "violation_rate": 0.08, "rush_hour": 2.5, "weather_sens": 1.2},
            {"id": "INT_002", "name": "Grand Central", "lat": 40.7614, "lon": -73.9776, "capacity": 180, "violation_rate": 0.06, "rush_hour": 2.2, "weather_sens": 1.1},
            {"id": "INT_003", "name": "Empire State Building", "lat": 40.7505, "lon": -73.9934, "capacity": 150, "violation_rate": 0.05, "rush_hour": 2.0, "weather_sens": 1.0},
            {"id": "INT_004", "name": "Central Park South", "lat": 40.7831, "lon": -73.9712, "capacity": 120, "violation_rate": 0.04, "rush_hour": 1.8, "weather_sens": 0.9},
            {"id": "INT_005", "name": "Union Square", "lat": 40.7359, "lon": -73.9911, "capacity": 140, "violation_rate": 0.07, "rush_hour": 2.1, "weather_sens": 1.1},
            
            # Brooklyn intersections
            {"id": "INT_006", "name": "Brooklyn Bridge", "lat": 40.7061, "lon": -73.9969, "capacity": 160, "violation_rate": 0.09, "rush_hour": 2.3, "weather_sens": 1.3},
            {"id": "INT_007", "name": "Downtown Brooklyn", "lat": 40.6928, "lon": -73.9902, "capacity": 170, "violation_rate": 0.06, "rush_hour": 2.0, "weather_sens": 1.0},
            {"id": "INT_008", "name": "Williamsburg", "lat": 40.7081, "lon": -73.9571, "capacity": 130, "violation_rate": 0.05, "rush_hour": 1.9, "weather_sens": 0.9},
            {"id": "INT_009", "name": "Park Slope", "lat": 40.6710, "lon": -73.9775, "capacity": 100, "violation_rate": 0.04, "rush_hour": 1.7, "weather_sens": 0.8},
            {"id": "INT_010", "name": "Bushwick", "lat": 40.7044, "lon": -73.9339, "capacity": 110, "violation_rate": 0.06, "rush_hour": 1.8, "weather_sens": 1.0},
            
            # Queens intersections
            {"id": "INT_011", "name": "Jamaica Center", "lat": 40.7023, "lon": -73.8870, "capacity": 140, "violation_rate": 0.07, "rush_hour": 2.0, "weather_sens": 1.1},
            {"id": "INT_012", "name": "Flushing", "lat": 40.7636, "lon": -73.8305, "capacity": 150, "violation_rate": 0.05, "rush_hour": 1.9, "weather_sens": 0.9},
            {"id": "INT_013", "name": "Astoria", "lat": 40.7720, "lon": -73.9301, "capacity": 120, "violation_rate": 0.04, "rush_hour": 1.8, "weather_sens": 0.8},
            {"id": "INT_014", "name": "Long Island City", "lat": 40.7448, "lon": -73.9487, "capacity": 130, "violation_rate": 0.06, "rush_hour": 2.1, "weather_sens": 1.0},
            {"id": "INT_015", "name": "Jackson Heights", "lat": 40.7520, "lon": -73.8772, "capacity": 125, "violation_rate": 0.05, "rush_hour": 1.9, "weather_sens": 0.9},
            
            # Bronx intersections
            {"id": "INT_016", "name": "Fordham", "lat": 40.8615, "lon": -73.8892, "capacity": 100, "violation_rate": 0.08, "rush_hour": 2.2, "weather_sens": 1.2},
            {"id": "INT_017", "name": "Grand Concourse", "lat": 40.8529, "lon": -73.9338, "capacity": 110, "violation_rate": 0.07, "rush_hour": 2.0, "weather_sens": 1.1},
            {"id": "INT_018", "name": "Yankee Stadium", "lat": 40.8296, "lon": -73.9276, "capacity": 140, "violation_rate": 0.09, "rush_hour": 2.4, "weather_sens": 1.3},
            {"id": "INT_019", "name": "Bronx Zoo", "lat": 40.8505, "lon": -73.8772, "capacity": 90, "violation_rate": 0.05, "rush_hour": 1.8, "weather_sens": 0.9},
            {"id": "INT_020", "name": "Co-op City", "lat": 40.8726, "lon": -73.8252, "capacity": 80, "violation_rate": 0.04, "rush_hour": 1.6, "weather_sens": 0.8},
        ]
        
        for config in intersection_configs:
            intersection = Intersection(
                id=config["id"],
                name=config["name"],
                latitude=config["lat"],
                longitude=config["lon"],
                traffic_capacity=config["capacity"],
                base_violation_rate=config["violation_rate"],
                rush_hour_multiplier=config["rush_hour"],
                weather_sensitivity=config["weather_sens"]
            )
            self.intersections.append(intersection)
    
    def _initialize_weather_patterns(self):
        """Initialize realistic weather patterns for 30 days"""
        # Generate weather patterns with seasonal variations
        weather_weights = {
            WeatherCondition.CLEAR: 0.4,
            WeatherCondition.CLOUDY: 0.3,
            WeatherCondition.RAIN: 0.2,
            WeatherCondition.SNOW: 0.05,
            WeatherCondition.FOG: 0.05
        }
        
        # Create 30 days of weather with some persistence
        current_weather = WeatherCondition.CLEAR
        for day in range(30):
            # 70% chance of weather persisting from previous day
            if random.random() < 0.7 and day > 0:
                weather = current_weather
            else:
                weather = random.choice(list(WeatherCondition))
                current_weather = weather
            
            # Add weather for each hour of the day
            for hour in range(24):
                self.weather_patterns.append(weather)
    
    def _initialize_special_events(self):
        """Initialize special events that affect traffic"""
        events = [
            {
                "date": datetime(2024, 1, 15),  # MLK Day
                "type": "holiday",
                "affected_intersections": ["INT_001", "INT_002", "INT_003"],
                "traffic_multiplier": 0.7,
                "violation_multiplier": 0.8
            },
            {
                "date": datetime(2024, 1, 20),  # Weekend event
                "type": "sports_event",
                "affected_intersections": ["INT_018"],  # Yankee Stadium
                "traffic_multiplier": 2.5,
                "violation_multiplier": 1.5
            },
            {
                "date": datetime(2024, 1, 25),  # Concert
                "type": "concert",
                "affected_intersections": ["INT_001"],  # Times Square
                "traffic_multiplier": 2.0,
                "violation_multiplier": 1.3
            },
            {
                "date": datetime(2024, 2, 2),   # Weekend
                "type": "weekend",
                "affected_intersections": ["INT_006", "INT_007"],  # Brooklyn
                "traffic_multiplier": 1.5,
                "violation_multiplier": 1.2
            },
            {
                "date": datetime(2024, 2, 10),  # Marathon
                "type": "marathon",
                "affected_intersections": ["INT_001", "INT_002", "INT_003", "INT_004"],
                "traffic_multiplier": 0.3,
                "violation_multiplier": 0.5
            }
        ]
        
        self.special_events = events
    
    def _is_rush_hour(self, hour: int, intersection: Intersection) -> bool:
        """Check if given hour is rush hour for intersection"""
        # Morning rush: 7-9 AM, Evening rush: 5-7 PM
        return (7 <= hour <= 9) or (17 <= hour <= 19)
    
    def _calculate_vehicle_count(self, intersection: Intersection, hour: int, 
                                weather: WeatherCondition, special_event: bool) -> int:
        """Calculate realistic vehicle count based on various factors"""
        base_count = self.base_vehicle_count * (intersection.traffic_capacity / 100)
        
        # Time of day factor
        if self._is_rush_hour(hour, intersection):
            time_factor = intersection.rush_hour_multiplier
        elif 22 <= hour or hour <= 5:  # Night time
            time_factor = 0.3
        elif 10 <= hour <= 16:  # Day time
            time_factor = 1.2
        else:  # Evening
            time_factor = 0.8
        
        # Weather factor
        weather_factors = {
            WeatherCondition.CLEAR: 1.0,
            WeatherCondition.CLOUDY: 0.9,
            WeatherCondition.RAIN: 0.7,
            WeatherCondition.SNOW: 0.5,
            WeatherCondition.FOG: 0.6
        }
        weather_factor = weather_factors[weather]
        
        # Apply weather sensitivity
        weather_factor = 1.0 - (1.0 - weather_factor) * intersection.weather_sensitivity
        
        # Special event factor
        event_factor = 1.0
        if special_event:
            event_factor = 2.0  # Generic event multiplier
        
        # Weekend factor
        day_of_week = hour // 24 % 7
        if day_of_week >= 5:  # Weekend
            weekend_factor = 0.7
        else:
            weekend_factor = 1.0
        
        # Calculate final count with random variation
        final_count = base_count * time_factor * weather_factor * event_factor * weekend_factor
        final_count += random.gauss(0, final_count * 0.1)  # Add noise
        
        return max(0, int(final_count))
    
    def _calculate_average_speed(self, vehicle_count: int, intersection: Intersection, 
                               weather: WeatherCondition) -> float:
        """Calculate average speed based on traffic density and conditions"""
        # Base speed
        base_speed = self.base_speed
        
        # Congestion factor (inverse relationship with vehicle count)
        congestion_ratio = vehicle_count / intersection.traffic_capacity
        if congestion_ratio < 0.3:
            congestion_factor = 1.0
        elif congestion_ratio < 0.6:
            congestion_factor = 0.8
        elif congestion_ratio < 0.8:
            congestion_factor = 0.5
        else:
            congestion_factor = 0.3
        
        # Weather factor
        weather_factors = {
            WeatherCondition.CLEAR: 1.0,
            WeatherCondition.CLOUDY: 0.95,
            WeatherCondition.RAIN: 0.7,
            WeatherCondition.SNOW: 0.4,
            WeatherCondition.FOG: 0.5
        }
        weather_factor = weather_factors[weather]
        
        # Apply weather sensitivity
        weather_factor = 1.0 - (1.0 - weather_factor) * intersection.weather_sensitivity
        
        # Calculate final speed with random variation
        final_speed = base_speed * congestion_factor * weather_factor
        final_speed += random.gauss(0, 5)  # Add noise
        
        return max(5, min(80, final_speed))  # Clamp between 5-80 km/h
    
    def _calculate_congestion_level(self, vehicle_count: int, intersection: Intersection) -> CongestionLevel:
        """Calculate congestion level based on vehicle count vs capacity"""
        congestion_ratio = vehicle_count / intersection.traffic_capacity
        
        if congestion_ratio < self.congestion_thresholds['low']:
            return CongestionLevel.LOW
        elif congestion_ratio < self.congestion_thresholds['medium']:
            return CongestionLevel.MEDIUM
        elif congestion_ratio < self.congestion_thresholds['high']:
            return CongestionLevel.HIGH
        else:
            return CongestionLevel.SEVERE
    
    def _calculate_historical_violation_count(self, intersection: Intersection, 
                                           vehicle_count: int, weather: WeatherCondition,
                                           special_event: bool) -> int:
        """Calculate historical violation count based on various factors"""
        base_violations = vehicle_count * intersection.base_violation_rate
        
        # Speed factor (lower speed = more violations)
        speed = self._calculate_average_speed(vehicle_count, intersection, weather)
        speed_factor = max(0.5, 1.0 - (speed - self.base_speed) / self.base_speed)
        
        # Weather factor
        weather_factors = {
            WeatherCondition.CLEAR: 1.0,
            WeatherCondition.CLOUDY: 1.1,
            WeatherCondition.RAIN: 1.5,
            WeatherCondition.SNOW: 2.0,
            WeatherCondition.FOG: 1.8
        }
        weather_factor = weather_factors[weather]
        
        # Special event factor
        event_factor = 1.5 if special_event else 1.0
        
        # Time of day factor
        hour = random.randint(0, 23)  # This would be passed in actual implementation
        if self._is_rush_hour(hour, intersection):
            time_factor = 1.3
        elif 22 <= hour or hour <= 5:
            time_factor = 0.7
        else:
            time_factor = 1.0
        
        # Calculate final violations with random variation
        final_violations = base_violations * speed_factor * weather_factor * event_factor * time_factor
        final_violations += random.gauss(0, final_violations * 0.2)  # Add noise
        
        return max(0, int(final_violations))
    
    def _check_special_event(self, timestamp: datetime, intersection_id: str) -> bool:
        """Check if there's a special event at the intersection"""
        for event in self.special_events:
            # Check if it's the same day
            if timestamp.date() == event["date"].date():
                # Check if intersection is affected
                if intersection_id in event["affected_intersections"]:
                    return True
        return False
    
    def generate_traffic_data(self, start_date: datetime, days: int = 30) -> pd.DataFrame:
        """Generate comprehensive traffic data for all intersections"""
        logger.info(f"Generating traffic data for {len(self.intersections)} intersections over {days} days")
        
        data_records = []
        
        for day in range(days):
            current_date = start_date + timedelta(days=day)
            logger.info(f"Generating data for day {day + 1}: {current_date.date()}")
            
            for hour in range(24):
                timestamp = current_date + timedelta(hours=hour)
                weather_index = day * 24 + hour
                current_weather = self.weather_patterns[weather_index % len(self.weather_patterns)]
                
                for intersection in self.intersections:
                    # Check for special events
                    special_event = self._check_special_event(timestamp, intersection.id)
                    
                    # Calculate metrics
                    vehicle_count = self._calculate_vehicle_count(
                        intersection, hour, current_weather, special_event
                    )
                    
                    average_speed = self._calculate_average_speed(
                        vehicle_count, intersection, current_weather
                    )
                    
                    congestion_level = self._calculate_congestion_level(
                        vehicle_count, intersection
                    )
                    
                    historical_violations = self._calculate_historical_violation_count(
                        intersection, vehicle_count, current_weather, special_event
                    )
                    
                    # Create record
                    record = {
                        'intersection_id': intersection.id,
                        'intersection_name': intersection.name,
                        'latitude': intersection.latitude,
                        'longitude': intersection.longitude,
                        'timestamp': timestamp,
                        'vehicle_count': vehicle_count,
                        'average_speed': round(average_speed, 2),
                        'congestion_level': congestion_level.value,
                        'weather_condition': current_weather.value,
                        'special_event_flag': special_event,
                        'historical_violation_count': historical_violations,
                        'traffic_capacity': intersection.traffic_capacity,
                        'base_violation_rate': intersection.base_violation_rate
                    }
                    
                    data_records.append(record)
        
        self.historical_data = pd.DataFrame(data_records)
        logger.info(f"Generated {len(data_records)} traffic data records")
        
        return self.historical_data
    
    def save_to_csv(self, filename: str = "traffic_data.csv"):
        """Save generated data to CSV file"""
        if self.historical_data.empty:
            raise ValueError("No data to save. Generate data first.")
        
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        self.historical_data.to_csv(filename, index=False)
        logger.info(f"Traffic data saved to {filename}")
        
        # Generate summary statistics
        self._generate_summary_report(filename)
    
    def _generate_summary_report(self, csv_filename: str):
        """Generate summary report of the generated data"""
        report_filename = csv_filename.replace('.csv', '_summary.txt')
        
        with open(report_filename, 'w') as f:
            f.write("Traffic Data Generation Summary Report\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Total Records: {len(self.historical_data)}\n")
            f.write(f"Date Range: {self.historical_data['timestamp'].min()} to {self.historical_data['timestamp'].max()}\n")
            f.write(f"Intersections: {len(self.historical_data['intersection_id'].unique())}\n\n")
            
            f.write("Intersection Statistics:\n")
            f.write("-" * 30 + "\n")
            intersection_stats = self.historical_data.groupby('intersection_name').agg({
                'vehicle_count': ['mean', 'max', 'min'],
                'average_speed': ['mean', 'max', 'min'],
                'historical_violation_count': ['mean', 'max', 'sum']
            }).round(2)
            f.write(intersection_stats.to_string())
            f.write("\n\n")
            
            f.write("Weather Distribution:\n")
            f.write("-" * 20 + "\n")
            weather_dist = self.historical_data['weather_condition'].value_counts()
            f.write(weather_dist.to_string())
            f.write("\n\n")
            
            f.write("Congestion Level Distribution:\n")
            f.write("-" * 30 + "\n")
            congestion_dist = self.historical_data['congestion_level'].value_counts()
            f.write(congestion_dist.to_string())
            f.write("\n\n")
            
            f.write("Special Events:\n")
            f.write("-" * 15 + "\n")
            event_count = self.historical_data['special_event_flag'].sum()
            f.write(f"Total special event records: {event_count}\n")
            f.write(f"Percentage: {(event_count / len(self.historical_data) * 100):.2f}%\n")
        
        logger.info(f"Summary report saved to {report_filename}")
    
    def insert_to_postgresql(self, db_config: Dict[str, str]):
        """Insert generated data into PostgreSQL database"""
        if self.historical_data.empty:
            raise ValueError("No data to insert. Generate data first.")
        
        try:
            # Connect to database
            conn = psycopg2.connect(**db_config)
            cursor = conn.cursor()
            
            # Create table if it doesn't exist
            create_table_query = """
            CREATE TABLE IF NOT EXISTS traffic_simulation_data (
                id SERIAL PRIMARY KEY,
                intersection_id VARCHAR(20) NOT NULL,
                intersection_name VARCHAR(100),
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                timestamp TIMESTAMP NOT NULL,
                vehicle_count INTEGER NOT NULL,
                average_speed DECIMAL(5, 2) NOT NULL,
                congestion_level VARCHAR(20) NOT NULL,
                weather_condition VARCHAR(20) NOT NULL,
                special_event_flag BOOLEAN NOT NULL,
                historical_violation_count INTEGER NOT NULL,
                traffic_capacity INTEGER,
                base_violation_rate DECIMAL(5, 3),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE INDEX IF NOT EXISTS idx_traffic_sim_intersection ON traffic_simulation_data(intersection_id);
            CREATE INDEX IF NOT EXISTS idx_traffic_sim_timestamp ON traffic_simulation_data(timestamp);
            CREATE INDEX IF NOT EXISTS idx_traffic_sim_weather ON traffic_simulation_data(weather_condition);
            """
            
            cursor.execute(create_table_query)
            
            # Prepare data for insertion
            insert_data = []
            for _, row in self.historical_data.iterrows():
                insert_data.append((
                    row['intersection_id'],
                    row['intersection_name'],
                    row['latitude'],
                    row['longitude'],
                    row['timestamp'],
                    row['vehicle_count'],
                    row['average_speed'],
                    row['congestion_level'],
                    row['weather_condition'],
                    row['special_event_flag'],
                    row['historical_violation_count'],
                    row['traffic_capacity'],
                    row['base_violation_rate']
                ))
            
            # Insert data in batches
            insert_query = """
            INSERT INTO traffic_simulation_data (
                intersection_id, intersection_name, latitude, longitude, timestamp,
                vehicle_count, average_speed, congestion_level, weather_condition,
                special_event_flag, historical_violation_count, traffic_capacity,
                base_violation_rate
            ) VALUES %s
            """
            
            execute_values(cursor, insert_query, insert_data)
            
            # Commit transaction
            conn.commit()
            
            # Get record count
            cursor.execute("SELECT COUNT(*) FROM traffic_simulation_data")
            record_count = cursor.fetchone()[0]
            
            cursor.close()
            conn.close()
            
            logger.info(f"Successfully inserted {record_count} records into PostgreSQL")
            
        except Exception as e:
            logger.error(f"Error inserting data into PostgreSQL: {e}")
            raise
    
    def visualize_data(self, save_plots: bool = True):
        """Create visualizations of the generated data"""
        if self.historical_data.empty:
            raise ValueError("No data to visualize. Generate data first.")
        
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        fig, axes = plt.subplots(2, 3, figsize=(20, 12))
        fig.suptitle('Traffic Data Simulation Analysis', fontsize=16)
        
        # 1. Vehicle Count Distribution
        axes[0, 0].hist(self.historical_data['vehicle_count'], bins=50, alpha=0.7, color='skyblue')
        axes[0, 0].set_title('Vehicle Count Distribution')
        axes[0, 0].set_xlabel('Vehicle Count')
        axes[0, 0].set_ylabel('Frequency')
        
        # 2. Average Speed Distribution
        axes[0, 1].hist(self.historical_data['average_speed'], bins=50, alpha=0.7, color='lightgreen')
        axes[0, 1].set_title('Average Speed Distribution')
        axes[0, 1].set_xlabel('Speed (km/h)')
        axes[0, 1].set_ylabel('Frequency')
        
        # 3. Congestion Levels
        congestion_counts = self.historical_data['congestion_level'].value_counts()
        axes[0, 2].bar(congestion_counts.index, congestion_counts.values, color='orange', alpha=0.7)
        axes[0, 2].set_title('Congestion Level Distribution')
        axes[0, 2].set_xlabel('Congestion Level')
        axes[0, 2].set_ylabel('Count')
        
        # 4. Weather Conditions
        weather_counts = self.historical_data['weather_condition'].value_counts()
        axes[1, 0].bar(weather_counts.index, weather_counts.values, color='lightcoral', alpha=0.7)
        axes[1, 0].set_title('Weather Condition Distribution')
        axes[1, 0].set_xlabel('Weather Condition')
        axes[1, 0].set_ylabel('Count')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 5. Violation Count vs Vehicle Count
        sample_data = self.historical_data.sample(n=1000, random_state=42)
        axes[1, 1].scatter(sample_data['vehicle_count'], sample_data['historical_violation_count'], 
                           alpha=0.5, color='purple')
        axes[1, 1].set_title('Violation Count vs Vehicle Count')
        axes[1, 1].set_xlabel('Vehicle Count')
        axes[1, 1].set_ylabel('Historical Violation Count')
        
        # 6. Speed vs Congestion
        congestion_speed = self.historical_data.groupby('congestion_level')['average_speed'].mean()
        axes[1, 2].bar(congestion_speed.index, congestion_speed.values, color='gold', alpha=0.7)
        axes[1, 2].set_title('Average Speed by Congestion Level')
        axes[1, 2].set_xlabel('Congestion Level')
        axes[1, 2].set_ylabel('Average Speed (km/h)')
        
        plt.tight_layout()
        
        if save_plots:
            os.makedirs('data_generation/plots', exist_ok=True)
            plt.savefig('data_generation/plots/traffic_data_analysis.png', dpi=300, bbox_inches='tight')
            logger.info("Plots saved to data_generation/plots/traffic_data_analysis.png")
        
        plt.show()
    
    def generate_correlation_analysis(self):
        """Generate correlation analysis of key variables"""
        if self.historical_data.empty:
            raise ValueError("No data to analyze. Generate data first.")
        
        # Select numeric columns for correlation
        numeric_cols = ['vehicle_count', 'average_speed', 'historical_violation_count', 
                       'traffic_capacity', 'base_violation_rate']
        
        correlation_matrix = self.historical_data[numeric_cols].corr()
        
        # Create heatmap
        plt.figure(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
                   square=True, fmt='.3f')
        plt.title('Correlation Matrix of Traffic Variables')
        plt.tight_layout()
        
        # Save plot
        os.makedirs('data_generation/plots', exist_ok=True)
        plt.savefig('data_generation/plots/correlation_matrix.png', dpi=300, bbox_inches='tight')
        logger.info("Correlation matrix saved to data_generation/plots/correlation_matrix.png")
        
        plt.show()
        
        return correlation_matrix


def main():
    """Main function to generate and save traffic data"""
    # Initialize simulator
    simulator = TrafficDataSimulator()
    
    # Generate data for 30 days starting from January 1, 2024
    start_date = datetime(2024, 1, 1)
    traffic_data = simulator.generate_traffic_data(start_date, days=30)
    
    # Save to CSV
    simulator.save_to_csv("data_generation/traffic_data.csv")
    
    # Create visualizations
    simulator.visualize_data(save_plots=True)
    
    # Generate correlation analysis
    correlation_matrix = simulator.generate_correlation_analysis()
    
    # Database configuration (update with your actual credentials)
    db_config = {
        'host': 'localhost',
        'port': 5432,
        'database': 'traffic_db',
        'user': 'traffic_user',
        'password': 'traffic_pass'
    }
    
    # Insert into PostgreSQL (uncomment when database is ready)
    try:
        simulator.insert_to_postgresql(db_config)
    except Exception as e:
        logger.warning(f"Could not insert into PostgreSQL: {e}")
        logger.info("Make sure PostgreSQL is running and configured correctly")
    
    # Print summary statistics
    print("\n" + "="*50)
    print("TRAFFIC DATA GENERATION COMPLETE")
    print("="*50)
    print(f"Total records generated: {len(traffic_data)}")
    print(f"Date range: {traffic_data['timestamp'].min()} to {traffic_data['timestamp'].max()}")
    print(f"Intersections: {len(traffic_data['intersection_id'].unique())}")
    print(f"Average vehicle count: {traffic_data['vehicle_count'].mean():.2f}")
    print(f"Average speed: {traffic_data['average_speed'].mean():.2f} km/h")
    print(f"Total violations: {traffic_data['historical_violation_count'].sum()}")
    print(f"Special events: {traffic_data['special_event_flag'].sum()}")
    
    # Print correlation insights
    print(f"\nKey Correlations:")
    print(f"Vehicle Count vs Violations: {correlation_matrix.loc['vehicle_count', 'historical_violation_count']:.3f}")
    print(f"Speed vs Violations: {correlation_matrix.loc['average_speed', 'historical_violation_count']:.3f}")
    print(f"Capacity vs Violations: {correlation_matrix.loc['traffic_capacity', 'historical_violation_count']:.3f}")


if __name__ == "__main__":
    main()
