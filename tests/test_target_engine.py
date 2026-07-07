from engine.target_engine import TargetEngine
from core.machine_profiles.profile_loader import load_machine_profile
from core.bean_profiles.loader import load_bean_profile


def test_target_engine_builds_medium_profile():
    machine = load_machine_profile("titanium_5kg")
    bean = load_bean_profile("brazil_santos")

    target = TargetEngine().build_target(machine, bean, "medium")

    assert target.objective == "medium"
    assert target.points[0].label == "Charge"
    assert target.points[-1].label == "Drop"
    assert target.points[-1].bt == 217


def test_target_engine_builds_light_profile():
    machine = load_machine_profile("titanium_5kg")
    bean = load_bean_profile("brazil_santos")

    target = TargetEngine().build_target(machine, bean, "light")

    assert target.objective == "light"
    assert target.points[-1].bt == 207
    assert target.points[-1].time == 690


def test_target_engine_builds_dark_profile():
    machine = load_machine_profile("titanium_5kg")
    bean = load_bean_profile("brazil_santos")

    target = TargetEngine().build_target(machine, bean, "dark")

    assert target.objective == "dark"
    assert target.points[-1].bt == 222
    assert target.points[-1].time == 900


def test_target_engine_uses_machine_and_bean_names():
    machine = load_machine_profile("titanium_5kg")
    bean = load_bean_profile("brazil_santos")

    target = TargetEngine().build_target(machine, bean, "medium")

    assert "Brazil Santos" in target.name
    assert "Titanium" in target.name