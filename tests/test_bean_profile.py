from core.bean_profiles.loader import load_bean_profile


def test_load_brazil():

    bean=load_bean_profile("brazil_santos")

    assert bean["origin"]=="Brazil"

    assert bean["recommended"]["charge_bt"]==215

    assert bean["recommended"]["medium_drop"]==217