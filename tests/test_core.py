from core.roast_session import RoastSession
from models.roast_state import RoastState


def test_roast_session_updates_phase():
    session = RoastSession()

    state = RoastState(
        time=360,
        bt=150.2,
        et=190.0,
        ror=8.0,
        gas=70,
        fan=55,
    )

    session.update(state)

    assert session.phase == "Maillard Early"


def test_manual_charge_event():
    session = RoastSession()

    event = session.manual_mark("Charge")

    assert event.name == "Charge"
    assert len(session.events) == 1


def test_metrics_after_events():
    session = RoastSession()

    session.manual_mark("Charge")

    session.state = RoastState(time=360, bt=150, et=190, ror=8, gas=70, fan=55)
    session.manual_mark("Dry End")

    session.state = RoastState(time=600, bt=196.5, et=210, ror=7, gas=60, fan=65)
    session.manual_mark("First Crack Start")

    session.state = RoastState(time=720, bt=207, et=215, ror=5, gas=35, fan=80)
    session.manual_mark("Drop")

    assert session.metrics.drying_time == 360
    assert session.metrics.maillard_time == 240
    assert session.metrics.development_time == 120
    assert round(session.metrics.development_ratio, 1) == 16.7