import unittest

from chat.skills.knowledge import tech_history


class TestTechHistory(unittest.TestCase):
    def test_who_invented_light_bulb(self):
        self.assertIn("爱迪生", tech_history.handle("谁发明了电灯"))

    def test_when_light_bulb(self):
        self.assertIn("1879", tech_history.handle("电灯是什么时候发明的"))

    def test_inventor_lookup(self):
        self.assertIn("电灯", tech_history.handle("爱迪生发明了什么"))

    def test_compare_order(self):
        reply = tech_history.handle("先有电话还是先有电灯")
        self.assertIn("电话（1876年）比电灯（1879年）早", reply)

    def test_compare_equal_year(self):
        reply = tech_history.handle("先有互联网还是先有登月")
        self.assertIn("1969", reply)
        self.assertIn("都在", reply)

    def test_era(self):
        self.assertIn("蒸汽机", tech_history.handle("第一次工业革命是什么"))

    def test_bare_era(self):
        self.assertIn("电力", tech_history.handle("第二次工业革命"))

    def test_timeline(self):
        reply = tech_history.handle("科技发展史时间线")
        self.assertIn("1879", reply)
        self.assertIn("1946", reply)

    def test_timeline_does_not_swallow_specific_question(self):
        reply = tech_history.handle("科技史中电灯是什么时候发明的")
        self.assertIn("1879", reply)
        self.assertNotIn("大事记", reply)

    def test_timeline_requires_explicit_intent(self):
        self.assertIsNone(tech_history.handle("公司发展历程"))
        self.assertIsNone(tech_history.handle("科技史中原子弹是谁发明的"))

    def test_what_is(self):
        self.assertIn("白炽灯", tech_history.handle("什么是电灯"))

    def test_desc_question(self):
        self.assertIn("白炽灯", tech_history.handle("电灯是什么"))

    def test_bare_event(self):
        self.assertIn("1879", tech_history.handle("电灯"))

    def test_approx_year(self):
        self.assertIn("约1040", tech_history.handle("活字印刷术是什么时候发明的"))

    def test_compound_words_are_not_events(self):
        self.assertIsNone(tech_history.handle("电话亭是谁发明的"))
        self.assertIsNone(tech_history.handle("电话簿是谁发明的"))
        self.assertIsNone(tech_history.handle("电话簿怎么查"))
        self.assertIsNone(tech_history.handle("谁发明了飞机场"))
        self.assertIsNone(tech_history.handle("汽车站怎么走"))
        self.assertIsNone(tech_history.handle("火药味是什么"))
        self.assertIsNone(tech_history.handle("计算机科学是什么"))
        self.assertIsNone(tech_history.handle("蒸汽机车是谁发明的"))

    def test_unrelated_sentence_is_not_answered(self):
        self.assertIsNone(tech_history.handle("我爱电灯"))

    def test_inventor_compound(self):
        self.assertIsNone(tech_history.handle("诺贝尔发明了什么"))

    def test_unknown_returns_none(self):
        self.assertIsNone(tech_history.handle("谁发明了时光机"))
        self.assertIsNone(tech_history.handle("火星在哪里"))


if __name__ == "__main__":
    unittest.main()
