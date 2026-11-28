import unittest

from chat import responses
from chat.memory import Memory
from chat.skills import chitchat, fallback


class TestChitchat(unittest.TestCase):
    def test_greeting_without_name(self):
        memory = Memory()
        self.assertIn(chitchat.handle("你好", memory), responses.RESPONSES["greeting"])

    def test_greeting_with_name(self):
        memory = Memory()
        memory.remember_name("小明")
        self.assertIn("小明", chitchat.handle("你好", memory))

    def test_thanks(self):
        memory = Memory()
        self.assertIn(chitchat.handle("谢谢你", memory), responses.RESPONSES["thanks"])

    def test_farewell(self):
        memory = Memory()
        self.assertIn(chitchat.handle("拜拜", memory), responses.RESPONSES["farewell"])

    def test_unknown_returns_none(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("今天股市怎么样", memory))

    def test_latin_substring_is_not_greeting(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("this is a test", memory))

    def test_think_is_not_greeting(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("I think so", memory))

    def test_chinese_greeting_followed_by_other_text_is_not_greeting(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("你好像不太开心", memory))
        self.assertIsNone(chitchat.handle("你好厉害", memory))

    def test_latin_greeting_is_case_insensitive(self):
        memory = Memory()
        self.assertIn(chitchat.handle("Hi", memory), responses.RESPONSES["greeting"])
        self.assertIn(chitchat.handle("HELLO", memory), responses.RESPONSES["greeting"])

    def test_chinese_greeting_with_particle(self):
        memory = Memory()
        self.assertIn(chitchat.handle("你好呀", memory), responses.RESPONSES["greeting"])

    def test_goodbye_is_farewell(self):
        memory = Memory()
        self.assertIn(chitchat.handle("goodbye", memory), responses.RESPONSES["farewell"])

    def test_chinese_greeting_with_ma(self):
        memory = Memory()
        self.assertIn(chitchat.handle("你好吗", memory), responses.RESPONSES["greeting"])

    def test_chinese_greeting_with_leading_whitespace(self):
        memory = Memory()
        self.assertIn(chitchat.handle("  你好", memory), responses.RESPONSES["greeting"])

    def test_latin_words_with_digits_do_not_match(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("hello123", memory))
        self.assertIsNone(chitchat.handle("thanks123", memory))
        self.assertIsNone(chitchat.handle("bye123", memory))

    def test_thanksgiving_is_not_thanks(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("thanksgiving", memory))


class TestFallback(unittest.TestCase):
    def test_fallback_without_name(self):
        memory = Memory()
        self.assertIn(fallback.handle("随便说点什么", memory), responses.RESPONSES["fallback"])

    def test_fallback_with_name(self):
        memory = Memory()
        memory.remember_name("小明")
        self.assertIn("小明", fallback.handle("随便说点什么", memory))


if __name__ == "__main__":
    unittest.main()
