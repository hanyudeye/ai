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

    def test_extract_name_all_forms(self):
        cases = {
            "我叫小明": "小明",
            "我的名字叫小刚": "小刚",
            "我的名字是小刚": "小刚",
            "我是小红": "小红",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                memory = Memory()
                self.assertEqual(memory.extract_name(text), expected)
                self.assertEqual(memory.user_name, expected)

    def test_particle_questions_are_not_names(self):
        for text in ("我是谁啊", "我叫什么呢", "我的名字是啥"):
            with self.subTest(text=text):
                memory = Memory()
                self.assertIsNone(memory.extract_name(text))
                self.assertIsNone(memory.user_name)

    def test_name_capture_stops_at_clause_boundary(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明，很高兴认识你"), "小明")

    def test_name_capture_strips_trailing_punctuation(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明…"), "小明")
        self.assertEqual(memory.extract_name("我是小明、"), "小明")

    def test_self_description_is_not_a_name(self):
        for text in ("我是学生", "我是中国人", "我是一个程序员"):
            with self.subTest(text=text):
                memory = Memory()
                self.assertIsNone(memory.extract_name(text))
                self.assertIsNone(memory.user_name)

    def test_measure_word_self_description_is_not_a_name(self):
        for text in ("我是一名医生", "我是一位老师", "我是名学生"):
            with self.subTest(text=text):
                memory = Memory()
                self.assertIsNone(memory.extract_name(text))
                self.assertIsNone(memory.user_name)

    def test_simple_name_still_extracted(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我是小明"), "小明")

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
