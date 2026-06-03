import React from 'react';
import { Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  EnvironmentOutlined,
  ExperimentOutlined,
  BarChartOutlined,
  ControlOutlined,
  SettingOutlined,
} from '@ant-design/icons';

const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/dashboard',
      icon: <DashboardOutlined />,
      label: 'Dashboard',
    },
    {
      key: '/traffic-map',
      icon: <EnvironmentOutlined />,
      label: 'Traffic Map',
    },
    {
      key: '/predictions',
      icon: <ExperimentOutlined />,
      label: 'Predictions',
    },
    {
      key: '/analytics',
      icon: <BarChartOutlined />,
      label: 'Analytics',
    },
    {
      key: '/signal-control',
      icon: <ControlOutlined />,
      label: 'Signal Control',
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: 'Settings',
    },
  ];

  const handleMenuClick = ({ key }) => {
    navigate(key);
  };

  return (
    <div className="fixed top-0 left-0 w-[250px] h-screen bg-gradient-to-b from-slate-900 to-slate-950 border-r border-cyan-500 shadow-[0_0_20px_rgba(8,145,178,0.2),0_0_40px_rgba(139,92,246,0.1)] text-white z-50">

      <div
        style={{
          height: 64,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'white',
          fontSize: '16px',
          fontWeight: 'bold',
          borderBottom: '1px solid #0891b2',
          textShadow: '0 0 8px rgba(8, 145, 178, 0.6)',
          background: 'linear-gradient(135deg, #0f172a 0%, #020617 100%)',
        }}
      >
        Traffic AI Platform
      </div>
      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[location.pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        style={{
          background: 'transparent',
          border: 'none',
        }}
        className="neon-sidebar-menu"
      />
    </div>
  );
};

export default Sidebar;
