from dataclasses import dataclass


@dataclass
class TargetPoint:
    time: int
    bt: float
    label: str


@dataclass
class TargetCurve:
    seconds: list[int]
    bt: list[float]
    et: list[float]
    ror: list[float]


@dataclass
class TargetProfile:
    name: str
    objective: str
    points: list[TargetPoint]
    curve: TargetCurve


class TargetEngine:
    def build_target(
        self,
        machine: dict,
        bean: dict,
        objective: str = "medium",
    ) -> TargetProfile:
        targets = machine["targets"]
        recommended = bean["recommended"]

        drop_bt = recommended.get("medium_drop", targets["medium_drop_bt"])
        drop_time = 720

        if objective == "light":
            drop_bt = recommended.get("light_drop", targets["light_drop_bt"])
            drop_time = 690

        if objective == "dark":
            drop_bt = recommended.get("dark_drop", targets["dark_drop_bt"])
            drop_time = 900

        points = [
            TargetPoint(0, targets["charge_bt"], "Charge"),
            TargetPoint(targets["turning_point_time"], targets["turning_point_bt"], "Turning Point"),
            TargetPoint(targets["dry_end_time"], targets["dry_end_bt"], "Dry End"),
            TargetPoint(targets["first_crack_time"], targets["first_crack_bt"], "First Crack Start"),
            TargetPoint(drop_time, drop_bt, "Drop"),
        ]

        curve = self._build_curve(points)

        return TargetProfile(
            name=f"{bean['name']} on {machine['name']}",
            objective=objective,
            points=points,
            curve=curve,
        )

    def _build_curve(self, points: list[TargetPoint]) -> TargetCurve:
        seconds = []
        bt_values = []

        for index in range(len(points) - 1):
            start = points[index]
            end = points[index + 1]

            duration = end.time - start.time

            if duration <= 0:
                continue

            for step in range(duration):
                sec = start.time + step
                ratio = step / duration
                bt = start.bt + (end.bt - start.bt) * ratio

                seconds.append(sec)
                bt_values.append(bt)

        seconds.append(points[-1].time)
        bt_values.append(points[-1].bt)

        et_values = self._build_et_curve(bt_values)
        ror_values = self._build_ror_curve(seconds, bt_values)

        return TargetCurve(
            seconds=seconds,
            bt=bt_values,
            et=et_values,
            ror=ror_values,
        )

    def _build_et_curve(self, bt_values: list[float]) -> list[float]:
        et_values = []

        for bt in bt_values:
            et_values.append(bt + 25)

        return et_values

    def _build_ror_curve(
        self,
        seconds: list[int],
        bt_values: list[float],
    ) -> list[float]:
        ror_values = []

        previous_bt = bt_values[0]

        for index, bt in enumerate(bt_values):
            if index == 0:
                ror_values.append(0.0)
                continue

            dt = seconds[index] - seconds[index - 1]
            if dt <= 0:
                ror_values.append(ror_values[-1])
                continue

            ror = (bt - previous_bt) / dt * 60
            ror_values.append(ror)

            previous_bt = bt

        return ror_values