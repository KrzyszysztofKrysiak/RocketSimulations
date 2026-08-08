"""
Analiza co naprawde limituje czas spalania:
- utleniacz (m_l konczy sie wczesniej)
- parafina (port osiaga r_outer wczesniej)

Plus sensitivity: co sie stanie jesli zmienimy mase parafiny vs mase N2O.
"""
import sys; sys.path.insert(0,'.')
from core.engine_model import EngineModel
from core.blowdown import n2o_vapor_pressure_pa, n2o_liquid_density
import math, copy

em = EngineModel.from_profile('orzel7')

# === 1. DIAGNOZA: co konczy spalanie? ===
r = em.simulate()
last = r.curve[-1]
r_outer = em._grain["outer_diameter_mm"] / 2
r_port_final = last.port_diameter_m * 1000 / 2

print("=== CO KONCZY SPALANIE? ===")
print(f"  r_port final: {r_port_final:.2f} mm  (OD/2 = {r_outer:.2f} mm)")
print(f"  Margines do burnthrough: {r_outer - r_port_final:.2f} mm")
if r_outer - r_port_final > 2:
    print("  -> UTLENIACZ wyczerpuje sie PRZED spaleniem ziarna!")
    print("  -> Dodanie wiecej parafiny NIE przedluzy czasu spalania.")
else:
    print("  -> ZIARNO spala sie do OD — burnthrough jest limitem.")

# Masa parafiny
r_o = em.grain_od_m / 2
r_i_init = em.grain_id_m / 2
r_i_final = last.port_diameter_m / 2
rho_f = em.fuel_density
L = em.grain_length_m
m_paraffin_init = rho_f * math.pi * (r_o**2 - (em.grain_id_m/2)**2) * L
m_paraffin_burned = rho_f * math.pi * (r_i_final**2 - r_i_init**2) * L
m_paraffin_unused = m_paraffin_init - m_paraffin_burned

print(f"\n=== BILANS PARAFINY ===")
print(f"  Masa poczatkowa:  {m_paraffin_init*1000:.1f} g")
print(f"  Masa spalona:     {m_paraffin_burned*1000:.1f} g")
print(f"  NIESPALONA reszta:{m_paraffin_unused*1000:.1f} g  ({m_paraffin_unused/m_paraffin_init*100:.0f}%)")

print(f"\n=== BILANS N2O ===")
m_ox_total = em._tank["oxidizer_mass_kg"]
m_ox_consumed = sum(p.mdot_ox_kgs * em._sim.get("dt",0.005) for p in r.curve)
print(f"  Masa poczatkowa:  {m_ox_total*1000:.1f} g")
print(f"  Masa skonsumowana:{m_ox_consumed*1000:.1f} g")
print(f"  Wsad/Spalenie OF: {m_ox_consumed/max(m_paraffin_burned,0.001):.2f}  (cel: {em._propulsion['OF_ratio']})")

# === 2. CO FAKTYCZNIE POMOZE? ===
print("\n" + "="*50)
print("=== CO PRZEDLUZY CZAS SPALANIA? ===")
print("="*50)

# Opcja A: wiecej N2O
for extra_n2o in [0.3, 0.5, 0.8]:
    profile_mod = copy.deepcopy(em.profile)
    profile_mod["tank"]["oxidizer_mass_kg"] += extra_n2o
    em2 = EngineModel(profile_mod)
    r2 = em2.simulate()
    print(f"  +{extra_n2o:.1f} kg N2O -> burn time: {r2.burn_time_s:.2f}s  (Avg F: {r2.avg_thrust_n:.0f}N)")

print()
# Opcja B: dluzsze ziarno
for extra_L_mm in [50, 100, 150]:
    profile_mod = copy.deepcopy(em.profile)
    profile_mod["grain"]["length_mm"] += extra_L_mm
    em3 = EngineModel(profile_mod)
    r3 = em3.simulate()
    print(f"  +{extra_L_mm}mm ziarna -> burn time: {r3.burn_time_s:.2f}s  (Avg F: {r3.avg_thrust_n:.0f}N, OF={r3.avg_of:.1f})")

print()
# Opcja C: wiekszy OD ziarna (grubsza parafina)
for extra_od_mm in [5, 10, 20]:
    profile_mod = copy.deepcopy(em.profile)
    profile_mod["grain"]["outer_diameter_mm"] += extra_od_mm
    em4 = EngineModel(profile_mod)
    r4 = em4.simulate()
    print(f"  +{extra_od_mm}mm OD ziarna -> burn time: {r4.burn_time_s:.2f}s  (Avg F: {r4.avg_thrust_n:.0f}N, OF={r4.avg_of:.1f})")
