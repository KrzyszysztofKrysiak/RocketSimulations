from design import Rocket, NoseCone, BodyTube, FinSet, Simulation, optimize_fin_position

def run_zorza_analysis():
    # 1. Initialize Rocket (100mm diameter)
    zorza = Rocket(diameter=0.1)

    # 2. Add Components
    # Nose: 0.3m, 0.5kg
    zorza.add(NoseCone("Main Nose", length=0.3, mass=0.5))
    
    # Body: 1.2m, 4.0kg, starts after nose
    zorza.add(BodyTube("Main Frame", length=1.2, diameter=0.1, mass=4.0, rel_position=0.3))
    
    # Fins: 4 fins, Root Chord 0.15, Tip Chord 0.05, Span 0.1, at 1.4m from nose tip
    zorza.add(FinSet("Stability Fins", n=4, cr=0.15, ct=0.08, span=0.1, xb=1.4, mass=0.8))

    # 3. Initial Simulation
    sim = Simulation(zorza)
    print("BEFORE OPTIMIZATION:")
    sim.run()

    # 4. Optimize Fin Position
    print("\nOptimizing fin position for 1.5 cal margin...")
    optimize_fin_position(zorza, target_margin=1.5)

    # 5. Final Results
    print("\nAFTER OPTIMIZATION:")
    sim.run()

if __name__ == "__main__":
    run_zorza_analysis()
