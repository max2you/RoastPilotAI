from core.knowledge.drying import DRY_END
from core.knowledge.first_crack import FIRST_CRACK
from core.knowledge.development import DEVELOPMENT
from core.knowledge.roast_levels import ROAST_LEVELS


def test_dry_end_knowledge():
    assert DRY_END["target_bt"] == 150.0
    assert DRY_END["min_bt"] == 148.0
    assert DRY_END["max_bt"] == 152.0


def test_first_crack_knowledge():
    assert FIRST_CRACK["start_bt"] == 196.5
    assert FIRST_CRACK["end_bt"] == 203.0


def test_development_knowledge():
    assert DEVELOPMENT["good_ratio_min"] == 16.0
    assert DEVELOPMENT["good_ratio_max"] == 23.0


def test_roast_levels_knowledge():
    assert ROAST_LEVELS["light"]["drop_bt"] == 207.0
    assert ROAST_LEVELS["medium"]["drop_bt"] == 217.0
    assert ROAST_LEVELS["dark"]["drop_bt"] == 222.0