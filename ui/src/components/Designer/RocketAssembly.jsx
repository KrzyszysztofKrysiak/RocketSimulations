import React from 'react';

/**
 * @component RocketAssembly
 * @description Horizontal CAD viewer for rocket stack assembly.
 */
const RocketAssembly = ({ 
  rocketStack, 
  selectedPartId, 
  setSelectedPartId, 
  draggedIndex, 
  dragOverIndex, 
  handleDragStart, 
  handleDragEnter, 
  handleDragEnd, 
  handleDropFromLib,
  draggedType,
  stabilityFull,
  stabilityEmpty,
  wetCgPercent,
  dryCgPercent,
  cpPercent,
  totalLength,
  referenceDiameter,
  wetStatus,
  dryStatus,
  cpPosition,
  wetCG,
  dryCG
}) => {
  return (
    <div className="panel cad-canvas" onDragOver={(e) => e.preventDefault()} onDrop={draggedType ? handleDropFromLib : null}>
      <div className="panel-title" style={{ position: 'absolute', top: '16px', left: '16px', borderBottom: 'none' }}>VEHICLE ASSEMBLY</div>
      <div className="builder-dropzone">DROP LIBRARY COMPONENT HERE</div>
      
      <div className="stability-hud">
        <div style={{color: wetStatus.color, marginBottom: '8px'}}>
          <div style={{fontSize: '0.65rem'}}>STABILITY (FULL / WET)</div>
          <div style={{fontSize: '1.2rem', fontWeight: 'bold'}}>{stabilityFull.toFixed(2)} cal</div>
          <div style={{fontSize: '0.6rem', opacity: 0.8}}>DIST: {((cpPosition - wetCG) * 100).toFixed(1)} cm | {wetStatus.status}</div>
        </div>
        <div style={{color: dryStatus.color, opacity: 0.9}}>
          <div style={{fontSize: '0.65rem'}}>STABILITY (EMPTY / DRY)</div>
          <div style={{fontSize: '1.2rem', fontWeight: 'bold'}}>{stabilityEmpty.toFixed(2)} cal</div>
          <div style={{fontSize: '0.6rem', opacity: 0.8}}>DIST: {((cpPosition - dryCG) * 100).toFixed(1)} cm | {dryStatus.status}</div>
        </div>
        <div style={{fontSize: '0.55rem', color: 'var(--text-muted)', marginTop: '8px', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '4px'}}>
          REF DIAMETER: {(referenceDiameter * 1000).toFixed(0)} mm
        </div>
      </div>

      <div className="rocket-stack">
        <div className="center-of-gravity" style={{ left: `${wetCgPercent}%`, transition: 'left 0.3s ease' }} title="Full Center of Gravity (Wet CG)"></div>
        <div className="center-of-gravity dry-cg" style={{ left: `${dryCgPercent}%`, transition: 'left 0.3s ease' }} title="Empty Center of Gravity (Dry CG)"></div>
        <div className="center-of-pressure" style={{ left: `${cpPercent}%`, transition: 'left 0.3s ease' }} title="Center of Pressure (CP)">
          <div className="pressure-vector v-left" style={{ top: '50%', transform: 'rotate(90deg)' }}></div>
          <div className="pressure-vector v-right" style={{ top: '50%', transform: 'rotate(90deg)' }}></div>
        </div>

        {rocketStack.map((part, index) => {
          const isSelected = part.id === selectedPartId;
          const isDragged = index === draggedIndex;
          const isDragOver = index === dragOverIndex && draggedIndex !== null;
          
          let partClass = 'rocket-part';
          if (isDragged) partClass += ' ghost-preview';
          if (isDragOver && draggedIndex > dragOverIndex) partClass += ' drop-target-top'; 
          if (isDragOver && draggedIndex < dragOverIndex) partClass += ' drop-target-bottom';

          let styleObj = { width: `${part.length * 300}px` };
          
          if (part.type === 'payload' && index === 0) partClass += ' part-nosecone';
          else if (part.type === 'engine') partClass += ' part-engine';
          else partClass += ' part-tube';

          return (
            <div key={part.id} 
              draggable
              onDragStart={(e) => handleDragStart(e, index)}
              onDragEnter={(e) => handleDragEnter(e, index)}
              onDragEnd={handleDragEnd}
              onDragOver={(e) => e.preventDefault()}
              className={`${partClass} ${isSelected ? 'selected' : ''}`} 
              style={styleObj} 
              onClick={() => setSelectedPartId(part.id)}
            >
              {isSelected && <span style={{position:'absolute', right: '-40px', color: 'var(--accent-blue)'}}>← SELECT</span>}
              {part.name.toUpperCase()}
            </div>
          )
        })}
        
        {rocketStack.map((p, i) => p.type === 'engine' && (
          <div key={`fins-${i}`} className="part-fins" style={{ left: `${(rocketStack.slice(0, i+1).reduce((s, x) => s + x.length, 0) / totalLength) * 100}%` }}>
            {[...Array(p.finCount || 4)].map((_, idx) => (
              <div key={idx} className={`fin-blade fin-${idx}`} style={{ transform: `rotate(${(360 / (p.finCount || 4)) * idx}deg)` }}></div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
};

export default RocketAssembly;
