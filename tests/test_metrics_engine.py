from engine.metrics_engine import MetricsEngine
from models.roast_event import RoastEventRecord, EventSource


def test_metrics_engine_calculates_development_ratio():
    events = [
        RoastEventRecord("Charge", 0, 215, 225, 0, 75, 45, EventSource.MANUAL),
        RoastEventRecord("Dry End", 360, 150, 190, 8, 70, 55, EventSource.AUTO),
        RoastEventRecord("First Crack Start", 600, 196.5, 210, 7, 60, 65, EventSource.AUTO),
        RoastEventRecord("Drop", 720, 207, 215, 5, 35, 80, EventSource.MANUAL),
    ]

    metrics = MetricsEngine().calculate(events, current_time=720)

    assert metrics.drying_time == 360
    assert metrics.maillard_time == 240
    assert metrics.development_time == 120
    assert round(metrics.development_ratio, 1) == 16.7
    assert metrics.status == "Good"