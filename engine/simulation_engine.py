import json
from pathlib import Path


class SimulationEngine:
    def __init__(self, profile_path: str):
        self.profile = json.loads(Path(profile_path).read_text())
        self.points = [
            self.profile["events"]["charge"],
            self.profile["events"]["tp"],
            self.profile["events"]["dry_end"],
            self.profile["events"]["first_crack"],
            self.profile["events"]["drop"],
        ]

    def bt_at(self, sec: int) -> float:
        for i in range(len(self.points) - 1):
            a = self.points[i]
            b = self.points[i + 1]

            if a["time"] <= sec <= b["time"]:
                ratio = (sec - a["time"]) / (b["time"] - a["time"])
                return a["bt"] + (b["bt"] - a["bt"]) * ratio

        return self.points[-1]["bt"]

    def et_at(self, sec: int) -> float:
        bt = self.bt_at(sec)
        return bt + 18

    def ror_at(self, sec: int) -> float:
        now = self.bt_at(sec)
        prev = self.bt_at(max(0, sec - 30))
        return (now - prev) / 30 * 60

    def phase_at(self, sec: int) -> str:
        if sec < 90:
            return "Charge → TP"
        if sec < 300:
            return "Drying"
        if sec < 570:
            return "Maillard"
        if sec < 702:
            return "Development"
        return "Drop"