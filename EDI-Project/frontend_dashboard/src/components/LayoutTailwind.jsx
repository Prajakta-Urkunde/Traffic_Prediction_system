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

function LayoutTailwind({ children }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const handleMenuItemClick = (path) => {
    navigate(path);
    setMobileMenuOpen(false);
  };

  return (
    <div className="flex min-h-screen bg-gray-50">
      {/* Mobile Menu Button */}
      <div className="lg:hidden fixed top-4 left-4 z-50">
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="p-2 rounded-lg bg-gray-800 text-white hover:bg-gray-700 transition-colors"
        >
          {mobileMenuOpen ? <CloseIcon /> : <MenuIcon />}
        </button>
      </div>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black bg-opacity-50 z-40"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar - Pure flex layout, no absolute positioning */}
      <aside
        className={`
          ${mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'}
          lg:translate-x-0 lg:relative fixed lg:block inset-y-0 left-0 z-50
          w-[250px] bg-gray-900 border-r border-gray-700
          transform transition-transform duration-300 ease-in-out
          flex flex-col flex-shrink-0
        `}
      >
        {/* Sidebar Header */}
        <div className="p-6 border-b border-gray-700">
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            🚦 Traffic Platform
          </h1>
        </div>

        {/* Sidebar Menu */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {menuItems.map((item) => (
            <button
              key={item.text}
              onClick={() => handleMenuItemClick(item.path)}
              className={`
                w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left
                transition-all duration-200 ease-in-out
                ${location.pathname === item.path
                  ? 'bg-blue-600 text-white shadow-lg'
                  : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                }
              `}
            >
              <span className="text-xl">{item.icon}</span>
              <span className="font-medium">{item.text}</span>
            </button>
          ))}
        </nav>

        {/* Sidebar Footer */}
        <div className="p-4 border-t border-gray-700">
          <div className="text-xs text-gray-400 text-center">
            <p>Real-time Traffic Monitoring</p>
            <p className="mt-1">v1.0.0</p>
          </div>
        </div>
      </aside>

      {/* Main Content Area - pure flex layout */}
      <main className="flex-1 flex flex-col min-h-0">
        {/* Top Navigation Bar */}
        <header className="bg-white border-b border-gray-200 shadow-sm sticky top-0 z-30">
          <div className="px-6 py-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="hidden lg:block">
                <h2 className="text-2xl font-bold text-gray-800">
                  Intelligent Traffic Violation Prediction Platform
                </h2>
              </div>
              <div className="lg:hidden">
                <TrafficIcon className="text-blue-600 text-3xl" />
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <div className="hidden sm:flex items-center gap-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-gray-600">System Online</span>
              </div>
              
              <div className="flex items-center gap-2">
                <div className="text-sm text-gray-500">
                  {new Date().toLocaleString()}
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Page Content - proper spacing and no overlap */}
        <div className="flex-1 p-4 lg:p-6 overflow-auto bg-gray-50">
          {/* Content wrapper to ensure proper spacing */}
          <div className="max-w-full">
            {children}
          </div>
        </div>
      </main>
    </div>
  );
}

export default LayoutTailwind;
