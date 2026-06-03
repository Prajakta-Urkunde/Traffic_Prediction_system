"""
Machine Learning Data Processing Pipeline for Traffic Violation Prediction

This pipeline processes raw traffic data and prepares it for ML model training.
Includes feature engineering, normalization, encoding, and label generation.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split
from typing import Dict, List, Tuple, Any, Optional
import logging
import json
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficMLPipeline:
    """Complete ML pipeline for traffic violation prediction data preparation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._get_default_config()
        self.raw_data: pd.DataFrame = pd.DataFrame()
        self.processed_data: pd.DataFrame = pd.DataFrame()
        self.feature_columns: List[str] = []
        self.target_column: str = 'violation_risk_label'
        self.scalers: Dict[str, Any] = {}
        self.encoders: Dict[str, Any] = {}
        self.feature_importance: Dict[str, float] = {}
        
    def _get_default_config(self) -> Dict[str, Any]:
        """Default configuration for the pipeline"""
        return {
            'input_file': 'data_generation/output/traffic_data.csv',
            'output_file': 'data_processing/processed_traffic_data.csv',
            'test_size': 0.2,
            'random_state': 42,
            'normalization_method': 'standard',  # 'standard', 'minmax', 'robust'
            'feature_engineering': {
                'create_time_features': True,
                'create_weather_features': True,
                'create_congestion_features': True,
                'create_interaction_features': True,
                'create_lag_features': False,
                'create_rolling_features': True
            },
            'label_generation': {
                'method': 'quantile',  # 'quantile', 'fixed_threshold', 'adaptive'
                'risk_thresholds': {
                    'low': 0.3,
                    'medium': 0.6,
                    'high': 0.8
                },
                'quantiles': [0.33, 0.66]
            },
            'validation': {
                'check_correlations': True,
                'check_feature_importance': True,
                'generate_reports': True
            }
        }
    
    def load_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
        """Load raw traffic data from CSV file"""
        input_file = file_path or self.config['input_file']
        
        logger.info(f"Loading traffic data from {input_file}")
        
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        try:
            self.raw_data = pd.read_csv(input_file)
            logger.info(f"Loaded {len(self.raw_data)} records with {len(self.raw_data.columns)} columns")
            
            # Convert timestamp to datetime
            if 'timestamp' in self.raw_data.columns:
                self.raw_data['timestamp'] = pd.to_datetime(self.raw_data['timestamp'])
            
            # Basic data validation
            self._validate_raw_data()
            
            return self.raw_data
            
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def _validate_raw_data(self):
        """Validate raw data structure"""
        required_columns = [
            'intersection_id', 'timestamp', 'vehicle_count', 'average_speed',
            'congestion_level', 'weather_condition', 'special_event_flag',
            'historical_violation_count'
        ]
        
        missing_columns = [col for col in required_columns if col not in self.raw_data.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        logger.info("Raw data validation passed")
    
    def engineer_features(self) -> pd.DataFrame:
        """Engineer features for ML model training"""
        logger.info("Starting feature engineering...")
        
        # Create a copy to avoid modifying raw data
        data = self.raw_data.copy()
        
        # 1. Time-based features
        if self.config['feature_engineering']['create_time_features']:
            data = self._create_time_features(data)
        
        # 2. Weather features
        if self.config['feature_engineering']['create_weather_features']:
            data = self._create_weather_features(data)
        
        # 3. Congestion features
        if self.config['feature_engineering']['create_congestion_features']:
            data = self._create_congestion_features(data)
        
        # 4. Interaction features
        if self.config['feature_engineering']['create_interaction_features']:
            data = self._create_interaction_features(data)
        
        # 5. Rolling features (if enough data)
        if self.config['feature_engineering']['create_rolling_features']:
            data = self._create_rolling_features(data)
        
        # 6. Lag features (if enabled)
        if self.config['feature_engineering']['create_lag_features']:
            data = self._create_lag_features(data)
        
        self.processed_data = data
        logger.info(f"Feature engineering completed. Final shape: {data.shape}")
        
        return data
    
    def _create_time_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create time-based features"""
        logger.info("Creating time-based features...")
        
        # Extract time components
        data['hour_of_day'] = data['timestamp'].dt.hour
        data['day_of_week'] = data['timestamp'].dt.dayofweek
        data['day_of_month'] = data['timestamp'].dt.day
        data['month'] = data['timestamp'].dt.month
        data['quarter'] = data['timestamp'].dt.quarter
        data['year'] = data['timestamp'].dt.year
        
        # Cyclical encoding for time features
        data['hour_sin'] = np.sin(2 * np.pi * data['hour_of_day'] / 24)
        data['hour_cos'] = np.cos(2 * np.pi * data['hour_of_day'] / 24)
        data['day_sin'] = np.sin(2 * np.pi * data['day_of_week'] / 7)
        data['day_cos'] = np.cos(2 * np.pi * data['day_of_week'] / 7)
        data['month_sin'] = np.sin(2 * np.pi * data['month'] / 12)
        data['month_cos'] = np.cos(2 * np.pi * data['month'] / 12)
        
        # Rush hour indicators
        data['is_morning_rush'] = ((data['hour_of_day'] >= 7) & (data['hour_of_day'] <= 9)).astype(int)
        data['is_evening_rush'] = ((data['hour_of_day'] >= 17) & (data['hour_of_day'] <= 19)).astype(int)
        data['is_rush_hour'] = (data['is_morning_rush'] | data['is_evening_rush']).astype(int)
        
        # Weekend indicator
        data['is_weekend'] = (data['day_of_week'] >= 5).astype(int)
        
        # Time of day categories
        data['time_of_day'] = pd.cut(data['hour_of_day'], 
                                    bins=[-1, 6, 12, 18, 24], 
                                    labels=['night', 'morning', 'afternoon', 'evening'])
        
        logger.info("Time-based features created")
        return data
    
    def _create_weather_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create weather-related features"""
        logger.info("Creating weather features...")
        
        # Weather severity score
        weather_severity = {
            'clear': 0,
            'cloudy': 1,
            'fog': 2,
            'rain': 3,
            'snow': 4
        }
        
        data['weather_severity'] = data['weather_condition'].map(weather_severity)
        
        # Bad weather indicators
        data['is_bad_weather'] = (data['weather_severity'] >= 2).astype(int)
        data['is_precipitation'] = data['weather_condition'].isin(['rain', 'snow']).astype(int)
        
        # Weather visibility impact
        visibility_impact = {
            'clear': 1.0,
            'cloudy': 0.9,
            'fog': 0.5,
            'rain': 0.7,
            'snow': 0.6
        }
        
        data['visibility_factor'] = data['weather_condition'].map(visibility_impact)
        
        logger.info("Weather features created")
        return data
    
    def _create_congestion_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create congestion-related features"""
        logger.info("Creating congestion features...")
        
        # Traffic density ratio
        if 'traffic_capacity' in data.columns:
            data['traffic_density_ratio'] = data['vehicle_count'] / data['traffic_capacity']
            data['is_over_capacity'] = (data['traffic_density_ratio'] > 1.0).astype(int)
        else:
            # Use average capacity if not available
            avg_capacity = data['vehicle_count'].mean() * 2
            data['traffic_density_ratio'] = data['vehicle_count'] / avg_capacity
            data['is_over_capacity'] = (data['traffic_density_ratio'] > 1.0).astype(int)
        
        # Congestion level encoding
        congestion_encoding = {
            'low': 0,
            'medium': 1,
            'high': 2,
            'severe': 3
        }
        
        data['congestion_numeric'] = data['congestion_level'].map(congestion_encoding)
        
        # Speed efficiency (actual speed vs expected speed)
        expected_speed = 50  # km/h base expected speed
        data['speed_efficiency'] = data['average_speed'] / expected_speed
        data['is_slow_traffic'] = (data['average_speed'] < 30).astype(int)
        
        # Congestion risk score
        data['congestion_risk_score'] = (
            data['traffic_density_ratio'] * 0.4 +
            (1 - data['speed_efficiency']) * 0.3 +
            data['congestion_numeric'] * 0.3
        )
        
        logger.info("Congestion features created")
        return data
    
    def _create_interaction_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create interaction features between variables"""
        logger.info("Creating interaction features...")
        
        # Weather x Traffic interactions
        data['weather_traffic_interaction'] = data['weather_severity'] * data['traffic_density_ratio']
        
        # Time x Traffic interactions
        data['rush_hour_traffic'] = data['is_rush_hour'] * data['vehicle_count']
        data['weekend_traffic'] = data['is_weekend'] * data['vehicle_count']
        
        # Speed x Congestion interactions
        data['speed_congestion_interaction'] = data['average_speed'] * data['congestion_numeric']
        
        # Event x Traffic interactions
        data['event_traffic_impact'] = data['special_event_flag'] * data['vehicle_count']
        
        # Weather x Speed interactions
        data['weather_speed_impact'] = data['weather_severity'] * data['average_speed']
        
        # Complex interaction: Risk score components
        data['violation_risk_factor'] = (
            data['traffic_density_ratio'] * 0.3 +
            (1 - data['speed_efficiency']) * 0.2 +
            data['weather_severity'] * 0.2 +
            data['is_rush_hour'] * 0.1 +
            data['special_event_flag'] * 0.2
        )
        
        logger.info("Interaction features created")
        return data
    
    def _create_rolling_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create rolling window features"""
        logger.info("Creating rolling features...")
        
        # Sort by intersection and timestamp for rolling calculations
        data_sorted = data.sort_values(['intersection_id', 'timestamp'])
        
        # Calculate rolling features for each intersection
        window_sizes = [3, 6, 12]  # 3, 6, 12 hour windows
        
        for window in window_sizes:
            # Rolling mean of vehicle count
            data[f'vehicle_count_rolling_mean_{window}h'] = (
                data_sorted.groupby('intersection_id')['vehicle_count']
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(level=0, drop=True)
            )
            
            # Rolling mean of speed
            data[f'speed_rolling_mean_{window}h'] = (
                data_sorted.groupby('intersection_id')['average_speed']
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(level=0, drop=True)
            )
            
            # Rolling mean of violations
            data[f'violations_rolling_mean_{window}h'] = (
                data_sorted.groupby('intersection_id')['historical_violation_count']
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(level=0, drop=True)
            )
            
            # Rolling standard deviation of vehicle count
            data[f'vehicle_count_rolling_std_{window}h'] = (
                data_sorted.groupby('intersection_id')['vehicle_count']
                .rolling(window=window, min_periods=1)
                .std()
                .reset_index(level=0, drop=True)
                .fillna(0)
            )
        
        # Trend features (change from previous period)
        data['vehicle_count_trend'] = (
            data_sorted.groupby('intersection_id')['vehicle_count']
            .diff()
            .fillna(0)
        )
        
        data['speed_trend'] = (
            data_sorted.groupby('intersection_id')['average_speed']
            .diff()
            .fillna(0)
        )
        
        logger.info("Rolling features created")
        return data
    
    def _create_lag_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create lag features for time series analysis"""
        logger.info("Creating lag features...")
        
        # Sort data for lag calculations
        data_sorted = data.sort_values(['intersection_id', 'timestamp'])
        
        # Create lag features for key variables
        lag_periods = [1, 2, 3]  # 1, 2, 3 hour lags
        
        for lag in lag_periods:
            data[f'vehicle_count_lag_{lag}h'] = (
                data_sorted.groupby('intersection_id')['vehicle_count']
                .shift(lag)
                .fillna(method='bfill')
            )
            
            data[f'speed_lag_{lag}h'] = (
                data_sorted.groupby('intersection_id')['average_speed']
                .shift(lag)
                .fillna(method='bfill')
            )
            
            data[f'violations_lag_{lag}h'] = (
                data_sorted.groupby('intersection_id')['historical_violation_count']
                .shift(lag)
                .fillna(method='bfill')
            )
        
        logger.info("Lag features created")
        return data
    
    def normalize_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Normalize numerical features"""
        logger.info("Normalizing numerical features...")
        
        # Identify numerical columns to normalize
        numerical_columns = data.select_dtypes(include=[np.number]).columns.tolist()
        
        # Exclude target column and certain ID columns
        exclude_columns = ['intersection_id', 'timestamp', self.target_column]
        numerical_columns = [col for col in numerical_columns if col not in exclude_columns]
        
        # Choose normalization method
        method = self.config['normalization_method']
        
        if method == 'standard':
            scaler = StandardScaler()
        elif method == 'minmax':
            scaler = MinMaxScaler()
        elif method == 'robust':
            from sklearn.preprocessing import RobustScaler
            scaler = RobustScaler()
        else:
            raise ValueError(f"Unknown normalization method: {method}")
        
        # Fit and transform numerical columns
        data[numerical_columns] = scaler.fit_transform(data[numerical_columns])
        
        # Store scaler for later use
        self.scalers['numerical'] = scaler
        
        logger.info(f"Normalized {len(numerical_columns)} numerical features using {method} scaling")
        return data
    
    def encode_categorical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features"""
        logger.info("Encoding categorical features...")
        
        # Identify categorical columns
        categorical_columns = data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Exclude ID and timestamp columns
        exclude_columns = ['intersection_id', 'timestamp']
        categorical_columns = [col for col in categorical_columns if col not in exclude_columns]
        
        for column in categorical_columns:
            if column in data.columns:
                # Use LabelEncoder for ordinal encoding
                encoder = LabelEncoder()
                data[f'{column}_encoded'] = encoder.fit_transform(data[column].astype(str))
                
                # Store encoder for later use
                self.encoders[column] = encoder
                
                # Drop original column (optional - keep for interpretability)
                # data.drop(column, axis=1, inplace=True)
        
        logger.info(f"Encoded {len(categorical_columns)} categorical features")
        return data
    
    def generate_violation_risk_labels(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate violation risk labels for supervised learning"""
        logger.info("Generating violation risk labels...")
        
        method = self.config['label_generation']['method']
        
        if method == 'quantile':
            data = self._generate_quantile_labels(data)
        elif method == 'fixed_threshold':
            data = self._generate_threshold_labels(data)
        elif method == 'adaptive':
            data = self._generate_adaptive_labels(data)
        else:
            raise ValueError(f"Unknown label generation method: {method}")
        
        # Create binary labels for classification
        data['violation_risk_binary'] = (data[self.target_column] != 'low').astype(int)
        
        # Create ordinal labels
        label_mapping = {'low': 0, 'medium': 1, 'high': 2, 'severe': 3}
        data['violation_risk_ordinal'] = data[self.target_column].map(label_mapping)
        
        logger.info("Violation risk labels generated")
        return data
    
    def _generate_quantile_labels(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate labels using quantile-based approach"""
        # Use historical violation count as basis for risk labeling
        violation_col = 'historical_violation_count'
        
        if violation_col not in data.columns:
            raise ValueError(f"Column {violation_col} not found for label generation")
        
        # Calculate quantiles
        quantiles = self.config['label_generation']['quantiles']
        thresholds = data[violation_col].quantile(quantiles).tolist()
        
        # Generate labels based on quantiles
        conditions = [
            data[violation_col] <= thresholds[0],
            (data[violation_col] > thresholds[0]) & (data[violation_col] <= thresholds[1]),
            data[violation_col] > thresholds[1]
        ]
        
        labels = ['low', 'medium', 'high']
        
        data[self.target_column] = np.select(conditions, labels, default='medium')
        
        logger.info(f"Generated quantile-based labels with thresholds: {thresholds}")
        return data
    
    def _generate_threshold_labels(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate labels using fixed thresholds"""
        violation_col = 'historical_violation_count'
        thresholds = self.config['label_generation']['risk_thresholds']
        
        if violation_col not in data.columns:
            raise ValueError(f"Column {violation_col} not found for label generation")
        
        # Calculate threshold values based on data distribution
        max_violations = data[violation_col].max()
        
        low_threshold = max_violations * thresholds['low']
        medium_threshold = max_violations * thresholds['medium']
        high_threshold = max_violations * thresholds['high']
        
        # Generate labels
        conditions = [
            data[violation_col] <= low_threshold,
            (data[violation_col] > low_threshold) & (data[violation_col] <= medium_threshold),
            (data[violation_col] > medium_threshold) & (data[violation_col] <= high_threshold),
            data[violation_col] > high_threshold
        ]
        
        labels = ['low', 'medium', 'high', 'severe']
        
        data[self.target_column] = np.select(conditions, labels, default='medium')
        
        logger.info(f"Generated threshold-based labels: {low_threshold:.2f}, {medium_threshold:.2f}, {high_threshold:.2f}")
        return data
    
    def _generate_adaptive_labels(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate labels using adaptive approach based on multiple factors"""
        # Create composite risk score
        data['composite_risk_score'] = (
            data['historical_violation_count'] * 0.4 +
            data.get('traffic_density_ratio', 0) * 50 * 0.3 +  # Scale to similar range
            (1 - data.get('speed_efficiency', 1)) * 50 * 0.2 +
            data.get('weather_severity', 0) * 10 * 0.1
        )
        
        # Use adaptive quantiles based on intersection
        def adaptive_labels(group):
            quantiles = [0.25, 0.5, 0.75]
            thresholds = group['composite_risk_score'].quantile(quantiles).tolist()
            
            conditions = [
                group['composite_risk_score'] <= thresholds[0],
                (group['composite_risk_score'] > thresholds[0]) & (group['composite_risk_score'] <= thresholds[1]),
                (group['composite_risk_score'] > thresholds[1]) & (group['composite_risk_score'] <= thresholds[2]),
                group['composite_risk_score'] > thresholds[2]
            ]
            
            labels = ['low', 'medium', 'high', 'severe']
            return pd.Series(np.select(conditions, labels, default='medium'), index=group.index)
        
        data[self.target_column] = data.groupby('intersection_id').apply(adaptive_labels).reset_index(level=0, drop=True)
        
        logger.info("Generated adaptive labels based on composite risk score")
        return data
    
    def select_features(self, data: pd.DataFrame) -> List[str]:
        """Select relevant features for ML training"""
        logger.info("Selecting features for ML training...")
        
        # Exclude non-feature columns
        exclude_columns = [
            'intersection_id', 'timestamp', self.target_column,
            'violation_risk_binary', 'violation_risk_ordinal'
        ]
        
        # Get all numerical columns
        numerical_features = data.select_dtypes(include=[np.number]).columns.tolist()
        numerical_features = [col for col in numerical_features if col not in exclude_columns]
        
        # Get encoded categorical features
        categorical_features = [col for col in data.columns if col.endswith('_encoded')]
        
        # Combine features
        all_features = numerical_features + categorical_features
        
        # Remove features with too many missing values
        missing_threshold = 0.1  # 10% missing values threshold
        feature_missing = data[all_features].isnull().mean()
        selected_features = [col for col in all_features if feature_missing[col] <= missing_threshold]
        
        # Remove features with low variance
        if len(selected_features) > 0:
            variance_threshold = 0.01
            feature_variance = data[selected_features].var()
            selected_features = [col for col in selected_features if feature_variance[col] >= variance_threshold]
        
        self.feature_columns = selected_features
        logger.info(f"Selected {len(selected_features)} features out of {len(all_features)} available")
        
        return selected_features
    
    def prepare_train_test_split(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        """Prepare train/test split for ML training"""
        logger.info("Preparing train/test split...")
        
        # Ensure we have features selected
        if not self.feature_columns:
            self.select_features(data)
        
        # Prepare features and target
        X = data[self.feature_columns].copy()
        y = data[self.target_column].copy()
        
        # Handle any remaining missing values
        X.fillna(X.mean(), inplace=True)
        
        # Split data
        test_size = self.config['test_size']
        random_state = self.config['random_state']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        logger.info(f"Train set: {X_train.shape[0]} samples")
        logger.info(f"Test set: {X_test.shape[0]} samples")
        logger.info(f"Target distribution: {y.value_counts().to_dict()}")
        
        return X_train, X_test, y_train, y_test
    
    def run_complete_pipeline(self, input_file: Optional[str] = None) -> Dict[str, Any]:
        """Run the complete ML data preparation pipeline"""
        logger.info("Starting complete ML pipeline...")
        
        # 1. Load data
        data = self.load_data(input_file)
        
        # 2. Feature engineering
        data = self.engineer_features(data)
        
        # 3. Encode categorical features
        data = self.encode_categorical_features(data)
        
        # 4. Generate labels
        data = self.generate_violation_risk_labels(data)
        
        # 5. Normalize features
        data = self.normalize_features(data)
        
        # 6. Feature selection
        selected_features = self.select_features(data)
        
        # 7. Train/test split
        X_train, X_test, y_train, y_test = self.prepare_train_test_split(data)
        
        # 8. Save processed data
        self.save_processed_data(data, X_train, X_test, y_train, y_test)
        
        # 9. Generate reports
        if self.config['validation']['generate_reports']:
            self.generate_reports(data, X_train, X_test, y_train, y_test)
        
        results = {
            'processed_data_shape': data.shape,
            'feature_count': len(selected_features),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'feature_columns': selected_features,
            'target_distribution': y_train.value_counts().to_dict(),
            'data_quality_score': self._calculate_data_quality_score(data)
        }
        
        logger.info("Complete ML pipeline finished successfully")
        return results
    
    def save_processed_data(self, data: pd.DataFrame, X_train: pd.DataFrame, 
                          X_test: pd.DataFrame, y_train: pd.Series, y_test: pd.Series):
        """Save processed data and splits"""
        output_dir = os.path.dirname(self.config['output_file'])
        os.makedirs(output_dir, exist_ok=True)
        
        # Save complete processed dataset
        data.to_csv(self.config['output_file'], index=False)
        
        # Save train/test splits
        train_file = self.config['output_file'].replace('.csv', '_train.csv')
        test_file = self.config['output_file'].replace('.csv', '_test.csv')
        
        train_data = X_train.copy()
        train_data[self.target_column] = y_train
        train_data.to_csv(train_file, index=False)
        
        test_data = X_test.copy()
        test_data[self.target_column] = y_test
        test_data.to_csv(test_file, index=False)
        
        # Save feature list and encoders
        metadata_file = self.config['output_file'].replace('.csv', '_metadata.json')
        metadata = {
            'feature_columns': self.feature_columns,
            'target_column': self.target_column,
            'scalers': {name: type(scaler).__name__ for name, scaler in self.scalers.items()},
            'encoders': list(self.encoders.keys()),
            'config': self.config
        }
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)
        
        logger.info(f"Processed data saved to {output_dir}")
    
    def generate_reports(self, data: pd.DataFrame, X_train: pd.DataFrame, 
                        X_test: pd.DataFrame, y_train: pd.Series, y_test: pd.Series):
        """Generate comprehensive reports"""
        logger.info("Generating reports...")
        
        output_dir = os.path.dirname(self.config['output_file'])
        
        # Feature importance report
        if self.config['validation']['check_feature_importance']:
            self._generate_feature_importance_report(X_train, y_train, output_dir)
        
        # Correlation analysis
        if self.config['validation']['check_correlations']:
            self._generate_correlation_report(data, output_dir)
        
        # Data summary report
        self._generate_summary_report(data, X_train, X_test, y_train, y_test, output_dir)
        
        logger.info("Reports generated")
    
    def _generate_feature_importance_report(self, X: pd.DataFrame, y: pd.Series, output_dir: str):
        """Generate feature importance report using simple correlation"""
        # For binary classification
        if y.nunique() == 2:
            y_binary = (y != 'low').astype(int)
            correlations = X.corrwith(pd.Series(y_binary))
        else:
            # For multiclass, use one-vs-rest approach
            y_ordinal = y.map({'low': 0, 'medium': 1, 'high': 2, 'severe': 3})
            correlations = X.corrwith(pd.Series(y_ordinal))
        
        # Sort by absolute correlation
        feature_importance = correlations.abs().sort_values(ascending=False)
        
        # Save to file
        importance_file = os.path.join(output_dir, 'feature_importance.csv')
        feature_importance.to_csv(importance_file, header=['importance'])
        
        self.feature_importance = feature_importance.to_dict()
        
        logger.info(f"Feature importance report saved to {importance_file}")
    
    def _generate_correlation_report(self, data: pd.DataFrame, output_dir: str):
        """Generate correlation analysis report"""
        # Select only numerical features
        numerical_data = data.select_dtypes(include=[np.number])
        
        # Calculate correlation matrix
        correlation_matrix = numerical_data.corr()
        
        # Save correlation matrix
        correlation_file = os.path.join(output_dir, 'correlation_matrix.csv')
        correlation_matrix.to_csv(correlation_file)
        
        logger.info(f"Correlation matrix saved to {correlation_file}")
    
    def _generate_summary_report(self, data: pd.DataFrame, X_train: pd.DataFrame, 
                                X_test: pd.DataFrame, y_train: pd.Series, y_test: pd.Series, output_dir: str):
        """Generate comprehensive summary report"""
        report = []
        report.append("TRAFFIC DATA ML PIPELINE SUMMARY REPORT")
        report.append("=" * 50)
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append("")
        
        # Data overview
        report.append("DATA OVERVIEW")
        report.append("-" * 15)
        report.append(f"Total records: {len(data):,}")
        report.append(f"Features: {len(X_train.columns)}")
        report.append(f"Train samples: {len(X_train):,}")
        report.append(f"Test samples: {len(X_test):,}")
        report.append("")
        
        # Target distribution
        report.append("TARGET DISTRIBUTION")
        report.append("-" * 20)
        target_dist = y_train.value_counts()
        for label, count in target_dist.items():
            percentage = (count / len(y_train)) * 100
            report.append(f"{label}: {count:,} ({percentage:.1f}%)")
        report.append("")
        
        # Feature types
        report.append("FEATURE TYPES")
        report.append("-" * 15)
        numerical_features = X_train.select_dtypes(include=[np.number]).shape[1]
        categorical_features = X_train.select_dtypes(exclude=[np.number]).shape[1]
        report.append(f"Numerical features: {numerical_features}")
        report.append(f"Categorical features: {categorical_features}")
        report.append("")
        
        # Data quality
        report.append("DATA QUALITY")
        report.append("-" * 15)
        quality_score = self._calculate_data_quality_score(data)
        report.append(f"Quality score: {quality_score:.2f}/100")
        report.append(f"Missing values: {data.isnull().sum().sum():,}")
        report.append(f"Duplicates: {data.duplicated().sum():,}")
        report.append("")
        
        # Top features
        if self.feature_importance:
            report.append("TOP 10 FEATURES BY IMPORTANCE")
            report.append("-" * 35)
            top_features = list(self.feature_importance.items())[:10]
            for feature, importance in top_features:
                report.append(f"{feature}: {importance:.4f}")
            report.append("")
        
        # Configuration
        report.append("PIPELINE CONFIGURATION")
        report.append("-" * 25)
        report.append(f"Normalization method: {self.config['normalization_method']}")
        report.append(f"Label generation method: {self.config['label_generation']['method']}")
        report.append(f"Test size: {self.config['test_size']}")
        report.append("")
        
        report_text = "\n".join(report)
        
        # Save report
        report_file = os.path.join(output_dir, 'pipeline_summary.txt')
        with open(report_file, 'w') as f:
            f.write(report_text)
        
        logger.info(f"Summary report saved to {report_file}")
    
    def _calculate_data_quality_score(self, data: pd.DataFrame) -> float:
        """Calculate overall data quality score"""
        total_cells = len(data) * len(data.columns)
        missing_cells = data.isnull().sum().sum()
        duplicate_rows = data.duplicated().sum()
        
        # Quality components
        completeness = ((total_cells - missing_cells) / total_cells) * 100
        uniqueness = ((len(data) - duplicate_rows) / len(data)) * 100
        
        # Overall score (weighted average)
        quality_score = (completeness * 0.6 + uniqueness * 0.4)
        
        return quality_score


def main():
    """Main function to run the ML pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Traffic Data ML Pipeline')
    parser.add_argument('--input', help='Input CSV file path')
    parser.add_argument('--output', help='Output CSV file path')
    parser.add_argument('--config', help='Configuration file path')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    config = {}
    if args.config:
        with open(args.config, 'r') as f:
            config = json.load(f)
    
    pipeline = TrafficMLPipeline(config)
    
    # Override input/output if provided
    if args.input:
        pipeline.config['input_file'] = args.input
    if args.output:
        pipeline.config['output_file'] = args.output
    
    try:
        # Run complete pipeline
        results = pipeline.run_complete_pipeline()
        
        # Print results
        print("\n" + "="*50)
        print("ML PIPELINE COMPLETED SUCCESSFULLY")
        print("="*50)
        print(f"Processed data shape: {results['processed_data_shape']}")
        print(f"Features selected: {results['feature_count']}")
        print(f"Train samples: {results['train_samples']:,}")
        print(f"Test samples: {results['test_samples']:,}")
        print(f"Data quality score: {results['data_quality_score']:.2f}/100")
        print(f"Target distribution: {results['target_distribution']}")
        
        print(f"\nFiles generated:")
        print(f"- Processed data: {pipeline.config['output_file']}")
        print(f"- Train data: {pipeline.config['output_file'].replace('.csv', '_train.csv')}")
        print(f"- Test data: {pipeline.config['output_file'].replace('.csv', '_test.csv')}")
        print(f"- Metadata: {pipeline.config['output_file'].replace('.csv', '_metadata.json')}")
        print(f"- Summary report: {pipeline.config['output_file'].replace('.csv', '_pipeline_summary.txt')}")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
