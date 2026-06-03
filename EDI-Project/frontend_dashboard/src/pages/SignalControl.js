import React, { useState } from 'react';
import { Button, Select, InputNumber, Input, Modal, Form, Space, Progress, Switch, Badge } from 'antd';
import { SettingOutlined, ReloadOutlined, ControlOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { fetchSignals, optimizeSignal, controlSignal } from '../services/api';
import { useSimulation } from '../context/SimulationContext';

const { Option } = Select;

const SignalControl = () => {
  const [isOptimizeModalVisible, setIsOptimizeModalVisible] = useState(false);
  const [isControlModalVisible, setIsControlModalVisible] = useState(false);
  const [selectedSignal, setSelectedSignal] = useState(null);
  const [form] = Form.useForm();
  const queryClient = useQueryClient();

  const { mode, liveData } = useSimulation();

  const { data: signals, isLoading } = useQuery(
    'signals',
    () => fetchSignals(),
    {
      enabled: mode === 'dataset',
      refetchInterval: 30000, // Refresh every 30 seconds
    }
  );

  const optimizeMutation = useMutation(optimizeSignal, {
    onSuccess: () => {
      queryClient.invalidateQueries('signals');
      setIsOptimizeModalVisible(false);
    },
  });

  const controlMutation = useMutation(controlSignal, {
    onSuccess: () => {
      queryClient.invalidateQueries('signals');
      setIsControlModalVisible(false);
      form.resetFields();
    },
  });

  const handleOptimize = (signal) => {
    setSelectedSignal(signal);
    setIsOptimizeModalVisible(true);
  };

  const handleControl = (signal) => {
    setSelectedSignal(signal);
    form.setFieldsValue({
      intersection_id: signal.intersection_id,
      phase_duration: signal.phase_duration,
    });
    setIsControlModalVisible(true);
  };

  const handleOptimizeSubmit = (values) => {
    optimizeMutation.mutate({
      intersection_id: selectedSignal.intersection_id,
      ...values,
    });
  };

  const handleControlSubmit = (values) => {
    controlMutation.mutate(values);
  };

  const getSignalPhaseColor = (phase) => {
    switch(phase?.toLowerCase()) {
      case 'green': return { color: 'text-green-400', bg: 'bg-green-500', glow: 'shadow-[0_0_15px_rgba(34,197,94,0.6)]' };
      case 'yellow': return { color: 'text-yellow-400', bg: 'bg-yellow-500', glow: 'shadow-[0_0_15px_rgba(234,179,8,0.6)]' };
      case 'red': return { color: 'text-red-400', bg: 'bg-red-500', glow: 'shadow-[0_0_15px_rgba(239,68,68,0.6)]' };
      default: return { color: 'text-gray-400', bg: 'bg-gray-500', glow: 'shadow-[0_0_15px_rgba(156,163,175,0.6)]' };
    }
  };

  const getControlModeColor = (mode) => {
    switch(mode) {
      case 'auto': return { color: 'green', label: 'AUTO', glow: 'shadow-[0_0_10px_rgba(34,197,94,0.5)]' };
      case 'manual': return { color: 'orange', label: 'MANUAL', glow: 'shadow-[0_0_10px_rgba(245,158,11,0.5)]' };
      case 'rl_optimized': return { color: 'blue', label: 'AI-OPTIMIZED', glow: 'shadow-[0_0_10px_rgba(59,130,246,0.5)]' };
      default: return { color: 'gray', label: 'UNKNOWN', glow: 'shadow-[0_0_10px_rgba(156,163,175,0.5)]' };
    }
  };

  const getEfficiencyColor = (efficiency) => {
    if (efficiency > 80) return { color: '#10b981', glow: 'shadow-[0_0_10px_rgba(16,185,129,0.6)]' };
    if (efficiency > 60) return { color: '#f59e0b', glow: 'shadow-[0_0_10px_rgba(245,158,11,0.6)]' };
    return { color: '#ef4444', glow: 'shadow-[0_0_10px_rgba(239,68,68,0.6)]' };
  };

  const getTrafficDensityColor = (density) => {
    if (density > 80) return { color: 'text-red-400', level: 'Critical' };
    if (density > 60) return { color: 'text-orange-400', level: 'High' };
    if (density > 40) return { color: 'text-yellow-400', level: 'Medium' };
    return { color: 'text-green-400', level: 'Low' };
  };

  // Mock data for demonstration
  const mockSignals = [
    {
      id: 1,
      intersection_id: "TSQ-001",
      location: "Times Square & 42nd St",
      current_phase: "green",
      phase_duration: 45,
      control_mode: "rl_optimized",
      efficiency: 87,
      traffic_density: 75,
      ai_recommendations: { green_duration: 50, yellow_duration: 5, red_duration: 35 },
      is_active: true,
      last_updated: new Date().toISOString()
    },
    {
      id: 2,
      intersection_id: "BWAY-002",
      location: "Broadway & 34th St",
      current_phase: "yellow",
      phase_duration: 5,
      control_mode: "auto",
      efficiency: 72,
      traffic_density: 82,
      ai_recommendations: { green_duration: 40, yellow_duration: 5, red_duration: 40 },
      is_active: true,
      last_updated: new Date().toISOString()
    },
    {
      id: 3,
      intersection_id: "PARK-003",
      location: "Park Ave & 59th St",
      current_phase: "red",
      phase_duration: 35,
      control_mode: "manual",
      efficiency: 58,
      traffic_density: 45,
      ai_recommendations: { green_duration: 55, yellow_duration: 5, red_duration: 30 },
      is_active: true,
      last_updated: new Date().toISOString()
    },
    {
      id: 4,
      intersection_id: "MAD-004",
      location: "Madison Ave & 34th St",
      current_phase: "green",
      phase_duration: 40,
      control_mode: "rl_optimized",
      efficiency: 91,
      traffic_density: 38,
      ai_recommendations: { green_duration: 45, yellow_duration: 5, red_duration: 35 },
      is_active: true,
      last_updated: new Date().toISOString()
    },
    {
      id: 5,
      intersection_id: "LEX-005",
      location: "Lexington Ave & 42nd St",
      current_phase: "red",
      phase_duration: 30,
      control_mode: "auto",
      efficiency: 79,
      traffic_density: 67,
      ai_recommendations: { green_duration: 48, yellow_duration: 5, red_duration: 32 },
      is_active: true,
      last_updated: new Date().toISOString()
    },
    {
      id: 6,
      intersection_id: "CPS-006",
      location: "Central Park South",
      current_phase: "yellow",
      phase_duration: 5,
      control_mode: "rl_optimized",
      efficiency: 85,
      traffic_density: 52,
      ai_recommendations: { green_duration: 42, yellow_duration: 5, red_duration: 38 },
      is_active: true,
      last_updated: new Date().toISOString()
    }
  ];

  let displaySignals = signals || mockSignals;

  if (mode === 'simulation' && liveData) {
    const scaleFactor = Math.max(1, liveData.vehicle_count);
    
    // Attempt to merge real signal data if provided by SUMO
    const liveSignalData = liveData.signal_status || {};
    const liveKeys = Object.keys(liveSignalData);
    
    displaySignals = mockSignals.map((s, i) => {
      // If we have real keys from Traci, use them, otherwise mock scale
      const traciKey = liveKeys[i % liveKeys.length];
      const traciPhase = traciKey ? liveSignalData[traciKey] : null;
      
      let phaseColor = s.current_phase;
      if (traciPhase) {
        if (traciPhase.toLowerCase().includes('g')) phaseColor = 'green';
        else if (traciPhase.toLowerCase().includes('y')) phaseColor = 'yellow';
        else if (traciPhase.toLowerCase().includes('r')) phaseColor = 'red';
      } else {
        // Randomly cycle if no strict matching
        const phases = ['green', 'yellow', 'red'];
        phaseColor = phases[(i + liveData.vehicle_count) % 3];
      }

      return {
        ...s,
        current_phase: phaseColor,
        traffic_density: Math.min(100, Math.round(s.traffic_density * 0.3 + scaleFactor * 0.7)),
        efficiency: liveData.average_speed > 25 ? 90 : (liveData.average_speed > 15 ? 75 : 45),
        control_mode: 'rl_optimized' // Force AI-optimized for simulation demo
      };
    });
  }

  const SignalCard = ({ signal }) => {
    const phaseInfo = getSignalPhaseColor(signal.current_phase);
    const modeInfo = getControlModeColor(signal.control_mode);
    const efficiencyInfo = getEfficiencyColor(signal.efficiency);
    const densityInfo = getTrafficDensityColor(signal.traffic_density);

    return (
      <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(168,85,247,0.5)] hover:shadow-[0_0_25px_rgba(168,85,247,0.7)] transition-all duration-300">
        {/* Header */}
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h3 className="text-white text-lg font-semibold mb-1">{signal.location}</h3>
            <div className="text-gray-400 text-sm">{signal.intersection_id}</div>
          </div>
          <Badge 
            count={modeInfo.label}
            style={{ 
              backgroundColor: modeInfo.color === 'green' ? '#10b981' : modeInfo.color === 'orange' ? '#f59e0b' : modeInfo.color === 'blue' ? '#3b82f6' : '#6b7280',
              boxShadow: modeInfo.glow
            }} 
          />
        </div>

        {/* Signal Phase Indicator */}
        <div className="mb-6">
          <div className="flex justify-center items-center mb-3">
            <div className={`w-16 h-16 rounded-full ${phaseInfo.bg} ${phaseInfo.glow} flex items-center justify-center transition-all duration-300`}>
              <div className="w-12 h-12 rounded-full bg-white/20 flex items-center justify-center">
                <div className={`w-8 h-8 rounded-full ${phaseInfo.bg} animate-pulse`}></div>
              </div>
            </div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${phaseInfo.color} mb-1`}>
              {signal.current_phase?.toUpperCase() || 'UNKNOWN'}
            </div>
            <div className="text-gray-400 text-sm">
              Phase Duration: {signal.phase_duration}s
            </div>
          </div>
        </div>

        {/* Metrics */}
        <div className="space-y-4">
          {/* Traffic Density */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-gray-400 text-sm">Traffic Density</span>
              <span className={`font-bold ${densityInfo.color}`}>
                {densityInfo.level}
              </span>
            </div>
            <Progress
                percent={signal.traffic_density}
                strokeColor={{
                  '0%': '#10b981',
                  '50%': '#f59e0b',
                  '100%': '#ef4444',
                }}
                trailColor="rgba(168, 85, 247, 0.1)"
                size="small"
              />
          </div>

          {/* Efficiency */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-gray-400 text-sm">Signal Efficiency</span>
              <span className="text-purple-400 font-bold">
                {signal.efficiency}%
              </span>
            </div>
            <Progress
              percent={signal.efficiency}
              strokeColor={efficiencyInfo.color}
              trailColor="rgba(168, 85, 247, 0.1)"
              size="small"
            />
          </div>

          {/* AI Recommendations */}
          <div>
            <span className="text-gray-400 text-sm block mb-2">AI Recommended Timing</span>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div className="bg-green-500/20 border border-green-500/50 rounded p-2">
                <div className="text-green-400 text-xs font-semibold">GREEN</div>
                <div className="text-white text-sm font-bold">{signal.ai_recommendations?.green_duration || 45}s</div>
              </div>
              <div className="bg-yellow-500/20 border border-yellow-500/50 rounded p-2">
                <div className="text-yellow-400 text-xs font-semibold">YELLOW</div>
                <div className="text-white text-sm font-bold">{signal.ai_recommendations?.yellow_duration || 5}s</div>
              </div>
              <div className="bg-red-500/20 border border-red-500/50 rounded p-2">
                <div className="text-red-400 text-xs font-semibold">RED</div>
                <div className="text-white text-sm font-bold">{signal.ai_recommendations?.red_duration || 35}s</div>
              </div>
            </div>
          </div>

          {/* Status */}
          <div className="flex justify-between items-center pt-3 border-t border-gray-700">
            <div className="flex items-center">
              <div className={`w-2 h-2 rounded-full ${signal.is_active ? 'bg-green-400' : 'bg-red-400'} mr-2`}></div>
              <span className="text-gray-400 text-sm">
                {signal.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
            <span className="text-gray-500 text-xs">
              {new Date(signal.last_updated).toLocaleTimeString()}
            </span>
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-2 mt-4 pt-4 border-t border-gray-700">
          <Button
            type="primary"
            size="small"
            icon={<SettingOutlined />}
            onClick={() => handleOptimize(signal)}
            className="bg-gradient-to-r from-purple-500 to-cyan-500 border-purple-500 text-white hover:from-purple-600 hover:to-cyan-600 flex-1"
          >
            Optimize
          </Button>
          <Button
            size="small"
            icon={<ControlOutlined />}
            onClick={() => handleControl(signal)}
            className="bg-cyan-500 border-cyan-500 text-white hover:bg-cyan-600 flex-1"
          >
            Control
          </Button>
        </div>
      </div>
    );
  };

  return (
    <div className="w-full p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white neon-text-purple">Signal Control</h1>
        <Button
          icon={<ReloadOutlined />}
          onClick={() => queryClient.invalidateQueries('signals')}
          loading={isLoading}
          className="bg-purple-500 border-purple-500 text-white hover:bg-purple-600"
        >
          Refresh
        </Button>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-[#0f172a] border border-purple-500 rounded-xl p-6 shadow-[0_0_15px_rgba(168,85,247,0.5)]">
          <div className="text-gray-400 text-sm mb-2">Total Signals</div>
          <div className="text-purple-400 text-2xl font-bold neon-number-purple">{displaySignals.length}</div>
        </div>
        <div className="bg-[#0f172a] border border-green-500 rounded-xl p-6 shadow-[0_0_15px_rgba(34,197,94,0.5)]">
          <div className="text-gray-400 text-sm mb-2">Active Signals</div>
          <div className="text-green-400 text-2xl font-bold">
            {displaySignals.filter(s => s.is_active).length}
          </div>
        </div>
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.5)]">
          <div className="text-gray-400 text-sm mb-2">AI Optimized</div>
          <div className="text-cyan-400 text-2xl font-bold neon-number">
            {displaySignals.filter(s => s.control_mode === 'rl_optimized').length}
          </div>
        </div>
        <div className="bg-[#0f172a] border border-yellow-500 rounded-xl p-6 shadow-[0_0_15px_rgba(234,179,8,0.5)]">
          <div className="text-gray-400 text-sm mb-2">Avg Efficiency</div>
          <div className="text-yellow-400 text-2xl font-bold">
            {Math.round(displaySignals.reduce((acc, s) => acc + s.efficiency, 0) / displaySignals.length)}%
          </div>
        </div>
      </div>

      {/* Signal Control Cards Grid */}
      <div>
        <h2 className="text-white text-xl font-semibold mb-4 neon-text-purple">Traffic Signals</h2>
        {isLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="text-purple-400 text-lg">Loading signals...</div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {displaySignals.map(signal => (
              <SignalCard key={signal.id} signal={signal} />
            ))}
          </div>
        )}
      </div>

      {/* Optimize Signal Modal */}
      <Modal
        title={<span className="text-white neon-text-purple">Optimize Signal Timing</span>}
        open={isOptimizeModalVisible}
        onCancel={() => setIsOptimizeModalVisible(false)}
        footer={null}
        width={600}
        className="bg-[#0f172a]"
      >
        <Form
          layout="vertical"
          onFinish={handleOptimizeSubmit}
          initialValues={{
            optimization_objective: 'minimize_delay',
            time_horizon: '1h',
          }}
        >
          <Form.Item label={<span className="text-gray-400">Intersection</span>}>
            <Input 
              value={selectedSignal?.intersection_id} 
              disabled 
              className="bg-[#0f172a] border-purple-500 text-purple-400"
            />
          </Form.Item>

          <Form.Item label={<span className="text-gray-400">Location</span>}>
            <Input 
              value={selectedSignal?.location} 
              disabled 
              className="bg-[#0f172a] border-purple-500 text-purple-400"
            />
          </Form.Item>

          <Form.Item
            name="optimization_objective"
            label={<span className="text-gray-400">Optimization Objective</span>}
            rules={[{ required: true, message: 'Please select optimization objective' }]}
          >
            <Select className="bg-[#0f172a] border-purple-500">
              <Option value="minimize_delay">Minimize Delay</Option>
              <Option value="minimize_stops">Minimize Stops</Option>
              <Option value="maximize_flow">Maximize Flow</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="time_horizon"
            label={<span className="text-gray-400">Time Horizon</span>}
            rules={[{ required: true, message: 'Please select time horizon' }]}
          >
            <Select className="bg-[#0f172a] border-purple-500">
              <Option value="30m">30 minutes</Option>
              <Option value="1h">1 hour</Option>
              <Option value="3h">3 hours</Option>
              <Option value="6h">6 hours</Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={optimizeMutation.isLoading}
                className="bg-gradient-to-r from-purple-500 to-cyan-500 border-purple-500 text-white hover:from-purple-600 hover:to-cyan-600"
              >
                Start Optimization
              </Button>
              <Button onClick={() => setIsOptimizeModalVisible(false)} className="bg-gray-600 border-gray-600 text-white">
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* Control Signal Modal */}
      <Modal
        title={<span className="text-white neon-text-purple">Manual Signal Control</span>}
        open={isControlModalVisible}
        onCancel={() => setIsControlModalVisible(false)}
        footer={null}
        width={500}
        className="bg-[#0f172a]"
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleControlSubmit}
        >
          <Form.Item
            name="intersection_id"
            label={<span className="text-gray-400">Intersection ID</span>}
            rules={[{ required: true, message: 'Please enter intersection ID' }]}
          >
            <Input 
              disabled 
              className="bg-[#0f172a] border-purple-500 text-purple-400"
            />
          </Form.Item>

          <Form.Item
            name="phase_duration"
            label={<span className="text-gray-400">Phase Duration (seconds)</span>}
            rules={[{ required: true, message: 'Please enter phase duration' }]}
          >
            <InputNumber
              style={{ width: '100%' }}
              min={10}
              max={300}
              placeholder="Enter phase duration"
              className="bg-[#0f172a] border-purple-500"
            />
          </Form.Item>

          <Form.Item
            name="force_override"
            label={<span className="text-gray-400">Force Override</span>}
            valuePropName="checked"
          >
            <Switch className="bg-purple-500" />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={controlMutation.isLoading}
                className="bg-gradient-to-r from-purple-500 to-cyan-500 border-purple-500 text-white hover:from-purple-600 hover:to-cyan-600"
              >
                Apply Control
              </Button>
              <Button onClick={() => setIsControlModalVisible(false)} className="bg-gray-600 border-gray-600 text-white">
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default SignalControl;
