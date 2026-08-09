from pathlib import Path

import pytest

from zorza_sim.params import Params

REPO_ROOT = Path(__file__).resolve().parents[2]
PARAMS_PATH = REPO_ROOT / "params" / "zorza-mk1.yaml"


@pytest.fixture(scope="session")
def params() -> Params:
    return Params.load(PARAMS_PATH)
