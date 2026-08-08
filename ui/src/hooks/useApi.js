import { useState } from 'react';

/**
 * @hook useApi
 * @description Provides the bridge to the Python/Flask backend for high-fidelity physics.
 */
export const useApi = () => {
  const [isSimulating, setIsSimulating] = useState(false);
  const [error, setError] = useState(null);
  const API_BASE = 'http://localhost:5000';

  /**
   * Fetches the RK4 simulation results from the Python backend.
   */
  const fetchSimulation = async (projectName, motorConfig) => {
    setIsSimulating(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/simulate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          projectName,
          grain_length: motorConfig.grain_length,
          mdot_ox_nominal: motorConfig.mdot_ox_nominal,
        }),
      });

      if (!response.ok) throw new Error('Failed to connect to ZEUS API.');

      const data = await response.json();
      setIsSimulating(false);
      return data;
    } catch (err) {
      console.error('API Error:', err);
      setError(err.message);
      setIsSimulating(false);
      return null;
    }
  };

  return { fetchSimulation, isSimulating, error };
};
