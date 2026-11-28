import re

from .memory import looks_like_name, strip_name_candidate
from .skills.knowledge import is_bare_name


_EXIT_RE = re.compile(
    r"^(退出|exit|quit|再见|拜拜|bye)\s*[。.!！?？~～呢啊呀吧啦]*$",
    re.IGNORECASE,
)

_CONT_RE = re.compile(r"再\s*(?:乘以|除以|加|减|乘|除)\s*-?\d")
_DIGIT_RE = re.compile(r"\d")
_OPERATOR_RE = re.compile(r"[+\-*/×÷]")
_KNOWLEDGE_QUESTION_RE = re.compile(r"(?:是|属于|在).+(?:吗|嘛)[?？]?$")
_NAME_QUESTION_RE = re.compile(
    r"我叫什么|我叫啥|我的名字(?:是|叫)?(?:什么|啥)|我是谁|你叫什么|你是谁|你的名字|记得我"
)
_NAME_INTRO_RE = re.compile(
    r"(?:我的名字是|我的名字叫|我叫|我是)\s*([^，。,.!！?？；;：:\s]+)"
)
_CHITCHAT_WORDS = (
    "你好", "您好", "hi", "hello", "嗨", "早上好", "晚上好", "哈喽",
    "谢谢", "多谢", "感谢", "thanks", "拜拜", "bye", "晚安",
)
_KNOWLEDGE_KEYWORDS = (
    "发明", "发现", "提出", "改良", "创立", "首次",
    "什么时候", "什么时间", "哪一年", "哪年", "何时", "年代",
    "时间线", "大事记", "科技史", "科技发展", "工业革命", "科技革命",
    "在哪里", "在哪", "位于", "位置", "是哪里", "哪个省", "哪个市", "介绍",
    "哪些", "几座", "几个", "多少个", "省会",
    "接壤", "相邻", "邻省", "沿海", "靠海", "海边", "临海", "沿江", "靠江", "临江",
    "苏南", "苏中", "苏北", "地理", "江苏", "地级市",
    "先有", "哪个先", "哪个早", "谁更早", "更早", "先后", "早于", "晚于",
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


def _is_strong_knowledge(text):
    if re.match(r"^(?:什么是|啥是)", text):
        return True
    if "是不是" in text:
        return True
    if _KNOWLEDGE_QUESTION_RE.search(text):
        return True
    if "属于" in text:
        return True
    return False


def _has_knowledge_keyword(text):
    return any(keyword in text for keyword in _KNOWLEDGE_KEYWORDS)


def _is_name_question(text):
    return bool(_NAME_QUESTION_RE.search(text))


def _is_name_intro(text):
    match = _NAME_INTRO_RE.search(text)
    if not match:
        return False
    candidate = strip_name_candidate(match.group(1))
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
    if _is_strong_knowledge(text):
        return "knowledge"
    if _is_name_question(text):
        return "name_memory"
    if _is_name_intro(text):
        return "name_intro"
    if _is_chitchat(text):
        return "chitchat"
    if _has_knowledge_keyword(text):
        return "knowledge"
    if is_bare_name(text):
        return "knowledge"
    return "fallback"
