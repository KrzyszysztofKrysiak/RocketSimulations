"""
Skill: Git Auto-Commit
Automatycznie tworzy nowy commit po pomyślnej optymalizacji.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from core.engine_model import EngineModel

def git_auto_commit():
    print("📦 Skill: Git Auto-Commit uaktywniony.")
    
    try:
        em = EngineModel.from_profile("orzel7")
        report = em.simulate()
        I_sp = report.avg_isp_s
        SF = report.validation.structural.safety_factor if report.validation.structural else 0
        I_tot = report.total_impulse_ns
        
        msg = f"Auto-Opt: Zoptymalizowano config. Isp={I_sp:.1f}s, I_tot={I_tot:.1f}Ns, SF={SF:.2f}"
        
        # Git commands
        subprocess.run(["git", "add", "config/engine_profiles/orzel7.json"], cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(["git", "commit", "-m", msg], cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print(f"✅ Git commit utworzony: '{msg}'")
    except subprocess.CalledProcessError as e:
        print("BŁĄD: Repozytorium Git nie jest zainicjowane lub brak zmian do zatwierdzenia.")
    except Exception as e:
        print(f"BŁĄD: {e}")

if __name__ == "__main__":
    git_auto_commit()
