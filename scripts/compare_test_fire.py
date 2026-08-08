"""
Skill: Test Stand Data Matcher
Kalibruje współczynnik regresji a (Marxman) w EngineModel na podstawie danych z hamowni.
"""

import sys
import numpy as np
from pathlib import Path
from scipy.optimize import minimize

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from core.engine_model import EngineModel

def load_or_mock_test_data():
    """Wczytuje CSV lub tworzy mocka jeśli nie ma pliku z hamowni"""
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    test_file = data_dir / "test_fire_01.csv"
    
    if not test_file.exists():
        print("   Tworzenie sztucznych danych hamowni do kalibracji...")
        # Zależność T=5s, Peak 900N, powolny spadek
        t = np.linspace(0, 5.0, 50)
        f = 900 * np.exp(-0.1 * t) * (1 - np.exp(-10 * t))
        np.savetxt(test_file, np.column_stack((t, f)), delimiter=",", header="Time_s,Thrust_N")
        
    data = np.loadtxt(test_file, delimiter=",", skiprows=1)
    return data[:, 0], data[:, 1]

def compare_test_fire():
    print("🔥 Skill: Test Stand Data Matcher uaktywniony.")
    t_test, f_test = load_or_mock_test_data()
    
    print("   Uruchamianie auto-kalibracji współczynnika regresji (Marxman 'a')...")
    em_base = EngineModel.from_profile("orzel7")
    
    def objective(x):
        # x to skalar, mnożnik dla bazowego marxman_a (0.15e-4)
        multiplier = x[0]
        em = EngineModel.from_profile("orzel7")
        em._propellant_db["SP-1a"]["marxman_a"] *= multiplier
        
        try:
            report = em.simulate()
            # Interp to same time grid
            f_sim = np.interp(t_test, [p.time_s for p in report.curve], [p.thrust_n for p in report.curve])
            # RMSE
            rmse = np.sqrt(np.mean((f_test - f_sim)**2))
            return rmse
        except Exception:
            return 1e6
            
    res = minimize(objective, [1.0], bounds=[(0.5, 2.0)], method='L-BFGS-B')
    
    best_multiplier = res.x[0]
    best_a = em_base._propellant_db["SP-1a"]["marxman_a"] * best_multiplier
    
    print(f"✅ Kalibracja zakończona (RMSE: {res.fun:.2f} N)")
    print(f"   Znaleziono optymalne a = {best_a:.2e} (skorygowano o x{best_multiplier:.2f})")
    print(f"   Teraz możesz zaktualizować config/engine_profiles/orzel7.json wpisując to nowe 'a'.")

if __name__ == "__main__":
    compare_test_fire()
