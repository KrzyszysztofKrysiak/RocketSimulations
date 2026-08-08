def compute_cg(components):
    total_mass = sum(c.mass for c in components)
    if total_mass == 0:
        return 0

    return sum(c.mass * c.position for c in components) / total_mass
