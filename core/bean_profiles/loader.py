from core.bean_profiles.brazil_santos import BEAN_PROFILE


BEANS = {

    BEAN_PROFILE["id"]:BEAN_PROFILE

}


def load_bean_profile(bean_id:str):

    if bean_id not in BEANS:

        raise ValueError(bean_id)

    return BEANS[bean_id]