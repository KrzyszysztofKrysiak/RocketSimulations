import random
import copy
from .components import FinSet

def optimize_fin_set(rocket, target_fin_set_name, population_size=100):
    """
    Focused optimization on a specific fin set to find best stability/drag balance.
    """
    best_variant = None
    max_apogee = -1
    
    for _ in range(population_size):
        variant = copy.deepcopy(rocket)
        
        # Find the specific fin set by name
        target_fin = next((c for c in variant.components if c.name == target_fin_set_name), None)
        if not target_fin: continue
            
        # Randomize only THIS fin set
        target_fin.cr = random.uniform(0.1, 0.3)
        target_fin.ct = random.uniform(0.02, 0.15)
        target_fin.span = random.uniform(0.05, 0.25)
        target_fin.xb = random.uniform(target_fin.xb - 0.2, target_fin.xb + 0.1) # Local search
        
        metrics = variant.evaluate()
        
        # Constraint: Stability must be healthy
        if 1.2 <= metrics["stability"] <= 2.0:
            if metrics["apogee"] > max_apogee:
                max_apogee = metrics["apogee"]
                best_variant = variant
                
    return best_variant if best_variant else rocket

def optimize_rocket(base_rocket, population_size=50):
    """
    Global random exploration to find Pareto-optimal configurations.
    """
    # ... (existing logic)
    pass
