import re

from .memory import looks_like_name


EXIT_WORDS = {"退出", "exit", "quit", "再见", "拜拜", "bye"}

_EXIT_RE = re.compile(
    r"^(退出|exit|quit|再见|拜拜|bye)\s*[。.!！?？~～呢啊呀吧啦]*$",
    re.IGNORECASE,
)

_CONT_RE = re.compile(r"再\s*(?:乘以|除以|加|减|乘|除)\s*-?\d")
_DIGIT_RE = re.compile(r"\d")
_OPERATOR_RE = re.compile(r"[+\-*/×÷]")
_KNOWLEDGE_QUESTION_RE = re.compile(r"(?:是|属于).+(?:吗|嘛)[?？]?$")
_NAME_QUESTION_RE = re.compile(
    r"我叫什么|我叫啥|我的名字(?:是|叫)?(?:什么|啥)|我是谁|你叫什么|你是谁|记得我"
)
_NAME_INTRO_RE = re.compile(
    r"(?:我的名字是|我的名字叫|我叫|我是)\s*([^，。,.!！?？；;：:\s]+)"
)
_CHITCHAT_WORDS = (
    "你好", "您好", "hi", "hello", "嗨", "早上好", "晚上好", "哈喽",
    "谢谢", "多谢", "感谢", "thanks", "拜拜", "bye", "晚安",
)


def is_exit(text):
    return bool(_EXIT_RE.match(text.strip()))


def _is_arithmetic(text):
    if _CONT_RE.search(text):
        return True
    if _DIGIT_RE.search(text) and _OPERATOR_RE.search(text):
        return True
    if ("计算" in text or "等于几" in text or "等于多少" in text) and _DIGIT_RE.search(text):
        return True
    return False


def _is_knowledge(text):
    if re.match(r"^(?:什么是|啥是)", text):
        return True
    if "是不是" in text:
        return True
    if _KNOWLEDGE_QUESTION_RE.search(text):
        return True
    if "属于" in text:
        return True
    return False


def _is_name_question(text):
    return bool(_NAME_QUESTION_RE.search(text))


def _is_name_intro(text):
    match = _NAME_INTRO_RE.search(text)
    if not match:
        return False
    candidate = match.group(1).rstrip("呢啊吗呀嘛吧")
    return looks_like_name(candidate)


def _is_chitchat(text):
    lowered = text.lower()
    return any(word in lowered for word in _CHITCHAT_WORDS)


def classify(text, memory=None):
    text = text.strip()
    if is_exit(text):
        return "exit"
    if _is_arithmetic(text):
        return "arithmetic"
    if _is_knowledge(text):
        return "knowledge"
    if _is_name_question(text):
        return "name_memory"
    if _is_name_intro(text):
        return "name_intro"
    if _is_chitchat(text):
        return "chitchat"
    return "fallback"
