"""
Configuration file for Traffic Data ML Pipeline
"""

import os
from typing import Dict, Any

# Default configuration
DEFAULT_CONFIG = {
    # Input/Output paths
    'input_file': 'data_generation/output/traffic_data.csv',
    'output_file': 'data_processing/output/processed_traffic_data.csv',
    
    # Data split parameters
    'test_size': 0.2,
    'random_state': 42,
    'validation_size': 0.1,  # Additional validation split
    
    # Feature engineering settings
    'feature_engineering': {
        'create_time_features': True,
        'create_weather_features': True,
        'create_congestion_features': True,
        'create_interaction_features': True,
        'create_lag_features': False,  # Set to True for time series
        'create_rolling_features': True,
        'rolling_windows': [3, 6, 12],  # Hours
        'lag_periods': [1, 2, 3],  # Hours
    },
    
    # Normalization settings
    'normalization_method': 'standard',  # 'standard', 'minmax', 'robust'
    'normalization_features': 'auto',  # 'auto' or list of column names
    
    # Label generation settings
    'label_generation': {
        'method': 'quantile',  # 'quantile', 'fixed_threshold', 'adaptive'
        'risk_thresholds': {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8
        },
        'quantiles': [0.33, 0.66],  # For quantile method
        'adaptive_features': [
            'historical_violation_count',
            'traffic_density_ratio',
            'speed_efficiency',
            'weather_severity'
        ]
    },
    
    # Feature selection settings
    'feature_selection': {
        'method': 'variance_threshold',  # 'variance_threshold', 'correlation', 'mutual_info'
        'variance_threshold': 0.01,
        'correlation_threshold': 0.95,
        'max_features': 100,
        'exclude_features': [
            'intersection_id',
            'timestamp',
            'latitude',
            'longitude'
        ]
    },
    
    # Validation settings
    'validation': {
        'check_correlations': True,
        'check_feature_importance': True,
        'generate_reports': True,
        'create_visualizations': True,
        'cross_validation_folds': 5
    },
    
    # Quality control
    'quality_control': {
        'missing_value_threshold': 0.1,  # 10% missing values max
        'duplicate_threshold': 0.05,  # 5% duplicates max
        'outlier_detection': True,
        'outlier_method': 'iqr',  # 'iqr', 'zscore', 'isolation_forest'
        'outlier_threshold': 3.0
    },
    
    # Advanced settings
    'advanced': {
        'enable_pca': False,
        'pca_components': 0.95,  # Keep 95% variance
        'enable_feature_scaling': True,
        'enable_categorical_encoding': True,
        'encoding_method': 'label',  # 'label', 'onehot', 'target'
        'handle_imbalance': True,
        'imbalance_method': 'smote'  # 'smote', 'undersample', 'oversample'
    }
}

# Environment-specific configurations
ENVIRONMENT_CONFIGS = {
    'development': {
        **DEFAULT_CONFIG,
        'test_size': 0.3,
        'validation': {
            **DEFAULT_CONFIG['validation'],
            'generate_reports': True,
            'create_visualizations': True
        }
    },
    
    'production': {
        **DEFAULT_CONFIG,
        'test_size': 0.2,
        'validation': {
            **DEFAULT_CONFIG['validation'],
            'generate_reports': False,
            'create_visualizations': False
        },
        'quality_control': {
            **DEFAULT_CONFIG['quality_control'],
            'missing_value_threshold': 0.05,
            'duplicate_threshold': 0.01
        }
    },
    
    'research': {
        **DEFAULT_CONFIG,
        'feature_engineering': {
            **DEFAULT_CONFIG['feature_engineering'],
            'create_lag_features': True,
            'create_rolling_features': True
        },
        'advanced': {
            **DEFAULT_CONFIG['advanced'],
            'enable_pca': True,
            'handle_imbalance': True
        }
    }
}

# Feature engineering templates
TIME_FEATURES = {
    'basic': ['hour_of_day', 'day_of_week', 'month'],
    'cyclical': ['hour_sin', 'hour_cos', 'day_sin', 'day_cos', 'month_sin', 'month_cos'],
    'derived': ['is_morning_rush', 'is_evening_rush', 'is_weekend', 'time_of_day'],
    'all': ['hour_of_day', 'day_of_week', 'month', 'quarter', 'year',
            'hour_sin', 'hour_cos', 'day_sin', 'day_cos', 'month_sin', 'month_cos',
            'is_morning_rush', 'is_evening_rush', 'is_rush_hour', 'is_weekend', 'time_of_day']
}

WEATHER_FEATURES = {
    'basic': ['weather_severity'],
    'derived': ['is_bad_weather', 'is_precipitation', 'visibility_factor'],
    'all': ['weather_severity', 'is_bad_weather', 'is_precipitation', 'visibility_factor']
}

CONGESTION_FEATURES = {
    'basic': ['traffic_density_ratio', 'congestion_numeric'],
    'derived': ['is_over_capacity', 'speed_efficiency', 'is_slow_traffic'],
    'advanced': ['congestion_risk_score', 'speed_congestion_interaction'],
    'all': ['traffic_density_ratio', 'congestion_numeric', 'is_over_capacity', 
            'speed_efficiency', 'is_slow_traffic', 'congestion_risk_score']
}

INTERACTION_FEATURES = {
    'basic': ['weather_traffic_interaction', 'rush_hour_traffic'],
    'advanced': ['weekend_traffic', 'speed_congestion_interaction', 
               'event_traffic_impact', 'weather_speed_impact'],
    'all': ['weather_traffic_interaction', 'rush_hour_traffic', 'weekend_traffic',
            'speed_congestion_interaction', 'event_traffic_impact', 'weather_speed_impact',
            'violation_risk_factor']
}

# Model-specific configurations
MODEL_CONFIGS = {
    'random_forest': {
        'feature_selection': {
            'method': 'mutual_info',
            'max_features': 50
        },
        'normalization_method': None  # Tree-based models don't need normalization
    },
    
    'xgboost': {
        'feature_selection': {
            'method': 'correlation',
            'correlation_threshold': 0.9
        },
        'normalization_method': None
    },
    
    'neural_network': {
        'normalization_method': 'standard',
        'advanced': {
            'enable_pca': True,
            'pca_components': 0.95
        }
    },
    
    'linear_models': {
        'normalization_method': 'standard',
        'feature_selection': {
            'method': 'correlation',
            'correlation_threshold': 0.95
        }
    },
    
    'time_series': {
        'feature_engineering': {
            'create_lag_features': True,
            'create_rolling_features': True,
            'rolling_windows': [6, 12, 24],
            'lag_periods': [1, 2, 3, 6, 12]
        },
        'normalization_method': 'minmax'
    }
}

# Data quality thresholds
QUALITY_THRESHOLDS = {
    'excellent': {
        'completeness': 95,
        'uniqueness': 98,
        'consistency': 95,
        'validity': 98
    },
    'good': {
        'completeness': 90,
        'uniqueness': 95,
        'consistency': 90,
        'validity': 95
    },
    'acceptable': {
        'completeness': 80,
        'uniqueness': 90,
        'consistency': 85,
        'validity': 90
    },
    'poor': {
        'completeness': 70,
        'uniqueness': 80,
        'consistency': 75,
        'validity': 80
    }
}

# File paths and directories
PATHS = {
    'input_dir': 'data_generation/output',
    'output_dir': 'data_processing/output',
    'reports_dir': 'data_processing/reports',
    'models_dir': 'data_processing/models',
    'logs_dir': 'data_processing/logs'
}

# Logging configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': os.path.join(PATHS['logs_dir'], 'ml_pipeline.log'),
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

def get_config(environment: str = 'development', model_type: str = None) -> Dict[str, Any]:
    """Get configuration for specific environment and model type"""
    
    # Start with base configuration
    config = ENVIRONMENT_CONFIGS.get(environment, DEFAULT_CONFIG).copy()
    
    # Apply model-specific configuration if provided
    if model_type and model_type in MODEL_CONFIGS:
        model_config = MODEL_CONFIGS[model_type]
        
        # Deep merge model config
        for key, value in model_config.items():
            if key in config and isinstance(config[key], dict) and isinstance(value, dict):
                config[key].update(value)
            else:
                config[key] = value
    
    # Ensure paths exist
    for path in PATHS.values():
        os.makedirs(os.path.dirname(path), exist_ok=True)
    
    return config

def get_feature_sets(feature_type: str = 'all') -> Dict[str, List[str]]:
    """Get predefined feature sets"""
    
    feature_sets = {
        'minimal': TIME_FEATURES['basic'] + WEATHER_FEATURES['basic'] + CONGESTION_FEATURES['basic'],
        'standard': TIME_FEATURES['derived'] + WEATHER_FEATURES['derived'] + CONGESTION_FEATURES['derived'],
        'comprehensive': TIME_FEATURES['all'] + WEATHER_FEATURES['all'] + CONGESTION_FEATURES['all'],
        'full': TIME_FEATURES['all'] + WEATHER_FEATURES['all'] + CONGESTION_FEATURES['all'] + INTERACTION_FEATURES['all']
    }
    
    return feature_sets.get(feature_type, feature_sets['comprehensive'])

def validate_config(config: Dict[str, Any]) -> bool:
    """Validate configuration parameters"""
    
    required_keys = [
        'input_file', 'output_file', 'test_size', 'random_state',
        'feature_engineering', 'normalization_method', 'label_generation'
    ]
    
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing required configuration key: {key}")
    
    # Validate values
    if not 0 < config['test_size'] < 1:
        raise ValueError("test_size must be between 0 and 1")
    
    if config['normalization_method'] not in ['standard', 'minmax', 'robust', None]:
        raise ValueError("Invalid normalization method")
    
    if config['label_generation']['method'] not in ['quantile', 'fixed_threshold', 'adaptive']:
        raise ValueError("Invalid label generation method")
    
    return True

# Export main configuration
CONFIG = get_config()
