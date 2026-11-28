import re


QUESTION_WORDS = {"谁", "什么", "哪位", "哪儿", "哪里", "啥"}
QUESTION_PREFIXES = ("谁", "什么", "哪", "啥")
SELF_DESCRIPTION_WORDS = {
    "学生", "老师", "同学", "朋友", "中国人", "外国人", "美国人", "英国人",
    "日本人", "韩国人", "男生", "女生", "男人", "女人", "大人", "小孩",
    "孩子", "程序员", "工程师", "医生", "护士", "司机", "老板", "员工",
    "机器人", "人类", "上班族", "打工人", "无聊", "开心", "难过", "高兴",
    "累了", "饿了", "困了",
}
TRAILING_PARTICLES = "呢啊吗呀嘛吧"
TRAILING_PUNCT = "。.!！?？，,；;：:、…"


def strip_name_candidate(candidate):
    return candidate.strip().rstrip(TRAILING_PUNCT).rstrip(TRAILING_PARTICLES)


def looks_like_name(candidate):
    if not candidate:
        return False
    if candidate in QUESTION_WORDS or candidate.startswith(QUESTION_PREFIXES):
        return False
    if candidate in SELF_DESCRIPTION_WORDS:
        return False
    if candidate.startswith(("一个", "一名", "一位", "个", "名", "位")):
        return False
    if re.fullmatch(r"[\u4e00-\u9fff]{1,4}", candidate):
        return True
    if re.fullmatch(r"[A-Za-z][A-Za-z .'\-]{0,19}", candidate):
        return True
    return False


class Memory:
    MAX_HISTORY = 20
    _EXPLICIT_PATTERNS = (
        re.compile(r"我(?:的名字)?叫\s*([^，。,.!！?？；;：:\s]+)"),
        re.compile(r"我的名字是\s*([^，。,.!！?？；;：:\s]+)"),
    )
    _SELF_PATTERN = re.compile(r"我是\s*([^，。,.!！?？；;：:\s]+)")
    _NAME_PATTERNS = _EXPLICIT_PATTERNS + (_SELF_PATTERN,)

    def __init__(self):
        self.user_name = None
        self.history = []
        self.last_number = None
        self.last_topic = None

    def remember_name(self, name):
        name = name.strip()
        if name:
            self.user_name = name

    def extract_name(self, text):
        return self._extract_with(self._NAME_PATTERNS, text)

    def extract_explicit_name(self, text):
        return self._extract_with(self._EXPLICIT_PATTERNS, text)

    def _extract_with(self, patterns, text):
        for pattern in patterns:
            match = pattern.search(text)
            if not match:
                continue
            candidate = strip_name_candidate(match.group(1))
            if not looks_like_name(candidate):
                continue
            self.remember_name(candidate)
            return candidate
        return None

    def add_user(self, text):
        self._add("user", text)

    def add_ai(self, text):
        self._add("ai", text)

    def _add(self, role, text):
        self.history.append((role, text))
        if len(self.history) > self.MAX_HISTORY:
            del self.history[:-self.MAX_HISTORY]
