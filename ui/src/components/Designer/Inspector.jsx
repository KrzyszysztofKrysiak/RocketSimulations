import React from 'react';

/**
 * @component Inspector
 * @description Sidebar form for editing individual component properties.
 */
const Inspector = ({ selectedPart, updatePart, removePart }) => {
  if (!selectedPart) {
    return (
      <div className="panel">
        <div className="panel-title">Properties Inspector</div>
        <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem', textAlign: 'center', marginTop: '40px' }}>
          SELECT A COMPONENT TO INSPECT
        </div>
      </div>
    );
  }

  return (
    <div className="panel">
      <div className="panel-title">Properties Inspector</div>
      <div>
        <div className="prop-group">
          <label className="prop-label">Component Name</label>
          <input className="prop-input" value={selectedPart.name} onChange={e => updatePart('name', e.target.value)} />
        </div>
        <div className="prop-group">
          <label className="prop-label">Mass (kg)</label>
          <input className="prop-input" type="number" step="0.1" value={selectedPart.mass} onChange={e => updatePart('mass', parseFloat(e.target.value))} />
        </div>
        <div className="prop-group">
          <label className="prop-label">Length (meters)</label>
          <input className="prop-input" type="number" step="0.1" value={selectedPart.length} onChange={e => updatePart('length', parseFloat(e.target.value))} />
        </div>
        
        <div className="prop-group">
          <label className="prop-label">Fuel Mass (kg)</label>
          <input className="prop-input" type="number" step="0.1" value={selectedPart.fuelMass || 0} onChange={e => updatePart('fuelMass', parseFloat(e.target.value))} />
        </div>
        
        {selectedPart.type === 'engine' && (
          <>
            <div className="prop-group">
              <label className="prop-label">Fin Count</label>
              <input className="prop-input" type="number" min="3" max="8" value={selectedPart.finCount || 4} onChange={e => updatePart('finCount', parseInt(e.target.value))} />
            </div>
            <div className="prop-group">
              <label className="prop-label">Fin Shape</label>
              <select className="prop-select" value={selectedPart.finShape || 'Trapezoidal'} onChange={e => updatePart('finShape', e.target.value)}>
                <option value="Trapezoidal">Trapezoidal</option>
                <option value="Delta">Delta (Sleek)</option>
                <option value="Elliptical">Elliptical (Low Drag)</option>
                <option value="Square">Square</option>
              </select>
            </div>
            <div className="prop-group">
              <label className="prop-label">Fuel Grain Material</label>
              <select className="prop-select" value={selectedPart.fuel || 'Paraffin'} onChange={e => updatePart('fuel', e.target.value)}>
                <option value="Paraffin">Paraffin Wax (SP-1a)</option>
                <option value="HTPB">HTPB Rubber</option>
                <option value="ABS">ABS Plastic (3D Printed)</option>
              </select>
            </div>
          </>
        )}
        
        <div style={{ marginTop: '24px' }}>
          <span className="data-label">Structural Warning Level</span>
          <div className="progress-container"><div className="progress-bar warning" style={{width: `${selectedPart.mass * 10}%`}}></div></div>
        </div>

        <button className="btn-action btn-danger" style={{marginTop: '24px'}} onClick={() => removePart(selectedPart.id)}>
          REMOVE COMPONENT
        </button>
      </div>
    </div>
  );
};

export default Inspector;
