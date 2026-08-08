import React from 'react';

/**
 * @component TelemetryHud
 * @description Real-time data readouts for altitude, thrust, velocity, and pressure.
 */
const TelemetryHud = ({ telemetry }) => {
  return (
    <div className="metrics-horizontal">
      <div className="data-readout">
        <span className="data-label">Alt (ASL) m</span>
        <span className="data-value val-orange">{telemetry.altitude.toFixed(1)}</span>
      </div>
      <div className="data-readout">
        <span className="data-label">Thrust (kN)</span>
        <span className="data-value val-green">{(telemetry.thrust / 1000).toFixed(2)}</span>
      </div>
      <div className="data-readout">
        <span className="data-label">Velocity (m/s)</span>
        <span className="data-value val-blue">{telemetry.velocity.toFixed(1)}</span>
      </div>
      <div className="data-readout">
        <span className="data-label">Mach</span>
        <span className="data-value">{telemetry.mach.toFixed(2)}</span>
      </div>
      <div className="data-readout">
        <span className="data-label">Mass (kg)</span>
        <span className="data-value">{telemetry.massTotal.toFixed(2)}</span>
      </div>
    </div>
  );
};

export default TelemetryHud;
