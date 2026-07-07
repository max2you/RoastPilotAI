from enum import Enum


class RoastEvent(str, Enum):
    CHARGE = "Charge"
    TURNING_POINT = "Turning Point"
    DRY_END = "Dry End"
    MAILLARD = "Maillard"
    FIRST_CRACK_START = "First Crack Start"
    FIRST_CRACK_END = "First Crack End"
    DEVELOPMENT = "Development"
    SECOND_CRACK_START = "Second Crack Start"
    SECOND_CRACK_END = "Second Crack End"
    DROP = "Drop"
    COOLING = "Cooling"


class RoastPhase(str, Enum):
    READY = "Ready"
    CHARGE_TO_TP = "Charge → TP"
    DRYING = "Drying"
    MAILLARD = "Maillard"
    FIRST_CRACK = "First Crack"
    DEVELOPMENT = "Development"
    SECOND_CRACK = "Second Crack"
    DROP = "Drop"
    COOLING = "Cooling"