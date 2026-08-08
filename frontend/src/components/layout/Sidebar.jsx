import { Home, Flame, Rocket, Scale, PenTool, Folder } from 'lucide-react';

const Sidebar = ({ currentView, setCurrentView }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: Home },
    { id: 'engine', label: 'Engine Designer', icon: Flame },
    { id: 'flight', label: 'Flight Simulator', icon: Rocket },
    { id: 'builder', label: 'Rocket Builder', icon: Scale },
    { id: 'cad', label: 'CAD Exporter', icon: PenTool },
    { id: 'projects', label: 'Projects', icon: Folder },
  ];

  return (
    <div className="w-64 h-screen bg-bg-elevated border-r border-border flex flex-col">
      <div className="p-6 border-b border-border">
        <h1 className="text-2xl font-display font-bold text-transparent bg-clip-text bg-gradient-to-r from-accent-fire to-accent-plasma tracking-wider">
          ZORZA
        </h1>
        <p className="text-xs text-text-muted mt-1 uppercase tracking-widest font-data">System V3.0</p>
      </div>
      
      <nav className="flex-1 py-6 px-4 space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentView === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setCurrentView(item.id)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 group ${
                isActive 
                  ? 'bg-bg-surface text-accent-sky border-l-4 border-accent-fire' 
                  : 'text-text-muted hover:bg-bg-surface/50 hover:text-text-primary hover:border-l-4 hover:border-border'
              }`}
            >
              <Icon size={20} className={isActive ? 'text-accent-fire' : 'group-hover:text-accent-sky transition-colors'} />
              <span className="font-ui font-medium">{item.label}</span>
            </button>
          );
        })}
      </nav>
      
      <div className="p-4 text-xs text-center text-text-muted font-data">
        <div className="flex items-center justify-center space-x-2 mb-2">
          <div className="w-2 h-2 rounded-full bg-status-success animate-soft-pulse"></div>
          <span>API Connected</span>
        </div>
        PRZ AEROSPACE 2026
      </div>
    </div>
  );
};

export default Sidebar;
