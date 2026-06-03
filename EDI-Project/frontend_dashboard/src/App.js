import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Layout/Sidebar';
import Dashboard from './pages/Dashboard';
import TrafficMap from './pages/TrafficMap';
import Predictions from './pages/Predictions';
import Analytics from './pages/Analytics';
import SignalControl from './pages/SignalControl';
import Settings from './pages/Settings';

// Improved Neon Cyber Theme: dark backgrounds (#020617/#0f172a), white text, neon accents on borders and numbers only


function App() {
  return (
    <div className="min-h-screen bg-slate-950">
      <Sidebar />
      <main className="ml-[250px] h-screen overflow-y-auto bg-slate-950">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/traffic-map" element={<TrafficMap />} />
          <Route path="/predictions" element={<Predictions />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/signal-control" element={<SignalControl />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
