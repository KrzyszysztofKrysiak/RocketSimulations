"""
Analiza trendu O/F w czasie — czy rosnie czy maleje?
Fizycznie w blowdown hybrydowym:
  - mdot_ox maleje (cisnienie butli spada)
  - mdot_fuel maleje (G_ox maleje + rdot maleje)
  - Pytanie: ktore maleje szybciej?
"""
import sys; sys.path.insert(0,'.')
from core.engine_model import EngineModel

em = EngineModel.from_profile('orzel7')
r = em.simulate()

print("t(s)   mdot_ox  mdot_fuel  OF      r_port  tank_P")
print("-"*60)
for p in r.curve[::20]:  # co 20 krokow = co 0.1s
    print(f"{p.time_s:.2f}   {p.mdot_ox_kgs:.5f}   {p.mdot_fuel_kgs:.5f}   {p.of_ratio:6.2f}   {p.port_diameter_m*1000:.1f}mm  {p.tank_pressure_bar:.1f}bar")
