import re

from .. import responses


_CHINESE_GREETINGS = ("你好", "您好", "早上好", "晚上好", "嗨", "哈喽")
_LATIN_GREETINGS = re.compile(r"(?<![a-z0-9])(hi|hello)(?![a-z0-9])")
_LATIN_THANKS = re.compile(r"(?<![a-z0-9])thanks(?![a-z0-9])")
_LATIN_FAREWELL = re.compile(r"(?<![a-z0-9])(?:goodbye|bye)(?![a-z0-9])")
_PARTICLES = set("呀啊呢哦哈嘛吧吗")
_AFTER_OK = set("，。！？!?,、 ~～")


def _is_greeting(text, lowered):
    if _LATIN_GREETINGS.search(lowered):
        return True
    for word in _CHINESE_GREETINGS:
        if not text.startswith(word):
            continue
        rest = text[len(word):]
        if rest == "" or rest[0] in _PARTICLES or rest[0] in _AFTER_OK:
            return True
    return False


def handle(text, memory):
    text = text.strip()
    lowered = text.lower()
    if _is_greeting(text, lowered):
        if memory.user_name:
            return responses.pick("greeting_named", name=memory.user_name)
        return responses.pick("greeting")
    if any(word in text for word in ("谢谢", "多谢", "感谢")) or _LATIN_THANKS.search(lowered):
        return responses.pick("thanks")
    if any(word in text for word in ("再见", "拜拜", "晚安")) or _LATIN_FAREWELL.search(lowered):
        return responses.pick("farewell")
    return None
