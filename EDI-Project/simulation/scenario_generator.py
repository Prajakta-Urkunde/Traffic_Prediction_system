import json
import random
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ScenarioType(Enum):
    RUSH_HOUR = "rush_hour"
    WEEKEND = "weekend"
    SPECIAL_EVENT = "special_event"
    WEATHER_EVENT = "weather_event"
    ACCIDENT = "accident"
    CONSTRUCTION = "construction"


@dataclass
class TrafficScenario:
    name: str
    scenario_type: ScenarioType
    description: str
    duration_hours: int
    parameters: Dict[str, Any]
    expected_outcomes: Dict[str, Any]


class ScenarioGenerator:
    """Generate various traffic scenarios for testing the AI system"""
    
    def __init__(self):
        self.scenarios: List[TrafficScenario] = []
        self._initialize_scenarios()
    
    def _initialize_scenarios(self):
        """Initialize predefined scenarios"""
        scenarios = [
            TrafficScenario(
                name="Morning Rush Hour",
                scenario_type=ScenarioType.RUSH_HOUR,
                description="Heavy traffic during morning commute hours",
                duration_hours=4,
                parameters={
                    "vehicle_generation_rate": 0.3,
                    "traffic_density_factor": 2.5,
                    "speed_reduction_factor": 0.6,
                    "violation_probability_multiplier": 1.8,
                    "peak_hours": [7, 8, 9],
                    "weather_condition": "clear"
                },
                expected_outcomes={
                    "average_speed": 25,
                    "violation_rate": 0.12,
                    "congestion_level": "high"
                }
            ),
            TrafficScenario(
                name="Evening Rush Hour",
                scenario_type=ScenarioType.RUSH_HOUR,
                description="Heavy traffic during evening commute hours",
                duration_hours=4,
                parameters={
                    "vehicle_generation_rate": 0.35,
                    "traffic_density_factor": 2.8,
                    "speed_reduction_factor": 0.5,
                    "violation_probability_multiplier": 2.0,
                    "peak_hours": [17, 18, 19],
                    "weather_condition": "clear"
                },
                expected_outcomes={
                    "average_speed": 20,
                    "violation_rate": 0.15,
                    "congestion_level": "high"
                }
            ),
            TrafficScenario(
                name="Weekend Light Traffic",
                scenario_type=ScenarioType.WEEKEND,
                description="Light traffic during weekend hours",
                duration_hours=12,
                parameters={
                    "vehicle_generation_rate": 0.08,
                    "traffic_density_factor": 0.6,
                    "speed_reduction_factor": 0.9,
                    "violation_probability_multiplier": 0.8,
                    "peak_hours": [],
                    "weather_condition": "clear"
                },
                expected_outcomes={
                    "average_speed": 55,
                    "violation_rate": 0.03,
                    "congestion_level": "low"
                }
            ),
            TrafficScenario(
                name="Rainy Weather",
                scenario_type=ScenarioType.WEATHER_EVENT,
                description="Reduced visibility and speeds due to rain",
                duration_hours=6,
                parameters={
                    "vehicle_generation_rate": 0.15,
                    "traffic_density_factor": 1.2,
                    "speed_reduction_factor": 0.7,
                    "violation_probability_multiplier": 1.5,
                    "peak_hours": [],
                    "weather_condition": "rain"
                },
                expected_outcomes={
                    "average_speed": 35,
                    "violation_rate": 0.08,
                    "congestion_level": "medium"
                }
            ),
            TrafficScenario(
                name="Snow Storm",
                scenario_type=ScenarioType.WEATHER_EVENT,
                description="Severe weather conditions with snow",
                duration_hours=8,
                parameters={
                    "vehicle_generation_rate": 0.05,
                    "traffic_density_factor": 0.8,
                    "speed_reduction_factor": 0.4,
                    "violation_probability_multiplier": 2.5,
                    "peak_hours": [],
                    "weather_condition": "snow"
                },
                expected_outcomes={
                    "average_speed": 20,
                    "violation_rate": 0.18,
                    "congestion_level": "high"
                }
            ),
            TrafficScenario(
                name="Stadium Event",
                scenario_type=ScenarioType.SPECIAL_EVENT,
                description="High traffic around stadium during event",
                duration_hours=6,
                parameters={
                    "vehicle_generation_rate": 0.4,
                    "traffic_density_factor": 3.0,
                    "speed_reduction_factor": 0.4,
                    "violation_probability_multiplier": 1.3,
                    "peak_hours": [18, 19, 20, 21, 22],
                    "weather_condition": "clear",
                    "event_location": (40.7505, -73.9934),  # Madison Square Garden
                    "event_radius": 2.0  # km
                },
                expected_outcomes={
                    "average_speed": 15,
                    "violation_rate": 0.10,
                    "congestion_level": "very_high"
                }
            ),
            TrafficScenario(
                name="Highway Accident",
                scenario_type=ScenarioType.ACCIDENT,
                description="Multi-vehicle accident causing major delays",
                duration_hours=3,
                parameters={
                    "vehicle_generation_rate": 0.2,
                    "traffic_density_factor": 2.0,
                    "speed_reduction_factor": 0.3,
                    "violation_probability_multiplier": 1.2,
                    "peak_hours": [],
                    "weather_condition": "clear",
                    "accident_location": (40.7614, -73.9776),  # Grand Central area
                    "accident_radius": 1.5,  # km
                    "lane_closure": True
                },
                expected_outcomes={
                    "average_speed": 10,
                    "violation_rate": 0.06,
                    "congestion_level": "severe"
                }
            ),
            TrafficScenario(
                name="Road Construction",
                scenario_type=ScenarioType.CONSTRUCTION,
                description="Ongoing construction reducing road capacity",
                duration_hours=12,
                parameters={
                    "vehicle_generation_rate": 0.18,
                    "traffic_density_factor": 1.8,
                    "speed_reduction_factor": 0.5,
                    "violation_probability_multiplier": 1.4,
                    "peak_hours": [],
                    "weather_condition": "clear",
                    "construction_zones": [
                        {"center": (40.7589, -73.9851), "radius": 1.0, "lanes_closed": 1},
                        {"center": (40.7505, -73.9934), "radius": 0.8, "lanes_closed": 2}
                    ]
                },
                expected_outcomes={
                    "average_speed": 30,
                    "violation_rate": 0.09,
                    "congestion_level": "medium"
                }
            )
        ]
        
        self.scenarios = scenarios
    
    def get_scenario(self, scenario_name: str) -> TrafficScenario:
        """Get a specific scenario by name"""
        for scenario in self.scenarios:
            if scenario.name == scenario_name:
                return scenario
        raise ValueError(f"Scenario '{scenario_name}' not found")
    
    def get_scenarios_by_type(self, scenario_type: ScenarioType) -> List[TrafficScenario]:
        """Get all scenarios of a specific type"""
        return [s for s in self.scenarios if s.scenario_type == scenario_type]
    
    def generate_custom_scenario(self, 
                               name: str,
                               scenario_type: ScenarioType,
                               description: str,
                               duration_hours: int,
                               **parameters) -> TrafficScenario:
        """Generate a custom scenario"""
        
        # Default parameters
        default_params = {
            "vehicle_generation_rate": 0.15,
            "traffic_density_factor": 1.0,
            "speed_reduction_factor": 0.8,
            "violation_probability_multiplier": 1.0,
            "peak_hours": [],
            "weather_condition": "clear"
        }
        
        # Merge with provided parameters
        final_params = {**default_params, **parameters}
        
        # Generate expected outcomes based on parameters
        expected_outcomes = self._estimate_outcomes(final_params)
        
        scenario = TrafficScenario(
            name=name,
            scenario_type=scenario_type,
            description=description,
            duration_hours=duration_hours,
            parameters=final_params,
            expected_outcomes=expected_outcomes
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _estimate_outcomes(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate expected outcomes based on parameters"""
        
        # Base values
        base_speed = 50
        base_violation_rate = 0.05
        
        # Adjust based on parameters
        speed_factor = parameters.get("speed_reduction_factor", 1.0)
        density_factor = parameters.get("traffic_density_factor", 1.0)
        violation_multiplier = parameters.get("violation_probability_multiplier", 1.0)
        
        # Calculate expected outcomes
        expected_speed = base_speed * speed_factor
        expected_violation_rate = base_violation_rate * violation_multiplier * density_factor
        
        # Determine congestion level
        if density_factor > 2.5:
            congestion_level = "very_high"
        elif density_factor > 2.0:
            congestion_level = "high"
        elif density_factor > 1.5:
            congestion_level = "medium"
        else:
            congestion_level = "low"
        
        return {
            "average_speed": expected_speed,
            "violation_rate": min(1.0, expected_violation_rate),
            "congestion_level": congestion_level
        }
    
    def export_scenarios(self, filename: str = "traffic_scenarios.json"):
        """Export all scenarios to JSON file"""
        scenarios_data = []
        
        for scenario in self.scenarios:
            scenario_dict = {
                "name": scenario.name,
                "scenario_type": scenario.scenario_type.value,
                "description": scenario.description,
                "duration_hours": scenario.duration_hours,
                "parameters": scenario.parameters,
                "expected_outcomes": scenario.expected_outcomes
            }
            scenarios_data.append(scenario_dict)
        
        with open(filename, 'w') as f:
            json.dump(scenarios_data, f, indent=2)
        
        logger.info(f"Scenarios exported to {filename}")
    
    def import_scenarios(self, filename: str):
        """Import scenarios from JSON file"""
        try:
            with open(filename, 'r') as f:
                scenarios_data = json.load(f)
            
            imported_scenarios = []
            for scenario_dict in scenarios_data:
                scenario = TrafficScenario(
                    name=scenario_dict["name"],
                    scenario_type=ScenarioType(scenario_dict["scenario_type"]),
                    description=scenario_dict["description"],
                    duration_hours=scenario_dict["duration_hours"],
                    parameters=scenario_dict["parameters"],
                    expected_outcomes=scenario_dict["expected_outcomes"]
                )
                imported_scenarios.append(scenario)
            
            self.scenarios.extend(imported_scenarios)
            logger.info(f"Imported {len(imported_scenarios)} scenarios from {filename}")
            
        except Exception as e:
            logger.error(f"Error importing scenarios: {e}")
            raise
    
    def generate_test_suite(self) -> List[TrafficScenario]:
        """Generate a comprehensive test suite with various scenario types"""
        test_scenarios = []
        
        # Add one scenario of each type
        for scenario_type in ScenarioType:
            scenarios_of_type = self.get_scenarios_by_type(scenario_type)
            if scenarios_of_type:
                test_scenarios.append(random.choice(scenarios_of_type))
        
        # Add some edge cases
        edge_cases = [
            self.generate_custom_scenario(
                name="Extreme Congestion",
                scenario_type=ScenarioType.RUSH_HOUR,
                description="Maximum traffic congestion scenario",
                duration_hours=2,
                vehicle_generation_rate=0.5,
                traffic_density_factor=4.0,
                speed_reduction_factor=0.2,
                violation_probability_multiplier=3.0
            ),
            self.generate_custom_scenario(
                name="Minimal Traffic",
                scenario_type=ScenarioType.WEEKEND,
                description="Very light traffic conditions",
                duration_hours=6,
                vehicle_generation_rate=0.02,
                traffic_density_factor=0.2,
                speed_reduction_factor=1.0,
                violation_probability_multiplier=0.5
            )
        ]
        
        test_scenarios.extend(edge_cases)
        
        return test_scenarios
    
    def compare_scenario_results(self, 
                               scenario_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Compare results from different scenarios"""
        comparison = {
            "scenarios": list(scenario_results.keys()),
            "metrics": {
                "average_speed": [],
                "violation_rate": [],
                "total_vehicles": [],
                "total_violations": []
            }
        }
        
        for scenario_name, results in scenario_results.items():
            comparison["metrics"]["average_speed"].append(results.get("average_speed", 0))
            comparison["metrics"]["violation_rate"].append(results.get("violation_rate", 0))
            comparison["metrics"]["total_vehicles"].append(results.get("total_vehicles", 0))
            comparison["metrics"]["total_violations"].append(results.get("total_violations", 0))
        
        # Calculate statistics
        for metric, values in comparison["metrics"].items():
            comparison[f"{metric}_stats"] = {
                "mean": np.mean(values),
                "std": np.std(values),
                "min": np.min(values),
                "max": np.max(values)
            }
        
        return comparison
    
    def get_scenario_recommendations(self, scenario: TrafficScenario) -> List[str]:
        """Get recommendations for handling a specific scenario"""
        recommendations = []
        
        if scenario.scenario_type == ScenarioType.RUSH_HOUR:
            recommendations.extend([
                "Increase signal cycle times during peak hours",
                "Deploy additional traffic enforcement units",
                "Activate variable speed limits",
                "Provide real-time traffic advisories"
            ])
        
        elif scenario.scenario_type == ScenarioType.WEATHER_EVENT:
            weather = scenario.parameters.get("weather_condition", "clear")
            if weather == "rain":
                recommendations.extend([
                    "Reduce speed limits by 20%",
                    "Increase following distance enforcement",
                    "Activate weather warning systems"
                ])
            elif weather == "snow":
                recommendations.extend([
                    "Reduce speed limits by 50%",
                    "Deploy snow removal equipment",
                    "Issue travel advisories"
                ])
        
        elif scenario.scenario_type == ScenarioType.SPECIAL_EVENT:
            recommendations.extend([
                "Implement temporary traffic restrictions",
                "Deploy additional traffic control personnel",
                "Set up detour routes",
                "Coordinate with event organizers"
            ])
        
        elif scenario.scenario_type == ScenarioType.ACCIDENT:
            recommendations.extend([
                "Immediately dispatch emergency services",
                "Implement lane closures",
                "Activate diversion routes",
                "Update traffic information systems"
            ])
        
        elif scenario.scenario_type == ScenarioType.CONSTRUCTION:
            recommendations.extend([
                "Provide clear signage for detours",
                "Adjust signal timing for reduced capacity",
                "Increase monitoring of construction zones",
                "Provide alternative route information"
            ])
        
        return recommendations


def main():
    """Main function to demonstrate scenario generation"""
    generator = ScenarioGenerator()
    
    # Print available scenarios
    print("Available Scenarios:")
    for scenario in generator.scenarios:
        print(f"- {scenario.name}: {scenario.description}")
    
    # Generate a custom scenario
    custom_scenario = generator.generate_custom_scenario(
        name="Custom Test Scenario",
        scenario_type=ScenarioType.RUSH_HOUR,
        description="Custom scenario for testing",
        duration_hours=3,
        vehicle_generation_rate=0.25,
        traffic_density_factor=1.8
    )
    
    print(f"\nGenerated custom scenario: {custom_scenario.name}")
    print(f"Expected outcomes: {custom_scenario.expected_outcomes}")
    
    # Get recommendations for a scenario
    rush_hour_scenario = generator.get_scenario("Morning Rush Hour")
    recommendations = generator.get_scenario_recommendations(rush_hour_scenario)
    
    print(f"\nRecommendations for {rush_hour_scenario.name}:")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    # Export scenarios
    generator.export_scenarios()
    print("\nScenarios exported to traffic_scenarios.json")


if __name__ == "__main__":
    main()
