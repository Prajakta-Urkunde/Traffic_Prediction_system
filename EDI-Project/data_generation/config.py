"""
Configuration file for traffic data generation
"""

import os
from datetime import datetime, timedelta
from typing import Dict, Any

# Database Configuration
DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 5432)),
    'database': os.getenv('DB_NAME', 'traffic_db'),
    'user': os.getenv('DB_USER', 'traffic_user'),
    'password': os.getenv('DB_PASSWORD', 'traffic_pass')
}

# Data Generation Parameters
DATA_GENERATION_CONFIG = {
    'start_date': datetime(2024, 1, 1),
    'days': 30,
    'intersections_count': 20,
    'data_points_per_day': 480,  # 20 intersections * 24 hours
    'base_vehicle_count': 50,
    'base_speed': 45,  # km/h
    'random_seed': 42
}

# File Paths
FILE_PATHS = {
    'output_dir': 'data_generation/output',
    'csv_file': 'data_generation/output/traffic_data.csv',
    'summary_file': 'data_generation/output/traffic_data_summary.txt',
    'plots_dir': 'data_generation/output/plots',
    'correlation_plot': 'data_generation/output/plots/correlation_matrix.png',
    'analysis_plot': 'data_generation/output/plots/traffic_data_analysis.png'
}

# Visualization Settings
VISUALIZATION_CONFIG = {
    'figure_size': (20, 12),
    'dpi': 300,
    'style': 'seaborn-v0_8',
    'save_plots': True,
    'show_plots': True
}

# Intersection Characteristics Templates
INTERSECTION_TEMPLATES = {
    'high_traffic': {
        'capacity_range': (150, 200),
        'violation_rate_range': (0.06, 0.10),
        'rush_hour_multiplier_range': (2.0, 2.5),
        'weather_sensitivity_range': (1.1, 1.3)
    },
    'medium_traffic': {
        'capacity_range': (100, 149),
        'violation_rate_range': (0.04, 0.08),
        'rush_hour_multiplier_range': (1.8, 2.2),
        'weather_sensitivity_range': (0.9, 1.1)
    },
    'low_traffic': {
        'capacity_range': (50, 99),
        'violation_rate_range': (0.02, 0.06),
        'rush_hour_multiplier_range': (1.5, 1.9),
        'weather_sensitivity_range': (0.7, 0.9)
    }
}

# Weather Patterns
WEATHER_PATTERNS = {
    'clear': {'weight': 0.4, 'speed_factor': 1.0, 'traffic_factor': 1.0},
    'cloudy': {'weight': 0.3, 'speed_factor': 0.95, 'traffic_factor': 0.9},
    'rain': {'weight': 0.2, 'speed_factor': 0.7, 'traffic_factor': 0.7},
    'snow': {'weight': 0.05, 'speed_factor': 0.4, 'traffic_factor': 0.5},
    'fog': {'weight': 0.05, 'speed_factor': 0.5, 'traffic_factor': 0.6}
}

# Special Events Configuration
SPECIAL_EVENTS = [
    {
        'name': 'MLK Day',
        'date': datetime(2024, 1, 15),
        'type': 'holiday',
        'traffic_multiplier': 0.7,
        'violation_multiplier': 0.8
    },
    {
        'name': 'Yankees Game',
        'date': datetime(2024, 1, 20),
        'type': 'sports_event',
        'traffic_multiplier': 2.5,
        'violation_multiplier': 1.5
    },
    {
        'name': 'Times Square Concert',
        'date': datetime(2024, 1, 25),
        'type': 'concert',
        'traffic_multiplier': 2.0,
        'violation_multiplier': 1.3
    },
    {
        'name': 'Brooklyn Marathon',
        'date': datetime(2024, 2, 2),
        'type': 'marathon',
        'traffic_multiplier': 0.3,
        'violation_multiplier': 0.5
    }
]

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'data_generation/logs/data_generation.log'
}

# Quality Control Parameters
QUALITY_CONTROL = {
    'min_vehicle_count': 0,
    'max_vehicle_count': 500,
    'min_speed': 5,
    'max_speed': 80,
    'min_violations': 0,
    'max_violations': 50,
    'outlier_threshold': 3.0  # Standard deviations
}

# Data Validation Rules
VALIDATION_RULES = {
    'required_columns': [
        'intersection_id', 'timestamp', 'vehicle_count', 'average_speed',
        'congestion_level', 'weather_condition', 'special_event_flag',
        'historical_violation_count'
    ],
    'data_types': {
        'intersection_id': 'object',
        'timestamp': 'datetime64[ns]',
        'vehicle_count': 'int64',
        'average_speed': 'float64',
        'congestion_level': 'object',
        'weather_condition': 'object',
        'special_event_flag': 'bool',
        'historical_violation_count': 'int64'
    },
    'value_ranges': {
        'vehicle_count': (0, 500),
        'average_speed': (5, 80),
        'historical_violation_count': (0, 50)
    }
}

# Export Configuration
EXPORT_CONFIG = {
    'csv_format': {
        'index': False,
        'date_format': '%Y-%m-%d %H:%M:%S',
        'encoding': 'utf-8'
    },
    'database_batch_size': 1000,
    'create_backup': True
}
