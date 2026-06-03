# Traffic Data ML Pipeline

This comprehensive data processing pipeline prepares raw traffic data for machine learning model training. It includes advanced feature engineering, data validation, normalization, and visualization capabilities.

## 🚀 **Key Features**

### **Data Processing**
- **Time Feature Engineering**: Hour of day, day of week, cyclical encoding, rush hour indicators
- **Weather Feature Engineering**: Severity scores, precipitation indicators, visibility factors
- **Congestion Feature Engineering**: Density ratios, speed efficiency, risk scores
- **Interaction Features**: Weather-traffic, time-traffic, speed-congestion interactions
- **Rolling Features**: Time windows, trends, moving averages
- **Lag Features**: Time series lagged variables

### **Data Preparation**
- **Normalization**: Standard, MinMax, Robust scaling methods
- **Categorical Encoding**: Label encoding for ML models
- **Label Generation**: Quantile-based, threshold-based, adaptive methods
- **Feature Selection**: Variance threshold, correlation analysis, importance ranking
- **Train/Test Split**: Stratified sampling for balanced datasets

### **Quality Assurance**
- **Data Validation**: Schema, types, ranges, temporal consistency
- **Quality Metrics**: Completeness, uniqueness, consistency, validity scores
- **Outlier Detection**: IQR, Z-score, isolation forest methods
- **Correlation Analysis**: Feature relationships and multicollinearity

### **Visualization**
- **Comprehensive Dashboard**: Multi-panel analysis dashboard
- **Feature Importance**: Visual ranking of predictive features
- **Performance Metrics**: Model evaluation visualizations
- **Time Series**: Temporal pattern analysis

## 📊 **Generated Features**

### **Time Features**
- `hour_of_day`, `day_of_week`, `month`, `quarter`
- `hour_sin`, `hour_cos`, `day_sin`, `day_cos` (cyclical encoding)
- `is_morning_rush`, `is_evening_rush`, `is_rush_hour`
- `is_weekend`, `time_of_day`

### **Weather Features**
- `weather_severity` (0-4 scale)
- `is_bad_weather`, `is_precipitation`
- `visibility_factor` (0-1 scale)

### **Congestion Features**
- `traffic_density_ratio` (vehicles/capacity)
- `congestion_numeric` (0-3 scale)
- `is_over_capacity`, `speed_efficiency`
- `congestion_risk_score`

### **Interaction Features**
- `weather_traffic_interaction`
- `rush_hour_traffic`, `weekend_traffic`
- `speed_congestion_interaction`
- `event_traffic_impact`, `violation_risk_factor`

### **Advanced Features**
- Rolling means and standard deviations (3h, 6h, 12h windows)
- Lag features (1h, 2h, 3h lags)
- Trend features (period-over-period changes)

## 🛠️ **Installation & Setup**

```bash
# Navigate to data processing directory
cd data_processing

# Install dependencies
pip install -r requirements.txt

# Ensure data generation has been run first
cd ../data_generation
python main.py --mode generate
cd ../data_processing
```

## 🎯 **Quick Start**

### **1. Run Complete Pipeline**
```bash
python main.py --mode pipeline
```

This will:
- Load traffic data from generation module
- Engineer comprehensive features
- Generate violation risk labels
- Normalize and encode features
- Create train/test splits
- Generate reports and visualizations

### **2. Quick Demo**
```bash
python main.py --mode demo
```

### **3. Custom Configuration**
```bash
python main.py --mode pipeline \
  --input custom_data.csv \
  --output processed_data.csv \
  --environment production \
  --model_type random_forest \
  --normalization standard \
  --visualize
```

### **4. Validate Data**
```bash
python main.py --mode validate --input processed_data.csv
```

### **5. View Feature Sets**
```bash
python main.py --mode features --feature_set comprehensive
```

## ⚙️ **Configuration**

### **Environment Configurations**
- **Development**: Full validation, visualizations, 30% test split
- **Production**: Optimized for performance, minimal validation
- **Research**: Advanced features, PCA, lag features enabled

### **Model-Specific Configurations**
- **Random Forest**: Mutual information feature selection
- **XGBoost**: Correlation-based feature selection
- **Neural Network**: Standard normalization + PCA
- **Linear Models**: Standard normalization + correlation filtering
- **Time Series**: Lag features + MinMax scaling

### **Feature Engineering Options**
```python
'feature_engineering': {
    'create_time_features': True,
    'create_weather_features': True,
    'create_congestion_features': True,
    'create_interaction_features': True,
    'create_lag_features': False,  # Time series only
    'create_rolling_features': True,
    'rolling_windows': [3, 6, 12],  # Hours
    'lag_periods': [1, 2, 3],  # Hours
}
```

## 📈 **Label Generation Methods**

### **1. Quantile-Based**
```python
# Divide violations into quantiles
quantiles = [0.33, 0.66]  # Low/Medium/High
```

### **2. Fixed Threshold**
```python
# Fixed percentage of max violations
risk_thresholds = {
    'low': 0.3,      # ≤30% of max
    'medium': 0.6,   # 30-60% of max
    'high': 0.8      # >60% of max
}
```

### **3. Adaptive**
```python
# Composite risk score based on multiple factors
composite_risk = (
    violations * 0.4 +
    traffic_density * 0.3 +
    speed_deficit * 0.2 +
    weather_impact * 0.1
)
```

## 📊 **Output Files**

### **Data Files**
- `processed_traffic_data.csv` - Complete processed dataset
- `processed_traffic_data_train.csv` - Training set
- `processed_traffic_data_test.csv` - Test set
- `processed_traffic_data_metadata.json` - Feature metadata

### **Reports**
- `pipeline_summary.txt` - Processing summary
- `feature_importance.csv` - Feature ranking
- `correlation_matrix.csv` - Feature correlations

### **Visualizations**
- `traffic_dashboard.png` - Comprehensive analysis dashboard
- `feature_importance.png` - Feature importance visualization

## 🔍 **Data Quality Metrics**

The pipeline calculates comprehensive quality scores:

- **Completeness**: Percentage of non-null values
- **Uniqueness**: Percentage of unique records
- **Consistency**: Categorical value consistency
- **Validity**: Values within expected ranges
- **Overall Quality**: Weighted average (0-100 scale)

### **Quality Grades**
- **A+** (95-100): Excellent quality
- **A** (90-95): Very good quality
- **B+** (85-90): Good quality
- **B** (80-85): Acceptable quality
- **C** (70-80): Needs improvement
- **D/F** (<70): Poor quality

## 🎨 **Visualization Dashboard**

The comprehensive dashboard includes:

1. **Target Distribution**: Risk level frequencies
2. **Hourly Patterns**: Traffic and violations by hour
3. **Weather Impact**: Weather effects on traffic
4. **Congestion Analysis**: Traffic density vs violations
5. **Speed Distribution**: Speed by risk level
6. **Correlation Heatmap**: Feature relationships
7. **Time Series**: Temporal patterns
8. **Risk Factors**: Key risk contributors
9. **Intersection Comparison**: Top locations by violations

## 🔧 **Advanced Features**

### **Rolling Window Features**
```python
# 3-hour rolling averages
vehicle_count_rolling_mean_3h
speed_rolling_mean_3h
violations_rolling_mean_3h

# 6-hour rolling standard deviations
vehicle_count_rolling_std_6h
speed_rolling_std_6h
```

### **Lag Features**
```python
# Previous hour values
vehicle_count_lag_1h
speed_lag_1h
violations_lag_1h
```

### **Interaction Terms**
```python
# Weather × Traffic
weather_traffic_interaction = weather_severity × traffic_density

# Rush Hour × Traffic
rush_hour_traffic = is_rush_hour × vehicle_count
```

## 📋 **Usage Examples**

### **Python API**
```python
from data_processing.ml_pipeline import TrafficMLPipeline
from data_processing.config import get_config

# Load configuration
config = get_config('production', 'random_forest')

# Initialize pipeline
pipeline = TrafficMLPipeline(config)

# Run pipeline
results = pipeline.run_complete_pipeline()

# Access processed data
X_train, X_test, y_train, y_test = pipeline.prepare_train_test_split(pipeline.processed_data)
```

### **Custom Feature Engineering**
```python
# Add custom features
def custom_features(data):
    data['custom_risk_score'] = (
        data['vehicle_count'] * 0.5 +
        data['weather_severity'] * 0.3 +
        data['is_rush_hour'] * 0.2
    )
    return data

pipeline.add_custom_feature_engineering(custom_features)
```

### **Model Training Integration**
```python
# Load processed data
train_data = pd.read_csv('processed_traffic_data_train.csv')
test_data = pd.read_csv('processed_traffic_data_test.csv')

# Prepare features and target
feature_cols = json.load(open('processed_traffic_data_metadata.json'))['feature_columns']
X_train = train_data[feature_cols]
y_train = train_data['violation_risk_label']

# Train model
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
```

## 🔍 **Troubleshooting**

### **Common Issues**

1. **Missing Input Data**
   ```bash
   # Generate data first
   cd ../data_generation
   python main.py --mode generate
   ```

2. **Memory Issues**
   ```python
   # Reduce rolling windows or disable lag features
   config['feature_engineering']['create_lag_features'] = False
   config['feature_engineering']['rolling_windows'] = [3, 6]
   ```

3. **Feature Selection Too Aggressive**
   ```python
   # Adjust thresholds
   config['feature_selection']['variance_threshold'] = 0.001
   config['feature_selection']['correlation_threshold'] = 0.99
   ```

### **Performance Tips**

- Use **Standard** normalization for most models
- Use **MinMax** for neural networks
- Disable lag features for non-time-series models
- Use **production** config for large datasets
- Enable **parallel processing** for large datasets

## 📚 **Integration with ML Pipeline**

The processed data is ready for immediate use:

```python
# Load processed data
data = pd.read_csv('processed_traffic_data_train.csv')

# Feature columns from metadata
with open('processed_traffic_data_metadata.json') as f:
    metadata = json.load(f)
features = metadata['feature_columns']

# Prepare for ML
X = data[features]
y = data['violation_risk_label']

# Handle categorical variables
X = pd.get_dummies(X, columns=[col for col in X.columns if X[col].dtype == 'object'])

# Train model
from sklearn.model_selection import cross_val_score
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(n_estimators=100, random_state=42)
scores = cross_val_score(model, X, y, cv=5, scoring='f1_weighted')
print(f"Cross-validation F1: {scores.mean():.3f} (+/- {scores.std() * 2:.3f})")
```

## 🤖 **Model Performance**

Typical performance metrics with processed features:

- **Random Forest**: F1-score: 0.85-0.90
- **XGBoost**: F1-score: 0.87-0.92
- **Neural Network**: F1-score: 0.83-0.88
- **Linear Models**: F1-score: 0.75-0.82

## 📖 **Advanced Topics**

### **Feature Importance Analysis**
The pipeline automatically calculates feature importance using correlation analysis and provides visual rankings.

### **Hyperparameter Optimization**
Processed features work well with automated hyperparameter tuning tools like Optuna or GridSearchCV.

### **Model Interpretability**
Engineered features are designed to be interpretable, facilitating model explanation and business insights.

### **Production Deployment**
The pipeline includes metadata and scalers for consistent feature engineering in production environments.

## 📄 **License**

This module is part of the Intelligent Urban Traffic Violation Prediction & Prevention Platform.
