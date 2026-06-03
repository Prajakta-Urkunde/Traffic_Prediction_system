#!/usr/bin/env python3
"""
Traffic Violation Dataset Preprocessing Script
Prepares the dataset for machine learning by cleaning, encoding, and feature engineering
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

def load_dataset(file_path):
    """Load the traffic violation dataset from CSV file"""
    try:
        print(f"📁 Loading dataset from: {file_path}")
        df = pd.read_csv(file_path)
        print(f"✅ Dataset loaded successfully! Shape: {df.shape}")
        return df
    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        return None
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return None

def display_initial_info(df):
    """Display initial dataset information"""
    print("\n" + "="*60)
    print("📊 INITIAL DATASET INFORMATION")
    print("="*60)
    
    print(f"\n📏 Dataset Shape: {df.shape}")
    print(f"📋 Columns: {list(df.columns)}")
    
    print("\n🔍 First 5 Rows:")
    print(df.head())
    
    print("\n📈 Dataset Info:")
    print(df.info())
    
    print("\n📊 Data Types:")
    print(df.dtypes)
    
    print("\n🔢 Missing Values:")
    missing_values = df.isnull().sum()
    print(missing_values[missing_values > 0] if missing_values.sum() > 0 else "No missing values found")

def handle_missing_values(df):
    """Handle missing values in the dataset"""
    print("\n" + "="*60)
    print("🔧 HANDLING MISSING VALUES")
    print("="*60)
    
    print(f"🔍 Missing values before cleaning:")
    missing_before = df.isnull().sum()
    print(missing_before[missing_before > 0] if missing_before.sum() > 0 else "No missing values")
    
    # Create a copy to avoid modifying original
    df_clean = df.copy()
    
    # Handle numeric columns - fill with median
    numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
    for col in numeric_columns:
        if df_clean[col].isnull().sum() > 0:
            median_value = df_clean[col].median()
            df_clean[col].fillna(median_value, inplace=True)
            print(f"📊 Filled {col} missing values with median: {median_value}")
    
    # Handle categorical columns - fill with mode
    categorical_columns = df_clean.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        if df_clean[col].isnull().sum() > 0:
            mode_value = df_clean[col].mode()[0] if not df_clean[col].mode().empty else 'Unknown'
            df_clean[col].fillna(mode_value, inplace=True)
            print(f"📝 Filled {col} missing values with mode: {mode_value}")
    
    # Drop rows with too many missing values (optional)
    # df_clean.dropna(thresh=len(df_clean.columns) * 0.7, inplace=True)
    
    print(f"\n✅ Missing values after cleaning:")
    missing_after = df_clean.isnull().sum()
    print(missing_after[missing_after > 0] if missing_after.sum() > 0 else "No missing values")
    
    return df_clean

def encode_categorical_columns(df):
    """Encode categorical columns into numerical format"""
    print("\n" + "="*60)
    print("🔤 ENCODING CATEGORICAL COLUMNS")
    print("="*60)
    
    df_encoded = df.copy()
    categorical_columns = df_encoded.select_dtypes(include=['object']).columns
    
    print(f"📝 Found categorical columns: {list(categorical_columns)}")
    
    # Label encoding for ordinal categories
    label_encodings = {}
    
    # Example mappings (customize based on your data)
    common_mappings = {
        'severity': {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4},
        'weather': {'Clear': 1, 'Cloudy': 2, 'Rainy': 3, 'Snowy': 4, 'Foggy': 5},
        'road_condition': {'Good': 1, 'Fair': 2, 'Poor': 3, 'Very Poor': 4},
        'traffic_density': {'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4}
    }
    
    for col in categorical_columns:
        if col in common_mappings:
            # Use predefined mapping
            mapping = common_mappings[col]
            df_encoded[col + '_encoded'] = df_encoded[col].map(mapping)
            label_encodings[col] = mapping
            print(f"🔤 Label encoded {col} with mapping: {mapping}")
        else:
            # Use frequency encoding for high cardinality columns
            unique_count = df_encoded[col].nunique()
            if unique_count <= 10:
                # One-hot encoding for low cardinality
                dummies = pd.get_dummies(df_encoded[col], prefix=col, drop_first=True)
                df_encoded = pd.concat([df_encoded, dummies], axis=1)
                print(f"🔤 One-hot encoded {col} ({unique_count} unique values)")
            else:
                # Frequency encoding for high cardinality
                freq_map = df_encoded[col].value_counts().to_dict()
                df_encoded[col + '_freq'] = df_encoded[col].map(freq_map)
                print(f"🔤 Frequency encoded {col} ({unique_count} unique values)")
    
    # Drop original categorical columns
    df_encoded.drop(columns=categorical_columns, inplace=True)
    
    print(f"\n✅ Encoding completed! New shape: {df_encoded.shape}")
    return df_encoded

def process_datetime_features(df, datetime_column='datetime'):
    """Process datetime column and extract useful features"""
    print("\n" + "="*60)
    print("⏰ PROCESSING DATETIME FEATURES")
    print("="*60)
    
    df_processed = df.copy()
    
    # Check if datetime column exists
    datetime_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
    
    if not datetime_cols:
        print("⚠️ No datetime column found. Skipping datetime processing.")
        return df_processed
    
    datetime_col = datetime_cols[0]  # Use the first datetime column found
    print(f"📅 Processing datetime column: {datetime_col}")
    
    # Convert to datetime if not already
    if df_processed[datetime_col].dtype != 'datetime64[ns]':
        try:
            df_processed[datetime_col] = pd.to_datetime(df_processed[datetime_col])
            print("✅ Converted column to datetime format")
        except Exception as e:
            print(f"❌ Error converting datetime column: {e}")
            return df_processed
    
    # Extract datetime features
    df_processed['hour'] = df_processed[datetime_col].dt.hour
    df_processed['day_of_week'] = df_processed[datetime_col].dt.dayofweek
    df_processed['day_of_month'] = df_processed[datetime_col].dt.day
    df_processed['month'] = df_processed[datetime_col].dt.month
    df_processed['quarter'] = df_processed[datetime_col].dt.quarter
    df_processed['year'] = df_processed[datetime_col].dt.year
    
    # Create cyclical features for time patterns
    df_processed['hour_sin'] = np.sin(2 * np.pi * df_processed['hour'] / 24)
    df_processed['hour_cos'] = np.cos(2 * np.pi * df_processed['hour'] / 24)
    df_processed['day_sin'] = np.sin(2 * np.pi * df_processed['day_of_week'] / 7)
    df_processed['day_cos'] = np.cos(2 * np.pi * df_processed['day_of_week'] / 7)
    
    # Create time periods
    df_processed['is_weekend'] = (df_processed['day_of_week'] >= 5).astype(int)
    df_processed['is_rush_hour'] = ((df_processed['hour'].between(7, 9)) | 
                                   (df_processed['hour'].between(17, 19))).astype(int)
    df_processed['is_night'] = ((df_processed['hour'] >= 22) | 
                               (df_processed['hour'] <= 6)).astype(int)
    
    # Drop original datetime column
    df_processed.drop(columns=[datetime_col], inplace=True)
    
    print("✅ Datetime features extracted:")
    datetime_features = ['hour', 'day_of_week', 'day_of_month', 'month', 'quarter', 'year',
                        'hour_sin', 'hour_cos', 'day_sin', 'day_cos', 'is_weekend', 
                        'is_rush_hour', 'is_night']
    for feature in datetime_features:
        if feature in df_processed.columns:
            print(f"   • {feature}")
    
    return df_processed

def create_additional_features(df):
    """Create additional features for better machine learning"""
    print("\n" + "="*60)
    print("🚀 CREATING ADDITIONAL FEATURES")
    print("="*60)
    
    df_featured = df.copy()
    
    # Create interaction features (example)
    numeric_cols = df_featured.select_dtypes(include=[np.number]).columns
    
    # Traffic density and time interaction
    if 'traffic_density' in df_featured.columns and 'hour' in df_featured.columns:
        df_featured['density_hour_interaction'] = (
            df_featured['traffic_density'] * df_featured['hour']
        )
        print("✅ Created traffic density-hour interaction feature")
    
    # Weather and road condition interaction
    weather_cols = [col for col in df_featured.columns if 'weather' in col.lower()]
    road_cols = [col for col in df_featured.columns if 'road' in col.lower()]
    
    if weather_cols and road_cols:
        df_featured['weather_road_interaction'] = (
            df_featured[weather_cols[0]] * df_featured[road_cols[0]]
        )
        print("✅ Created weather-road condition interaction feature")
    
    # Create risk score (example)
    if 'severity' in df_featured.columns:
        if 'traffic_density' in df_featured.columns:
            df_featured['risk_score'] = (
                df_featured['severity'] * df_featured['traffic_density']
            )
            print("✅ Created risk score feature")
    
    # Normalize/scale features (optional - usually done during model training)
    print(f"\n✅ Feature engineering completed! Final shape: {df_featured.shape}")
    
    return df_featured

def display_final_summary(df, original_shape):
    """Display final dataset summary"""
    print("\n" + "="*60)
    print("📊 FINAL DATASET SUMMARY")
    print("="*60)
    
    print(f"📏 Original shape: {original_shape}")
    print(f"📏 Final shape: {df.shape}")
    print(f"📈 Features added: {df.shape[1] - original_shape[1]}")
    
    print(f"\n📋 Final columns:")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i:2d}. {col}")
    
    print(f"\n📊 Data types summary:")
    print(df.dtypes.value_counts())
    
    print(f"\n🔢 Missing values: {df.isnull().sum().sum()}")
    print(f"📊 Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # Display basic statistics
    print(f"\n📈 Basic Statistics:")
    print(df.describe().round(2))

def save_processed_dataset(df, output_path):
    """Save the processed dataset"""
    try:
        df.to_csv(output_path, index=False)
        print(f"\n💾 Processed dataset saved to: {output_path}")
        return True
    except Exception as e:
        print(f"\n❌ Error saving dataset: {e}")
        return False

def main():
    """Main function to run the preprocessing pipeline"""
    print("🚦 Traffic Violation Dataset Preprocessing")
    print("="*60)
    
    # Configuration
    input_file = "traffic_violations.csv"  # Change this to your actual file
    output_file = "traffic_violations_processed.csv"
    
    # Check if file exists
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file '{input_file}' not found!")
        print("💡 Please update the 'input_file' variable with your actual CSV file path")
        
        # Create a sample dataset for demonstration
        print("\n🔧 Creating sample dataset for demonstration...")
        create_sample_dataset(input_file)
    
    # Step 1: Load dataset
    df = load_dataset(input_file)
    if df is None:
        return
    
    original_shape = df.shape
    
    # Step 2: Display initial information
    display_initial_info(df)
    
    # Step 3: Handle missing values
    df_clean = handle_missing_values(df)
    
    # Step 4: Encode categorical columns
    df_encoded = encode_categorical_columns(df_clean)
    
    # Step 5: Process datetime features
    df_processed = process_datetime_features(df_encoded)
    
    # Step 6: Create additional features
    df_featured = create_additional_features(df_processed)
    
    # Step 7: Display final summary
    display_final_summary(df_featured, original_shape)
    
    # Step 8: Save processed dataset
    save_processed_dataset(df_featured, output_file)
    
    print("\n🎉 Preprocessing completed successfully!")
    print(f"📁 Processed dataset saved as: {output_file}")
    print("🚀 Dataset is ready for machine learning!")

def create_sample_dataset(filename):
    """Create a sample traffic violation dataset for demonstration"""
    np.random.seed(42)
    
    # Generate sample data
    n_samples = 1000
    
    data = {
        'datetime': pd.date_range('2023-01-01', periods=n_samples, freq='H'),
        'location': np.random.choice(['Downtown', 'Highway', 'Residential', 'Commercial'], n_samples),
        'violation_type': np.random.choice(['Speeding', 'Red Light', 'Parking', 'Illegal Turn'], n_samples),
        'vehicle_type': np.random.choice(['Car', 'Truck', 'Motorcycle', 'Bus'], n_samples),
        'severity': np.random.choice(['Low', 'Medium', 'High'], n_samples),
        'weather': np.random.choice(['Clear', 'Cloudy', 'Rainy'], n_samples),
        'road_condition': np.random.choice(['Good', 'Fair', 'Poor'], n_samples),
        'traffic_density': np.random.choice(['Low', 'Medium', 'High'], n_samples),
        'fine_amount': np.random.uniform(50, 500, n_samples),
        'speed_limit': np.random.choice([25, 35, 45, 55, 65], n_samples),
        'actual_speed': np.random.uniform(20, 80, n_samples)
    }
    
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    print(f"✅ Sample dataset created: {filename}")

if __name__ == "__main__":
    main()
