import math
from engine.roast_events import RoastPhase


class PhysicsEngine:
    def __init__(self):
        self.ambient_temp = 30.0
        self.bean_temp = 215.0
        self.env_temp = 230.0
        self.drum_temp = 220.0
        self.time_sec = 0

    def step(self, gas: float = 65, fan: float = 60, dt: int = 5):
        self.time_sec += dt

        heat_input = gas * 0.055
        cooling = fan * 0.018
        thermal_pull = (self.env_temp - self.bean_temp) * 0.018

        if self.time_sec < 90:
            self.bean_temp -= 6.4 * (dt / 5)
        else:
            self.env_temp += (heat_input - cooling) * 0.35
            self.bean_temp += thermal_pull + heat_input - cooling

        self.bean_temp = max(30, min(self.bean_temp, 240))
        self.env_temp = max(self.bean_temp + 8, min(self.env_temp, 260))

        return {
            "time": self.time_sec,
            "bt": self.bean_temp,
            "et": self.env_temp,
            "ror": self.calculate_ror(),
            "phase": self.phase_at(),
        }

    def calculate_ror(self):
        t = self.time_sec / 60
        if t < 1.5:
            return -35 + t * 20
        return max(3.0, 18 * math.exp(-(t - 1.5) / 6))

    def phase_at(self):
        bt = self.bean_temp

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