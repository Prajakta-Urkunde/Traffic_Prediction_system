import React, { useState } from 'react';
import {
  Menu as MenuIcon,
  Dashboard as DashboardIcon,
  Map as MapIcon,
  Analytics as AnalyticsIcon,
  Settings as SettingsIcon,
  Traffic as TrafficIcon,
  X as CloseIcon,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';

const menuItems = [
  { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard' },
  { text: 'Map View', icon: <MapIcon />, path: '/map' },
  { text: 'Analytics', icon: <AnalyticsIcon />, path: '/analytics' },
  { text: 'Settings', icon: <SettingsIcon />, path: '/settings' },
  { text: 'Tailwind Demo', icon: <TrafficIcon />, path: '/demo' },
];

function Sidebar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const handleMenuItemClick = (path) => {
    navigate(path);
    setMobileMenuOpen(false);
  };

  return (
    <>
      {/* Mobile Menu Button */}
      <div className="lg:hidden fixed top-4 left-4 z-50">
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="p-2 rounded-lg bg-[#0f172a] border border-[#0891b2] text-[#22d3ee] hover:bg-[#0891b2]/20 hover:shadow-[0_0_10px_rgba(8,145,178,0.5)] transition-all"
        >
          {mobileMenuOpen ? <CloseIcon /> : <MenuIcon />}
        </button>
      </div>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/80 backdrop-blur-sm z-40"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar - Flex child */}
      <aside
        className={`
          ${mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'}
          absolute lg:relative lg:translate-x-0 lg:flex lg:flex-col
          w-[250px] h-screen lg:h-auto bg-[#0f172a]/90 backdrop-blur-md border-r border-[#0891b2]
          transform transition-transform duration-300 ease-in-out
          flex-shrink-0 z-40 shadow-[4px_0_24px_rgba(8,145,178,0.2)]
        `}
      >
        {/* Sidebar Header */}
        <div className="p-6 border-b border-[#0891b2]/50">
          <h1 className="text-xl font-bold text-white flex items-center gap-2 neon-text">
            🚦 Traffic Platform
          </h1>
        </div>

        {/* Sidebar Menu */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {menuItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <button
                key={item.text}
                onClick={() => handleMenuItemClick(item.path)}
                className={`
                  w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left
                  transition-all duration-300 ease-in-out border border-transparent
                  ${isActive
                    ? 'bg-gradient-to-r from-[#0891b2] to-[#8b5cf6] text-white shadow-[0_0_15px_rgba(8,145,178,0.5)] border-[#0891b2]'
                    : 'text-gray-300 hover:bg-[#0891b2]/20 hover:text-[#22d3ee] hover:border-[#0891b2]/50 hover:shadow-[0_0_10px_rgba(8,145,178,0.2)]'
                  }
                `}
              >
                <span className={`text-xl ${isActive ? 'text-white' : 'text-[#22d3ee]'}`}>
                  {item.icon}
                </span>
                <span className="font-medium">{item.text}</span>
              </button>
            );
          })}
        </nav>

        {/* Sidebar Footer */}
        <div className="p-4 border-t border-[#0891b2]/50">
          <div className="text-xs text-[#22d3ee] text-center">
            <p className="neon-text">Real-time Traffic Monitoring</p>
            <p className="mt-1 opacity-70">v1.0.0</p>
          </div>
        </div>
      </aside>
    </>
  );
}

export default Sidebar;
