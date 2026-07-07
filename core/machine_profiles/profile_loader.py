from core.machine_profiles.titanium_5kg import MACHINE_PROFILE as TITANIUM_5KG


MACHINE_PROFILES = {
    "titanium_5kg": TITANIUM_5KG,
}


def load_machine_profile(profile_id: str = "titanium_5kg") -> dict:
    if profile_id not in MACHINE_PROFILES:
        raise ValueError(f"Unknown machine profile: {profile_id}")

    return MACHINE_PROFILES[profile_id]


def value_from_profile_steps(steps: list[tuple[int, float]], sec: int) -> float:
    current_value = steps[0][1]

    for start_sec, value in steps:
        if sec >= start_sec:
            current_value = value
        else:
            break

    return current_value