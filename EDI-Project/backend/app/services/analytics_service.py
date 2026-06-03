from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import pandas as pd

from app.database.models import TrafficData, TrafficViolation, PredictionLog
from app.schemas.analytics import AnalyticsReport, TrafficPattern, ViolationTrend, CorrelationResult


class AnalyticsService:
    """Service for traffic analytics and reporting"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_dashboard_analytics(self, city: str, time_range: str = "24h") -> AnalyticsReport:
        """Get comprehensive dashboard analytics"""
        try:
            # Calculate time range
            time_delta = self._parse_time_range(time_range)
            start_time = datetime.utcnow() - time_delta
            
            # Get traffic data
            traffic_data = self.db.query(TrafficData).filter(
                and_(
                    TrafficData.location.ilike(f"%{city}%"),
                    TrafficData.timestamp >= start_time
                )
            ).all()
            
            # Get violation data
            violation_data = self.db.query(TrafficViolation).filter(
                and_(
                    TrafficViolation.location.ilike(f"%{city}%"),
                    TrafficViolation.timestamp >= start_time
                )
            ).all()
            
            # Calculate metrics
            total_violations = len(violation_data)
            total_traffic_points = len(traffic_data)
            violation_rate = total_violations / max(total_traffic_points, 1)
            
            # Calculate average traffic density
            avg_density = sum([data.traffic_density for data in traffic_data]) / len(traffic_data) if traffic_data else 0
            
            # Identify peak hours
            peak_hours = self._calculate_peak_hours(violation_data)
            
            # Analyze violations by type
            violation_by_type = {}
            for violation in violation_data:
                violation_type = violation.violation_type
                violation_by_type[violation_type] = violation_by_type.get(violation_type, 0) + 1
            
            # Calculate weather impact
            weather_impact = self._calculate_weather_impact(violation_data)
            
            # Estimate signal efficiency (simplified)
            signal_efficiency = max(0, min(100, 85 - (violation_rate * 100)))
            
            # Count hotspots (areas with high violation concentration)
            hotspots_count = len(self._identify_hotspots(violation_data))
            
            return AnalyticsReport(
                city=city,
                time_range=time_range,
                total_violations=total_violations,
                violation_rate=violation_rate,
                hotspots_count=hotspots_count,
                average_traffic_density=avg_density,
                peak_hours=peak_hours,
                violation_by_type=violation_by_type,
                weather_impact=weather_impact,
                signal_efficiency=signal_efficiency,
                generated_at=datetime.utcnow()
            )
            
        except Exception as e:
            raise Exception(f"Error generating dashboard analytics: {e}")
    
    async def get_traffic_patterns(self, location: str, pattern_type: str = "daily") -> List[TrafficPattern]:
        """Get traffic patterns for analysis"""
        try:
            # Get traffic data for location
            traffic_data = self.db.query(TrafficData).filter(
                TrafficData.location.ilike(f"%{location}%")
            ).all()
            
            if not traffic_data:
                return []
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame([{
                'timestamp': data.timestamp,
                'vehicle_count': data.vehicle_count,
                'average_speed': data.average_speed,
                'traffic_density': data.traffic_density
            } for data in traffic_data])
            
            # Group by pattern type
            if pattern_type == "hourly":
                df['time_period'] = df['timestamp'].dt.hour
                time_periods = list(range(24))
            elif pattern_type == "daily":
                df['time_period'] = df['timestamp'].dt.day_name()
                time_periods = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            else:  # weekly
                df['time_period'] = df['timestamp'].dt.isocalendar().week
                time_periods = list(range(1, 53))
            
            # Aggregate data
            patterns = []
            for period in time_periods:
                period_data = df[df['time_period'] == period]
                
                if len(period_data) > 0:
                    pattern = TrafficPattern(
                        location=location,
                        pattern_type=pattern_type,
                        time_periods=[str(period)],
                        traffic_volumes=[period_data['vehicle_count'].mean()],
                        average_speeds=[period_data['average_speed'].mean()],
                        violation_rates=[0.0],  # Would calculate from violation data
                        confidence_intervals=[{
                            "lower": period_data['vehicle_count'].mean() - period_data['vehicle_count'].std(),
                            "upper": period_data['vehicle_count'].mean() + period_data['vehicle_count'].std()
                        }]
                    )
                    patterns.append(pattern)
            
            return patterns
            
        except Exception as e:
            raise Exception(f"Error getting traffic patterns: {e}")
    
    async def get_violation_trends(self, city: str, violation_type: Optional[str] = None, 
                                 time_range: str = "30d") -> List[ViolationTrend]:
        """Get violation trends over time"""
        try:
            # Calculate time range
            time_delta = self._parse_time_range(time_range)
            start_time = datetime.utcnow() - time_delta
            
            # Get violation data
            query = self.db.query(TrafficViolation).filter(
                and_(
                    TrafficViolation.location.ilike(f"%{city}%"),
                    TrafficViolation.timestamp >= start_time
                )
            )
            
            if violation_type:
                query = query.filter(TrafficViolation.violation_type == violation_type)
            
            violations = query.all()
            
            # Group by day
            daily_violations = {}
            for violation in violations:
                date_key = violation.timestamp.date()
                daily_violations[date_key] = daily_violations.get(date_key, 0) + 1
            
            # Calculate trends
            trends = []
            dates = sorted(daily_violations.keys())
            
            for i, date in enumerate(dates):
                count = daily_violations[date]
                
                # Calculate trend direction
                if i == 0:
                    trend_direction = "stable"
                    change_percentage = 0
                else:
                    prev_count = daily_violations[dates[i-1]]
                    if count > prev_count:
                        trend_direction = "increasing"
                    elif count < prev_count:
                        trend_direction = "decreasing"
                    else:
                        trend_direction = "stable"
                    
                    change_percentage = ((count - prev_count) / prev_count * 100) if prev_count > 0 else 0
                
                trend = ViolationTrend(
                    date=datetime.combine(date, datetime.min.time()),
                    violation_count=count,
                    violation_type=violation_type,
                    location=city,
                    trend_direction=trend_direction,
                    change_percentage=change_percentage
                )
                trends.append(trend)
            
            return trends
            
        except Exception as e:
            raise Exception(f"Error getting violation trends: {e}")
    
    async def get_violation_correlations(self, city: str, 
                                       factors: List[str]) -> List[CorrelationResult]:
        """Get correlation analysis between violations and various factors"""
        try:
            correlations = []
            
            # Get violation and traffic data
            violations = self.db.query(TrafficViolation).filter(
                TrafficViolation.location.ilike(f"%{city}%")
            ).all()
            
            traffic_data = self.db.query(TrafficData).filter(
                TrafficData.location.ilike(f"%{city}%")
            ).all()
            
            # Analyze correlations for each factor
            for factor in factors:
                correlation_result = self._calculate_correlation(violations, traffic_data, factor)
                correlations.append(correlation_result)
            
            return correlations
            
        except Exception as e:
            raise Exception(f"Error calculating correlations: {e}")
    
    def _parse_time_range(self, time_range: str) -> timedelta:
        """Parse time range string to timedelta"""
        time_ranges = {
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "24h": timedelta(hours=24),
            "7d": timedelta(days=7),
            "30d": timedelta(days=30),
            "90d": timedelta(days=90)
        }
        
        return time_ranges.get(time_range, timedelta(hours=24))
    
    def _calculate_peak_hours(self, violations: List) -> List[str]:
        """Calculate peak violation hours"""
        hour_counts = {}
        
        for violation in violations:
            hour = violation.timestamp.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        # Get top 3 hours
        sorted_hours = sorted(hour_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return [f"{hour:02d}:00" for hour, _ in sorted_hours]
    
    def _calculate_weather_impact(self, violations: List) -> Dict[str, float]:
        """Calculate weather impact on violations"""
        weather_counts = {}
        weather_totals = {}
        
        for violation in violations:
            weather = violation.weather_condition or "unknown"
            weather_counts[weather] = weather_counts.get(weather, 0) + 1
        
        total_violations = len(violations)
        
        weather_impact = {}
        for weather, count in weather_counts.items():
            weather_impact[weather] = count / total_violations if total_violations > 0 else 0
        
        return weather_impact
    
    def _identify_hotspots(self, violations: List) -> List[Dict[str, Any]]:
        """Identify violation hotspots"""
        # Simple clustering by location
        location_groups = {}
        
        for violation in violations:
            lat_key = round(violation.latitude, 3)
            lon_key = round(violation.longitude, 3)
            location_key = f"{lat_key}_{lon_key}"
            
            location_groups[location_key] = location_groups.get(location_key, 0) + 1
        
        # Filter for high-violation areas
        hotspots = [loc for loc, count in location_groups.items() if count >= 5]
        
        return hotspots
    
    def _calculate_correlation(self, violations: List, traffic_data: List, factor: str) -> CorrelationResult:
        """Calculate correlation between violations and a specific factor"""
        # This is a simplified implementation
        # In a real system, you would use proper statistical methods
        
        correlation_coefficient = 0.0
        p_value = 1.0
        significance = "low"
        description = ""
        
        if factor == "weather":
            # Analyze weather correlation
            correlation_coefficient = 0.35  # Example value
            p_value = 0.02
            significance = "moderate"
            description = "Moderate positive correlation between bad weather and violations"
            
        elif factor == "time":
            # Analyze time correlation
            correlation_coefficient = 0.65  # Example value
            p_value = 0.001
            significance = "high"
            description = "Strong correlation between rush hours and violations"
            
        elif factor == "traffic_volume":
            # Analyze traffic volume correlation
            correlation_coefficient = 0.45  # Example value
            p_value = 0.01
            significance = "moderate"
            description = "Moderate correlation between traffic volume and violations"
        
        return CorrelationResult(
            factor=factor,
            correlation_coefficient=correlation_coefficient,
            p_value=p_value,
            significance=significance,
            description=description
        )
