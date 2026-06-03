"""
Data visualization utilities for traffic data analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Any, Tuple
import logging
import os
from datetime import datetime

# Set up logging
logger = logging.getLogger(__name__)

class TrafficDataVisualizer:
    """Comprehensive visualization toolkit for traffic data analysis"""
    
    def __init__(self, output_dir: str = 'data_processing/reports'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
        
        # Color schemes
        self.colors = {
            'primary': '#2E86AB',
            'secondary': '#A23B72',
            'accent': '#F18F01',
            'success': '#C73E1D',
            'warning': '#F4A261',
            'info': '#264653'
        }
    
    def create_comprehensive_dashboard(self, data: pd.DataFrame, 
                                    target_column: str = 'violation_risk_label') -> str:
        """Create a comprehensive dashboard with multiple visualizations"""
        
        # Create figure with subplots
        fig = plt.figure(figsize=(20, 16))
        
        # Define subplot layout
        gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)
        
        # 1. Target distribution (top left)
        ax1 = fig.add_subplot(gs[0, 0])
        self._plot_target_distribution(data, target_column, ax1)
        
        # 2. Traffic patterns by hour (top middle)
        ax2 = fig.add_subplot(gs[0, 1:3])
        self._plot_hourly_patterns(data, ax2)
        
        # 3. Weather impact (top right)
        ax3 = fig.add_subplot(gs[0, 3])
        self._plot_weather_impact(data, ax3)
        
        # 4. Congestion vs violations (row 2, left)
        ax4 = fig.add_subplot(gs[1, 0])
        self._plot_congestion_vs_violations(data, ax4)
        
        # 5. Speed distribution (row 2, middle-left)
        ax5 = fig.add_subplot(gs[1, 1])
        self._plot_speed_distribution(data, ax5)
        
        # 6. Feature correlation heatmap (row 2, middle-right to right)
        ax6 = fig.add_subplot(gs[1, 2:4])
        self._plot_correlation_heatmap(data, ax6)
        
        # 7. Time series patterns (row 3, span all)
        ax7 = fig.add_subplot(gs[2, :])
        self._plot_time_series_patterns(data, ax7)
        
        # 8. Risk factors analysis (row 4, left)
        ax8 = fig.add_subplot(gs[3, 0:2])
        self._plot_risk_factors(data, ax8)
        
        # 9. Intersection comparison (row 4, right)
        ax9 = fig.add_subplot(gs[3, 2:4])
        self._plot_intersection_comparison(data, ax9)
        
        # Add title
        fig.suptitle('Traffic Data Analysis Dashboard', fontsize=20, fontweight='bold')
        
        # Save dashboard
        dashboard_path = os.path.join(self.output_dir, 'traffic_dashboard.png')
        plt.savefig(dashboard_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Dashboard saved to {dashboard_path}")
        return dashboard_path
    
    def _plot_target_distribution(self, data: pd.DataFrame, target_column: str, ax):
        """Plot target variable distribution"""
        if target_column not in data.columns:
            ax.text(0.5, 0.5, f'Target column\n{target_column}\nnot found', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        target_counts = data[target_column].value_counts()
        colors = [self.colors['primary'], self.colors['secondary'], 
                 self.colors['accent'], self.colors['success']]
        
        bars = ax.bar(target_counts.index, target_counts.values, color=colors[:len(target_counts)])
        
        # Add percentage labels
        total = len(data)
        for bar, count in zip(bars, target_counts.values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + total*0.01,
                   f'{count/total:.1%}', ha='center', va='bottom')
        
        ax.set_title('Target Distribution', fontweight='bold')
        ax.set_xlabel('Risk Level')
        ax.set_ylabel('Count')
        ax.tick_params(axis='x', rotation=45)
    
    def _plot_hourly_patterns(self, data: pd.DataFrame, ax):
        """Plot hourly traffic patterns"""
        if 'hour_of_day' not in data.columns:
            ax.text(0.5, 0.5, 'Hour data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        hourly_data = data.groupby('hour_of_day').agg({
            'vehicle_count': 'mean',
            'historical_violation_count': 'mean',
            'average_speed': 'mean'
        }).reset_index()
        
        # Create twin axis for speed
        ax2 = ax.twinx()
        
        # Plot vehicle count and violations
        line1 = ax.plot(hourly_data['hour_of_day'], hourly_data['vehicle_count'], 
                       color=self.colors['primary'], linewidth=2, label='Avg Vehicle Count')
        line2 = ax.plot(hourly_data['hour_of_day'], hourly_data['historical_violation_count'], 
                       color=self.colors['secondary'], linewidth=2, label='Avg Violations')
        
        # Plot speed on twin axis
        line3 = ax2.plot(hourly_data['hour_of_day'], hourly_data['average_speed'], 
                        color=self.colors['accent'], linewidth=2, linestyle='--', label='Avg Speed')
        
        ax.set_xlabel('Hour of Day')
        ax.set_ylabel('Vehicle Count / Violations', color=self.colors['primary'])
        ax2.set_ylabel('Average Speed (km/h)', color=self.colors['accent'])
        
        # Combine legends
        lines = line1 + line2 + line3
        labels = [l.get_label() for l in lines]
        ax.legend(lines, labels, loc='upper left')
        
        ax.set_title('Hourly Traffic Patterns', fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _plot_weather_impact(self, data: pd.DataFrame, ax):
        """Plot weather impact on violations"""
        if 'weather_condition' not in data.columns:
            ax.text(0.5, 0.5, 'Weather data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        weather_violations = data.groupby('weather_condition')['historical_violation_count'].mean()
        weather_traffic = data.groupby('weather_condition')['vehicle_count'].mean()
        
        x = np.arange(len(weather_violations))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, weather_violations.values, width, 
                      label='Avg Violations', color=self.colors['primary'])
        ax2 = ax.twinx()
        bars2 = ax2.bar(x + width/2, weather_traffic.values, width, 
                       label='Avg Traffic', color=self.colors['secondary'], alpha=0.7)
        
        ax.set_xlabel('Weather Condition')
        ax.set_ylabel('Avg Violations', color=self.colors['primary'])
        ax2.set_ylabel('Avg Vehicle Count', color=self.colors['secondary'])
        
        ax.set_xticks(x)
        ax.set_xticklabels(weather_violations.index, rotation=45)
        ax.set_title('Weather Impact', fontweight='bold')
        
        # Add legends
        ax.legend(loc='upper left')
        ax2.legend(loc='upper right')
    
    def _plot_congestion_vs_violations(self, data: pd.DataFrame, ax):
        """Plot congestion vs violations scatter plot"""
        if 'congestion_level' not in data.columns:
            ax.text(0.5, 0.5, 'Congestion data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        congestion_order = ['low', 'medium', 'high', 'severe']
        
        for level in congestion_order:
            if level in data['congestion_level'].values:
                level_data = data[data['congestion_level'] == level]
                ax.scatter(level_data['vehicle_count'], level_data['historical_violation_count'],
                          label=level.capitalize(), alpha=0.6, s=20)
        
        ax.set_xlabel('Vehicle Count')
        ax.set_ylabel('Historical Violations')
        ax.set_title('Congestion vs Violations', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_speed_distribution(self, data: pd.DataFrame, ax):
        """Plot speed distribution by risk level"""
        if 'average_speed' not in data.columns:
            ax.text(0.5, 0.5, 'Speed data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        if 'violation_risk_label' not in data.columns:
            ax.text(0.5, 0.5, 'Risk labels\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        risk_levels = data['violation_risk_label'].unique()
        
        for i, level in enumerate(sorted(risk_levels)):
            level_data = data[data['violation_risk_label'] == level]['average_speed']
            ax.hist(level_data, alpha=0.7, label=level.capitalize(), 
                   bins=20, color=list(self.colors.values())[i % len(self.colors)])
        
        ax.set_xlabel('Average Speed (km/h)')
        ax.set_ylabel('Frequency')
        ax.set_title('Speed Distribution by Risk', fontweight='bold')
        ax.legend()
    
    def _plot_correlation_heatmap(self, data: pd.DataFrame, ax):
        """Plot correlation heatmap of key features"""
        # Select numerical columns
        numerical_cols = data.select_dtypes(include=[np.number]).columns.tolist()
        
        # Limit to most relevant features
        key_features = ['vehicle_count', 'average_speed', 'historical_violation_count',
                       'traffic_density_ratio', 'congestion_numeric', 'weather_severity']
        
        available_features = [col for col in key_features if col in numerical_cols]
        
        if len(available_features) < 2:
            ax.text(0.5, 0.5, 'Insufficient numerical\nfeatures for correlation', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        correlation_matrix = data[available_features].corr()
        
        # Create heatmap
        im = ax.imshow(correlation_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
        
        # Set ticks and labels
        ax.set_xticks(range(len(available_features)))
        ax.set_yticks(range(len(available_features)))
        ax.set_xticklabels(available_features, rotation=45, ha='right')
        ax.set_yticklabels(available_features)
        
        # Add correlation values
        for i in range(len(available_features)):
            for j in range(len(available_features)):
                text = ax.text(j, i, f'{correlation_matrix.iloc[i, j]:.2f}',
                             ha="center", va="center", color="black", fontsize=8)
        
        ax.set_title('Feature Correlations', fontweight='bold')
        
        # Add colorbar
        plt.colorbar(im, ax=ax, shrink=0.8)
    
    def _plot_time_series_patterns(self, data: pd.DataFrame, ax):
        """Plot time series patterns"""
        if 'timestamp' not in data.columns:
            ax.text(0.5, 0.5, 'Timestamp data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        # Convert timestamp if needed
        if not pd.api.types.is_datetime64_any_dtype(data['timestamp']):
            data['timestamp'] = pd.to_datetime(data['timestamp'])
        
        # Resample by day
        daily_data = data.set_index('timestamp').resample('D').agg({
            'vehicle_count': 'mean',
            'historical_violation_count': 'mean',
            'average_speed': 'mean'
        }).reset_index()
        
        # Plot time series
        ax.plot(daily_data['timestamp'], daily_data['vehicle_count'], 
               color=self.colors['primary'], linewidth=2, label='Avg Vehicle Count')
        ax.plot(daily_data['timestamp'], daily_data['historical_violation_count'] * 10, 
               color=self.colors['secondary'], linewidth=2, label='Avg Violations (x10)')
        
        ax.set_xlabel('Date')
        ax.set_ylabel('Count')
        ax.set_title('Time Series Patterns', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    def _plot_risk_factors(self, data: pd.DataFrame, ax):
        """Plot risk factors analysis"""
        # Create risk factors if not present
        risk_factors = []
        risk_values = []
        
        if 'traffic_density_ratio' in data.columns:
            risk_factors.append('Traffic Density')
            risk_values.append(data['traffic_density_ratio'].mean())
        
        if 'weather_severity' in data.columns:
            risk_factors.append('Weather Severity')
            risk_values.append(data['weather_severity'].mean() / 4)  # Normalize to 0-1
        
        if 'is_rush_hour' in data.columns:
            risk_factors.append('Rush Hour')
            risk_values.append(data['is_rush_hour'].mean())
        
        if 'special_event_flag' in data.columns:
            risk_factors.append('Special Event')
            risk_values.append(data['special_event_flag'].mean())
        
        if not risk_factors:
            ax.text(0.5, 0.5, 'Risk factors\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        # Create horizontal bar chart
        bars = ax.barh(risk_factors, risk_values, color=self.colors['primary'])
        
        # Add value labels
        for bar, value in zip(bars, risk_values):
            width = bar.get_width()
            ax.text(width + 0.01, bar.get_y() + bar.get_height()/2,
                   f'{value:.3f}', ha='left', va='center')
        
        ax.set_xlabel('Average Risk Factor Value')
        ax.set_title('Risk Factors Analysis', fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
    
    def _plot_intersection_comparison(self, data: pd.DataFrame, ax):
        """Plot intersection comparison"""
        if 'intersection_id' not in data.columns:
            ax.text(0.5, 0.5, 'Intersection data\nnot available', 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        # Get top 10 intersections by violations
        intersection_stats = data.groupby('intersection_id').agg({
            'historical_violation_count': 'mean',
            'vehicle_count': 'mean',
            'average_speed': 'mean'
        }).nlargest(10, 'historical_violation_count')
        
        x = np.arange(len(intersection_stats))
        width = 0.25
        
        bars1 = ax.bar(x - width, intersection_stats['historical_violation_count'], 
                      width, label='Avg Violations', color=self.colors['primary'])
        bars2 = ax.bar(x, intersection_stats['vehicle_count'] / 10, 
                      width, label='Avg Traffic (÷10)', color=self.colors['secondary'], alpha=0.7)
        bars3 = ax.bar(x + width, intersection_stats['average_speed'] / 10, 
                      width, label='Avg Speed (÷10)', color=self.colors['accent'], alpha=0.7)
        
        ax.set_xlabel('Intersection ID')
        ax.set_ylabel('Count / Speed')
        ax.set_title('Top 10 Intersections by Violations', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(intersection_stats.index, rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
    
    def create_feature_importance_plot(self, feature_importance: Dict[str, float], 
                                     top_n: int = 20) -> str:
        """Create feature importance visualization"""
        
        # Sort features by importance
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        features, importance = zip(*sorted_features)
        
        # Create horizontal bar chart
        plt.figure(figsize=(12, 8))
        bars = plt.barh(features, importance, color=self.colors['primary'])
        
        # Add value labels
        for bar, imp in zip(bars, importance):
            width = bar.get_width()
            plt.text(width + 0.001, bar.get_y() + bar.get_height()/2,
                    f'{imp:.3f}', ha='left', va='center')
        
        plt.xlabel('Feature Importance')
        plt.title(f'Top {top_n} Feature Importance', fontweight='bold')
        plt.grid(True, alpha=0.3, axis='x')
        
        # Save plot
        importance_path = os.path.join(self.output_dir, 'feature_importance.png')
        plt.savefig(importance_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Feature importance plot saved to {importance_path}")
        return importance_path
    
    def create_model_performance_plot(self, metrics: Dict[str, Any], 
                                    model_name: str = "Model") -> str:
        """Create model performance visualization"""
        
        # Extract metrics
        accuracy = metrics.get('accuracy', 0)
        precision = metrics.get('precision', 0)
        recall = metrics.get('recall', 0)
        f1_score = metrics.get('f1_score', 0)
        
        # Create bar chart
        metric_names = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        metric_values = [accuracy, precision, recall, f1_score]
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(metric_names, metric_values, color=[
            self.colors['primary'], self.colors['secondary'], 
            self.colors['accent'], self.colors['success']
        ])
        
        # Add value labels
        for bar, value in zip(bars, metric_values):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{value:.3f}', ha='center', va='bottom')
        
        plt.ylabel('Score')
        plt.ylim(0, 1)
        plt.title(f'{model_name} Performance Metrics', fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        
        # Save plot
        performance_path = os.path.join(self.output_dir, f'{model_name.lower()}_performance.png')
        plt.savefig(performance_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Performance plot saved to {performance_path}")
        return performance_path
    
    def create_confusion_matrix_plot(self, y_true: np.ndarray, y_pred: np.ndarray,
                                   class_names: List[str], model_name: str = "Model") -> str:
        """Create confusion matrix visualization"""
        
        from sklearn.metrics import confusion_matrix
        
        # Calculate confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        
        # Create heatmap
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=class_names, yticklabels=class_names)
        
        plt.xlabel('Predicted Label')
        plt.ylabel('True Label')
        plt.title(f'{model_name} Confusion Matrix', fontweight='bold')
        
        # Save plot
        cm_path = os.path.join(self.output_dir, f'{model_name.lower()}_confusion_matrix.png')
        plt.savefig(cm_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Confusion matrix saved to {cm_path}")
        return cm_path
    
    def create_learning_curves_plot(self, train_scores: List[float], 
                                  val_scores: List[float],
                                  model_name: str = "Model") -> str:
        """Create learning curves visualization"""
        
        epochs = range(1, len(train_scores) + 1)
        
        plt.figure(figsize=(10, 6))
        plt.plot(epochs, train_scores, 'b-', label='Training Score', color=self.colors['primary'])
        plt.plot(epochs, val_scores, 'r-', label='Validation Score', color=self.colors['secondary'])
        
        plt.xlabel('Epoch')
        plt.ylabel('Score')
        plt.title(f'{model_name} Learning Curves', fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        curves_path = os.path.join(self.output_dir, f'{model_name.lower()}_learning_curves.png')
        plt.savefig(curves_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Learning curves saved to {curves_path}")
        return curves_path


def main():
    """Example usage of the visualizer"""
    
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    
    sample_data = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=n_samples, freq='H'),
        'vehicle_count': np.random.poisson(50, n_samples),
        'average_speed': np.random.normal(45, 10, n_samples),
        'historical_violation_count': np.random.poisson(5, n_samples),
        'weather_condition': np.random.choice(['clear', 'cloudy', 'rain', 'snow'], n_samples),
        'congestion_level': np.random.choice(['low', 'medium', 'high', 'severe'], n_samples),
        'hour_of_day': np.random.randint(0, 24, n_samples),
        'violation_risk_label': np.random.choice(['low', 'medium', 'high'], n_samples)
    })
    
    # Initialize visualizer
    visualizer = TrafficDataVisualizer()
    
    # Create dashboard
    dashboard_path = visualizer.create_comprehensive_dashboard(sample_data)
    print(f"Dashboard created: {dashboard_path}")
    
    # Create feature importance plot
    sample_importance = {
        'vehicle_count': 0.25,
        'average_speed': 0.20,
        'weather_severity': 0.15,
        'hour_of_day': 0.12,
        'traffic_density_ratio': 0.10,
        'congestion_numeric': 0.08,
        'is_rush_hour': 0.06,
        'special_event_flag': 0.04
    }
    
    importance_path = visualizer.create_feature_importance_plot(sample_importance)
    print(f"Feature importance plot created: {importance_path}")


if __name__ == "__main__":
    main()
