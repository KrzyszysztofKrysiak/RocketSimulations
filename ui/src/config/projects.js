/**
 * @file projects.js
 * @description Project presets and initial rocket stack configurations.
 * Synchronized with Orzeł 7 (Steel L-200) optimization results.
 */

export const PROJECT_CONFIGS = {
  'ORZEŁ 7': {
    name: 'ORZEŁ 7 MASTER (L-200)',
    description: 'Zoptymalizowana konfiguracja stalowa (Pc=60 bar)',
    tag: '/steel-optimized-rk4',
    diameter: 0.057,
    mdot_ox: 0.441,
    target: 'O/F 3.1 | L/D 43:1 | P_max 60 bar',
    defaultStack: [
      { id: 'o1', type: 'payload', name: 'Nosecone (Ogive 4:1)', mass: 0.35, length: 0.28, fuelMass: 0 },
      { id: 'o2', type: 'payload', name: 'Avionics & Recovery', mass: 0.45, length: 0.15, fuelMass: 0 },
      { id: 'o3', type: 'tank', name: 'N2O Oxidizer (2.2kg)', mass: 3.2, length: 1.06, fuelMass: 2.2 },
      { id: 'o4', type: 'tank', name: 'Valve & Servo Section', mass: 0.5, length: 0.15, fuelMass: 0 },
      { id: 'o5', type: 'engine', name: 'Steel Engine (20cm Grain)', mass: 2.5, length: 0.38, fuel: 'Paraffin', fuelMass: 0.42, finCount: 3, finShape: 'Delta' }
    ]
  },
  'AURORA': {
    name: 'AURORA 20K (OPTIMIZED)',
    description: 'Carbon-Alu High Altitude (Apogeum ~22.1 km)',
    tag: '/aurora-20k-rk4',
    diameter: 0.100,
    mdot_ox: 0.840,
    target: 'TWR 8.2 | Mach 3.3 | Blow-down 60 bar',
    defaultStack: [
      { id: 'a1', type: 'payload', name: 'Nosecone (Haack Ogive)', mass: 0.8, length: 0.45, fuelMass: 0 },
      { id: 'a2', type: 'payload', name: 'Recovery & Avionics', mass: 1.15, length: 0.35, fuelMass: 0 },
      { id: 'a3', type: 'tank', name: 'Optimized Alu Tank', mass: 2.45, length: 1.8, fuelMass: 10.07 },
      { id: 'a4', type: 'engine', name: 'T700 Motor + Fins', mass: 2.05, length: 0.6, fuel: 'Paraffin', fuelMass: 1.63, finCount: 3, finShape: 'Delta' }
    ]
  },
  'ZEUS OLYMPUS': {
    name: 'ZEUS OLYMPUS 30K (ELITE)',
    description: 'Helium-Supercharged Strategy (30.1 km)',
    tag: '/olympus-30k-he',
    diameter: 0.120,
    mdot_ox: 0.661,
    target: 'STEADY THRUST | Mach 3.5+ | Ti-Carbon',
    defaultStack: [
      { id: 'z1', type: 'payload', name: 'Ti-Tipped Nosecone', mass: 1.1, length: 0.6, fuelMass: 0 },
      { id: 'z2', type: 'payload', name: 'Carbon Structural Shell', mass: 3.4, length: 3.5, fuelMass: 0 },
      { id: 'z3', type: 'tank', name: 'Helium Pack (300 bar)', mass: 3.6, length: 0.4, fuelMass: 0 },
      { id: 'z4', type: 'tank', name: 'COPV N2O Tank', mass: 4.2, length: 2.2, fuelMass: 11.9 },
      { id: 'z5', type: 'engine', name: 'Supercharged Motor', mass: 2.5, length: 0.8, fuel: 'Paraffin', fuelMass: 2.2, finCount: 3, finShape: 'Delta' }
    ]
  }
};
