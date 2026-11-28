import unittest

from chat.skills.knowledge import tech_history


class TestTechHistory(unittest.TestCase):
    def test_who_invented_light_bulb(self):
        self.assertIn("爱迪生", tech_history.handle("谁发明了电灯"))

    def test_when_light_bulb(self):
        reply = tech_history.handle("电灯是什么时候发明的")
        self.assertIn("1879", reply)

    def test_inventor_lookup(self):
        self.assertIn("电灯", tech_history.handle("爱迪生发明了什么"))

    def test_compare_order(self):
        reply = tech_history.handle("先有电话还是先有电灯")
        self.assertIn("电话", reply)
        self.assertIn("早", reply)

    def test_era(self):
        self.assertIn("蒸汽机", tech_history.handle("第一次工业革命是什么"))

    def test_timeline(self):
        reply = tech_history.handle("科技发展史时间线")
        self.assertIn("1879", reply)
        self.assertIn("1946", reply)

    def test_what_is(self):
        self.assertIn("白炽灯", tech_history.handle("什么是电灯"))

    def test_bare_event(self):
        self.assertIn("1879", tech_history.handle("电灯"))

    def test_unknown_returns_none(self):
        self.assertIsNone(tech_history.handle("谁发明了时光机"))
        self.assertIsNone(tech_history.handle("火星在哪里"))


if __name__ == "__main__":
    unittest.main()
