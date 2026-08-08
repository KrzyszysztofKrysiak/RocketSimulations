"""
Math Simulations - Aerodynamics & Atmosphere Model (Aurora 1)

Provides standard ISA atmosphere properties and basic supersonic 
drag estimation for flight dynamics solver.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

@dataclass
class AtmosphereState:
    altitude_m: float
    temperature_k: float
    pressure_pa: float
    density_kgm3: float
    speed_of_sound_ms: float

class StandardAtmosphere:
    """ISA (International Standard Atmosphere) Model up to 32 km."""
    
    # Constants
    T0 = 288.15     # Sea level temperature [K]
    P0 = 101325.0   # Sea level pressure [Pa]
    R = 287.05      # Specific gas constant [J/(kg*K)]
    G0 = 9.80665    # Gravity [m/s^2]
    GAMMA = 1.4     # Heat capacity ratio for air
    
    # Troposphere (0 to 11 km)
    L_lapse_rate = -0.0065  # [K/m]
    H_tropopause = 11000.0  # [m]
    
    # Stratosphere lower (11 km to 20 km) - Isothermal
    T11 = T0 + L_lapse_rate * H_tropopause
    P11 = P0 * (T11 / T0) ** (-G0 / (L_lapse_rate * R))
    
    @classmethod
    def get_state(cls, altitude_m: float) -> AtmosphereState:
        h = max(altitude_m, 0.0)
        
        if h <= cls.H_tropopause:
            T = cls.T0 + cls.L_lapse_rate * h
            P = cls.P0 * (T / cls.T0) ** (-cls.G0 / (cls.L_lapse_rate * cls.R))
        elif h <= 20000.0: # Isothermal layer up to 20km
            T = cls.T11
            P = cls.P11 * math.exp(-cls.G0 / (cls.R * cls.T11) * (h - cls.H_tropopause))
        else:
            # Just simple extension for > 20km for testing (actually has positive lapse rate +0.001 K/m)
            L2 = 0.001
            T = cls.T11 + L2 * (h - 20000.0)
            P20 = cls.P11 * math.exp(-cls.G0 / (cls.R * cls.T11) * (20000.0 - cls.H_tropopause))
            P = P20 * (T / cls.T11) ** (-cls.G0 / (L2 * cls.R))
            
        rho = P / (cls.R * T)
        sos = math.sqrt(cls.GAMMA * cls.R * T)
        
        return AtmosphereState(
            altitude_m=h,
            temperature_k=T,
            pressure_pa=P,
            density_kgm3=rho,
            speed_of_sound_ms=sos
        )

class DragModel:
    """Empirical Drag coefficient based on Mach number."""
    
    def __init__(self, cd_subsonic: float = 0.35, cd_supersonic: float = 0.5):
        self.cd_sub = cd_subsonic
        self.cd_super = cd_supersonic
        
    def get_cd(self, mach: float) -> float:
        """
        Simplified Cd vs Mach curve mimicking passing transonic region.
        In reality, this should be generated via PyFluent or OpenRocket.
        """
        mach = abs(mach)
        if mach < 0.8:
            return self.cd_sub
        elif mach < 1.2:
            # Transonic drag spike (interpolation)
            dt = (mach - 0.8) / 0.4
            peak = self.cd_super * 1.5
            if mach < 1.0:
                t = (mach - 0.8) / 0.2
                return self.cd_sub + t * (peak - self.cd_sub)
            else:
                t = (mach - 1.0) / 0.2
                return peak - t * (peak - self.cd_super)
        else:
            # Gradually decreasing supersonic Cd
            return self.cd_super * (1.2 / mach)**0.2
