import { useState, useEffect, useRef } from 'react';
import './App.css';

// Config & Utils
import { PROJECT_CONFIGS } from './config/projects';
import { calculateCG, getCPPercent, getAirProperties } from './utils/physics';

// Hooks
import { useAudio } from './hooks/useAudio';
import { useSimulation } from './hooks/useSimulation';
import { useApi } from './hooks/useApi';

// Components
import Header from './components/Layout/Header';
import Sidebar from './components/Layout/Sidebar';
import RocketAssembly from './components/Designer/RocketAssembly';
import Inspector from './components/Designer/Inspector';
import TelemetryHud from './components/Simulation/TelemetryHud';
import LogConsole from './components/Simulation/LogConsole';

function App() {
  const [activeTab, setActiveTab] = useState('DESIGN');
  const [activeProject, setActiveProject] = useState('ORZEŁ 7');
  const currentProjectData = PROJECT_CONFIGS[activeProject];

  // ── HOOKS ──
  const { playUISound, playTone } = useAudio();
  const { fetchSimulation, isSimulating, error: apiError } = useApi();
  const [missionTime, setMissionTime] = useState(0);
  const [engineState, setEngineState] = useState('STANDBY');
  const [logs, setLogs] = useState([{ time: 0, msg: 'SYSTEM READY', type: 'info' }]);
  const [isCountingDown, setIsCountingDown] = useState(false);
  const [cdTimer, setCdTimer] = useState(null);
  
  const addLog = (msg, type = 'info') => setLogs(prev => [...prev, { time: missionTime, msg, type }]);
  const playVoice = (file) => {
    try { const audio = new Audio(`/audio/${file}.mp3`); audio.play(); } catch(e) {}
  };

  // ── DESIGNER STATE ──
  const [rocketStack, setRocketStack] = useState(() => {
    const saved = localStorage.getItem(`zorza_stack_${activeProject}`);
    return saved ? JSON.parse(saved) : (PROJECT_CONFIGS[activeProject]?.defaultStack || []);
  });
  const [selectedPartId, setSelectedPartId] = useState(null);
  const [draggedType, setDraggedType] = useState(null);
  const [draggedIndex, setDraggedIndex] = useState(null);
  const [dragOverIndex, setDragOverIndex] = useState(null);

  useEffect(() => {
    const saved = localStorage.getItem(`zorza_stack_${activeProject}`);
    setRocketStack(saved ? JSON.parse(saved) : (PROJECT_CONFIGS[activeProject]?.defaultStack || []));
    setSelectedPartId(null);
  }, [activeProject]);

  useEffect(() => {
    localStorage.setItem(`zorza_stack_${activeProject}`, JSON.stringify(rocketStack));
  }, [rocketStack, activeProject]);

  // ── PHYSICS CALCULATIONS ──
  const totalLength = rocketStack.reduce((sum, p) => sum + p.length, 0);
  const wetMass = rocketStack.reduce((sum, p) => sum + p.mass, 0);
  const dryMass = wetMass - rocketStack.reduce((sum, p) => sum + (p.fuelMass || 0), 0);
  const refDiam = currentProjectData?.diameter || 0.1;
  const wetCG = calculateCG(rocketStack, false);
  const dryCG = calculateCG(rocketStack, true);
  const cpPercent = getCPPercent(rocketStack, totalLength);
  const cpPos = (cpPercent / 100) * totalLength;
  const stabFull = (cpPos - wetCG) / refDiam;
  const stabEmpty = (cpPos - dryCG) / refDiam;

  const getStatus = (cal) => {
    if (cal >= 1.5 && cal <= 2.5) return { status: 'STABLE', color: 'var(--accent-green)' };
    if (cal >= 1.0) return { status: 'WARNING', color: 'var(--accent-orange)' };
    return { status: 'CRITICAL', color: 'var(--accent-red)' };
  };

  // ── SIMULATION HOOK ──
  const { telemetry, setTelemetry, history } = useSimulation(
    engineState, setEngineState, wetMass, dryMass, rocketStack, missionTime, setMissionTime, addLog, playVoice
  );

  // ── HANDLERS ──
  const handleReset = () => {
    localStorage.removeItem(`zorza_stack_${activeProject}`);
    setRocketStack(PROJECT_CONFIGS[activeProject]?.defaultStack || []);
    addLog(`PROJECT ${activeProject} RESET TO OPTIMIZED DEFAULTS`, 'warn');
    playUISound('success');
  };

  const handleIgnition = async () => {
    if(engineState !== 'STANDBY') { setEngineState('STANDBY'); return; }
    
    // FETCH HIGH-FIDELITY RK4 DATA FROM PYTHON BEFORE STARTING
    const motorConfig = {
       grain_length: rocketStack.find(p => p.type === 'engine')?.length || 0.20,
       mdot_ox_nominal: currentProjectData.mdot_ox || 0.441 
    };
    
    addLog('REQUESTING HIGH-FIDELITY RK4 PHYSIC DATA...', 'info');
    const realData = await fetchSimulation(activeProject, motorConfig);
    
    if (realData) {
       addLog('RK4 DATA RECEIVED. READY FOR LAUNCH.', 'success');
       playUISound('success');
    } else {
       addLog('API ERROR: USING LOCAL FALLBACK.', 'error');
       playUISound('error');
    }

    setIsCountingDown(true);
    for (let i = 10; i > 0; i--) {
      setCdTimer(i);
      playTone(800, 0.1);
      await new Promise(r => setTimeout(r, 1000));
    }
    setCdTimer(0);
    setIsCountingDown(false);
    setTelemetry({ ...telemetry, massTotal: wetMass, altitude: 0, velocity: 0 });
    setEngineState('BURNING');
    playVoice('ignition');
  };

  return (
    <div className="dashboard-container">
      <Header currentProject={currentProjectData} setProject={setActiveProject} />
      
      <Sidebar 
        activeTab={activeTab} setActiveTab={setActiveTab} 
        currentProjectData={currentProjectData} 
        wetMass={wetMass} totalLength={totalLength}
        setDraggedType={setDraggedType}
        engineState={engineState} handleIgnition={handleIgnition}
        handleReset={handleReset}
        isCountingDown={isCountingDown} cdTimer={cdTimer}
      />

      <main className="main-view">
        {activeTab === 'DESIGN' && (
          <div className="builder-layout">
            <RocketAssembly 
               rocketStack={rocketStack} selectedPartId={selectedPartId} setSelectedPartId={setSelectedPartId}
               draggedIndex={draggedIndex} dragOverIndex={dragOverIndex} draggedType={draggedType}
               stabilityFull={stabFull} stabilityEmpty={stabEmpty}
               wetCgPercent={(wetCG/totalLength)*100} dryCgPercent={(dryCG/totalLength)*100}
               cpPercent={cpPercent} totalLength={totalLength} referenceDiameter={refDiam}
               wetStatus={getStatus(stabFull)} dryStatus={getStatus(stabEmpty)}
               cpPosition={cpPos} wetCG={wetCG} dryCG={dryCG}
               handleDragStart={(e, i) => setDraggedIndex(i)}
               handleDragEnter={(e, i) => setDragOverIndex(i)}
               handleDragEnd={() => {
                  const newStack = [...rocketStack];
                  const item = newStack.splice(draggedIndex, 1)[0];
                  newStack.splice(dragOverIndex, 0, item);
                  setRocketStack(newStack);
                  setDraggedIndex(null); setDragOverIndex(null);
               }}
               handleDropFromLib={() => {
                  const p = { id: Math.random().toString(), type: draggedType, name: `New ${draggedType}`, mass: 1, length: 0.4 };
                  setRocketStack([...rocketStack, p]);
                  setDraggedType(null);
               }}
            />
            <Inspector 
              selectedPart={rocketStack.find(p => p.id === selectedPartId)}
              updatePart={(f, v) => setRocketStack(rocketStack.map(p => p.id === selectedPartId ? {...p, [f]: v} : p))}
              removePart={(id) => setRocketStack(rocketStack.filter(p => p.id !== id))}
            />
          </div>
        )}
        
        {activeTab === 'SIMULATION' && (
          <div className="panel" style={{flexGrow: 1, display: 'flex', flexDirection: 'column'}}>
             <div className="panel-title">VEHICLE TELEMETRY & SYSTEM LOG</div>
             
             <TelemetryHud telemetry={telemetry} />

             <LogConsole logs={logs} />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
