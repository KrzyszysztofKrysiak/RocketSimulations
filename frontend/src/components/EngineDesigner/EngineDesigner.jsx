import { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Save, Play, RefreshCw, AlertTriangle, CheckCircle } from 'lucide-react';
import useStore from '../../store/useStore';
import api from '../../utils/api';

const InputField = ({ label, value, onChange, unit }) => (
  <div className="flex flex-col mb-3">
    <label className="text-xs font-ui text-text-muted mb-1 uppercase tracking-wider">{label}</label>
    <div className="relative">
      <input
        type="number"
        value={value}
        onChange={onChange}
        step="any"
        className="w-full bg-bg-surface border border-border rounded-md py-2 pl-3 pr-8 text-text-primary font-data focus:outline-none focus:border-accent-sky transition-colors"
      />
      {unit && <span className="absolute right-3 top-2.5 text-xs text-text-muted font-ui">{unit}</span>}
    </div>
  </div>
);

const EngineDesigner = () => {
  const { currentProfile, setCurrentProfile, simulationResult, setSimulationResult, isSimulating, setIsSimulating } = useStore();
  const [activeTab, setActiveTab] = useState('performance');
  
  // Local state for the form so we can edit before saving
  const [formData, setFormData] = useState(null);

  useEffect(() => {
    // Initial load
    const loadData = async () => {
      try {
        if (!currentProfile) {
          const res = await api.get('/projects/orzel7');
          setCurrentProfile(res.data);
          setFormData(res.data);
        } else {
          setFormData(currentProfile);
        }
      } catch (e) {
        console.error("Failed to load profile", e);
      }
    };
    loadData();
  }, [currentProfile, setCurrentProfile]);

  const runSimulation = async () => {
    if (!formData) return;
    setIsSimulating(true);
    try {
      const res = await api.post('/engine/simulate', formData);
      setSimulationResult(res.data);
      setCurrentProfile(formData);
    } catch (e) {
      console.error("Simulation failed", e);
    } finally {
      setIsSimulating(false);
    }
  };

  if (!formData) {
    return <div className="p-8 text-text-muted">Loading profile...</div>;
  }

  // Helper to handle nested state updates safely
  const handleChange = (section, field, value) => {
    setFormData(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: parseFloat(value) || 0
      }
    }));
  };

  const validation = simulationResult?.validation;

  return (
    <div className="flex h-full gap-6">
      {/* LEFT: Parameters Panel */}
      <div className="w-80 flex-shrink-0 flex flex-col gap-4">
        <div className="bg-bg-surface/80 backdrop-blur-md border border-border rounded-xl shadow-lg p-5 flex flex-col h-full overflow-y-auto custom-scrollbar">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-display font-bold">PARAMETERS</h2>
            <div className="flex gap-2">
              <button onClick={runSimulation} className="p-2 bg-accent-fire/20 hover:bg-accent-fire/40 text-accent-fire rounded-md transition-colors" title="Run Simulation">
                {isSimulating ? <RefreshCw size={18} className="animate-spin" /> : <Play size={18} />}
              </button>
              <button className="p-2 bg-bg-elevated hover:bg-bg-surface text-text-primary rounded-md transition-colors border border-border" title="Save Profile">
                <Save size={18} />
              </button>
            </div>
          </div>

          <div className="space-y-6">
            <div>
              <h3 className="text-sm font-ui text-accent-sky border-b border-border pb-1 mb-3">GEOMETRY (NOZZLE)</h3>
              <InputField label="Throat Diameter" value={formData.nozzle.throat_diameter_mm} onChange={(e) => handleChange('nozzle', 'throat_diameter_mm', e.target.value)} unit="mm" />
              <InputField label="Exit Diameter" value={formData.nozzle.exit_diameter_mm} onChange={(e) => handleChange('nozzle', 'exit_diameter_mm', e.target.value)} unit="mm" />
            </div>

            <div>
              <h3 className="text-sm font-ui text-accent-sky border-b border-border pb-1 mb-3">TANK & FEED</h3>
              <InputField label="Tank Volume" value={formData.tank.volume_L} onChange={(e) => handleChange('tank', 'volume_L', e.target.value)} unit="L" />
              <InputField label="Initial Pressure" value={formData.propulsion.initial_pressure_bar} onChange={(e) => handleChange('propulsion', 'initial_pressure_bar', e.target.value)} unit="bar" />
              <InputField label="Initial N2O Mass" value={formData.tank.oxidizer_mass_kg} onChange={(e) => handleChange('tank', 'oxidizer_mass_kg', e.target.value)} unit="kg" />
            </div>

            <div>
              <h3 className="text-sm font-ui text-accent-sky border-b border-border pb-1 mb-3">GRAIN</h3>
              <InputField label="Grain Length" value={formData.grain.length_mm} onChange={(e) => handleChange('grain', 'length_mm', e.target.value)} unit="mm" />
              <InputField label="Port Diameter" value={formData.grain.initial_port_diameter_mm} onChange={(e) => handleChange('grain', 'initial_port_diameter_mm', e.target.value)} unit="mm" />
            </div>
          </div>
        </div>
      </div>

      {/* RIGHT: Charts & Results */}
      <div className="flex-1 flex flex-col gap-6 overflow-hidden">
        {/* Validation Banner */}
        {validation && (
          <div className={`p-4 rounded-lg flex items-start gap-3 border ${validation.passed ? 'bg-status-success/10 border-status-success/30 text-status-success' : 'bg-status-danger/10 border-status-danger/30 text-status-danger'}`}>
            {validation.passed ? <CheckCircle size={24} className="mt-0.5" /> : <AlertTriangle size={24} className="mt-0.5" />}
            <div>
              <h4 className="font-bold font-ui">{validation.passed ? 'SIMULATION PASSED' : 'VALIDATION FAILED'}</h4>
              {!validation.passed && validation.errors.map((err, i) => <p key={i} className="text-sm mt-1">{err}</p>)}
              {validation.passed && <p className="text-sm mt-1">Structural SF: {validation.structural?.safety_factor?.toFixed(2)} | Thermal: {validation.thermal?.wall_safe ? 'Safe' : 'Unsafe'}</p>}
            </div>
          </div>
        )}

        <div className="bg-bg-surface/80 backdrop-blur-md border border-border rounded-xl shadow-lg p-5 flex-1 flex flex-col">
          <div className="flex gap-4 mb-6 border-b border-border">
            <button className={`pb-3 font-ui font-bold text-sm tracking-wide ${activeTab === 'performance' ? 'text-accent-fire border-b-2 border-accent-fire' : 'text-text-muted hover:text-text-primary'}`} onClick={() => setActiveTab('performance')}>PERFORMANCE</button>
            <button className={`pb-3 font-ui font-bold text-sm tracking-wide ${activeTab === 'thermo' ? 'text-accent-fire border-b-2 border-accent-fire' : 'text-text-muted hover:text-text-primary'}`} onClick={() => setActiveTab('thermo')}>THERMODYNAMICS</button>
          </div>

          <div className="flex-1 min-h-[400px]">
            {simulationResult ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={simulationResult.curve} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" vertical={false} />
                  <XAxis dataKey="t" stroke="#6B7280" tickFormatter={(t) => t.toFixed(1) + 's'} />
                  
                  {activeTab === 'performance' ? (
                    <>
                      <YAxis yAxisId="left" stroke="#F97316" domain={[0, 'auto']} />
                      <YAxis yAxisId="right" orientation="right" stroke="#3B82F6" domain={[0, 'auto']} />
                      <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#1F2937', color: '#F9FAFB' }} itemStyle={{ fontFamily: 'JetBrains Mono' }} />
                      <Legend />
                      <Line yAxisId="left" type="monotone" dataKey="F" name="Thrust (N)" stroke="#F97316" strokeWidth={2} dot={false} activeDot={{ r: 6 }} />
                      <Line yAxisId="right" type="monotone" dataKey="Pc" name="Chamber Press. (bar)" stroke="#3B82F6" strokeWidth={2} dot={false} />
                    </>
                  ) : (
                    <>
                      <YAxis yAxisId="left" stroke="#8B5CF6" domain={[0, 'auto']} />
                      <YAxis yAxisId="right" orientation="right" stroke="#EAB308" domain={[0, 'auto']} />
                      <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#1F2937', color: '#F9FAFB' }} itemStyle={{ fontFamily: 'JetBrains Mono' }} />
                      <Legend />
                      <Line yAxisId="left" type="monotone" dataKey="OF" name="O/F Ratio" stroke="#8B5CF6" strokeWidth={2} dot={false} />
                      <Line yAxisId="right" type="monotone" dataKey="tank_temp" name="Tank Temp (K)" stroke="#EAB308" strokeWidth={2} dot={false} />
                      <Line yAxisId="right" type="monotone" dataKey="tank_pc" name="Tank Press (bar)" stroke="#22C55E" strokeWidth={2} dot={false} />
                    </>
                  )}
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center flex-col text-text-muted">
                <Play size={48} className="mb-4 opacity-20" />
                <p className="font-ui">Run simulation to visualize telemetry</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default EngineDesigner;
