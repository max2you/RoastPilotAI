from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from engine.event_engine import EventEngine
from engine.metrics_engine import MetricsEngine, RoastMetrics
from engine.phase_engine import PhaseEngine
from engine.timeline_engine import TimelineEngine, TimelineSegment
from models.roast_event import RoastEventRecord
from models.roast_state import RoastState


@dataclass
class RoastSession:
    session_id: str = field(default_factory=lambda: str(uuid4()))
    batch_name: str = "Brazil Santos 4kg Demo"
    machine_name: str = "Simulation Driver"
    operator: str = "Founder"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    state: RoastState = field(default_factory=RoastState)
    events: list[RoastEventRecord] = field(default_factory=list)
    timeline: list[TimelineSegment] = field(default_factory=list)
    metrics: RoastMetrics = field(default_factory=RoastMetrics)
    phase: str = "Ready"

    event_engine: EventEngine = field(default_factory=EventEngine)
    timeline_engine: TimelineEngine = field(default_factory=TimelineEngine)
    metrics_engine: MetricsEngine = field(default_factory=MetricsEngine)
    phase_engine: PhaseEngine = field(default_factory=PhaseEngine)

    def update(self, state: RoastState) -> list[RoastEventRecord]:
        self.state = state
        self.phase = self.phase_engine.evaluate(state)

        new_events = self.event_engine.process(
            timestamp=state.time,
            bt=state.bt,
            et=state.et,
            ror=state.ror,
            gas=state.gas,
            fan=state.fan,
        )

        self._refresh()
        return new_events

    def manual_mark(self, name: str, notes: str = "Manual marker") -> RoastEventRecord:
        event = self.event_engine.manual_mark(
            name=name,
            timestamp=self.state.time,
            bt=self.state.bt,
            et=self.state.et,
            ror=self.state.ror,
            gas=self.state.gas,
            fan=self.state.fan,
            notes=notes,
        )

        self._refresh()
        return event

    def reset(self) -> None:
        self.state = RoastState()
        self.events.clear()
        self.timeline.clear()
        self.metrics = RoastMetrics()
        self.phase = "Ready"

        self.event_engine = EventEngine()
        self.timeline_engine = TimelineEngine()
        self.metrics_engine = MetricsEngine()
        self.phase_engine = PhaseEngine()

    def _refresh(self) -> None:
        self.events = self.event_engine.history.all()
        self.timeline = self.timeline_engine.build_segments(self.events, self.state.time)
        self.metrics = self.metrics_engine.calculate(self.events, self.state.time)