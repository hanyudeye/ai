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


if __name__ == "__main__":
    unittest.main()
