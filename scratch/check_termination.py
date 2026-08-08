import sys; sys.path.insert(0,'.')
from core.engine_model import EngineModel

em = EngineModel.from_profile('orzel7')
r = em.simulate()

last = r.curve[-5:]
print("Ostatnie 5 krokow symulacji:")
print("t(s)    F(N)    Pc(bar)  mdot_ox   port(mm)  m_l(kg)")
for p in last:
    print(f"{p.time_s:.3f}  {p.thrust_n:7.1f}  {p.chamber_pressure_pa/1e5:6.2f}  {p.mdot_ox_kgs:.5f}  {p.port_diameter_m*1000:7.2f}")

print()
grain_r_outer = em._grain["outer_diameter_mm"] / 2
grain_r_port_final = r.curve[-1].port_diameter_m * 1000 / 2
print(f"Grain r_outer: {grain_r_outer:.2f} mm")
print(f"Port r_final:  {grain_r_port_final:.2f} mm")

# Check why loop ended
if abs(grain_r_port_final - grain_r_outer) < 1.0:
    print("KONIEC: port osiagl granice OD ziarna (burnthrough)!")
else:
    print("KONIEC: prawdopodobnie skonczyl sie utleniacz m_l <= 0.01 kg")

print()
# Estimate what mass was actually consumed
total_mdot_int = sum(p.mdot_ox_kgs * 0.005 for p in r.curve)
print(f"Utleniacz skonsumowany (integracja): {total_mdot_int:.3f} kg")
print(f"Utleniacz poczatkowy:                {em._tank['oxidizer_mass_kg']:.3f} kg")
print(f"Stosunek:                            {total_mdot_int/em._tank['oxidizer_mass_kg']*100:.1f}%")
