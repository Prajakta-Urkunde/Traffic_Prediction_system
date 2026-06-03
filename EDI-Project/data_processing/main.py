"""
Main execution script for Traffic Data ML Pipeline
"""

import os
import sys
import logging
import argparse
import json
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_processing.ml_pipeline import TrafficMLPipeline
from data_processing.data_visualizer import TrafficDataVisualizer
from data_processing.config import get_config, validate_config

def setup_logging(log_level: str = 'INFO'):
    """Setup logging configuration"""
    log_dir = 'data_processing/logs'
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'ml_pipeline.log')),
            logging.StreamHandler(sys.stdout)
        ]
    )

def run_pipeline(args):
    """Run the ML pipeline with specified arguments"""
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = get_config(args.environment, args.model_type)
        
        # Override config with command line arguments
        if args.input:
            config['input_file'] = args.input
        if args.output:
            config['output_file'] = args.output
        if args.test_size:
            config['test_size'] = float(args.test_size)
        if args.normalization:
            config['normalization_method'] = args.normalization
        if args.label_method:
            config['label_generation']['method'] = args.label_method
        
        # Validate configuration
        validate_config(config)
        
        logger.info("Starting Traffic Data ML Pipeline...")
        logger.info(f"Configuration: {json.dumps(config, indent=2, default=str)}")
        
        # Initialize pipeline
        pipeline = TrafficMLPipeline(config)
        
        # Run complete pipeline
        results = pipeline.run_complete_pipeline()
        
        # Print results
        print("\n" + "="*60)
        print("ML PIPELINE COMPLETED SUCCESSFULLY")
        print("="*60)
        print(f"Processed data shape: {results['processed_data_shape']}")
        print(f"Features selected: {results['feature_count']}")
        print(f"Train samples: {results['train_samples']:,}")
        print(f"Test samples: {results['test_samples']:,}")
        print(f"Data quality score: {results['data_quality_score']:.2f}/100")
        print(f"Target distribution: {results['target_distribution']}")
        
        # Generate visualizations if requested
        if args.visualize:
            logger.info("Generating visualizations...")
            visualizer = TrafficDataVisualizer()
            
            # Load processed data
            processed_data = pipeline.processed_data
            
            # Create dashboard
            dashboard_path = visualizer.create_comprehensive_dashboard(processed_data)
            print(f"Dashboard created: {dashboard_path}")
            
            # Create feature importance plot if available
            if pipeline.feature_importance:
                importance_path = visualizer.create_feature_importance_plot(
                    pipeline.feature_importance
                )
                print(f"Feature importance plot created: {importance_path}")
        
        # Print file locations
        output_dir = os.path.dirname(config['output_file'])
        print(f"\nGenerated files:")
        print(f"- Processed data: {config['output_file']}")
        print(f"- Train data: {config['output_file'].replace('.csv', '_train.csv')}")
        print(f"- Test data: {config['output_file'].replace('.csv', '_test.csv')}")
        print(f"- Metadata: {config['output_file'].replace('.csv', '_metadata.json')}")
        print(f"- Summary report: {config['output_file'].replace('.csv', '_pipeline_summary.txt')}")
        
        if args.visualize:
            print(f"- Dashboard: {os.path.join(output_dir, 'traffic_dashboard.png')}")
        
        logger.info("Pipeline execution completed successfully")
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        raise

def run_quick_demo():
    """Run a quick demonstration of the pipeline"""
    logger = logging.getLogger(__name__)
    
    print("Running quick demo...")
    
    # Demo configuration
    demo_config = {
        'input_file': 'data_generation/output/traffic_data.csv',
        'output_file': 'data_processing/output/demo_processed_data.csv',
        'test_size': 0.3,
        'random_state': 42,
        'normalization_method': 'standard',
        'feature_engineering': {
            'create_time_features': True,
            'create_weather_features': True,
            'create_congestion_features': True,
            'create_interaction_features': True,
            'create_lag_features': False,
            'create_rolling_features': True
        },
        'label_generation': {
            'method': 'quantile',
            'quantiles': [0.33, 0.66]
        },
        'validation': {
            'generate_reports': True,
            'create_visualizations': True
        }
    }
    
    try:
        # Initialize and run pipeline
        pipeline = TrafficMLPipeline(demo_config)
        results = pipeline.run_complete_pipeline()
        
        print(f"\nDemo completed successfully!")
        print(f"Processed {results['processed_data_shape'][0]:,} records")
        print(f"Generated {results['feature_count']} features")
        print(f"Data quality: {results['data_quality_score']:.1f}/100")
        
        # Create visualizations
        visualizer = TrafficDataVisualizer()
        dashboard_path = visualizer.create_comprehensive_dashboard(pipeline.processed_data)
        print(f"Dashboard: {dashboard_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        return False

def validate_data(args):
    """Validate existing processed data"""
    logger = logging.getLogger(__name__)
    
    input_file = args.input or 'data_processing/output/processed_traffic_data.csv'
    
    if not os.path.exists(input_file):
        logger.error(f"File not found: {input_file}")
        return False
    
    try:
        import pandas as pd
        from data_processing.data_validator import TrafficDataValidator
        from data_processing.config import VALIDATION_RULES, QUALITY_CONTROL
        
        # Load data
        data = pd.read_csv(input_file)
        logger.info(f"Loaded data: {data.shape}")
        
        # Validate
        validator_config = {
            'validation_rules': VALIDATION_RULES,
            'quality_control': QUALITY_CONTROL
        }
        
        validator = TrafficDataValidator(validator_config)
        results = validator.validate_data(data)
        
        # Generate report
        report_file = input_file.replace('.csv', '_validation_report.txt')
        report = validator.generate_validation_report(report_file)
        
        print(f"\nValidation Results:")
        print(f"Status: {'PASSED' if results['passed'] else 'FAILED'}")
        print(f"Quality Score: {results['quality_metrics']['overall_quality']['percentage']:.2f}%")
        print(f"Grade: {results['quality_metrics']['overall_quality']['grade']}")
        print(f"Report saved to: {report_file}")
        
        return results['passed']
        
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        return False

def show_feature_info(args):
    """Show information about engineered features"""
    logger = logging.getLogger(__name__)
    
    from data_processing.config import get_feature_sets
    
    feature_set = args.feature_set or 'comprehensive'
    features = get_feature_sets(feature_set)
    
    print(f"\nFeature Set: {feature_set.upper()}")
    print(f"Total Features: {len(features)}")
    print("\nFeatures:")
    
    for i, feature in enumerate(features, 1):
        print(f"{i:2d}. {feature}")
    
    # Show feature categories
    from data_processing.config import TIME_FEATURES, WEATHER_FEATURES, CONGESTION_FEATURES
    
    print(f"\nFeature Categories:")
    print(f"Time Features: {len(TIME_FEATURES[feature_set])}")
    print(f"Weather Features: {len(WEATHER_FEATURES[feature_set])}")
    print(f"Congestion Features: {len(CONGESTION_FEATURES[feature_set])}")

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(
        description='Traffic Data ML Pipeline - Prepare traffic data for machine learning',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete pipeline
  python main.py --mode pipeline --input data.csv --output processed.csv
  
  # Run with specific configuration
  python main.py --mode pipeline --environment production --model_type random_forest
  
  # Run quick demo
  python main.py --mode demo
  
  # Validate existing data
  python main.py --mode validate --input processed_data.csv
  
  # Show feature information
  python main.py --mode features --feature_set comprehensive
        """
    )
    
    parser.add_argument('--mode', choices=['pipeline', 'demo', 'validate', 'features'], 
                       default='pipeline', help='Operation mode')
    
    # Pipeline arguments
    parser.add_argument('--input', help='Input CSV file path')
    parser.add_argument('--output', help='Output CSV file path')
    parser.add_argument('--environment', choices=['development', 'production', 'research'], 
                       default='development', help='Environment configuration')
    parser.add_argument('--model_type', choices=['random_forest', 'xgboost', 'neural_network', 
                       'linear_models', 'time_series'], help='Model-specific configuration')
    parser.add_argument('--test_size', type=float, help='Test set size (0.0-1.0)')
    parser.add_argument('--normalization', choices=['standard', 'minmax', 'robust'], 
                       help='Normalization method')
    parser.add_argument('--label_method', choices=['quantile', 'fixed_threshold', 'adaptive'], 
                       help='Label generation method')
    parser.add_argument('--visualize', action='store_true', help='Generate visualizations')
    
    # Other arguments
    parser.add_argument('--feature_set', choices=['minimal', 'standard', 'comprehensive', 'full'], 
                       help='Feature set to display')
    parser.add_argument('--log_level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       default='INFO', help='Logging level')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    logger.info(f"Starting Traffic Data ML Pipeline in {args.mode} mode")
    
    try:
        if args.mode == 'pipeline':
            run_pipeline(args)
        elif args.mode == 'demo':
            success = run_quick_demo()
            sys.exit(0 if success else 1)
        elif args.mode == 'validate':
            success = validate_data(args)
            sys.exit(0 if success else 1)
        elif args.mode == 'features':
            show_feature_info(args)
        
        logger.info("Operation completed successfully")
        
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Operation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
