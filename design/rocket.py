from .mass import compute_cg
from .aerodynamics import compute_cp

class Rocket:
    def __init__(self, diameter):
        self.components = []
        self.diameter = diameter

    def add(self, component):
        self.components.append(component)

    def total_oxidizer_mass(self):
        return sum(getattr(c, 'oxidizer_mass', 0.0) for c in self.components)

    def mass_dry(self):
        return sum(c.mass for c in self.components)

    def mass_wet(self):
        return self.mass_dry() + self.total_oxidizer_mass()

    def cg(self):
        # Weighted CG of components (assumed dry) + oxidizer contribution
        dry_mass = self.mass_dry()
        if dry_mass == 0: return 0
        numerator = sum(c.mass * c.position for c in self.components)
        
        # Add oxidizer contribution (assumed centered in BodyTube)
        for c in self.components:
            if hasattr(c, 'oxidizer_mass'):
                numerator += c.oxidizer_mass * c.position
                
        return numerator / self.mass_wet()

    def cp(self):
        return compute_cp(self.components, self.diameter)

    def stability_margin(self):
        if self.diameter == 0: return 0
        return (self.cp() - self.cg()) / self.diameter

    def evaluate(self):
        """Returns key metrics for optimization"""
        from .simulation import FlightSimulation
        sim = FlightSimulation(self, fuel_mass=self.total_oxidizer_mass())
        results = sim.run()
        return {
            "apogee": results["apogee"],
            "stability": self.stability_margin(),
            "mass": self.mass_wet()
        }
