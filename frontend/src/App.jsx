import { useState } from 'react';
import Layout from './components/layout/Layout';
import Dashboard from './components/Dashboard/Dashboard';
import EngineDesigner from './components/EngineDesigner/EngineDesigner';

// Placeholder dla innych widoków
const PlaceholderView = ({ name }) => (
  <div className="flex items-center justify-center h-full">
    <div className="bg-bg-surface/80 backdrop-blur-md border border-border rounded-xl shadow-lg p-12 text-center">
      <h2 className="text-2xl font-display font-bold text-text-primary mb-4">{name}</h2>
      <p className="text-text-muted font-ui">Moduł w fazie konstrukcji. Oczekuj na aktualizację ZORZA v3.</p>
    </div>
  </div>
);

function App() {
  const [currentView, setCurrentView] = useState('dashboard');

  const renderView = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard />;
      case 'engine':
        return <EngineDesigner />;
      case 'flight':
        return <PlaceholderView name="Flight Simulator" />;
      case 'builder':
        return <PlaceholderView name="Rocket Builder" />;
      case 'cad':
        return <PlaceholderView name="CAD Exporter" />;
      case 'projects':
        return <PlaceholderView name="Projects" />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <Layout currentView={currentView} setCurrentView={setCurrentView}>
      {renderView()}
    </Layout>
  );
}

export default App;
