"""
Skill: Auto-CAD Exporter
Generuje instrukcje CNC i profil 2D SVG dyszy i ziarna na podstawie profilu JSON.
"""

import sys
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from core.engine_model import EngineModel

def export_cad():
    print("🛠️ Skill: Auto-CAD Exporter uaktywniony.")
    em = EngineModel.from_profile("orzel7")
    
    # Krok 1: Dysza (Machining Instructions)
    d_th = em._nozzle.get("throat_diameter_mm", 16.0)
    d_ex = em._nozzle.get("exit_diameter_mm", 32.0)
    
    out_dir = ROOT / "cad_exports"
    out_dir.mkdir(exist_ok=True)
    
    inst_path = out_dir / "nozzle_machining_instructions.txt"
    with open(inst_path, "w", encoding="utf-8") as f:
        f.write(f"=== INSTRUKCJA TOCZENIA CNC - DYSZA ORZEŁ 7 ===\n")
        f.write(f"Materiał: Stal S235 / Grafit\n")
        f.write(f"1. Średnica gardzieli (D_th): {d_th:.1f} mm\n")
        f.write(f"2. Średnica wylotu (D_ex): {d_ex:.1f} mm\n")
        f.write(f"3. Kąt zbieżny: 45 stopni\n")
        f.write(f"4. Kąt rozbieżny: 15 stopni\n")
        f.write(f"UWAGA: Polerować gardziel do chropowatości Ra=1.6\n")
        
    print(f"   [Dysza] Wygenerowano instrukcje CNC: {inst_path.name}")
    
    # Krok 2: Ziarno paliwowe (SVG Profile)
    od = em._grain.get("outer_diameter_mm", 53.0)
    id = em._grain.get("initial_port_diameter_mm", 11.0)
    
    svg_path = out_dir / "grain_profile.svg"
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(f'<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">\n')
        f.write(f'  <circle cx="100" cy="100" r="{od}" fill="lightgray" stroke="black" stroke-width="2"/>\n')
        f.write(f'  <circle cx="100" cy="100" r="{id}" fill="white" stroke="black" stroke-width="2"/>\n')
        f.write(f'</svg>\n')
        
    print(f"   [Ziarno] Wygenerowano profil 2D SVG: {svg_path.name}")
    print("✅ Gotowe.")

if __name__ == "__main__":
    export_cad()
