from core.machine_profiles.profile_loader import (
    load_machine_profile,
    value_from_profile_steps,
)


def test_load_titanium_profile():
    machine = load_machine_profile("titanium_5kg")

    assert machine["id"] == "titanium_5kg"
    assert machine["targets"]["charge_bt"] == 215.0
    assert machine["targets"]["medium_drop_bt"] == 217.0


def test_gas_profile_values():
    machine = load_machine_profile("titanium_5kg")
    gas_steps = machine["control_profile"]["gas"]

    assert value_from_profile_steps(gas_steps, 0) == 75
    assert value_from_profile_steps(gas_steps, 200) == 70
    assert value_from_profile_steps(gas_steps, 400) == 60
    assert value_from_profile_steps(gas_steps, 650) == 35
    assert value_from_profile_steps(gas_steps, 800) == 25


def test_fan_profile_values():
    machine = load_machine_profile("titanium_5kg")
    fan_steps = machine["control_profile"]["fan"]

    assert value_from_profile_steps(fan_steps, 0) == 45
    assert value_from_profile_steps(fan_steps, 200) == 55
    assert value_from_profile_steps(fan_steps, 400) == 65
    assert value_from_profile_steps(fan_steps, 650) == 80
    assert value_from_profile_steps(fan_steps, 800) == 85