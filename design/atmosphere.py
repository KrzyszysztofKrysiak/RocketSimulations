import math

def get_density(altitude):
    """
    ISA (International Standard Atmosphere) simplified model
    Rho = Rho0 * exp(-h / H)
    """
    rho0 = 1.225  # sea level [kg/m^3]
    h_scale = 8500  # scale height [m]
    return rho0 * math.exp(-max(0, altitude) / h_scale)

def get_gravity(altitude):
    return 9.80665 # Simplified
