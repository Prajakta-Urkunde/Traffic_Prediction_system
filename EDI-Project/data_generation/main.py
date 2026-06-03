"""
Main script for traffic data generation and validation
"""

import os
import sys
import logging
from datetime import datetime
import argparse

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_generation.traffic_data_simulator import TrafficDataSimulator
from data_generation.data_validator import TrafficDataValidator
from data_generation.config import (
    DATABASE_CONFIG, DATA_GENERATION_CONFIG, FILE_PATHS, 
    VISUALIZATION_CONFIG, LOGGING_CONFIG
)

def setup_logging():
    """Setup logging configuration"""
    os.makedirs(os.path.dirname(LOGGING_CONFIG['file']), exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, LOGGING_CONFIG['level']),
        format=LOGGING_CONFIG['format'],
        handlers=[
            logging.FileHandler(LOGGING_CONFIG['file']),
            logging.StreamHandler(sys.stdout)
        ]
    )

def create_directories():
    """Create necessary directories"""
    directories = [
        FILE_PATHS['output_dir'],
        FILE_PATHS['plots_dir'],
        os.path.dirname(LOGGING_CONFIG['file'])
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def run_data_generation():
    """Run the complete data generation pipeline"""
    logger = logging.getLogger(__name__)
    logger.info("Starting traffic data generation pipeline...")
    
    # Initialize simulator
    simulator = TrafficDataSimulator()
    
    # Generate data
    logger.info("Generating traffic data...")
    start_date = DATA_GENERATION_CONFIG['start_date']
    days = DATA_GENERATION_CONFIG['days']
    
    traffic_data = simulator.generate_traffic_data(start_date, days)
    
    # Save to CSV
    logger.info("Saving data to CSV...")
    simulator.save_to_csv(FILE_PATHS['csv_file'])
    
    # Create visualizations
    if VISUALIZATION_CONFIG['save_plots']:
        logger.info("Creating visualizations...")
        simulator.visualize_data(save_plots=True)
        simulator.generate_correlation_analysis()
    
    # Validate data
    logger.info("Validating generated data...")
    from data_generation.config import VALIDATION_RULES, QUALITY_CONTROL
    validator_config = {
        'validation_rules': VALIDATION_RULES,
        'quality_control': QUALITY_CONTROL
    }
    
    validator = TrafficDataValidator(validator_config)
    validation_results = validator.validate_data(traffic_data)
    
    # Generate validation report
    report_file = FILE_PATHS['csv_file'].replace('.csv', '_validation_report.txt')
    validation_report = validator.generate_validation_report(report_file)
    
    # Insert into database if requested
    insert_to_db = input("Insert data into PostgreSQL? (y/n): ").lower().strip()
    if insert_to_db == 'y':
        try:
            logger.info("Inserting data into PostgreSQL...")
            simulator.insert_to_postgresql(DATABASE_CONFIG)
            logger.info("Data successfully inserted into PostgreSQL")
        except Exception as e:
            logger.error(f"Failed to insert data into PostgreSQL: {e}")
            logger.info("Please check your database configuration and connection")
    
    # Print summary
    print("\n" + "="*60)
    print("TRAFFIC DATA GENERATION COMPLETE")
    print("="*60)
    print(f"Total records generated: {len(traffic_data):,}")
    print(f"Date range: {traffic_data['timestamp'].min()} to {traffic_data['timestamp'].max()}")
    print(f"Intersections: {len(traffic_data['intersection_id'].unique())}")
    print(f"Data validation: {'PASSED' if validation_results['passed'] else 'FAILED'}")
    print(f"Overall quality: {validation_results['quality_metrics']['overall_quality']['percentage']:.2f}%")
    print(f"Quality grade: {validation_results['quality_metrics']['overall_quality']['grade']}")
    
    # File locations
    print("\nGenerated Files:")
    print(f"- CSV data: {FILE_PATHS['csv_file']}")
    print(f"- Summary report: {FILE_PATHS['summary_file']}")
    print(f"- Validation report: {report_file}")
    if VISUALIZATION_CONFIG['save_plots']:
        print(f"- Analysis plots: {FILE_PATHS['analysis_plot']}")
        print(f"- Correlation matrix: {FILE_PATHS['correlation_plot']}")
    
    # Key statistics
    print(f"\nKey Statistics:")
    print(f"- Average vehicle count: {traffic_data['vehicle_count'].mean():.2f}")
    print(f"- Average speed: {traffic_data['average_speed'].mean():.2f} km/h")
    print(f"- Total violations: {traffic_data['historical_violation_count'].sum():,}")
    print(f"- Special events: {traffic_data['special_event_flag'].sum():,}")
    print(f"- Weather distribution: {traffic_data['weather_condition'].value_counts().to_dict()}")
    
    logger.info("Traffic data generation pipeline completed successfully")
    return traffic_data, validation_results

def run_validation_only():
    """Run validation on existing CSV data"""
    logger = logging.getLogger(__name__)
    
    csv_file = input("Enter path to CSV file to validate: ").strip()
    if not os.path.exists(csv_file):
        logger.error(f"File not found: {csv_file}")
        return
    
    logger.info(f"Loading data from {csv_file}...")
    import pandas as pd
    data = pd.read_csv(csv_file)
    
    logger.info("Running validation...")
    from data_generation.config import VALIDATION_RULES, QUALITY_CONTROL
    validator_config = {
        'validation_rules': VALIDATION_RULES,
        'quality_control': QUALITY_CONTROL
    }
    
    validator = TrafficDataValidator(validator_config)
    validation_results = validator.validate_data(data)
    
    # Generate report
    report_file = csv_file.replace('.csv', '_validation_report.txt')
    validation_report = validator.generate_validation_report(report_file)
    
    print(f"\nValidation Results:")
    print(f"Status: {'PASSED' if validation_results['passed'] else 'FAILED'}")
    print(f"Quality Score: {validation_results['quality_metrics']['overall_quality']['percentage']:.2f}%")
    print(f"Quality Grade: {validation_results['quality_metrics']['overall_quality']['grade']}")
    print(f"Report saved to: {report_file}")

def run_database_insertion():
    """Insert existing CSV data into database"""
    logger = logging.getLogger(__name__)
    
    csv_file = input("Enter path to CSV file to insert: ").strip()
    if not os.path.exists(csv_file):
        logger.error(f"File not found: {csv_file}")
        return
    
    logger.info(f"Loading data from {csv_file}...")
    import pandas as pd
    data = pd.read_csv(csv_file)
    
    # Create simulator instance for database operations
    simulator = TrafficDataSimulator()
    simulator.historical_data = data
    
    try:
        logger.info("Inserting data into PostgreSQL...")
        simulator.insert_to_postgresql(DATABASE_CONFIG)
        logger.info("Data successfully inserted into PostgreSQL")
        print(f"Inserted {len(data):,} records into PostgreSQL")
    except Exception as e:
        logger.error(f"Failed to insert data: {e}")
        print(f"Error: {e}")

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Traffic Data Generation and Validation System')
    parser.add_argument('--mode', choices=['generate', 'validate', 'insert'], 
                       default='generate', help='Operation mode')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--output', help='Output directory')
    
    args = parser.parse_args()
    
    # Setup
    setup_logging()
    create_directories()
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting traffic data system in {args.mode} mode")
    
    try:
        if args.mode == 'generate':
            run_data_generation()
        elif args.mode == 'validate':
            run_validation_only()
        elif args.mode == 'insert':
            run_database_insertion()
        
        logger.info("Operation completed successfully")
        
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Operation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
