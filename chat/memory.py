import re


class Memory:
    MAX_HISTORY = 20
    _NAME_PATTERNS = (
        re.compile(r"我(?:的名字)?叫\s*(\S+)"),
        re.compile(r"我的名字是\s*(\S+)"),
        re.compile(r"我是\s*(\S+)"),
    )
    _QUESTION_WORDS = {"谁", "什么", "哪位", "哪儿", "哪里"}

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
            candidate = match.group(1).strip().rstrip("。.!！?？，,")
            if candidate and candidate not in self._QUESTION_WORDS:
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
            self.history = self.history[-self.MAX_HISTORY:]
