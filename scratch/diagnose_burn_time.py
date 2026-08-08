import sys; sys.path.insert(0,'.')
from core.engine_model import EngineModel
from core.blowdown import n2o_vapor_pressure_pa, n2o_liquid_density
import math

em = EngineModel.from_profile('orzel7')

T_tank = em._tank["initial_temperature_K"]
P_tank = n2o_vapor_pressure_pa(T_tank)
rho_l = n2o_liquid_density(T_tank)
m_n2o = em._tank["oxidizer_mass_kg"]
pc_target = em._propulsion["initial_pressure_bar"] * 1e5

inj = em.profile["injector"]
CdA = inj["Cd"] * inj["A_orifice_mm2"] * 1e-6
dP_avg = (P_tank - pc_target) * 0.6  # average blowdown deltaP

mdot_avg = CdA * math.sqrt(2 * rho_l * dP_avg)
t_est = m_n2o / mdot_avg

print("=== ANALIZA CZASU SPALANIA ===")
print(f"P_tank initial:  {P_tank/1e5:.1f} bar")
print(f"rho_l N2O:       {rho_l:.1f} kg/m3")
print(f"CdA injectora:   {CdA*1e6:.2f} mm2")
print(f"deltaP (init):   {(P_tank-pc_target)/1e5:.1f} bar")
print(f"deltaP (sredni): {dP_avg/1e5:.1f} bar")
print(f"mdot_ox sredni:  {mdot_avg:.4f} kg/s")
print(f"m_n2o:           {m_n2o:.3f} kg")
print(f"t_burn estym:    {t_est:.2f} s")
print(f"t_burn cel:      {em._propulsion['target_burn_time_s']} s")
print()
# What CdA would give target burn time?
t_target = em._propulsion["target_burn_time_s"]
mdot_needed = m_n2o / t_target
cda_needed = mdot_needed / math.sqrt(2 * rho_l * dP_avg)
print(f"Aby uzyskac {t_target}s, potrzeba:")
print(f"  mdot_ox:  {mdot_needed:.4f} kg/s")
print(f"  CdA:      {cda_needed*1e6:.2f} mm2")
print(f"  (vs obecne {CdA*1e6:.2f} mm2 - {CdA/cda_needed:.1f}x za duze)")
print()
# Ullage check
print("=== ANALIZA ULLAGE ===")
vol_L = em._tank["volume_L"]
ullage = em._tank["ullage_fraction"]
vol_liquid = m_n2o / rho_l * 1000  # L
vol_ullage = vol_L - vol_liquid
ullage_actual = vol_ullage / vol_L
print(f"Objetosc butli:  {vol_L} L")
print(f"Ciecz N2O:       {vol_liquid:.3f} L")
print(f"Ullage faktyczny:{ullage_actual*100:.1f}%  (w JSON: {ullage*100:.0f}%)")
if ullage_actual > 0.5:
    print(f"UWAGA: Ullage {ullage_actual*100:.0f}% jest bardzo duze! Masa N2O za mala?")
