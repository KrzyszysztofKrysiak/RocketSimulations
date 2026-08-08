import { useState, useEffect, useRef } from 'react';
import { getAirProperties } from '../utils/physics';

/**
 * @hook useSimulation
 * @description Manages the high-fidelity flight simulation state and telemetry.
 */
export const useSimulation = (engineState, setEngineState, wetMass, dryMass, rocketStack, missionTime, setMissionTime, addLog, playVoice) => {
  const [telemetry, setTelemetry] = useState({
    thrust: 0, chamberPressure: 1.01, altitude: 0, velocity: 0, mach: 0, massTotal: wetMass, oxValvePos: 0
  });
  const [history, setHistory] = useState([]);
  
  const lastStateLogged = useRef('STANDBY');

  // Sync wetMass when project or designer stack changes
  useEffect(() => {
    if (engineState === 'STANDBY') {
      setTelemetry(t => ({ ...t, massTotal: wetMass }));
    }
  }, [wetMass, engineState]);

  useEffect(() => {
    let interval;
    if (engineState !== 'STANDBY' && engineState !== 'LANDED') {
      interval = setInterval(() => {
        setMissionTime(t => t + 0.1);
        setTelemetry(prev => {
          let { velocity, altitude, thrust, massTotal } = prev;
          const dt = 0.1;

          const airData = getAirProperties(altitude);
          const mach = velocity / airData.speedOfSound;

          let Cd = 0.45; 
          if (mach > 0.8 && mach < 1.2) Cd = 0.75; 
          else if (mach >= 1.2) Cd = 0.60; 
          
          if (engineState === 'BURNING') {
            const burnDuration = 10.0;
            const totalPropellant = rocketStack.reduce((sum, p) => sum + (p.fuelMass || 0), 0);
            const mFlow = totalPropellant / burnDuration;
            
            thrust = 600 * (1 - (missionTime / burnDuration) * 0.2); 
            massTotal -= mFlow * dt;

            const drag = 0.5 * airData.airDensity * (velocity ** 2) * Cd * 0.00785;
            const acceleration = (thrust - drag - massTotal * 9.81) / massTotal;

            velocity += acceleration * dt;

            if (massTotal <= (wetMass - totalPropellant + 0.01)) {
              if (lastStateLogged.current !== 'BURNOUT') {
                setTimeout(() => { 
                  setEngineState('BURNOUT'); 
                  addLog('ENGINE BURNOUT. T+10.0s', 'warn'); 
                  playVoice('burnout'); 
                }, 0);
                lastStateLogged.current = 'BURNOUT';
              }
            }
          } 
          else if (engineState === 'BURNOUT') {
            thrust = 0;
            const drag = 0.5 * airData.airDensity * (velocity ** 2) * 0.5 * 0.00785;
            const acceleration = (-drag - massTotal * 9.81) / massTotal;
            velocity += acceleration * dt;

            if (velocity <= 0) {
              if (lastStateLogged.current !== 'DROGUE') {
                setTimeout(() => { 
                  setEngineState('DROGUE'); 
                  addLog('APOGEE REACHED. DROGUE DEPLOYED.', 'info'); 
                  playVoice('drogue'); 
                }, 0);
                lastStateLogged.current = 'DROGUE';
              }
            }
          }
          else if (engineState === 'DROGUE') {
             velocity += (((0.5 * airData.airDensity * velocity * velocity * 0.15) - (massTotal * 9.81)) / massTotal) * dt;
             if (altitude <= 400.0 && velocity < 0) {
               if (lastStateLogged.current !== 'MAIN') {
                 setTimeout(() => { 
                   setEngineState('MAIN'); 
                   addLog('MAIN CHUTE DEPLOYED AT 400m.', 'warn'); 
                   playVoice('main'); 
                 }, 0);
                 lastStateLogged.current = 'MAIN';
               }
             }
          }
          else if (engineState === 'MAIN') {
             velocity += (((0.5 * airData.airDensity * velocity * velocity * 4.5) - (massTotal * 9.81)) / massTotal) * dt;
             if (altitude <= 0) {
               altitude = 0; velocity = 0;
               if (lastStateLogged.current !== 'LANDED') {
                 setTimeout(() => { 
                   setEngineState('LANDED'); 
                   addLog('TOUCHDOWN CONFIRMED. SYSTEM SECURE.', 'info'); 
                   playVoice('landed'); 
                 }, 0);
                 lastStateLogged.current = 'LANDED';
               }
             }
          }

          altitude += velocity * dt;
          if (altitude < 0) altitude = 0;

          setHistory(h => {
             const nh = [...h, { t: missionTime, thrust: thrust, alt: altitude }];
             return nh.length > 50 ? nh.slice(nh.length - 50) : nh;
          });

          return { ...prev, thrust, altitude, velocity, mach, massTotal };
        });
      }, 100);
    }
    return () => clearInterval(interval);
  }, [engineState, missionTime]);

  return { telemetry, setTelemetry, history, setHistory };
};
