import React, { useState } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  Refresh as RefreshIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';
import { useQuery } from '@tanstack/react-query';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

import { trafficAPI } from '../services/api';

const Dashboard = () => {
  const [timeRange, setTimeRange] = useState('24h');
  const [selectedMetric, setSelectedMetric] = useState('risk');

  // Fetch system statistics
  const { data: systemStats, isLoading: statsLoading, error: statsError, refetch: refetchStats } = useQuery({
    queryKey: ['systemStats'],
    queryFn: () => trafficAPI.getSystemStats(),
    refetchInterval: 30000, // Refresh every 30 seconds
  });

  // Fetch traffic data
  const { data: trafficData, isLoading: trafficLoading, refetch: refetchTraffic } = useQuery({
    queryKey: ['trafficData', timeRange],
    queryFn: () => trafficAPI.getTrafficData({ limit: 100 }),
    refetchInterval: 30000,
  });

  // Fetch violation risk data
  const { data: violationData, isLoading: violationLoading, refetch: refetchViolation } = useQuery({
    queryKey: ['violationRisk'],
    queryFn: () => trafficAPI.getViolationRisk({ risk_threshold: 0.5 }),
    refetchInterval: 30000,
  });

  const handleRefresh = () => {
    refetchStats();
    refetchTraffic();
    refetchViolation();
  };

  const getRiskColor = (risk) => {
    if (risk > 0.7) return '#d32f2f';
    if (risk > 0.5) return '#f57c00';
    if (risk > 0.3) return '#fbc02d';
    return '#388e3c';
  };

  const getTrendIcon = (current, previous) => {
    if (current > previous) return <TrendingUpIcon color="error" />;
    if (current < previous) return <TrendingDownIcon color="success" />;
    return null;
  };

  // Prepare chart data
  const prepareTimeSeriesData = () => {
    if (!trafficData?.data) return [];
    
    return trafficData.data.slice(0, 24).map((item, index) => ({
      time: new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      risk: item.violation_probability * 100,
      vehicles: item.vehicle_count,
      speed: item.average_speed,
    }));
  };

  const prepareCongestionData = () => {
    if (!systemStats?.congestion_distribution) return [];
    
    return Object.entries(systemStats.congestion_distribution || {}).map(([level, count]) => ({
      name: level?.charAt(0)?.toUpperCase() + level?.slice(1) || 'Unknown',
      value: count || 0,
      color: getRiskColor(level === 'severe' ? 0.9 : level === 'high' ? 0.7 : level === 'medium' ? 0.5 : 0.2),
    }));
  };

  const COLORS = ['#388e3c', '#fbc02d', '#f57c00', '#d32f2f'];

  if (statsError) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          Error loading dashboard data: {statsError.message}
        </Alert>
        <Button onClick={handleRefresh} startIcon={<RefreshIcon />}>
          Retry
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ flexGrow: 1, p: 3 }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          🚦 Traffic Violation Prediction Dashboard
        </Typography>
        <Button onClick={handleRefresh} startIcon={<RefreshIcon />} variant="outlined">
          Refresh
        </Button>
      </Box>

      {/* Key Metrics Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card className="metric-card traffic-card">
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <CheckCircleIcon sx={{ mr: 1, color: 'white' }} />
                <Typography variant="h6" component="div" sx={{ color: 'white' }}>
                  Total Intersections
                </Typography>
              </Box>
              <Typography variant="h4" sx={{ color: 'white' }}>
                {systemStats?.network?.total_intersections || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card className="metric-card violation-card">
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <WarningIcon sx={{ mr: 1, color: 'white' }} />
                <Typography variant="h6" component="div" sx={{ color: 'white' }}>
                  High Risk Intersections
                </Typography>
              </Box>
              <Typography variant="h4" sx={{ color: 'white' }}>
                {systemStats?.risk?.high_risk_intersections || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card className="metric-card prediction-card">
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <TrendingUpIcon sx={{ mr: 1, color: 'white' }} />
                <Typography variant="h6" component="div" sx={{ color: 'white' }}>
                  Average Risk Score
                </Typography>
              </Box>
              <Typography variant="h4" sx={{ color: 'white' }}>
                {systemStats?.risk?.average_risk_score?.toFixed(3) || '0.000'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card className="metric-card signal-card">
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <ErrorIcon sx={{ mr: 1, color: 'white' }} />
                <Typography variant="h6" component="div" sx={{ color: 'white' }}>
                  Active Optimizations
                </Typography>
              </Box>
              <Typography variant="h4" sx={{ color: 'white' }}>
                {systemStats?.active_optimizations || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Charts Section */}
      <Grid container spacing={3}>
        {/* Risk Trend Chart */}
        <Grid item xs={12} md={8}>
          <Card className="chart-container">
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📈 Risk & Traffic Trends (Last 24 Hours)
              </Typography>
              {trafficLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                  <CircularProgress />
                </Box>
              ) : (
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={prepareTimeSeriesData()}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis yAxisId="left" />
                    <YAxis yAxisId="right" orientation="right" />
                    <Tooltip />
                    <Legend />
                    <Line
                      yAxisId="left"
                      type="monotone"
                      dataKey="risk"
                      stroke="#d32f2f"
                      size={2}
                      name="Risk %"
                    />
                    <Line
                      yAxisId="right"
                      type="monotone"
                      dataKey="vehicles"
                      stroke="#1976d2"
                      size={2}
                      name="Vehicle Count"
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Congestion Distribution */}
        <Grid item xs={12} md={4}>
          <Card className="chart-container">
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🚦 Congestion Distribution
              </Typography>
              {statsLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                  <CircularProgress />
                </Box>
              ) : (
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={prepareCongestionData()}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {prepareCongestionData().map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* High Risk Intersections Table */}
        <Grid item xs={12} md={6}>
          <Card className="chart-container">
            <CardContent>
              <Typography variant="h6" gutterBottom>
                ⚠️ High Risk Intersections
              </Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Intersection</TableCell>
                      <TableCell>Risk Score</TableCell>
                      <TableCell>Congestion</TableCell>
                      <TableCell>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {violationLoading ? (
                      <TableRow>
                        <TableCell colSpan={4} align="center">
                          <CircularProgress size={24} />
                        </TableCell>
                      </TableRow>
                    ) : (
                      violationData?.intersections
                        .filter(intersection => intersection.risk_score > 0.5)
                        .slice(0, 5)
                        .map((intersection, index) => (
                          <TableRow key={intersection.intersection_id}>
                            <TableCell>{intersection.name}</TableCell>
                            <TableCell>
                              <Chip
                                size="small"
                                label={intersection.risk_score.toFixed(3)}
                                color={intersection.risk_score > 0.7 ? 'error' : 'warning'}
                              sx={{ fontWeight: 'bold' }}
                              style={{ backgroundColor: getRiskColor(intersection.risk_score), color: 'white' }}
                              labelStyle={{ color: 'white' }}
                            />
                            </TableCell>
                            <TableCell>
                              <Chip
                                size="small"
                                label={intersection.congestion_level}
                                color={intersection.congestion_level === 'severe' ? 'error' : 
                                       intersection.congestion_level === 'high' ? 'warning' : 'default'}
                              />
                            </TableCell>
                            <TableCell>
                              {intersection.risk_score > 0.7 ? (
                                <Chip size="small" icon={<ErrorIcon />} label="Critical" color="error" />
                              ) : (
                                <Chip size="small" icon={<WarningIcon />} label="Monitor" color="warning" />
                              )}
                            </TableCell>
                          </TableRow>
                        ))
                    )}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Traffic Statistics */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📊 Traffic Statistics
              </Typography>
              {statsLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                  <CircularProgress />
                </Box>
              ) : (
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="textSecondary">
                      Total Vehicles
                    </Typography>
                    <Typography variant="h6">
                      {systemStats?.traffic?.total_vehicles || 0}
                    </Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="textSecondary">
                      Average Speed
                    </Typography>
                    <Typography variant="h6">
                      {systemStats?.traffic?.average_speed?.toFixed(1) || 0} km/h
                    </Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="textSecondary">
                      Average Density
                    </Typography>
                    <Typography variant="h6">
                      {systemStats?.traffic?.average_density?.toFixed(3) || 0}
                    </Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="textSecondary">
                      Network Density
                    </Typography>
                    <Typography variant="h6">
                      {systemStats?.network?.network_density?.toFixed(3) || 0}
                    </Typography>
                  </Grid>
                </Grid>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
