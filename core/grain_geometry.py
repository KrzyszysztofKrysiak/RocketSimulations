"""
ZORZA System — Grain Geometry Models

Calculates regression surface area A_burn(t), geometric properties,
and SVG cross-sections for various solid fuel grain shapes.

Supported geometries:
  - BATES: Classic cylinder with circular port.
  - STAR: Star-shaped port profile.
  - FINOCYL: Cylinder with finned port.
  - END_BURNER: Solid cylinder burning from one end.
  - C_SLOT: Cylinder with a C-shaped slot.
  - MOON_BURNER: Cylinder with an offset circular port.
"""

from __future__ import annotations
import math
from abc import ABC, abstractmethod
import numpy as np


class GrainGeometry(ABC):
    """Abstract base class for fuel grain geometries."""
    
    def __init__(self, outer_diameter_m: float, length_m: float):
        self.D_outer = outer_diameter_m
        self.L = length_m

    @abstractmethod
    def get_burn_area(self, web_distance: float) -> float:
        """Returns burning surface area [m²] at a given web distance regression."""
        pass
        
    @abstractmethod
    def get_port_area(self, web_distance: float) -> float:
        """Returns the cross-sectional area of the port [m²] at a given web distance."""
        pass

    def get_kn_profile(self, max_web: float, throat_area: float, steps: int = 50) -> np.ndarray:
        """
        Returns an array of Kn values (A_burn / A_throat) over the web thickness.
        """
        webs = np.linspace(0, max_web, steps)
        kns = [self.get_burn_area(w) / throat_area for w in webs]
        return np.array(kns)

    def classify_burn_profile(self, max_web: float) -> str:
        """Classify the profile as neutral, progressive, or regressive."""
        a_start = self.get_burn_area(0.0)
        a_end = self.get_burn_area(max_web * 0.95) # just before burnout
        
        ratio = a_end / a_start if a_start > 0 else 1.0
        
        if ratio > 1.05:
            return "Progressive"
        elif ratio < 0.95:
            return "Regressive"
        else:
            return "Neutral"

    @abstractmethod
    def get_svg_cross_section(self, web_distance: float) -> str:
        """Generate SVG path representation of the cross section."""
        pass


class BatesGeometry(GrainGeometry):
    """
    BATES (BAllistic Test and Evaluation System) / Cylindrical Port.
    Standard geometry for ZORZA Orzeł 7.
    """
    
    def __init__(self, outer_diameter_m: float, length_m: float, initial_port_diameter_m: float):
        super().__init__(outer_diameter_m, length_m)
        self.D_port = initial_port_diameter_m

    def get_burn_area(self, web_distance: float) -> float:
        r_port = (self.D_port / 2) + web_distance
        r_outer = self.D_outer / 2
        
        if r_port >= r_outer:
            return 0.0
            
        # Core lateral surface area
        return 2 * math.pi * r_port * self.L

    def get_port_area(self, web_distance: float) -> float:
        r_port = (self.D_port / 2) + web_distance
        r_outer = self.D_outer / 2
        r_port = min(r_port, r_outer)
        return math.pi * (r_port ** 2)

    def get_svg_cross_section(self, web_distance: float) -> str:
        size = 100
        center = size / 2
        r_out_px = (size / 2) * 0.9
        r_port_px = r_out_px * ((self.D_port / 2 + web_distance) / (self.D_outer / 2))
        
        if r_port_px >= r_out_px:
            r_port_px = r_out_px - 0.5  # Just a tiny sliver left
            
        return f'''
        <svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">
            <circle cx="{center}" cy="{center}" r="{r_out_px}" fill="#333" stroke="#F97316" stroke-width="2"/>
            <circle cx="{center}" cy="{center}" r="{r_port_px}" fill="#0A0E1A" />
        </svg>
        '''


class StarGeometry(GrainGeometry):
    """
    Star-shaped inner port geometry. Provide points/valleys.
    (Simplified approximation for SVG and Area).
    """
    
    def __init__(self, outer_diameter_m: float, length_m: float, points: int = 5):
        super().__init__(outer_diameter_m, length_m)
        self.points = points
        # Simplified: area roughly scales neutrally for a well-designed star
        self._initial_perimeter = math.pi * outer_diameter_m * 0.6 
        
    def get_burn_area(self, web_distance: float) -> float:
        # Very simplified approximation for a neutral burning star grain
        r_outer = self.D_outer / 2
        if web_distance >= r_outer:
            return 0.0
        return self._initial_perimeter * self.L

    def get_port_area(self, web_distance: float) -> float:
        return math.pi * (web_distance ** 2) * 2  # Fake approx

    def get_svg_cross_section(self, web_distance: float) -> str:
        # Placeholder SVG
        size = 100
        return f'''
        <svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">
            <circle cx="50" cy="50" r="45" fill="#333" stroke="#F97316" stroke-width="2"/>
            <!-- Star polygon placeholder -->
            <polygon points="50,15 61,35 83,35 65,48 72,70 50,56 28,70 35,48 17,35 39,35" fill="#0A0E1A" />
        </svg>
        '''

# Placeholder classes for future implementation
class FinocylGeometry(StarGeometry): pass
class EndBurnerGeometry(StarGeometry): pass
class CSlotGeometry(StarGeometry): pass
class MoonBurnerGeometry(StarGeometry): pass

