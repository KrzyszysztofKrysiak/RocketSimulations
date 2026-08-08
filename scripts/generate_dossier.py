"""
Skill: Auto-Dossier
Aktualizuje dokumentację Orzel7_Master_Dossier.md na podstawie aktualnych wyników symulacji.
"""

import os
import sys
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from core.engine_model import EngineModel

def generate_dossier():
    print("🚀 Skill: Auto-Dossier uaktywniony.")
    
    # 1. Oblicz parametry
    print("   Obliczanie fizyki (EngineModel)...")
    em = EngineModel.from_profile("orzel7")
    report = em.simulate()
    
    L_mm = em._grain["length_mm"]
    D_i = em._grain.get("initial_port_diameter_mm", 11.0)
    D_th = em._nozzle.get("throat_diameter_mm", 16.0)
    D_e = em._nozzle.get("exit_diameter_mm", 32.0)
    m_fuel = report.fuel_consumed_kg
    m_ox = report.ox_consumed_kg
    V_tank = em._tank.get("volume_L", 7.5)
    
    I_tot = report.total_impulse_ns
    I_sp = report.avg_isp_s
    OF_avg = report.avg_of
    P_max = report.peak_pc_bar
    delta_p = em._propulsion.get("initial_pressure_bar", 65.0) - P_max # Uproszczenie
    
    # 2. Czytanie pliku
    dossier_path = ROOT / "Orzel7" / "Orzel7_Master_Dossier.md"
    if not dossier_path.exists():
        print(f"BŁĄD: Nie znaleziono {dossier_path}")
        return
        
    with open(dossier_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # 3. Zastępowanie w tabeli za pomocą regex
    def replace_in_table(text, param_name, new_val):
        # Szuka linii z parametrem i podmienia wartość w 3 kolumnie
        pattern = rf"(\|\s*[^|]*{param_name}[^|]*\|\s*)(\*\*?[0-9\.]+.*?)(?=\s*\|)"
        return re.sub(pattern, rf"\g<1>**{new_val:.1f}** ", text)

    content = replace_in_table(content, "Długość ziarna", L_mm)
    content = replace_in_table(content, "Średnica kanału", D_i)
    content = replace_in_table(content, "Masa paliwa", m_fuel)
    content = replace_in_table(content, "Średnica gardzieli", D_th)
    content = replace_in_table(content, "Masa utleniacza", m_ox)
    content = replace_in_table(content, "Objętość butli", V_tank)
    content = replace_in_table(content, "Impuls Całkowity", I_tot)
    content = replace_in_table(content, "Średni Impuls", I_sp)
    content = replace_in_table(content, "Średni stosunek", OF_avg)
    content = replace_in_table(content, "Ciśnienie szczytowe", P_max)

    with open(dossier_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    print(f"   Zaktualizowano plik: {dossier_path.name} najnowszymi danymi.")
    print("✅ Gotowe.")

if __name__ == "__main__":
    generate_dossier()
