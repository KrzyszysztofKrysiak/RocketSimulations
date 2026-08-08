import math

class Component:
    def __init__(self, name, mass, position):
        self.name = name
        self.mass = mass          # [kg]
        self.position = position  # [m] from tip of nose
        self.length = 0.0

class NoseCone(Component):
    def __init__(self, name, length, mass):
        # Conic nose CG is 2/3 of its length from tip
        super().__init__(name, mass, position=0.666 * length)
        self.length = length

    def cn(self):
        # Barrowman CN slope for nose is always 2.0
        return 2.0

    def cp(self):
        # Barrowman CP for conical nose
        return 0.666 * self.length

class BodyTube(Component):
    def __init__(self, name, length, diameter, mass, rel_position):
        super().__init__(name, mass, position=rel_position + length / 2)
        self.length = length
        self.diameter = diameter
        self.rel_position = rel_position
        self.oxidizer_mass = 0.0

    def cn(self):
        # Body tube CN slope is negligible at low alpha
        return 0.0

    def cp(self):
        return self.rel_position + self.length / 2

class FinSet(Component):
    def __init__(self, name, n, cr, ct, span, xb, mass):
        """
        n: number of fins
        cr: root chord
        ct: tip chord
        span: fin span (height)
        xb: distance from nose tip to fin root leading edge
        """
        # Apparent CG of fin set
        super().__init__(name, mass, position=xb + cr/2)
        self.n = n
        self.cr = cr
        self.ct = ct
        self.span = span
        self.xb = xb
        self.shape = "Trapezoidal"
        self.length = cr # length of root

    def area(self):
        # Area of ONE fin
        return 0.5 * (self.cr + self.ct) * self.span

    def mac(self):
        # Mean Aerodynamic Chord
        return (2/3) * (self.cr + self.ct - (self.cr * self.ct) / (self.cr + self.ct))

    def cn(self, diameter):
        if diameter == 0: return 0
        # Barrowman CN alpha for fin set
        term1 = (self.n * (self.span / diameter)**2)
        term2 = 1 + math.sqrt(1 + (2 * self.span / (self.cr + self.ct))**2)
        return term1 / term2

    def cp(self):
        # Barrowman Fin CP distance from root leading edge
        term1 = (self.cr + 2 * self.ct) / (3 * (self.cr + self.ct)) * self.cr
        # Approx quarter chord shift
        return self.xb + term1 + 0.25 * self.mac()
