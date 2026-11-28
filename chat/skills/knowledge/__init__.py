from .basic import (
    CATEGORY_PARENT,
    FACTS,
    KNOWN_CATEGORIES,
    category_chain,
    is_a,
)
from .basic import handle as _basic_handle


def handle(text):
    return _basic_handle(text)
