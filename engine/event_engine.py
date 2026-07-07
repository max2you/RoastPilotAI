from engine.event_history import EventHistory
from engine.event_rules import DEFAULT_EVENT_RULES, EventRule
from models.roast_event import EventSource, RoastEventRecord


class EventEngine:
    def __init__(self, rules: list[EventRule] | None = None):
        self.rules = rules or DEFAULT_EVENT_RULES
        self.history = EventHistory()
        self.previous_ror: float | None = None

    def process(
        self,
        timestamp: int,
        bt: float,
        et: float,
        ror: float,
        gas: float,
        fan: float,
    ) -> list[RoastEventRecord]:
        new_events = []

        tp_event = self._detect_turning_point(timestamp, bt, et, ror, gas, fan)
        if tp_event:
            new_events.append(tp_event)

        for rule in self.rules:
            if not rule.auto_enabled:
                continue

            if self.history.has_event(rule.name):
                continue

            if not self._sequence_ready(rule, timestamp):
                continue

            if not self._rule_matched(rule, bt, ror):
                continue

            event = RoastEventRecord(
                name=rule.name,
                timestamp=timestamp,
                bt=bt,
                et=et,
                ror=ror,
                gas=gas,
                fan=fan,
                source=EventSource.AUTO,
                confidence=self._confidence(rule, bt, ror),
            )

            self.history.add(event)
            new_events.append(event)

        self.previous_ror = ror
        return new_events

    def manual_mark(
        self,
        name: str,
        timestamp: int,
        bt: float,
        et: float,
        ror: float,
        gas: float,
        fan: float,
        notes: str = "",
    ) -> RoastEventRecord:
        event = RoastEventRecord(
            name=name,
            timestamp=timestamp,
            bt=bt,
            et=et,
            ror=ror,
            gas=gas,
            fan=fan,
            source=EventSource.MANUAL,
            confidence=1.0,
            notes=notes,
        )
        self.history.add(event)
        return event

    def _detect_turning_point(
        self,
        timestamp: int,
        bt: float,
        et: float,
        ror: float,
        gas: float,
        fan: float,
    ) -> RoastEventRecord | None:
        if self.history.has_event("Turning Point"):
            return None

        if not self.history.has_event("Charge"):
            return None

        if timestamp < 45:
            return None

        if self.previous_ror is None:
            return None

        if self.previous_ror < 0 <= ror:
            event = RoastEventRecord(
                name="Turning Point",
                timestamp=timestamp,
                bt=bt,
                et=et,
                ror=ror,
                gas=gas,
                fan=fan,
                source=EventSource.AUTO,
                confidence=0.95,
                notes="Auto detected by RoR crossing from negative to positive",
            )
            self.history.add(event)
            return event

        return None

    def _sequence_ready(self, rule: EventRule, timestamp: int) -> bool:
        if rule.after_event is None:
            return timestamp >= rule.min_time

        previous = next(
            (event for event in self.history.all() if event.name == rule.after_event),
            None,
        )

        if previous is None:
            return False

        return (timestamp - previous.timestamp) >= rule.min_time

    def _rule_matched(self, rule: EventRule, bt: float, ror: float) -> bool:
        if rule.bt_threshold is not None and bt < rule.bt_threshold:
            return False

        if rule.min_ror is not None and ror < rule.min_ror:
            return False

        if rule.max_ror is not None and ror > rule.max_ror:
            return False

        return True

    def _confidence(self, rule: EventRule, bt: float, ror: float) -> float:
        confidence = 0.75

        if rule.bt_threshold is not None:
            diff = abs(bt - rule.bt_threshold)
            if diff <= 0.5:
                confidence += 0.15
            elif diff <= 1.5:
                confidence += 0.10

        if rule.min_ror is not None and ror >= rule.min_ror:
            confidence += 0.10

        return min(confidence, 0.99)

    def clear(self) -> None:
        self.history.clear()
        self.previous_ror = None