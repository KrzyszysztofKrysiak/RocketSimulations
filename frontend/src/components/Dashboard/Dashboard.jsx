import { useState, useEffect } from 'react';
import api from '../../utils/api';
import { Activity, Zap, Clock, Gauge, ArrowRight } from 'lucide-react';

const KPICard = ({ title, value, unit, icon: Icon, trend }) => (
  <div className="bg-bg-surface/80 backdrop-blur-md border border-border rounded-xl shadow-lg p-6 relative overflow-hidden group hover:border-accent-plasma/50 transition-colors">
    <div className="absolute -right-6 -top-6 w-24 h-24 bg-accent-plasma/10 rounded-full blur-2xl group-hover:bg-accent-plasma/20 transition-all"></div>
    <div className="flex justify-between items-start mb-4 relative z-10">
      <h3 className="text-sm font-ui text-text-muted uppercase tracking-wider">{title}</h3>
      <Icon className="text-accent-plasma" size={20} />
    </div>
    <div className="flex items-end space-x-2 relative z-10">
      <span className="text-4xl font-data font-bold text-text-primary tracking-tight">{value}</span>
      <span className="text-accent-sky font-ui mb-1">{unit}</span>
    </div>
    {trend && (
      <div className="mt-4 text-xs font-ui text-status-success flex items-center space-x-1">
        <span>{trend}</span>
      </div>
    )}
  </div>
);

const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLatestSimulation = async () => {
      try {
        // Fetch orzel7 profile
        const profileRes = await api.get('/projects/orzel7');
        const profileData = profileRes.data;
        
        // Run simulation to get KPIs
        const simRes = await api.post('/engine/simulate', profileData);
        setData(simRes.data);
      } catch (error) {
        console.error("Error fetching data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchLatestSimulation();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-border border-t-accent-fire rounded-full animate-spin"></div>
          <p className="font-ui text-text-muted animate-pulse">Initializing ZORZA Telemetry...</p>
        </div>
      </div>
    );
  }

  const kpis = data ? {
    f_mean: data.summary.avg_thrust_N.toFixed(1),
    i_total: data.summary.total_impulse_Ns.toFixed(0),
    t_burn: data.summary.burn_time_s.toFixed(2),
    pc_avg: data.summary.avg_pc_bar.toFixed(1),
    isp: data.summary.avg_isp_s.toFixed(1)
  } : {
    f_mean: '---', i_total: '---', t_burn: '---', pc_avg: '---', isp: '---'
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-end pb-6 border-b border-border/50">
        <div>
          <div className="flex items-center space-x-3 mb-2">
            <span className="px-2.5 py-1 rounded-md bg-status-warning/10 text-status-warning text-xs font-ui font-bold uppercase tracking-wider border border-status-warning/20">
              Oczekuje na Static Fire
            </span>
            <span className="text-xs font-data text-text-muted">v2.10</span>
          </div>
          <h1 className="text-5xl font-display font-bold text-text-primary tracking-tight">ORZEŁ 7</h1>
        </div>
        <button className="flex items-center space-x-2 px-6 py-3 bg-accent-fire hover:bg-accent-fire/90 text-bg-primary font-ui font-bold rounded-lg transition-all shadow-[0_0_15px_rgba(249,115,22,0.3)] hover:shadow-[0_0_25px_rgba(249,115,22,0.5)]">
          <Zap size={18} />
          <span>RUN SIMULATION</span>
        </button>
      </div>

      {/* KPIs Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard title="Mean Thrust" value={kpis.f_mean} unit="N" icon={Activity} />
        <KPICard title="Total Impulse" value={kpis.i_total} unit="Ns" icon={Zap} />
        <KPICard title="Burn Time" value={kpis.t_burn} unit="s" icon={Clock} />
        <KPICard title="Avg Chamber Press." value={kpis.pc_avg} unit="bar" icon={Gauge} />
      </div>

      {/* Quick Access Modules */}
      <div className="mt-12">
        <h2 className="text-xl font-display font-semibold mb-6 flex items-center space-x-2">
          <span className="w-1.5 h-6 bg-accent-sky rounded-full"></span>
          <span>System Modules</span>
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {['Engine Designer', 'Flight Simulator', 'CAD Exporter'].map((mod, i) => (
            <div key={i} className="bg-bg-surface/80 backdrop-blur-md border border-border rounded-xl shadow-lg p-6 cursor-pointer hover:-translate-y-1 transition-transform group">
              <h3 className="font-ui font-bold text-lg mb-2 group-hover:text-accent-sky transition-colors">{mod}</h3>
              <p className="text-sm text-text-muted mb-4">Access detailed configuration and live telemetry data.</p>
              <div className="flex justify-end">
                <ArrowRight className="text-border group-hover:text-accent-sky transition-colors" size={20} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
