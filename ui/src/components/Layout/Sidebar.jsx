import React from 'react';

/**
 * @component Sidebar
 * @description Lateral navigation and mission summary.
 */
const Sidebar = ({ activeTab, setActiveTab, currentProjectData, wetMass, totalLength, setDraggedType, engineState, handleIgnition, handleReset, isCountingDown, cdTimer }) => {
  return (
    <aside className="sidebar">
      <div className="panel" style={{ padding: "12px" }}>
         <div className="project-info-mini">
            <div className="data-label">ACTIVE MISSION</div>
            <div style={{ color: 'var(--text-main)', fontSize: '0.8rem', fontWeight: 'bold' }}>{currentProjectData?.description}</div>
            <div style={{ color: 'var(--accent-orange)', fontSize: '0.65rem', marginTop: '4px', fontFamily: 'var(--font-mono)' }}>TARGET: {currentProjectData?.target}</div>
         </div>
         <ul className="nav-menu" style={{ marginTop: '16px' }}>
           <li className={`nav-item ${activeTab === 'DESIGN' ? 'active' : ''}`} onClick={() => setActiveTab('DESIGN')}>Design</li>
           <li className={`nav-item ${activeTab === 'SIMULATION' ? 'active' : ''}`} onClick={() => setActiveTab('SIMULATION')}>Simulation</li>
           <li className={`nav-item ${activeTab === 'TEST_STAND' ? 'active' : ''}`} onClick={() => setActiveTab('TEST_STAND')}>Test Stand</li>
           <li className={`nav-item ${activeTab === 'TRAJECTORY' ? 'active' : ''}`} onClick={() => setActiveTab('TRAJECTORY')}>Trajectory</li>
         </ul>
      </div>

      {(activeTab === 'DESIGN') && (
        <div className="panel" style={{ flexGrow: 1 }}>
          <div className="panel-title">Component Library</div>
          <div className="lib-item" draggable onDragStart={() => setDraggedType('payload')}>[+] Avionics Bay</div>
          <div className="lib-item" draggable onDragStart={() => setDraggedType('tank')}>[+] Oxidizer Tank</div>
          <div className="lib-item" draggable onDragStart={() => setDraggedType('engine')}>[+] Hybrid Motor</div>
          <div className="lib-item" draggable onDragStart={() => setDraggedType('fins')}>[+] Fin Can</div>
          <div style={{ marginTop: 'auto' }}>
             <div className="data-label" style={{marginBottom: '8px'}}>Global Mass</div>
             <div className="data-value">{wetMass.toFixed(2)} kg</div>
             <div className="data-label" style={{marginTop: '16px', marginBottom: '8px'}}>Total Length</div>
             <div className="data-value">{totalLength.toFixed(2)} m</div>
             <button 
                onClick={handleReset}
                style={{ marginTop: '24px', background: 'transparent', border: '1px solid var(--text-muted)', color: 'var(--text-muted)', padding: '8px', fontSize: '0.65rem', cursor: 'pointer', width: '100%' }}
             >
                RESET TO OPTIMIZED
             </button>
          </div>
        </div>
      )}

      {(activeTab === 'SIMULATION' || activeTab === 'TEST_STAND') && (
        <div className="panel" style={{ flexGrow: 1, justifyContent: 'flex-end', border: 'none', padding: 0 }}>
          {isCountingDown && (
            <div style={{ fontSize: '3rem', color: 'var(--accent-orange)', textAlign: 'center', marginBottom: '16px', fontFamily: 'var(--font-mono)' }}>
              T-{cdTimer}s
            </div>
          )}
          <button 
            className={`btn-action ${engineState === 'BURNING' || isCountingDown ? 'btn-danger' : ''}`}
            onClick={handleIgnition}
            disabled={isCountingDown}
            style={{ opacity: isCountingDown ? 0.5 : 1.0 }}
          >
            {isCountingDown ? 'LOCKED (AUTO SEQUENCE)' : (engineState === 'STANDBY' ? 'INITIATE T-10 SEQUENCE' : 'MANUAL ABORT')}
          </button>
        </div>
      )}
    </aside>
  );
};

export default Sidebar;
