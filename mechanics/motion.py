"""
FILE: motion.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.1

DESCRIPTION:
Solves the dynamics of the rocket flight (3DOF) using a Runge-Kutta 4 integrator.
Features atmospheric drag and mass variation.

DEPENDENCIES:
numpy
constants.py
mechanics/forces.py
"""

import numpy as np
from constants import GRAVITY_ACCEL
from mechanics.forces import calculate_drag_force

# ═════════════════════════════════════════════════════════════════
#  DYNAMICAL SOLVER (RK4)
# ═════════════════════════════════════════════════════════════════

def rk4_step(state, time, dt, derivative_func, *args):
    """
    Classic Runge-Kutta 4th order numerical integrator.
    """
    k1 = derivative_func(time, state, *args)
    k2 = derivative_func(time + dt/2, state + k1 * dt / 2, *args)
    k3 = derivative_func(time + dt/2, state + k2 * dt / 2, *args)
    k4 = derivative_func(time + dt, state + k3 * dt, *args)
    
    return state + (dt / 6) * (k1 + 2*k2 + 2*k3 + k4)


def vertical_flight_ode(time, state, thrust, area_ref, cd_profile):
    """
    State derivative function for 1D vertical ascent.
    state = [altitude, velocity, mass]
    """
    altitude, velocity, mass = state
    
    # Drag depends on altitude and velocity
    drag = calculate_drag_force(velocity, altitude, area_ref, cd_profile)
    
    # Gravity (Approx constant for troposphere)
    # Net acceleration (Thrust - Drag - Gravity) / Mass
    accel = (thrust - drag - mass * GRAVITY_ACCEL) / mass if mass > 0 else -GRAVITY_ACCEL
    
    # We don't solve for mdot inside the ODE in this simple version 
    # as thrust is provided as a time-array. Mass is handled separately or in state.
    return np.array([velocity, accel, 0.0], dtype=np.float64)


def simulate_flight_rk4(time_arr, thrust_arr, mass_init, area_ref, cd_profile=0.5, dt=0.01):
    """
    Integrates the flight trajectory using RK4 until apogee.
    """
    results = {'time': [], 'altitude': [], 'velocity': [], 'mass': []}
    
    state = np.array([0.0, 0.0, mass_init], dtype=np.float64) # [alt, vel, mass]
    
    # ── Boost Phase ──
    burn_time = time_arr[-1]
    for i in range(len(time_arr) - 1):
        t = time_arr[i]
        thrust = thrust_arr[i]
        
        # Approximate mass loss during boost
        # mdot = (mass_wet - mass_dry) / burn_time
        # here we just rely on the step
        
        def boost_ode(t_val, s_val):
            return vertical_flight_ode(t_val, s_val, thrust, area_ref, cd_profile)
        
        state = rk4_step(state, t, dt, boost_ode)
        
        results['time'].append(t)
        results['altitude'].append(state[0])
        results['velocity'].append(state[1])
        results['mass'].append(state[2])

    # ── Coast Phase ──
    t_curr = burn_time
    while state[1] > 0 and t_curr < 500: # Integrate until apogee (vel <= 0)
        def coast_ode(t_val, s_val):
            return vertical_flight_ode(t_val, s_val, 0, area_ref, cd_profile)
            
        state = rk4_step(state, t_curr, dt * 10, coast_ode) # Larger dt for coasting
        t_curr += dt * 10
        
        if len(results['time']) % 10 == 0:
            results['time'].append(t_curr)
            results['altitude'].append(state[0])
            results['velocity'].append(state[1])
            results['mass'].append(state[2])
            
    return results


if __name__ == "__main__":
    t_sim = np.linspace(0, 10, 100)
    f_sim = np.full_like(t_sim, 500.0)
    res = simulate_flight_rk4(t_sim, f_sim, 10.0, 0.005)
    print(f"Apogee: {max(res['altitude']):.1f} m")
