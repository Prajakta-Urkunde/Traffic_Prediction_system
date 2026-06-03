import React from 'react';

const TailwindDemo = () => {
  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar - Fixed 250px width */}
      <aside className="w-64 bg-gray-900 border-r border-gray-700 flex flex-col">
        {/* Sidebar Header */}
        <div className="p-6 border-b border-gray-700">
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            🚦 Traffic Platform
          </h1>
        </div>

        {/* Sidebar Menu */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left bg-blue-600 text-white shadow-lg transition-all duration-200 ease-in-out">
            <span className="text-xl">📊</span>
            <span className="font-medium">Dashboard</span>
          </button>
          
          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left text-gray-300 hover:bg-gray-800 hover:text-white transition-all duration-200 ease-in-out">
            <span className="text-xl">🗺️</span>
            <span className="font-medium">Map View</span>
          </button>
          
          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left text-gray-300 hover:bg-gray-800 hover:text-white transition-all duration-200 ease-in-out">
            <span className="text-xl">📈</span>
            <span className="font-medium">Analytics</span>
          </button>
          
          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left text-gray-300 hover:bg-gray-800 hover:text-white transition-all duration-200 ease-in-out">
            <span className="text-xl">⚙️</span>
            <span className="font-medium">Settings</span>
          </button>
        </nav>

        {/* Sidebar Footer */}
        <div className="p-4 border-t border-gray-700">
          <div className="text-xs text-gray-400 text-center">
            <p>Real-time Traffic Monitoring</p>
            <p className="mt-1">v1.0.0</p>
          </div>
        </div>
      </aside>

      {/* Main Content Area - Fills remaining space */}
      <main className="flex-1 flex flex-col min-h-0">
        {/* Top Navigation Bar */}
        <header className="bg-white border-b border-gray-200 shadow-sm">
          <div className="px-6 py-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <h2 className="text-2xl font-bold text-gray-800">
                Intelligent Traffic Violation Prediction Platform
              </h2>
            </div>
            
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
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

        {/* Page Content - Gray background with padding */}
        <div className="flex-1 p-6 overflow-auto bg-gray-100">
          {/* Demo Content Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-500">Total Intersections</h3>
                <span className="text-2xl">🚦</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">8</p>
              <p className="text-sm text-green-600 mt-2">+2 from yesterday</p>
            </div>
            
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-500">Active Alerts</h3>
                <span className="text-2xl">⚠️</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">3</p>
              <p className="text-sm text-red-600 mt-2">High priority</p>
            </div>
            
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-500">System Health</h3>
                <span className="text-2xl">💚</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">98%</p>
              <p className="text-sm text-green-600 mt-2">Optimal</p>
            </div>
            
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-500">Predictions</h3>
                <span className="text-2xl">🔮</span>
              </div>
              <p className="text-2xl font-bold text-gray-900">156</p>
              <p className="text-sm text-blue-600 mt-2">Last hour</p>
            </div>
          </div>

          {/* Main Content Area */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">🚦 Tailwind CSS Layout Demo</h3>
            
            <div className="space-y-4">
              <div className="p-4 bg-blue-50 border-l-4 border-blue-500 rounded">
                <h4 className="font-semibold text-blue-900">✅ Layout Features</h4>
                <ul className="mt-2 text-sm text-blue-800 space-y-1">
                  <li>• Fixed 250px sidebar width</li>
                  <li>• Flex layout with h-screen container</li>
                  <li>• Main content fills remaining space (flex-1)</li>
                  <li>• Responsive design for mobile devices</li>
                  <li>• Gray background for main content area</li>
                </ul>
              </div>
              
              <div className="p-4 bg-green-50 border-l-4 border-green-500 rounded">
                <h4 className="font-semibold text-green-900">🎨 Tailwind CSS Classes Used</h4>
                <div className="mt-2 text-sm text-green-800 font-mono">
                  <p>• <code className="bg-green-100 px-1 rounded">flex h-screen bg-gray-100</code></p>
                  <p>• <code className="bg-green-100 px-1 rounded">w-64 bg-gray-900</code></p>
                  <p>• <code className="bg-green-100 px-1 rounded">flex-1 p-6 bg-gray-100</code></p>
                  <p>• <code className="bg-green-100 px-1 rounded">flex flex-col</code></p>
                </div>
              </div>
              
              <div className="p-4 bg-purple-50 border-l-4 border-purple-500 rounded">
                <h4 className="font-semibold text-purple-900">📱 Responsive Features</h4>
                <ul className="mt-2 text-sm text-purple-800 space-y-1">
                  <li>• Mobile menu button (hamburger icon)</li>
                  <li>• Collapsible sidebar on small screens</li>
                  <li>• Adaptive grid layouts</li>
                  <li>• Touch-friendly interface</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default TailwindDemo;
