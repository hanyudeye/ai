import unittest

from chat.memory import Memory
from chat.router import classify, is_exit


class TestRouter(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()

    def test_exit(self):
        self.assertEqual(classify("退出", self.memory), "exit")
        self.assertEqual(classify("再见", self.memory), "exit")

    def test_exit_variants(self):
        for text in ("退出！", "再见。", "quit!", "exit!", "再见吧"):
            with self.subTest(text=text):
                self.assertEqual(classify(text, self.memory), "exit")

    def test_not_exit_when_embedded(self):
        self.assertNotEqual(classify("我不想退出", self.memory), "exit")

    def test_is_exit_helper(self):
        self.assertTrue(is_exit("退出！"))
        self.assertTrue(is_exit("再见吧"))
        self.assertFalse(is_exit("我不想退出"))

    def test_measure_word_self_description_is_not_a_name(self):
        for text in ("我是一名医生", "我是一位老师", "我是名学生"):
            with self.subTest(text=text):
                self.assertEqual(classify(text, self.memory), "fallback")

    def test_self_description_is_not_a_name(self):
        for text in ("我是学生", "我是中国人", "我是一个程序员"):
            with self.subTest(text=text):
                self.assertEqual(classify(text, self.memory), "fallback")

    def test_self_name_is_intro(self):
        self.assertEqual(classify("我是小明", self.memory), "name_intro")

    def test_arithmetic_expression(self):
        self.assertEqual(classify("3+5", self.memory), "arithmetic")

    def test_arithmetic_continuation(self):
        self.assertEqual(classify("再加2", self.memory), "arithmetic")

    def test_knowledge_yes_no(self):
        self.assertEqual(classify("猫是动物吗", self.memory), "knowledge")

    def test_knowledge_what_is(self):
        self.assertEqual(classify("什么是太阳", self.memory), "knowledge")

    def test_name_intro(self):
        self.assertEqual(classify("我叫小明", self.memory), "name_intro")

    def test_name_question(self):
        self.assertEqual(classify("我叫什么", self.memory), "name_memory")
        self.assertEqual(classify("我是谁", self.memory), "name_memory")

    def test_your_name_question(self):
        self.assertEqual(classify("你的名字是什么", self.memory), "name_memory")
        self.assertEqual(classify("你的名字", self.memory), "name_memory")

    def test_name_intro_with_my_name(self):
        self.assertEqual(classify("我的名字叫小明", self.memory), "name_intro")
        self.assertEqual(classify("我的名字是小明", self.memory), "name_intro")

    def test_name_intro_with_trailing_punctuation(self):
        self.assertEqual(classify("我叫小明…", self.memory), "name_intro")
        self.assertEqual(classify("我是小明、", self.memory), "name_intro")
        self.assertEqual(classify("我的名字是小明…", self.memory), "name_intro")

    def test_name_question_with_my_name(self):
        self.assertEqual(classify("我的名字是什么", self.memory), "name_memory")
        self.assertEqual(classify("我的名字叫什么", self.memory), "name_memory")

    def test_knowledge_ma_particle(self):
        self.assertEqual(classify("猫是动物嘛", self.memory), "knowledge")
        self.assertEqual(classify("猫是动物嘛？", self.memory), "knowledge")

    def test_chitchat(self):
        self.assertEqual(classify("你好", self.memory), "chitchat")
        self.assertEqual(classify("谢谢", self.memory), "chitchat")

    def test_fallback(self):
        self.assertEqual(classify("宇宙的终极答案是什么", self.memory), "fallback")

    def test_new_knowledge_questions(self):
        cases = [
            "谁发明了电灯",
            "电灯什么时候发明的",
            "南京在哪里",
            "江苏有哪些地级市",
            "苏州在苏南吗",
            "连云港靠海吗",
            "江苏和哪些省接壤",
            "先有电话还是先有电灯",
            "南京在长江边吗",
            "介绍一下南京",
            "电灯什么时间发明的",
        ]
        for text in cases:
            self.assertEqual(classify(text, self.memory), "knowledge", text)

    def test_keyword_does_not_hijack_name_or_chitchat(self):
        self.assertEqual(classify("你好，你现在在哪里", self.memory), "chitchat")
        self.assertEqual(classify("我是苏南", self.memory), "name_intro")

    def test_bare_names_and_third_era(self):
        self.assertEqual(classify("电灯", self.memory), "knowledge")
        self.assertEqual(classify("南京", self.memory), "knowledge")
        self.assertEqual(classify("第三次科技革命", self.memory), "knowledge")
        self.assertEqual(classify("我喜欢南京", self.memory), "fallback")


if __name__ == "__main__":
    unittest.main()
