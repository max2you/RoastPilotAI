MACHINE_PROFILE = {
    "id": "titanium_5kg",
    "name": "Titanium 5kg Double Ceramic IR",
    "capacity_kg": 5.0,
    "recommended_batch_kg": 4.0,

    "sensor": {
        "bt": "Bean probe",
        "et": "Environment / exhaust probe",
    },

    "targets": {
        "charge_bt": 215.0,
        "turning_point_bt": 100.0,
        "turning_point_time": 90,
        "dry_end_bt": 150.0,
        "dry_end_time": 360,
        "first_crack_bt": 196.5,
        "first_crack_time": 600,
        "light_drop_bt": 207.0,
        "medium_drop_bt": 217.0,
        "dark_drop_bt": 222.0,
        "max_time": 1140,
    },

    "control_profile": {
        "gas": [
            (0, 75),
            (180, 70),
            (360, 60),
            (600, 35),
            (720, 25),
        ],
        "fan": [
            (0, 45),
            (180, 55),
            (360, 65),
            (600, 80),
            (720, 85),
        ],
    },

    "capabilities": {
        "supports_gas": True,
        "supports_fan": True,
        "supports_drum": True,
        "supports_airflow": False,
        "supports_pressure": False,
        "supports_plc": True,
    },
}