from dataclasses import dataclass
from engine.roast_events import RoastPhase


@dataclass
class ThermalState:
    time: int
    gas: float
    fan: float
    drum_temp: float
    air_temp: float
    bean_surface_temp: float
    bean_core_temp: float
    probe_bt: float
    ror: float
    phase: str


class ThermalModel:
    def __init__(self):
        self.time_sec = 0

        self.ambient_temp = 30.0

        self.gas = 65.0
        self.fan = 60.0

        self.drum_temp = 225.0
        self.air_temp = 230.0
        self.bean_surface_temp = 215.0
        self.bean_core_temp = 215.0

        self.previous_bt = self.bean_core_temp

    def step(self, gas: float = 65.0, fan: float = 60.0, dt: int = 5) -> ThermalState:
        self.time_sec += dt
        self.gas = gas
        self.fan = fan

        heat_from_gas = gas * 0.10
        airflow_cooling = fan * 0.035

        # Drum stores heat, then slowly gives heat to air and beans
        self.drum_temp += (heat_from_gas - airflow_cooling) * 0.18
        self.drum_temp = max(80.0, min(self.drum_temp, 280.0))

        # Hot air follows drum but is pulled down by fan
        self.air_temp += (self.drum_temp - self.air_temp) * 0.08
        self.air_temp -= airflow_cooling * 0.10
        self.air_temp = max(50.0, min(self.air_temp, 270.0))

        # Bean surface reacts faster
        surface_gain = (self.air_temp - self.bean_surface_temp) * 0.045
        drum_radiation = (self.drum_temp - self.bean_surface_temp) * 0.018

        # First 90 sec: bean probe drops toward TP because cold bean mass absorbs heat
        if self.time_sec <= 90:
            self.bean_surface_temp -= 5.9 * (dt / 5)
            self.bean_core_temp -= 6.4 * (dt / 5)
        else:
            self.bean_surface_temp += surface_gain + drum_radiation

            # Bean core lags behind surface
            core_gain = (self.bean_surface_temp - self.bean_core_temp) * 0.035
            self.bean_core_temp += core_gain

        self.bean_surface_temp = max(30.0, min(self.bean_surface_temp, 245.0))
        self.bean_core_temp = max(30.0, min(self.bean_core_temp, 240.0))

        probe_bt = self.bean_core_temp

        ror = (probe_bt - self.previous_bt) / dt * 60
        self.previous_bt = probe_bt

        return ThermalState(
            time=self.time_sec,
            gas=gas,
            fan=fan,
            drum_temp=self.drum_temp,
            air_temp=self.air_temp,
            bean_surface_temp=self.bean_surface_temp,
            bean_core_temp=self.bean_core_temp,
            probe_bt=probe_bt,
            ror=ror,
            phase=self.phase_at(probe_bt),
        )

    def phase_at(self, bt: float) -> str:
        if self.time_sec < 90:
            return RoastPhase.CHARGE_TO_TP.value
        if bt < 155:
            return RoastPhase.DRYING.value
        if bt < 197:
            return RoastPhase.MAILLARD.value
        if bt < 203:
            return RoastPhase.FIRST_CRACK.value
        if bt < 224:
            return RoastPhase.DEVELOPMENT.value
        if bt < 230:
            return RoastPhase.SECOND_CRACK.value
        return RoastPhase.DROP.value