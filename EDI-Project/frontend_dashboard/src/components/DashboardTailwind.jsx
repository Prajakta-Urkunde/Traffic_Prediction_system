import React, { useState } from 'react';
import {
  Refresh as RefreshIcon,
  Traffic as TrafficIcon,
} from '@mui/icons-material';

const DashboardTailwind = () => {
  const [timeRange, setTimeRange] = useState('24h');

  // Mock data for demonstration
  const metrics = {
    totalIntersections: 8,
    highRiskIntersections: 3,
    averageRiskScore: 0.342,
    activeOptimizations: 2,
  };

  const trafficData = [
    { time: '00:00', risk: 0.12, vehicles: 45 },
    { time: '04:00', risk: 0.08, vehicles: 23 },
    { time: '08:00', risk: 0.45, vehicles: 89 },
    { time: '12:00', risk: 0.38, vehicles: 76 },
    { time: '16:00', risk: 0.52, vehicles: 92 },
    { time: '20:00', risk: 0.28, vehicles: 58 },
  ];

  const congestionData = [
    { name: 'Low', value: 45, color: '#10b981' },
    { name: 'Medium', value: 30, color: '#f59e0b' },
    { name: 'High', value: 20, color: '#ef4444' },
    { name: 'Severe', value: 5, color: '#dc2626' },
  ];

  const highRiskIntersections = [
    { name: 'Times Square', risk: 0.78, violations: 23, status: 'critical' },
    { name: 'Central Park', risk: 0.65, violations: 18, status: 'high' },
    { name: 'Brooklyn Bridge', risk: 0.58, violations: 15, status: 'high' },
    { name: 'Downtown BK', risk: 0.52, violations: 12, status: 'medium' },
  ];

  const getRiskColor = (risk) => {
    if (risk > 0.7) return 'text-red-500 neon-text-red';
    if (risk > 0.5) return 'text-orange-500 neon-text-orange';
    if (risk > 0.3) return 'text-yellow-500 neon-text-yellow';
    return 'text-green-500 neon-text-green';
  };

  const getStatusBadge = (status) => {
    const colors = {
      critical: 'bg-red-500/20 text-red-400 border border-red-500/50',
      high: 'bg-orange-500/20 text-orange-400 border border-orange-500/50',
      medium: 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/50',
      low: 'bg-green-500/20 text-green-400 border border-green-500/50',
    };
    return colors[status] || 'bg-gray-500/20 text-gray-400 border border-gray-500/50';
  };

  return (
    <React.Fragment>
      {/* Top Navigation Bar */}
      <header className="bg-[#0f172a]/80 backdrop-blur-md border-b border-[#0891b2] sticky top-0 z-30 shadow-[0_4px_20px_rgba(8,145,178,0.15)]">
        <div className="px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="hidden lg:block">
              <h2 className="text-2xl font-bold text-white neon-text">
                Intelligent Traffic Violation Prediction Platform
              </h2>
            </div>
            <div className="lg:hidden">
              <TrafficIcon className="text-[#22d3ee] text-3xl" />
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="hidden sm:flex items-center gap-2">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse shadow-[0_0_8px_#4ade80]"></div>
              <span className="text-sm text-gray-300">System Online</span>
            </div>
            
            <div className="flex items-center gap-2">
              <div className="text-sm text-[#22d3ee]">
                {new Date().toLocaleString()}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Page Content */}
      <div className="w-full p-4 lg:p-6 text-white">
        {/* Page Header */}
        <div className="mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-4">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2 neon-text">🚦 Traffic Dashboard</h1>
              <p className="text-gray-400">Real-time traffic monitoring and violation prediction</p>
            </div>
            <div className="flex items-center gap-4 mt-4 sm:mt-0">
              <select
                value={timeRange}
                onChange={(e) => setTimeRange(e.target.value)}
                className="px-4 py-2 bg-[#0f172a] border border-[#a855f7] text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-[#22d3ee] shadow-[0_0_10px_rgba(168,85,247,0.2)]"
              >
                <option value="1h">Last Hour</option>
                <option value="24h">Last 24 Hours</option>
                <option value="7d">Last 7 Days</option>
                <option value="30d">Last 30 Days</option>
              </select>
              <button
                onClick={() => window.location.reload()}
                className="neon-button flex items-center gap-2"
              >
                <RefreshIcon className="w-4 h-4" />
                Refresh
              </button>
            </div>
          </div>
        </div>

      {/* Metrics Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6 mb-6">
        <div className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-300">Total Intersections</h3>
            <span className="text-2xl">🚦</span>
          </div>
          <p className="text-3xl font-bold text-white mb-2 neon-number">{metrics.totalIntersections}</p>
          <p className="text-sm text-gray-400">+2 from yesterday</p>
        </div>

        <div className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-300">High Risk Intersections</h3>
            <span className="text-2xl">⚠️</span>
          </div>
          <p className="text-3xl font-bold text-white mb-2 neon-number-purple">{metrics.highRiskIntersections}</p>
          <p className="text-sm text-red-400">Requires attention</p>
        </div>

        <div className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-300">Average Risk Score</h3>
            <span className="text-2xl">📊</span>
          </div>
          <p className="text-3xl font-bold text-white mb-2 neon-number">{metrics.averageRiskScore.toFixed(3)}</p>
          <p className="text-sm text-green-400">Within normal range</p>
        </div>

        <div className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-300">Active Optimizations</h3>
            <span className="text-2xl">🔄</span>
          </div>
          <p className="text-3xl font-bold text-white mb-2 neon-number-purple">{metrics.activeOptimizations}</p>
          <p className="text-sm text-green-400">Running smoothly</p>
        </div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 lg:gap-6 mb-6">
        {/* Traffic Trend Chart */}
        <div className="lg:col-span-2 chart-container">
          <h3 className="text-lg font-semibold text-white mb-4 neon-text">📈 Traffic & Risk Trends (Last 24 Hours)</h3>
          <div className="h-64 flex items-center justify-center bg-[#0f172a]/50 rounded-lg border border-[#0891b2]/30 backdrop-blur-sm">
            <div className="text-center w-full px-6">
              <div className="text-[#0891b2] mb-2">📊 Chart Component Placeholder</div>
              <p className="text-sm text-gray-400">Traffic and risk trends visualization</p>
              <div className="mt-4 space-y-2">
                {trafficData.slice(0, 3).map((item, index) => (
                  <div key={index} className="flex items-center justify-between text-sm border-b border-[#0891b2]/20 pb-2">
                    <span className="text-gray-300">{item.time}</span>
                    <div className="flex items-center gap-4">
                      <span className={getRiskColor(item.risk)}>{(item.risk * 100).toFixed(1)}% risk</span>
                      <span className="text-[#22d3ee]">{item.vehicles} vehicles</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Congestion Distribution */}
        <div className="chart-container">
          <h3 className="text-lg font-semibold text-white mb-4 neon-text">🚦 Congestion Distribution</h3>
          <div className="h-64 flex items-center justify-center bg-[#0f172a]/50 rounded-lg border border-[#0891b2]/30 backdrop-blur-sm">
            <div className="text-center w-full px-6">
              <div className="text-[#8b5cf6] mb-2">🥧 Pie Chart Placeholder</div>
              <p className="text-sm text-gray-400">Congestion levels breakdown</p>
              <div className="mt-4 space-y-2">
                {congestionData.map((item, index) => (
                  <div key={index} className="flex items-center justify-between text-sm border-b border-[#8b5cf6]/20 pb-2">
                    <span className="flex items-center gap-2">
                      <div 
                        className="w-3 h-3 rounded-full shadow-[0_0_8px_currentColor]" 
                        style={{ backgroundColor: item.color, color: item.color }}
                      ></div>
                      <span className="text-gray-300">{item.name}</span>
                    </span>
                    <span className="font-medium text-white">{item.value}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* High Risk Intersections Table */}
      <div className="chart-container overflow-hidden">
        <h3 className="text-lg font-semibold text-white mb-4 neon-text">⚠️ High Risk Intersections</h3>
        <div className="overflow-x-auto rounded-lg border border-[#0891b2]/30">
          <table className="min-w-full divide-y divide-[#0891b2]/30">
            <thead className="bg-[#0f172a]/80 backdrop-blur-sm">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-[#22d3ee] uppercase tracking-wider">
                  Intersection
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-[#22d3ee] uppercase tracking-wider">
                  Risk Score
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-[#22d3ee] uppercase tracking-wider">
                  Violations
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-[#22d3ee] uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="bg-transparent divide-y divide-[#0891b2]/20">
              {highRiskIntersections.map((intersection, index) => (
                <tr key={index} className="hover:bg-[#0891b2]/10 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">
                    {intersection.name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm">
                    <span className={`font-medium ${getRiskColor(intersection.risk)}`}>
                      {(intersection.risk * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                    {intersection.violations}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusBadge(intersection.status)}`}>
                      {intersection.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      </div>
    </React.Fragment>
  );
};

export default DashboardTailwind;
