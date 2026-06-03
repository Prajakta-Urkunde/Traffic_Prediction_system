import React, { useState } from 'react';
import { Form, Input, Select, Switch, Button, Space, Upload, message } from 'antd';
import { SaveOutlined, UploadOutlined, ReloadOutlined } from '@ant-design/icons';

const { Option } = Select;

const Settings = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values) => {
    setLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success('Settings saved successfully');
    } catch (error) {
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    form.resetFields();
    message.info('Settings reset to default');
  };

  const uploadProps = {
    name: 'file',
    action: '/api/upload',
    onChange(info) {
      if (info.file.status === 'done') {
        message.success(`${info.file.name} file uploaded successfully`);
      } else if (info.file.status === 'error') {
        message.error(`${info.file.name} file upload failed.`);
      }
    },
  };

  return (
    <div className="w-full p-6 space-y-6">
      <h2 className="text-white text-xl font-semibold mb-4">
        System Settings
      </h2>
      
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSave}
        initialValues={{
          city: 'New York',
          prediction_threshold: 0.7,
          auto_optimization: true,
          real_time_updates: true,
          alert_notifications: true,
          data_retention_days: 30,
          model_update_frequency: 'weekly',
          map_provider: 'openstreetmap',
          theme: 'light',
        }}
      >
        {/* Grid Layout for Settings Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 gap-6">
          {/* General Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              General Settings
            </h2>
            
            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Default City</label>
                <Form.Item name="city" rules={[{ required: true, message: 'Please select a city' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="city"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please select a city' }]}
                    >
                      <Option value="New York">New York</Option>
                      <Option value="Los Angeles">Los Angeles</Option>
                      <Option value="Chicago">Chicago</Option>
                      <Option value="Houston">Houston</Option>
                    </Select>
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Prediction Threshold</label>
                <Form.Item name="prediction_threshold" rules={[{ required: true, message: 'Please enter prediction threshold' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="prediction_threshold"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please enter prediction threshold' }]}
                    >
                      <Option value={0.5}>50% - Low Sensitivity</Option>
                      <Option value={0.7}>70% - Medium Sensitivity</Option>
                      <Option value={0.9}>90% - High Sensitivity</Option>
                    </Select>
                  </div>
                </Form.Item>
                <div className="text-gray-500 text-xs mt-1">Minimum probability to trigger alerts</div>
              </div>
            </div>
          </div>

          {/* AI/ML Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              AI/ML Settings
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Automatic Signal Optimization</label>
                <Switch
                  name="auto_optimization"
                  className="bg-cyan-500"
                  checkedChildren="ON"
                  unCheckedChildren="OFF"
                />
                <div className="text-gray-500 text-xs mt-1">Enable AI-powered signal optimization</div>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Model Update Frequency</label>
                <Form.Item name="model_update_frequency" rules={[{ required: true, message: 'Please select update frequency' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="model_update_frequency"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please select update frequency' }]}
                    >
                      <Option value="daily">Daily</Option>
                      <Option value="weekly">Weekly</Option>
                      <Option value="monthly">Monthly</Option>
                    </Select>
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Training Data Retention (days)</label>
                <Form.Item name="training_data_retention" rules={[{ required: true, message: 'Please enter retention period' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input
                      name="training_data_retention"
                      type="number"
                      min={7}
                      max={365}
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please enter retention period' }]}
                    />
                  </div>
                </Form.Item>
              </div>
            </div>
          </div>

          {/* Data Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              Data Settings
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Real-time Updates</label>
                <Switch
                  name="real_time_updates"
                  className="bg-cyan-500"
                  checkedChildren="ON"
                  unCheckedChildren="OFF"
                />
                <div className="text-gray-500 text-xs mt-1">Enable real-time traffic data updates</div>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Data Retention Period (days)</label>
                <Form.Item name="data_retention_days" rules={[{ required: true, message: 'Please enter retention period' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input
                      name="data_retention_days"
                      type="number"
                      min={1}
                      max={365}
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please enter retention period' }]}
                    />
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Backup Frequency</label>
                <Form.Item name="backup_frequency" rules={[{ required: true, message: 'Please select backup frequency' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="backup_frequency"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please select backup frequency' }]}
                    >
                      <Option value="hourly">Hourly</Option>
                      <Option value="daily">Daily</Option>
                      <Option value="weekly">Weekly</Option>
                    </Select>
                  </div>
                </Form.Item>
              </div>
            </div>
          </div>

          {/* Notification Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              Notification Settings
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Alert Notifications</label>
                <Switch
                  name="alert_notifications"
                  className="bg-cyan-500"
                  checkedChildren="ON"
                  unCheckedChildren="OFF"
                />
                <div className="text-gray-500 text-xs mt-1">Enable email/SMS alerts for critical events</div>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Notification Email</label>
                <Form.Item name="notification_email" rules={[{ type: 'email', message: 'Please enter a valid email' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input
                      name="notification_email"
                      placeholder="admin@example.com"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ type: 'email', message: 'Please enter a valid email' }]}
                    />
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Alert Types</label>
                <Form.Item name="alert_types" noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="alert_types"
                      mode="multiple"
                      placeholder="Select alert types"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                    >
                      <Option value="high_violation_risk">High Violation Risk</Option>
                      <Option value="traffic_congestion">Traffic Congestion</Option>
                      <Option value="signal_malfunction">Signal Malfunction</Option>
                      <Option value="system_error">System Error</Option>
                    </Select>
                  </div>
                </Form.Item>
              </div>
            </div>
          </div>

          {/* Map Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              Map Settings
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Map Provider</label>
                <Form.Item name="map_provider" rules={[{ required: true, message: 'Please select map provider' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Select
                      name="map_provider"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please select map provider' }]}
                    >
                      <Option value="openstreetmap">OpenStreetMap (Free)</Option>
                      <Option value="mapbox">MapBox</Option>
                      <Option value="google">Google Maps</Option>
                    </Select>
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Map API Key</label>
                <Form.Item name="map_api_key" noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input.Password
                      name="map_api_key"
                      placeholder="Enter your API key"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                    />
                  </div>
                </Form.Item>
                <div className="text-gray-500 text-xs mt-1">Required for MapBox and Google Maps</div>
              </div>
            </div>
          </div>

          {/* API Settings Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              API Settings
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">API Rate Limit (requests/minute)</label>
                <Form.Item name="api_rate_limit" rules={[{ required: true, message: 'Please enter rate limit' }]} noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input
                      name="api_rate_limit"
                      type="number"
                      min={10}
                      max={1000}
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                      rules={[{ required: true, message: 'Please enter rate limit' }]}
                    />
                  </div>
                </Form.Item>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Webhook URL</label>
                <Form.Item name="webhook_url" noStyle>
                  <div className="border border-purple-500 rounded-lg px-3 py-2 bg-[#020617] focus-within:border-cyan-400">
                    <Input
                      name="webhook_url"
                      placeholder="https://your-webhook-url.com/endpoint"
                      className="w-full bg-transparent text-white border-none outline-none focus:ring-0"
                    />
                  </div>
                </Form.Item>
                <div className="text-gray-500 text-xs mt-1">URL for receiving real-time notifications</div>
              </div>
            </div>
          </div>

          {/* Data Import/Export Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              Data Import/Export
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Import Training Data</label>
                <Upload {...uploadProps}>
                  <Button
                    icon={<UploadOutlined />}
                    className="bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]"
                  >
                    Select File
                  </Button>
                </Upload>
              </div>

              <div>
                <label className="text-gray-400 text-sm block mb-2">Export Configuration</label>
                <Space direction="vertical" className="w-full">
                  <Button className="w-full bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]">Export Settings</Button>
                  <Button className="w-full bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]">Export Data</Button>
                  <Button className="w-full bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]">Export Reports</Button>
                </Space>
              </div>
            </div>
          </div>

          {/* System Actions Card */}
          <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
            <h2 className="text-white text-xl font-semibold mb-4">
              System Actions
            </h2>

            <div className="space-y-4">
              <div>
                <label className="text-gray-400 text-sm block mb-2">Model Management</label>
                <Space direction="vertical" className="w-full">
                  <Button className="w-full bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]">Retrain Models</Button>
                  <Button className="w-full bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]">Clear Cache</Button>
                  <Button className="w-full bg-red-500 text-white rounded-lg px-4 py-2 shadow-[0_0_10px_rgba(239,68,68,0.5)]">Reset to Defaults</Button>
                </Space>
              </div>
            </div>
          </div>
        </div>

        {/* Form Actions */}
        <div className="bg-[#0f172a] border border-cyan-500 rounded-xl p-6 shadow-[0_0_15px_rgba(0,255,255,0.4)]">
          <Form.Item>
            <Space size="large">
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                icon={<SaveOutlined />}
                className="bg-cyan-500 text-black rounded-lg px-4 py-2 shadow-[0_0_10px_cyan]"
              >
                Save Settings
              </Button>
              <Button
                onClick={handleReset}
                icon={<ReloadOutlined />}
                className="bg-gray-600 text-white rounded-lg px-4 py-2"
              >
                Reset to Default
              </Button>
            </Space>
          </Form.Item>
        </div>
      </Form>
    </div>
  );
};

export default Settings;
