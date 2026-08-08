/**
 * @file physics.js
 * @description Aerodynamic and stability calculations for UI-side simulations.
 */

/**
 * Computes Center of Gravity (CG) for a rocket stack.
 * @param {Array} stack Array of rocket parts
 * @param {boolean} isDry Whether to compute for dry mass (no fuel/ox)
 * @returns {number} Position of CG from rocket nose [m]
 */
export const calculateCG = (stack, isDry) => {
  let momentSum = 0;
  let currentPos = 0;
  let massSum = 0;
  
  stack.forEach(part => {
    const fuelMass = part.fuelMass || 0;
    const actualMass = isDry ? (part.mass - fuelMass) : part.mass;
    const partCenter = currentPos + (part.length / 2);
    momentSum += actualMass * partCenter;
    massSum += actualMass;
    currentPos += part.length;
  });
  
  return massSum > 0 ? momentSum / massSum : 0;
};

/**
 * Estimates Center of Pressure (CP) based on fin geometry.
 * @param {Array} stack Rocket stack
 * @param {number} totalLength Total vehicle length
 * @returns {number} Percentage of length from nose where CP acts [%]
 */
export const getCPPercent = (stack, totalLength) => {
  const enginePart = stack.find(p => p.type === 'engine');
  const noseconePart = stack[0]; // Assuming nose is first
  
  if (!enginePart || !noseconePart) return 45; 
  
  // Barrowman-lite: CP is influenced by nosecone length and fins
  // Nosecone acts as a lift-generating surface, CP is usually at 0.66 * L_nose
  const noseCp = (noseconePart.length * 0.66);
  
  // Fins are at the tail, CP is roughly near their center of area
  const tailCp = totalLength - (enginePart.length * 0.4);
  
  const finCount = enginePart.finCount || 3;
  const finShape = enginePart.finShape || 'Delta';
  
  let finEffectiveness = 1.0;
  if (finShape === 'Delta') finEffectiveness = 1.25;
  if (finShape === 'Square') finEffectiveness = 0.95;
  
  // Weighted Average for CP
  // Nose lifting coefficient is roughly 2.0, Fins is ~4.0 to 10.0 depending on count
  const noseCn = 2.0;
  const finCn = (finCount * 1.5) * finEffectiveness; // Simplified Cn_alpha for fins
  
  const cpPosition = (noseCp * noseCn + tailCp * finCn) / (noseCn + finCn);
  
  return (cpPosition / totalLength) * 100;
};

/**
 * ISA Atmospheric properties.
 */
export const getAirProperties = (altitude) => {
  const T0 = 288.15; // Sea level temp [K]
  const L = 0.0065;   // Lapse rate [K/m]
  const P0 = 101325;  // Sea level pressure [Pa]
  const R = 287.05;   // Gas constant for air
  
  const temp = T0 - L * altitude;
  const pressure = P0 * Math.pow(1 - (L * altitude) / T0, 5.2561);
  const airDensity = pressure / (R * temp);
  const speedOfSound = Math.sqrt(1.4 * R * temp);
  
  return { airDensity, speedOfSound, pressure };
};
