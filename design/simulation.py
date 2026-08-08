import math
from .atmosphere import get_density

class FlightSimulation:
    def __init__(self, rocket, thrust=1500, burn_time=5.0, fuel_mass=2.0):
        self.rocket = rocket
        self.thrust = thrust       # [N]
        self.burn_time = burn_time # [s]
        self.fuel_mass = fuel_mass # [kg]
        
        # State
        self.time = 0.0
        self.altitude = 0.0
        self.velocity = 0.0
        self.acceleration = 0.0
        self.mass = rocket.mass_wet()
        
        self.history = [] # For analysis

    def step(self, dt):
        # 1. Update Mass (Linear burn)
        if self.time < self.burn_time:
            dm = (self.fuel_mass / self.burn_time) * dt
            self.mass -= dm
            current_thrust = self.thrust
        else:
            current_thrust = 0
            
        # 2. Physics Environment
        rho = get_density(self.altitude)
        g = 9.80665
        
        # 3. Aerodynamics
        area = math.pi * (self.rocket.diameter / 2)**2
        cd = 0.5 # Simplified drag coefficient
        drag = 0.5 * rho * (self.velocity**2) * cd * area
        
        # 4. Forces & Integration
        net_force = current_thrust - drag - (self.mass * g)
        
        # On rail?
        if self.altitude <= 0 and net_force <= 0:
            self.acceleration = 0
            self.velocity = 0
        else:
            self.acceleration = net_force / self.mass
            self.velocity += self.acceleration * dt
            self.altitude += self.velocity * dt
            
        self.time += dt
        
        # Logging
        self.history.append({
            't': self.time,
            'h': self.altitude,
            'v': self.velocity,
            'm': self.mass
        })

    def run(self, dt=0.01, max_time=120):
        while self.time < max_time:
            self.step(dt)
            if self.altitude < 0 and self.time > 1.0:
                break # Impact
        return self.get_results()

    def get_results(self):
        apogee = max(h['h'] for h in self.history) if self.history else 0
        max_vel = max(h['v'] for h in self.history) if self.history else 0
        return {
            "apogee": apogee,
            "max_vel": max_vel,
            "flight_time": self.time
        }
