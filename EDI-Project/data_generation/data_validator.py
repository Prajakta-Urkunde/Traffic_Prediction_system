"""
Data validation module for traffic data quality control
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class TrafficDataValidator:
    """Validator for traffic data quality and consistency"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.validation_results = {}
        self.quality_metrics = {}
    
    def validate_data(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive validation of traffic data"""
        logger.info("Starting data validation...")
        
        validation_results = {
            'timestamp': datetime.now().isoformat(),
            'total_records': len(data),
            'validation_checks': {},
            'quality_metrics': {},
            'errors': [],
            'warnings': [],
            'passed': True
        }
        
        # 1. Schema validation
        schema_results = self._validate_schema(data)
        validation_results['validation_checks']['schema'] = schema_results
        
        # 2. Data type validation
        type_results = self._validate_data_types(data)
        validation_results['validation_checks']['data_types'] = type_results
        
        # 3. Value range validation
        range_results = self._validate_value_ranges(data)
        validation_results['validation_checks']['value_ranges'] = range_results
        
        # 4. Temporal consistency validation
        temporal_results = self._validate_temporal_consistency(data)
        validation_results['validation_checks']['temporal'] = temporal_results
        
        # 5. Logical consistency validation
        logical_results = self._validate_logical_consistency(data)
        validation_results['validation_checks']['logical'] = logical_results
        
        # 6. Outlier detection
        outlier_results = self._detect_outliers(data)
        validation_results['validation_checks']['outliers'] = outlier_results
        
        # 7. Calculate quality metrics
        quality_metrics = self._calculate_quality_metrics(data)
        validation_results['quality_metrics'] = quality_metrics
        
        # 8. Overall validation status
        validation_results['passed'] = self._determine_overall_status(validation_results)
        
        self.validation_results = validation_results
        logger.info(f"Data validation completed. Status: {'PASSED' if validation_results['passed'] else 'FAILED'}")
        
        return validation_results
    
    def _validate_schema(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate that all required columns are present"""
        required_columns = self.config['validation_rules']['required_columns']
        missing_columns = [col for col in required_columns if col not in data.columns]
        extra_columns = [col for col in data.columns if col not in required_columns]
        
        result = {
            'passed': len(missing_columns) == 0,
            'missing_columns': missing_columns,
            'extra_columns': extra_columns,
            'total_columns': len(data.columns),
            'required_columns': len(required_columns)
        }
        
        if missing_columns:
            result['error'] = f"Missing required columns: {missing_columns}"
        
        return result
    
    def _validate_data_types(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate data types of columns"""
        expected_types = self.config['validation_rules']['data_types']
        type_mismatches = {}
        
        for column, expected_type in expected_types.items():
            if column in data.columns:
                actual_type = str(data[column].dtype)
                
                # Handle datetime conversion
                if expected_type == 'datetime64[ns]':
                    try:
                        pd.to_datetime(data[column])
                        type_mismatches[column] = {'expected': expected_type, 'actual': 'datetime64[ns]', 'passed': True}
                    except:
                        type_mismatches[column] = {'expected': expected_type, 'actual': actual_type, 'passed': False}
                else:
                    passed = expected_type in actual_type
                    type_mismatches[column] = {'expected': expected_type, 'actual': actual_type, 'passed': passed}
        
        failed_types = [col for col, result in type_mismatches.items() if not result['passed']]
        
        return {
            'passed': len(failed_types) == 0,
            'type_mismatches': type_mismatches,
            'failed_columns': failed_types
        }
    
    def _validate_value_ranges(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate that numeric values are within expected ranges"""
        value_ranges = self.config['validation_rules']['value_ranges']
        range_violations = {}
        
        for column, (min_val, max_val) in value_ranges.items():
            if column in data.columns:
                violations = data[(data[column] < min_val) | (data[column] > max_val)]
                range_violations[column] = {
                    'expected_range': (min_val, max_val),
                    'actual_range': (data[column].min(), data[column].max()),
                    'violation_count': len(violations),
                    'violation_percentage': (len(violations) / len(data)) * 100,
                    'passed': len(violations) == 0
                }
        
        failed_ranges = [col for col, result in range_violations.items() if not result['passed']]
        
        return {
            'passed': len(failed_ranges) == 0,
            'range_violations': range_violations,
            'failed_columns': failed_ranges
        }
    
    def _validate_temporal_consistency(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate temporal consistency of the data"""
        if 'timestamp' not in data.columns:
            return {'passed': False, 'error': 'Timestamp column not found'}
        
        try:
            timestamps = pd.to_datetime(data['timestamp'])
        except:
            return {'passed': False, 'error': 'Invalid timestamp format'}
        
        # Check for duplicate timestamps
        duplicate_timestamps = timestamps.duplicated().sum()
        
        # Check temporal sequence
        sorted_timestamps = timestamps.sort_values()
        time_gaps = sorted_timestamps.diff().dropna()
        
        # Expected hourly data
        expected_gap = pd.Timedelta(hours=1)
        gap_violations = (time_gaps != expected_gap).sum()
        
        # Check date range
        date_range = {
            'start': timestamps.min(),
            'end': timestamps.max(),
            'duration': timestamps.max() - timestamps.min()
        }
        
        return {
            'passed': duplicate_timestamps == 0 and gap_violations == 0,
            'duplicate_timestamps': int(duplicate_timestamps),
            'gap_violations': int(gap_violations),
            'date_range': date_range,
            'expected_records_per_day': len(data['intersection_id'].unique()) * 24,
            'actual_records_per_day': len(data) / max(1, (date_range['duration'].days + 1))
        }
    
    def _validate_logical_consistency(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate logical consistency between variables"""
        logical_checks = {}
        
        # 1. Congestion level vs vehicle count consistency
        if 'congestion_level' in data.columns and 'vehicle_count' in data.columns:
            congestion_speed = data.groupby('congestion_level')['vehicle_count'].mean()
            expected_order = ['low', 'medium', 'high', 'severe']
            actual_order = congestion_speed.sort_values().index.tolist()
            
            # Check if congestion levels are ordered correctly by vehicle count
            order_correct = all(actual_order.index(level) < actual_order.index(next_level) 
                             for level, next_level in zip(expected_order[:-1], expected_order[1:]) 
                             if level in actual_order and next_level in actual_order)
            
            logical_checks['congestion_vehicle_count'] = {
                'passed': order_correct,
                'expected_order': expected_order,
                'actual_order': actual_order,
                'congestion_speeds': congestion_speed.to_dict()
            }
        
        # 2. Speed vs congestion consistency
        if 'average_speed' in data.columns and 'congestion_level' in data.columns:
            speed_by_congestion = data.groupby('congestion_level')['average_speed'].mean()
            # Higher congestion should generally mean lower speed
            speed_decreasing = speed_by_congestion.is_monotonic_decreasing
            
            logical_checks['speed_congestion'] = {
                'passed': speed_decreasing,
                'speeds_by_congestion': speed_by_congestion.to_dict()
            }
        
        # 3. Violation count vs vehicle count correlation
        if 'historical_violation_count' in data.columns and 'vehicle_count' in data.columns:
            correlation = data['historical_violation_count'].corr(data['vehicle_count'])
            # Should be positive correlation
            correlation_reasonable = correlation > 0.3
            
            logical_checks['violation_vehicle_correlation'] = {
                'passed': correlation_reasonable,
                'correlation': correlation,
                'interpretation': 'Positive correlation expected'
            }
        
        # 4. Special events vs traffic patterns
        if 'special_event_flag' in data.columns and 'vehicle_count' in data.columns:
            event_traffic = data[data['special_event_flag'] == True]['vehicle_count'].mean()
            normal_traffic = data[data['special_event_flag'] == False]['vehicle_count'].mean()
            # Special events should generally increase traffic
            event_impact = event_traffic > normal_traffic * 1.2
            
            logical_checks['special_event_impact'] = {
                'passed': event_impact,
                'event_traffic': event_traffic,
                'normal_traffic': normal_traffic,
                'impact_ratio': event_traffic / normal_traffic if normal_traffic > 0 else 0
            }
        
        failed_checks = [check for check, result in logical_checks.items() if not result['passed']]
        
        return {
            'passed': len(failed_checks) == 0,
            'logical_checks': logical_checks,
            'failed_checks': failed_checks
        }
    
    def _detect_outliers(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Detect outliers using statistical methods"""
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        outlier_results = {}
        threshold = self.config['quality_control']['outlier_threshold']
        
        for column in numeric_columns:
            if column in data.columns:
                values = data[column].dropna()
                
                # Z-score method
                z_scores = np.abs((values - values.mean()) / values.std())
                z_outliers = values[z_scores > threshold]
                
                # IQR method
                Q1 = values.quantile(0.25)
                Q3 = values.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                iqr_outliers = values[(values < lower_bound) | (values > upper_bound)]
                
                outlier_results[column] = {
                    'z_outliers': {
                        'count': len(z_outliers),
                        'percentage': (len(z_outliers) / len(values)) * 100,
                        'threshold': threshold
                    },
                    'iqr_outliers': {
                        'count': len(iqr_outliers),
                        'percentage': (len(iqr_outliers) / len(values)) * 100,
                        'bounds': (lower_bound, upper_bound)
                    },
                    'statistics': {
                        'mean': values.mean(),
                        'std': values.std(),
                        'min': values.min(),
                        'max': values.max()
                    }
                }
        
        # Calculate overall outlier percentage
        total_outliers = sum(result['z_outliers']['count'] for result in outlier_results.values())
        total_values = sum(len(data[col].dropna()) for col in numeric_columns)
        overall_outlier_percentage = (total_outliers / total_values) * 100 if total_values > 0 else 0
        
        return {
            'passed': overall_outlier_percentage < 5,  # Less than 5% outliers
            'overall_outlier_percentage': overall_outlier_percentage,
            'outlier_results': outlier_results
        }
    
    def _calculate_quality_metrics(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calculate comprehensive quality metrics"""
        metrics = {}
        
        # 1. Completeness metrics
        total_cells = len(data) * len(data.columns)
        missing_cells = data.isnull().sum().sum()
        completeness = (total_cells - missing_cells) / total_cells * 100
        
        metrics['completeness'] = {
            'percentage': completeness,
            'missing_cells': int(missing_cells),
            'total_cells': int(total_cells)
        }
        
        # 2. Uniqueness metrics
        duplicate_rows = data.duplicated().sum()
        uniqueness = ((len(data) - duplicate_rows) / len(data)) * 100
        
        metrics['uniqueness'] = {
            'percentage': uniqueness,
            'duplicate_rows': int(duplicate_rows),
            'total_rows': len(data)
        }
        
        # 3. Consistency metrics
        # Check for consistent categorical values
        categorical_columns = data.select_dtypes(include=['object']).columns
        consistency_scores = {}
        
        for col in categorical_columns:
            if col in data.columns:
                # Check for inconsistent capitalization
                unique_values = data[col].dropna().unique()
                consistency_score = 1.0  # Start with perfect consistency
                
                # Check for mixed case in same category
                for val in unique_values:
                    if isinstance(val, str):
                        same_values_different_case = data[col].str.lower().eq(val.lower()).sum()
                        if same_values_different_case != data[col].eq(val).sum():
                            consistency_score -= 0.1
                
                consistency_scores[col] = max(0, consistency_score)
        
        avg_consistency = np.mean(list(consistency_scores.values())) if consistency_scores else 1.0
        metrics['consistency'] = {
            'percentage': avg_consistency * 100,
            'column_scores': consistency_scores
        }
        
        # 4. Validity metrics
        valid_ranges = self.config['validation_rules']['value_ranges']
        valid_records = len(data)
        
        for col, (min_val, max_val) in valid_ranges.items():
            if col in data.columns:
                invalid_records = data[(data[col] < min_val) | (data[col] > max_val)]
                valid_records -= len(invalid_records)
        
        validity = (valid_records / len(data)) * 100
        metrics['validity'] = {
            'percentage': validity,
            'valid_records': valid_records,
            'total_records': len(data)
        }
        
        # 5. Timeliness metrics (if timestamp exists)
        if 'timestamp' in data.columns:
            timestamps = pd.to_datetime(data['timestamp'])
            current_time = datetime.now()
            data_age = (current_time - timestamps.max()).days
            
            timeliness = max(0, 100 - (data_age * 2))  # Deduct 2% per day old
            metrics['timeliness'] = {
                'percentage': timeliness,
                'data_age_days': data_age,
                'latest_timestamp': timestamps.max().isoformat()
            }
        
        # Overall quality score
        quality_scores = [
            metrics['completeness']['percentage'],
            metrics['uniqueness']['percentage'],
            metrics['consistency']['percentage'],
            metrics['validity']['percentage']
        ]
        
        if 'timeliness' in metrics:
            quality_scores.append(metrics['timeliness']['percentage'])
        
        overall_quality = np.mean(quality_scores)
        metrics['overall_quality'] = {
            'percentage': overall_quality,
            'grade': self._get_quality_grade(overall_quality)
        }
        
        return metrics
    
    def _get_quality_grade(self, score: float) -> str:
        """Get quality grade based on score"""
        if score >= 95:
            return 'A+'
        elif score >= 90:
            return 'A'
        elif score >= 85:
            return 'B+'
        elif score >= 80:
            return 'B'
        elif score >= 75:
            return 'C+'
        elif score >= 70:
            return 'C'
        elif score >= 65:
            return 'D+'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _determine_overall_status(self, validation_results: Dict[str, Any]) -> bool:
        """Determine overall validation status"""
        # Check if any critical validation failed
        critical_checks = ['schema', 'data_types']
        
        for check in critical_checks:
            if not validation_results['validation_checks'][check]['passed']:
                return False
        
        # Check if quality score is acceptable
        overall_quality = validation_results['quality_metrics'].get('overall_quality', {}).get('percentage', 0)
        if overall_quality < 70:
            return False
        
        return True
    
    def generate_validation_report(self, output_file: str = None) -> str:
        """Generate comprehensive validation report"""
        if not self.validation_results:
            return "No validation results available. Run validate_data() first."
        
        report = []
        report.append("TRAFFIC DATA VALIDATION REPORT")
        report.append("=" * 50)
        report.append(f"Generated: {self.validation_results['timestamp']}")
        report.append(f"Total Records: {self.validation_results['total_records']}")
        report.append(f"Overall Status: {'PASSED' if self.validation_results['passed'] else 'FAILED'}")
        report.append("")
        
        # Validation checks summary
        report.append("VALIDATION CHECKS SUMMARY")
        report.append("-" * 30)
        for check_name, check_result in self.validation_results['validation_checks'].items():
            status = "PASSED" if check_result['passed'] else "FAILED"
            report.append(f"{check_name.upper()}: {status}")
            
            if not check_result['passed'] and 'error' in check_result:
                report.append(f"  Error: {check_result['error']}")
        
        report.append("")
        
        # Quality metrics
        report.append("QUALITY METRICS")
        report.append("-" * 20)
        quality_metrics = self.validation_results['quality_metrics']
        
        for metric_name, metric_data in quality_metrics.items():
            if isinstance(metric_data, dict) and 'percentage' in metric_data:
                report.append(f"{metric_name.title()}: {metric_data['percentage']:.2f}%")
        
        report.append("")
        report.append(f"Overall Quality: {quality_metrics['overall_quality']['percentage']:.2f}% ({quality_metrics['overall_quality']['grade']})")
        report.append("")
        
        # Errors and warnings
        if self.validation_results['errors']:
            report.append("ERRORS")
            report.append("-" * 10)
            for error in self.validation_results['errors']:
                report.append(f"- {error}")
            report.append("")
        
        if self.validation_results['warnings']:
            report.append("WARNINGS")
            report.append("-" * 12)
            for warning in self.validation_results['warnings']:
                report.append(f"- {warning}")
            report.append("")
        
        # Detailed results
        report.append("DETAILED VALIDATION RESULTS")
        report.append("-" * 35)
        report.append(json.dumps(self.validation_results, indent=2, default=str))
        
        report_text = "\n".join(report)
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report_text)
            logger.info(f"Validation report saved to {output_file}")
        
        return report_text
