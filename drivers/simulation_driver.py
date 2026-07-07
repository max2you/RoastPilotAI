from engine.heat_balance_engine import HeatBalanceEngine
from models.roast_state import RoastState


class SimulationDriver:
    def __init__(self):
        self.engine = HeatBalanceEngine()

    def next(self, gas: float, fan: float) -> RoastState:
        s = self.engine.step(gas=gas, fan=fan)

        return RoastState(
            time=s.time,
            bt=s.bt,
            et=s.et,
            ror=s.ror,
            gas=s.gas,
            fan=s.fan,
            phase=s.phase,
            bean_surface_temp=s.bean_surface_temp,
            bean_core_temp=s.bean_core_temp,
            drum_wall_temp=s.drum_wall_temp,
            burner_temp=s.burner_temp,
        )

    def reset(self):
        self.engine = HeatBalanceEngine()