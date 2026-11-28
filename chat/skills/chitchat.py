from .. import responses


GREETING_WORDS = ("你好", "您好", "hi", "hello", "嗨", "早上好", "晚上好", "哈喽")
THANKS_WORDS = ("谢谢", "多谢", "感谢", "thanks")
FAREWELL_WORDS = ("再见", "拜拜", "bye", "晚安")


def handle(text, memory):
    lowered = text.lower()
    if any(word in lowered for word in GREETING_WORDS):
        if memory.user_name:
            return responses.pick("greeting_named", name=memory.user_name)
        return responses.pick("greeting")
    if any(word in lowered for word in THANKS_WORDS):
        return responses.pick("thanks")
    if any(word in lowered for word in FAREWELL_WORDS):
        return responses.pick("farewell")
    return None
