from . import responses
from .memory import Memory
from .router import classify
from .skills import arithmetic, chitchat, fallback, knowledge

_FULLWIDTH = str.maketrans(
    "０１２３４５６７８９＋－＊／（）？",
    "0123456789+-*/()?",
)


class Bot:
    def __init__(self, memory=None):
        self.memory = memory or Memory()

    def normalize(self, text):
        text = text.translate(_FULLWIDTH)
        text = text.replace("×", "*").replace("÷", "/").replace("—", "-")
        return text.strip()

    def respond(self, user_text):
        normalized = self.normalize(user_text)
        if not normalized:
            return ""
        normalized = normalized[:500]
        self.memory.add_user(normalized)
        try:
            intent = classify(normalized, self.memory)
            is_question = normalized.endswith("?")
            if is_question:
                extracted = self.memory.extract_explicit_name(normalized)
                if intent == "name_intro" and not extracted:
                    intent = "fallback"
            elif intent in ("knowledge", "name_memory"):
                self.memory.extract_explicit_name(normalized)
            else:
                self.memory.extract_name(normalized)
            reply = self._dispatch(intent, normalized)
        except Exception:
            reply = None
        if not reply:
            reply = fallback.handle(normalized, self.memory)
        self.memory.add_ai(reply)
        return reply

    def _dispatch(self, intent, text):
        if intent == "arithmetic":
            return arithmetic.handle(text, self.memory)
        if intent == "knowledge":
            return knowledge.handle(text)
        if intent == "name_memory":
            return self._handle_name_question(text)
        if intent == "name_intro":
            return self._handle_name_intro()
        if intent == "chitchat":
            return chitchat.handle(text, self.memory)
        if intent == "exit":
            return responses.pick("farewell")
        return fallback.handle(text, self.memory)

    def _handle_name_question(self, text):
        if any(word in text for word in ("你叫什么", "你是谁", "你的名字")):
            return "我叫小呆，一个只会简单聊天的本地小机器人。"
        if self.memory.user_name:
            return f"你叫{self.memory.user_name}呀。"
        return "你还没告诉我你叫什么呢，可以说“我叫小明”。"

    def _handle_name_intro(self):
        if self.memory.user_name:
            return f"你好呀，{self.memory.user_name}，记住你啦！"
        return responses.pick("greeting")
