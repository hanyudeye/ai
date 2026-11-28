import re


class Memory:
    MAX_HISTORY = 20
    _NAME_PATTERNS = (
        re.compile(r"我(?:的名字)?叫\s*([^，。,.!！?？；;：:\s]+)"),
        re.compile(r"我的名字是\s*([^，。,.!！?？；;：:\s]+)"),
        re.compile(r"我是\s*([^，。,.!！?？；;：:\s]+)"),
    )
    _QUESTION_WORDS = {"谁", "什么", "哪位", "哪儿", "哪里", "啥"}
    _QUESTION_PREFIXES = ("谁", "什么", "哪", "啥")
    _TRAILING_PARTICLES = "呢啊吗呀嘛吧"
    _TRAILING_PUNCT = "。.!！?？，,；;：:、…"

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
        for pattern in self._NAME_PATTERNS:
            match = pattern.search(text)
            if not match:
                continue
            candidate = match.group(1).strip().rstrip(self._TRAILING_PUNCT)
            candidate = candidate.rstrip(self._TRAILING_PARTICLES)
            if not candidate:
                continue
            if candidate in self._QUESTION_WORDS or candidate.startswith(
                self._QUESTION_PREFIXES
            ):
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
