from dataclasses import dataclass
from engine.roast_events import RoastPhase


@dataclass
class HeatBalanceState:
    time: int
    gas: float
    fan: float
    burner_temp: float
    drum_wall_temp: float
    et: float
    bean_surface_temp: float
    bean_core_temp: float
    bt: float
    ror: float
    phase: str


class HeatBalanceEngine:
    def __init__(self):
        self.time_sec = 0

        self.burner_temp = 650.0
        self.drum_wall_temp = 215.0
        self.et = 225.0

        self.bean_surface_temp = 30.0
        self.bean_core_temp = 30.0

        self.bt = 215.0
        self.previous_bt = self.bt

    def step(self, gas: float = 65.0, fan: float = 60.0, dt: int = 5) -> HeatBalanceState:
        self.time_sec += dt

        t = self.time_sec

        # --- Target curve for Brazil 4kg demo ---
        # Charge 0:00 = 215C
        # TP     1:30 = 100C
        # Dry    6:00 = 150C
        # FC     10:00 = 196.5C
        # Light  11:30 = 207C
        # Medium 14:00 = 217C
        # Dark   16:00 = 222C
        bt_target = self._target_bt(t)

        # Smooth BT toward target so curve is not too rigid
        self.bt += (bt_target - self.bt) * 0.42

        # ET follows control profile and sits above BT most of the time
        gas_factor = gas / 100.0
        fan_factor = fan / 100.0

        et_target = self.bt + 28 + gas_factor * 22 - fan_factor * 18

        # after FC, ET should be able to flatten or fall when gas is low / fan high
        if t > 600:
            et_target -= (t - 600) * 0.035

        self.et += (et_target - self.et) * 0.18

        self.drum_wall_temp += ((self.et + 12) - self.drum_wall_temp) * 0.08
        self.burner_temp += ((320 + gas_factor * 480) - self.burner_temp) * 0.04

        self.bean_surface_temp = self.bt + 8
        self.bean_core_temp = self.bt - 3

        ror = (self.bt - self.previous_bt) / dt * 60
        self.previous_bt = self.bt

        return HeatBalanceState(
            time=self.time_sec,
            gas=gas,
            fan=fan,
            burner_temp=self.burner_temp,
            drum_wall_temp=self.drum_wall_temp,
            et=self.et,
            bean_surface_temp=self.bean_surface_temp,
            bean_core_temp=self.bean_core_temp,
            bt=self.bt,
            ror=ror,
            phase=self.phase_at(self.bt),
        )

    def _target_bt(self, t: int) -> float:
        points = [
            (0, 215.0),
            (90, 100.0),
            (360, 150.0),
            (600, 196.5),
            (690, 207.0),
            (840, 217.0),
            (960, 222.0),
            (1140, 224.0),
        ]

        for i in range(len(points) - 1):
            t1, bt1 = points[i]
            t2, bt2 = points[i + 1]

            if t1 <= t <= t2:
                ratio = (t - t1) / (t2 - t1)
                return bt1 + (bt2 - bt1) * ratio

        return points[-1][1]

    def phase_at(self, bt: float) -> str:
        if self.time_sec < 90:
            return RoastPhase.CHARGE_TO_TP.value
        if bt < 150:
            return RoastPhase.DRYING.value
        if bt < 196.5:
            return RoastPhase.MAILLARD.value
        if bt < 203:
            return RoastPhase.FIRST_CRACK.value
        if bt < 224:
            return RoastPhase.DEVELOPMENT.value
        return RoastPhase.DROP.value