import unittest

from chat import responses
from chat.bot import Bot


class TestBot(unittest.TestCase):
    def test_empty_input(self):
        bot = Bot()
        self.assertEqual(bot.respond("   "), "")

    def test_name_intro_and_recall(self):
        bot = Bot()
        self.assertIn("小明", bot.respond("我叫小明"))
        self.assertIn("小明", bot.respond("我叫什么"))

    def test_arithmetic_flow(self):
        bot = Bot()
        self.assertEqual(bot.respond("3+5"), "3 + 5 = 8")
        self.assertEqual(bot.respond("再加2"), "8 + 2 = 10")

    def test_knowledge_flow(self):
        bot = Bot()
        self.assertEqual(bot.respond("猫是动物吗"), "是的，猫是动物")

    def test_unknown_entity_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("火星是动物吗"), responses.RESPONSES["fallback"])

    def test_nonsense_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("宇宙的终极答案是什么"), responses.RESPONSES["fallback"])

    def test_exit_farewell(self):
        bot = Bot()
        self.assertIn(bot.respond("再见"), responses.RESPONSES["farewell"])

    def test_history_records_turn(self):
        bot = Bot()
        bot.respond("你好")
        self.assertEqual(bot.memory.history[-2][0], "user")
        self.assertEqual(bot.memory.history[-1][0], "ai")

    def test_self_question_does_not_store_name(self):
        bot = Bot()
        r = bot.respond("我是动物吗")
        self.assertIsNone(bot.memory.user_name)
        self.assertIn(r, responses.RESPONSES["fallback"])

    def test_question_does_not_store_name(self):
        bot = Bot()
        r = bot.respond("我是不是小明")
        self.assertIsNone(bot.memory.user_name)
        self.assertIn(r, responses.RESPONSES["fallback"])

    def test_no_name_after_question(self):
        bot = Bot()
        bot.respond("我是动物吗")
        self.assertIn("还没告诉我", bot.respond("我叫什么"))

    def test_name_still_stored_on_intro(self):
        bot = Bot()
        bot.respond("我叫小明")
        self.assertEqual(bot.memory.user_name, "小明")
        self.assertIn("小明", bot.respond("我叫什么"))

    def test_normalize_fullwidth_and_symbols(self):
        bot = Bot()
        self.assertEqual(bot.respond("３＋５"), "3 + 5 = 8")
        self.assertEqual(bot.respond("3×4"), "3 * 4 = 12")
        self.assertEqual(bot.respond("8÷2"), "8 / 2 = 4")
        self.assertEqual(bot.respond("3—1"), "3 - 1 = 2")

    def test_long_input_capped(self):
        bot = Bot()
        bot.respond("啊" * 600)
        self.assertEqual(len(bot.memory.history[-2][1]), 500)

    def test_dispatch_exception_falls_back(self):
        bot = Bot()
        bot._dispatch = lambda intent, text: (_ for _ in ()).throw(RuntimeError("x"))
        self.assertIn(bot.respond("你好"), responses.RESPONSES["fallback"])

    def test_empty_dispatch_reply_falls_back(self):
        bot = Bot()
        bot._dispatch = lambda intent, text: ""
        self.assertIn(bot.respond("你好"), responses.RESPONSES["fallback"])

    def test_question_mark_self_description_not_name(self):
        bot = Bot()
        r = bot.respond("我是动物？")
        self.assertIsNone(bot.memory.user_name)
        self.assertIn(r, responses.RESPONSES["fallback"])
        bot.respond("我是动物?")
        self.assertIsNone(bot.memory.user_name)

    def test_compound_intro_with_question_keeps_name(self):
        bot = Bot()
        bot.respond("我叫小明，猫是动物吗")
        self.assertEqual(bot.memory.user_name, "小明")
        self.assertIn("小明", bot.respond("我叫什么"))

    def test_explicit_compound_intro_with_self_question(self):
        bot = Bot()
        bot.respond("我的名字是小刚，我是谁")
        self.assertEqual(bot.memory.user_name, "小刚")

    def test_question_mark_intro_still_stores_name(self):
        bot = Bot()
        r = bot.respond("我叫小明？")
        self.assertEqual(bot.memory.user_name, "小明")
        self.assertIn("小明", r)

    def test_intro_with_question_suffix(self):
        bot = Bot()
        bot.respond("我叫小明，你呢？")
        self.assertEqual(bot.memory.user_name, "小明")

    def test_my_name_is_with_question(self):
        bot = Bot()
        bot.respond("我的名字是小明？")
        self.assertEqual(bot.memory.user_name, "小明")

    def test_question_mark_self_description_still_not_name(self):
        bot = Bot()
        r = bot.respond("我是动物？")
        self.assertIsNone(bot.memory.user_name)
        self.assertIn(r, responses.RESPONSES["fallback"])

    def test_your_name_question(self):
        bot = Bot()
        r = bot.respond("你的名字是什么")
        self.assertIn("小呆", r)

    def test_tech_history_flow(self):
        bot = Bot()
        self.assertIn("爱迪生", bot.respond("谁发明了电灯"))
        self.assertIn("1879", bot.respond("电灯是什么时候发明的"))

    def test_jiangsu_geo_flow(self):
        bot = Bot()
        self.assertIn("南京", bot.respond("江苏省会在哪"))
        reply = bot.respond("江苏有哪些地级市")
        self.assertIn("南京", reply)
        self.assertIn("苏州", reply)
        self.assertIn("苏南", bot.respond("苏州在苏南吗"))

    def test_unknown_knowledge_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("谁发明了时光机"), responses.RESPONSES["fallback"])

    def test_river_with_strong_question(self):
        bot = Bot()
        self.assertIn("沿江", bot.respond("南京在长江边吗"))

    def test_intro_cue(self):
        bot = Bot()
        self.assertIn("南京", bot.respond("介绍一下南京"))

    def test_bare_knowledge_names(self):
        bot = Bot()
        self.assertIn("1879", bot.respond("电灯"))
        self.assertIn("南京", bot.respond("南京"))
        self.assertIn("原子能", bot.respond("第三次科技革命"))


if __name__ == "__main__":
    unittest.main()
