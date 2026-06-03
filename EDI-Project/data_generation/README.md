# Traffic Data Generation Module

This module generates realistic urban traffic data for training traffic violation prediction models. It creates comprehensive datasets with multiple intersections, weather conditions, special events, and temporal patterns.

## Features

- **20 Urban Intersections**: Realistic NYC-area intersections with unique characteristics
- **30-Day Simulation**: Hourly data for comprehensive temporal coverage
- **Multiple Factors**: Weather, special events, rush hours, congestion levels
- **Data Validation**: Comprehensive quality control and validation
- **Database Integration**: Direct PostgreSQL insertion with PostGIS support
- **Visualization**: Automated plots and correlation analysis
- **High-Quality Data**: Realistic patterns and correlations for ML training

## Generated Data Schema

| Column | Type | Description |
|--------|------|-------------|
| `intersection_id` | String | Unique intersection identifier |
| `intersection_name` | String | Human-readable intersection name |
| `latitude` | Float | Intersection latitude |
| `longitude` | Float | Intersection longitude |
| `timestamp` | DateTime | Data collection timestamp |
| `vehicle_count` | Integer | Number of vehicles at intersection |
| `average_speed` | Float | Average vehicle speed (km/h) |
| `congestion_level` | String | Low/Medium/High/Severe |
| `weather_condition` | String | Clear/Cloudy/Rain/Snow/Fog |
| `special_event_flag` | Boolean | Special event occurring |
| `historical_violation_count` | Integer | Historical violation count |
| `traffic_capacity` | Integer | Intersection traffic capacity |
| `base_violation_rate` | Float | Base violation probability |

## Installation

```bash
# Navigate to the data generation directory
cd data_generation

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

### 1. Generate Complete Dataset
```bash
python main.py --mode generate
```

This will:
- Generate 30 days of hourly traffic data for 20 intersections
- Save data to CSV file
- Create visualizations and correlation analysis
- Validate data quality
- Optionally insert into PostgreSQL

### 2. Validate Existing Data
```bash
python main.py --mode validate
```

### 3. Insert CSV into Database
```bash
python main.py --mode insert
```

## Configuration

### Database Setup
Update `config.py` with your PostgreSQL credentials:

```python
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'traffic_db',
    'user': 'traffic_user',
    'password': 'traffic_pass'
}
```

### Data Generation Parameters
Modify `DATA_GENERATION_CONFIG` in `config.py`:

```python
DATA_GENERATION_CONFIG = {
    'start_date': datetime(2024, 1, 1),
    'days': 30,
    'intersections_count': 20,
    'base_vehicle_count': 50,
    'base_speed': 45,  # km/h
}
```

## Output Files

The system generates several output files:

### Data Files
- `traffic_data.csv` - Main dataset
- `traffic_data_summary.txt` - Generation summary
- `traffic_data_validation_report.txt` - Quality validation report

### Visualization Files
- `plots/traffic_data_analysis.png` - Data distribution analysis
- `plots/correlation_matrix.png` - Variable correlations

### Log Files
- `logs/data_generation.log` - Process logs

## Data Quality Features

### Validation Checks
- **Schema Validation**: Required columns and data types
- **Range Validation**: Values within expected ranges
- **Temporal Consistency**: Proper timestamp sequencing
- **Logical Consistency**: Variable relationships
- **Outlier Detection**: Statistical outlier identification

### Quality Metrics
- **Completeness**: Percentage of non-null values
- **Uniqueness**: Percentage of unique records
- **Consistency**: Categorical value consistency
- **Validity**: Values within valid ranges
- **Timeliness**: Data recency

## Realistic Data Patterns

### Traffic Patterns
- **Rush Hours**: 7-9 AM and 5-7 PM with increased traffic
- **Weekend Effects**: Reduced traffic on weekends
- **Night Time**: Minimal traffic during late hours

### Weather Impacts
- **Clear**: Normal traffic patterns
- **Rain**: 30% traffic reduction, 50% speed reduction
- **Snow**: 50% traffic reduction, 60% speed reduction
- **Fog**: 40% traffic reduction, 50% speed reduction

### Special Events
- **Holidays**: Reduced traffic (70% of normal)
- **Sports Events**: Increased traffic (250% of normal)
- **Concerts**: Increased traffic (200% of normal)
- **Marathons**: Severe traffic reduction (30% of normal)

### Violation Patterns
- **Speed Correlation**: Higher speeds increase violation probability
- **Congestion Impact**: Heavy congestion affects violation rates
- **Weather Effects**: Poor weather increases violations
- **Event Effects**: Special events modify violation patterns

## Intersection Characteristics

The 20 intersections represent different NYC areas:

### Manhattan (5 intersections)
- Times Square, Grand Central, Empire State Building
- High traffic capacity, high violation rates
- Strong weather sensitivity

### Brooklyn (5 intersections)
- Brooklyn Bridge, Downtown Brooklyn, Williamsburg
- Medium traffic capacity, moderate violation rates
- Variable weather sensitivity

### Queens (5 intersections)
- Jamaica Center, Flushing, Astoria
- Mixed traffic characteristics
- Moderate weather impact

### Bronx (5 intersections)
- Fordham, Grand Concourse, Yankee Stadium
- Variable traffic patterns
- Event-sensitive areas

## Database Schema

The data is stored in PostgreSQL with the following table structure:

```sql
CREATE TABLE traffic_simulation_data (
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
```

## Usage Examples

### Python API Usage
```python
from traffic_data_simulator import TrafficDataSimulator
from data_validator import TrafficDataValidator

# Generate data
simulator = TrafficDataSimulator()
data = simulator.generate_traffic_data(
    start_date=datetime(2024, 1, 1), 
    days=30
)

# Save to CSV
simulator.save_to_csv("my_traffic_data.csv")

# Validate data
validator = TrafficDataValidator(config)
results = validator.validate_data(data)
```

### Custom Configuration
```python
# Custom intersection
simulator.generate_custom_intersection(
    id="CUSTOM_001",
    name="My Intersection",
    latitude=40.7128,
    longitude=-74.0060,
    capacity=150,
    violation_rate=0.06
)
```

## Data Statistics

Generated dataset typically includes:
- **Total Records**: 14,400 (20 intersections × 24 hours × 30 days)
- **Date Range**: 30 consecutive days
- **Time Resolution**: Hourly data
- **Geographic Coverage**: NYC metropolitan area
- **Variable Correlations**: Realistic relationships between variables

### Typical Correlations
- Vehicle Count ↔ Violation Count: 0.65-0.85
- Speed ↔ Congestion: -0.70 to -0.90
- Weather ↔ Traffic Volume: -0.30 to -0.60
- Events ↔ Traffic Volume: 0.40-0.80

## Troubleshooting

### Common Issues

1. **Database Connection**
   - Ensure PostgreSQL is running
   - Check credentials in config.py
   - Verify database exists

2. **Memory Issues**
   - Reduce days parameter for smaller datasets
   - Process data in chunks
   - Increase system memory

3. **Validation Failures**
   - Check data generation parameters
   - Review validation report
   - Adjust quality thresholds

### Performance Tips

- Use SSD for faster I/O
- Allocate sufficient RAM (8GB+ recommended)
- Use database indexes for queries
- Process data in batches for large datasets

## Integration with ML Pipeline

The generated data is ready for machine learning:

```python
# Load data for ML
import pandas as pd
from sklearn.model_selection import train_test_split

data = pd.read_csv('traffic_data.csv')

# Feature engineering
data['hour'] = pd.to_datetime(data['timestamp']).dt.hour
data['day_of_week'] = pd.to_datetime(data['timestamp']).dt.dayofweek

# Prepare features and target
features = ['vehicle_count', 'average_speed', 'congestion_level', 
           'weather_condition', 'special_event_flag']
target = 'historical_violation_count'

X = pd.get_dummies(data[features])
y = data[target]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
```

## Contributing

To extend the simulator:

1. Add new intersection types in `_initialize_intersections()`
2. Modify weather patterns in `_initialize_weather_patterns()`
3. Add special events in `_initialize_special_events()`
4. Update validation rules in config.py
5. Add new visualization methods

## License

This module is part of the Intelligent Urban Traffic Violation Prediction & Prevention Platform.
