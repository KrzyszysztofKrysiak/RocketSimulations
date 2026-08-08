import { create } from 'zustand';

const useStore = create((set) => ({
  currentProfile: null,
  simulationResult: null,
  isSimulating: false,

  setCurrentProfile: (profile) => set({ currentProfile: profile }),
  setSimulationResult: (result) => set({ simulationResult: result }),
  setIsSimulating: (status) => set({ isSimulating: status }),
}));

export default useStore;
