from enum import Enum

from core.knowledge.drying import DRY_END
from core.knowledge.first_crack import FIRST_CRACK
from core.knowledge.maillard import MAILLARD
from core.knowledge.roast_levels import ROAST_LEVELS
from models.roast_state import RoastState


class RoastPhaseName(str, Enum):
    READY = "Ready"
    CHARGE_TO_TP = "Charge → TP"
    DRYING = "Drying"
    MAILLARD_EARLY = "Maillard Early"
    MAILLARD_LATE = "Maillard Late"
    FIRST_CRACK = "First Crack"
    DEVELOPMENT_LIGHT = "Development Light"
    DEVELOPMENT_MEDIUM = "Development Medium"
    DEVELOPMENT_DARK = "Development Dark"
    DROP = "Drop"


class PhaseEngine:
    def evaluate(self, state: RoastState) -> str:
        bt = state.bt
        time_sec = state.time

        dry_end_bt = DRY_END["target_bt"]
        maillard_early_max = MAILLARD["early_bt_max"]
        fc_start_bt = FIRST_CRACK["start_bt"]
        fc_end_bt = FIRST_CRACK["end_bt"]

        light_drop_bt = ROAST_LEVELS["light"]["drop_bt"]
        medium_drop_bt = ROAST_LEVELS["medium"]["drop_bt"]
        dark_drop_bt = ROAST_LEVELS["dark"]["drop_bt"]

        if time_sec <= 0:
            return RoastPhaseName.READY.value

        if time_sec < 90 and bt > 100:
            return RoastPhaseName.CHARGE_TO_TP.value

        if bt < dry_end_bt:
            return RoastPhaseName.DRYING.value

        if dry_end_bt <= bt < maillard_early_max:
            return RoastPhaseName.MAILLARD_EARLY.value

        if maillard_early_max <= bt < fc_start_bt:
            return RoastPhaseName.MAILLARD_LATE.value

        if fc_start_bt <= bt < fc_end_bt:
            return RoastPhaseName.FIRST_CRACK.value

        if fc_end_bt <= bt < medium_drop_bt:
            return RoastPhaseName.DEVELOPMENT_LIGHT.value

        if medium_drop_bt <= bt < dark_drop_bt:
            return RoastPhaseName.DEVELOPMENT_MEDIUM.value

        if dark_drop_bt <= bt < 225:
            return RoastPhaseName.DEVELOPMENT_DARK.value

        return RoastPhaseName.DROP.value