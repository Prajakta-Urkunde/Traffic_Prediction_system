#!/usr/bin/env python
"""
Simple Traffic Prediction System Demo
Runs without requiring Docker or a full database setup
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

def generate_sample_traffic_data():
    """Generate sample traffic data"""
    data = {
        "timestamp": datetime.now().isoformat(),
        "intersections": []
    }
    
    # Generate data for 5 intersections
    intersections = [
        {"id": 1, "name": "5th Ave & 42nd St", "lat": 40.7505, "lon": -73.9867},
        {"id": 2, "name": "Broadway & 34th St", "lat": 40.7489, "lon": -73.9680},
        {"id": 3, "name": "Park Ave & 59th St", "lat": 40.7685, "lon": -73.9635},
        {"id": 4, "name": "Madison Ave & 34th St", "lat": 40.7489, "lon": -73.9849},
        {"id": 5, "name": "Lexington Ave & 42nd St", "lat": 40.7505, "lon": -73.9740},
    ]
    
    for intersection in intersections:
        traffic_flow = {
            **intersection,
            "vehicle_count": random.randint(20, 200),
            "average_speed": random.uniform(5, 30),  # km/h
            "congestion_level": random.choice(["low", "medium", "high", "critical"]),
            "violation_probability": random.uniform(0, 1),
            "signal_status": random.choice(["red", "green", "yellow"]),
        }
        data["intersections"].append(traffic_flow)
    
    return data

def generate_violations_report():
    """Generate traffic violations report"""
    report = {
        "timestamp": datetime.now().isoformat(),
        "predictions": {
            "high_risk_intersections": [
                {
                    "intersection": "5th Ave & 42nd St",
                    "violation_probability": 0.87,
                    "confidence": 0.92,
                    "recommended_action": "Increase enforcement"
                },
                {
                    "intersection": "Broadway & 34th St",
                    "violation_probability": 0.71,
                    "confidence": 0.85,
                    "recommended_action": "Adjust signal timing"
                }
            ],
            "low_risk_intersections": [
                {
                    "intersection": "Madison Ave & 34th St",
                    "violation_probability": 0.23,
                    "confidence": 0.88,
                    "recommended_action": "Monitor regularly"
                }
            ]
        }
    }
    return report

def main():
    """Main demo function"""
    print("\n" + "="*60)
    print("🚦 Intelligent Urban Traffic Violation Prediction System")
    print("="*60 + "\n")
    
    print("📊 TRAFFIC DATA SNAPSHOT")
    print("-" * 60)
    traffic_data = generate_sample_traffic_data()
    print(json.dumps(traffic_data, indent=2))
    
    print("\n\n🎯 VIOLATION PREDICTION REPORT")
    print("-" * 60)
    violations = generate_violations_report()
    print(json.dumps(violations, indent=2))
    
    print("\n\n📈 SYSTEM STATUS")
    print("-" * 60)
    print(f"✓ Data Generation Module: ACTIVE")
    print(f"✓ Traffic Analysis Engine: ACTIVE")
    print(f"✓ Violation Predictor: ACTIVE")
    print(f"✓ Signal Optimization: READY")
    print(f"✓ Alert System: READY")
    
    print("\n\n🌐 ACCESS POINTS")
    print("-" * 60)
    print("When full system is running:")
    print("  • Frontend Dashboard: http://localhost:3000")
    print("  • Backend API: http://localhost:8000")
    print("  • API Documentation: http://localhost:8000/docs")
    print("  • Health Check: http://localhost:8000/health")
    
    print(" \n📁 PROJECT MODULES")
    print("-" * 60)
    modules = [
        ("alert_system", "Traffic violation alert generation"),
        ("backend", "FastAPI server with REST endpoints"),
        ("data_generation", "Traffic data simulator"),
        ("data_processing", "ML pipeline for feature engineering"),
        ("frontend_dashboard", "React web dashboard"),
        ("heatmap_generator", "Risk heatmap visualization"),
        ("ml_models", "Violation prediction models"),
        ("reinforcement_learning", "Signal optimization with Q-learning"),
        ("road_network", "Graph-based network modeling"),
        ("simulation", "Traffic simulation environment"),
    ]
    
    for module, description in modules:
        module_path = Path(module)
        exists = "✓" if module_path.exists() else "✗"
        print(f"  {exists} {module:<25} - {description}")
    
    print("\n\n🚀 NEXT STEPS TO RUN FULL SYSTEM")
    print("-" * 60)
    print("1. Install Docker and Docker Compose")
    print("2. Run: docker-compose up --build")
    print("3. Or for local Python setup:")
    print("   - python -m pip install -r integration/requirements.txt")
    print("   - python integration/integration_workflow.py")
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
