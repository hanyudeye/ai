from . import jiangsu_geo, tech_history
from .basic import (
    CATEGORY_PARENT,
    FACTS,
    KNOWN_CATEGORIES,
    category_chain,
    is_a,
)
from .basic import handle as _basic_handle


def is_bare_name(text):
    return tech_history.is_bare_event(text) or jiangsu_geo.is_bare_city_name(text)


def handle(text):
    for skill in (_basic_handle, tech_history.handle, jiangsu_geo.handle):
        reply = skill(text)
        if reply:
            return reply
    return None
