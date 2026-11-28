import unittest

from chat.skills import knowledge


class TestKnowledge(unittest.TestCase):
    def test_is_a_true(self):
        self.assertTrue(knowledge.is_a("猫", "动物"))

    def test_is_a_through_parent(self):
        self.assertTrue(knowledge.is_a("苹果", "植物"))

    def test_is_a_false(self):
        self.assertFalse(knowledge.is_a("苹果", "动物"))

    def test_is_a_unknown(self):
        self.assertIsNone(knowledge.is_a("火星", "动物"))

    def test_yes_question(self):
        self.assertEqual(knowledge.handle("猫是动物吗"), "是的，猫是动物")

    def test_no_question_gives_real_category(self):
        self.assertEqual(knowledge.handle("苹果是动物吗"), "不是，苹果是水果")

    def test_parent_category_question(self):
        self.assertEqual(knowledge.handle("苹果是植物吗"), "是的，苹果是植物")

    def test_what_is(self):
        self.assertIn("恒星", knowledge.handle("什么是太阳"))

    def test_unknown_entity_returns_none(self):
        self.assertIsNone(knowledge.handle("火星是动物吗"))
        self.assertIsNone(knowledge.handle("什么是火星"))

    def test_non_knowledge_question_returns_none(self):
        self.assertIsNone(knowledge.handle("苹果是不是很好吃"))

    def test_unknown_target_category_returns_none(self):
        self.assertIsNone(knowledge.handle("猫是铅笔吗"))

    def test_sun_is_star(self):
        self.assertEqual(knowledge.handle("太阳是恒星吗"), "是的，太阳是恒星")

    def test_sun_is_celestial_body_through_parent(self):
        self.assertEqual(knowledge.handle("太阳是天体吗"), "是的，太阳是天体")

    def test_trailing_particle_is_stripped(self):
        self.assertEqual(knowledge.handle("猫是不是动物吗"), "是的，猫是动物")

    def test_empty_what_is_returns_none(self):
        self.assertIsNone(knowledge.handle("什么是"))


if __name__ == "__main__":
    unittest.main()
