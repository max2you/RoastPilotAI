from engine.phase_engine import PhaseEngine
from models.roast_state import RoastState


def test_phase_engine_maillard_early():
    phase = PhaseEngine().evaluate(RoastState(time=360, bt=150.2))
    assert phase == "Maillard Early"


def test_phase_engine_development_medium():
    phase = PhaseEngine().evaluate(RoastState(time=800, bt=218.0))
    assert phase == "Development Medium"