import React, { createContext, useState, useEffect, useContext } from 'react';
import { startSimulation as apiStartSimulation, stopSimulation as apiStopSimulation, getLiveSimulationData } from '../services/api';

const SimulationContext = createContext();

export const useSimulation = () => useContext(SimulationContext);

export const SimulationProvider = ({ children }) => {
  const [mode, setMode] = useState('dataset'); // 'dataset' or 'simulation'
  const [simulationRunning, setSimulationRunning] = useState(false);
  const [liveData, setLiveData] = useState(null);
  const [simulationError, setSimulationError] = useState(null);

  // Poll live simulation data globally
  useEffect(() => {
    let interval;
    if (mode === 'simulation' && simulationRunning) {
      interval = setInterval(async () => {
        try {
          const data = await getLiveSimulationData();
          setLiveData(data);
          setSimulationError(null);
        } catch (err) {
          setSimulationError('Failed to fetch live simulation data');
          console.error(err);
        }
      }, 2000); // Poll every 2 seconds
    }
    return () => clearInterval(interval);
  }, [mode, simulationRunning]);

  const handleStartSimulation = async () => {
    try {
      const result = await apiStartSimulation();
      if (result.status === 'success') {
        setSimulationRunning(true);
        setSimulationError(null);
      } else {
        setSimulationError(result.message || 'Failed to start simulation');
      }
    } catch (err) {
      setSimulationError('Failed to start simulation');
      console.error(err);
    }
  };

  const handleStopSimulation = async () => {
    try {
      const result = await apiStopSimulation();
      if (result.status === 'success') {
        setSimulationRunning(false);
        setLiveData(null);
        setSimulationError(null);
      } else {
        setSimulationError(result.message || 'Failed to stop simulation');
      }
    } catch (err) {
      setSimulationError('Failed to stop simulation');
      console.error(err);
    }
  };

  const handleModeChange = (newMode) => {
    if (newMode === 'dataset' && simulationRunning) {
      handleStopSimulation();
    }
    setMode(newMode);
  };

  return (
    <SimulationContext.Provider
      value={{
        mode,
        simulationRunning,
        liveData,
        simulationError,
        setSimulationError,
        handleStartSimulation,
        handleStopSimulation,
        handleModeChange
      }}
    >
      {children}
    </SimulationContext.Provider>
  );
};
