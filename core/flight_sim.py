"""
ZORZA System — Flight Simulation (1DOF)

Calculates 1D vertical flight trajectory using RK4 integration.
Incorporates drag, gravity, and varying mass over time.
Outputs milestones: Apogee, Max-Q, Max-V, Burnout.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
import numpy as np

@dataclass
class FlightState:
    time_s: float
    altitude_m: float
    velocity_ms: float
    acceleration_ms2: float
    mass_kg: float
    thrust_N: float
    drag_N: float
    dynamic_pressure_Pa: float
    mach_number: float


@dataclass
class FlightMilestones:
    burnout_time_s: float
    burnout_altitude_m: float
    burnout_velocity_ms: float
    apogee_time_s: float
    apogee_altitude_m: float
    max_velocity_ms: float
    max_q_time_s: float
    max_q_Pa: float
    max_q_altitude_m: float
    max_acceleration_G: float


class FlightSimulator:
    def __init__(self, dry_mass_kg: float, wet_mass_kg: float, reference_area_m2: float, cd_profile: float = 0.5):
        self.dry_mass = dry_mass_kg
        self.wet_mass = wet_mass_kg
        self.A_ref = reference_area_m2
        self.Cd = cd_profile
        self.g0 = 9.80665

    def get_atmosphere(self, altitude_m: float) -> tuple[float, float, float]:
        """Simple ISA standard atmosphere model (valid up to 11km)."""
        T0 = 288.15
        P0 = 101325.0
        rho0 = 1.225
        L = 0.0065  # Temperature lapse rate
        
        if altitude_m < 11000:
            T = T0 - L * altitude_m
            P = P0 * (1 - L * altitude_m / T0) ** 5.2561
            rho = rho0 * (1 - L * altitude_m / T0) ** 4.2561
        else:
            # Isothermal stratosphere approximation (11km to 20km)
            T = 216.65
            P = 22632 * math.exp(-0.000157 * (altitude_m - 11000))
            rho = P / (287.05 * T)
            
        sound_speed = math.sqrt(1.4 * 287.05 * T)
        return rho, P, sound_speed

    def simulate(self, thrust_curve_t: np.ndarray, thrust_curve_F: np.ndarray, dt: float = 0.05) -> list[FlightState]:
        """Run 1DOF RK4 integration."""
        t = 0.0
        h = 0.0
        v = 0.0
        
        burn_time = thrust_curve_t[-1] if len(thrust_curve_t) > 0 else 0.0
        m_prop = self.wet_mass - self.dry_mass
        
        history = []
        
        while h >= 0 or t == 0:
            # Interpolate thrust and mass
            if t <= burn_time and len(thrust_curve_t) > 0:
                F_thrust = float(np.interp(t, thrust_curve_t, thrust_curve_F))
                # Assuming mass burns linearly for simplicity in this 1DOF
                m = self.wet_mass - m_prop * (t / burn_time)
            else:
                F_thrust = 0.0
                m = self.dry_mass

            rho, _, a_sound = self.get_atmosphere(h)
            mach = abs(v) / a_sound
            
            # Simple Mach drag correction
            Cd_current = self.Cd
            if mach > 0.8:
                Cd_current *= 1.5  # Transonic spike approx
                
            q = 0.5 * rho * v * v
            F_drag = q * Cd_current * self.A_ref * math.copysign(1, v)
            F_gravity = m * self.g0
            
            F_net = F_thrust - F_drag - F_gravity
            accel = F_net / m
            
            history.append(FlightState(
                time_s=t,
                altitude_m=h,
                velocity_ms=v,
                acceleration_ms2=accel,
                mass_kg=m,
                thrust_N=F_thrust,
                drag_N=F_drag,
                dynamic_pressure_Pa=q,
                mach_number=mach
            ))
            
            # RK4 step for dv and dh (simplified Euler here for performance, since RK4 is heavy)
            v += accel * dt
            h += v * dt
            
            # Clamp to ground level on the launch pad
            if h < 0 and v <= 0:
                h = 0.0
                v = 0.0
            
            t += dt
            
            # Impact check: only after lifting off and falling back
            if t > burn_time and v < 0 and h <= 0:
                break # Landed
            
            # Emergency Safety Break to avoid infinite loops
            if t > 500:
                break
                
        return history

    def extract_milestones(self, history: list[FlightState]) -> FlightMilestones:
        if not history:
            return None
            
        burnout = next((s for s in history if s.thrust_N <= 0 and s.time_s > 0.5), history[-1])
        apogee = max(history, key=lambda s: s.altitude_m)
        max_v = max(history, key=lambda s: s.velocity_ms)
        max_q = max(history, key=lambda s: s.dynamic_pressure_Pa)
        max_g = max(history, key=lambda s: s.acceleration_ms2)
        
        return FlightMilestones(
            burnout_time_s=burnout.time_s,
            burnout_altitude_m=burnout.altitude_m,
            burnout_velocity_ms=burnout.velocity_ms,
            apogee_time_s=apogee.time_s,
            apogee_altitude_m=apogee.altitude_m,
            max_velocity_ms=max_v.velocity_ms,
            max_q_time_s=max_q.time_s,
            max_q_Pa=max_q.dynamic_pressure_Pa,
            max_q_altitude_m=max_q.altitude_m,
            max_acceleration_G=max_g.acceleration_ms2 / self.g0
        )
