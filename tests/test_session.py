from core.roast_session import RoastSession
from models.roast_state import RoastState


def test_roast_session_updates_state_and_phase():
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

    assert session.state.bt == 150.2
    assert session.phase == "Maillard Early"


def test_roast_session_manual_mark_charge():
    session = RoastSession()

    event = session.manual_mark("Charge")

    assert event.name == "Charge"
    assert len(session.events) == 1