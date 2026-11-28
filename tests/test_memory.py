import unittest

from chat.memory import Memory


class TestMemory(unittest.TestCase):
    def test_extract_name_from_intro(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明"), "小明")
        self.assertEqual(memory.user_name, "小明")

    def test_extract_name_with_punctuation(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明。"), "小明")

    def test_question_word_is_not_a_name(self):
        memory = Memory()
        self.assertIsNone(memory.extract_name("我是谁"))
        self.assertIsNone(memory.user_name)
        self.assertIsNone(memory.extract_name("我叫什么"))
        self.assertIsNone(memory.user_name)

    def test_remember_name_directly(self):
        memory = Memory()
        memory.remember_name("小红")
        self.assertEqual(memory.user_name, "小红")

    def test_history_is_capped(self):
        memory = Memory()
        for i in range(30):
            memory.add_user(f"m{i}")
        self.assertEqual(len(memory.history), Memory.MAX_HISTORY)
        self.assertEqual(memory.history[-1], ("user", "m29"))

    def test_history_keeps_roles(self):
        memory = Memory()
        memory.add_user("你好")
        memory.add_ai("你好呀")
        self.assertEqual(memory.history, [("user", "你好"), ("ai", "你好呀")])


if __name__ == "__main__":
    unittest.main()
