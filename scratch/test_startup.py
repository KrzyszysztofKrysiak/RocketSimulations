import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.engine_model import EngineModel
import matplotlib.pyplot as plt

em = EngineModel.from_profile("orzel7")

# test default
report1 = em.simulate()

# test with P_atm
# We will temporarily monkeypatch the simulate method or just edit the file and revert if it fails.
