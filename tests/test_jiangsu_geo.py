import unittest

from chat.skills.knowledge import jiangsu_geo


class TestJiangsuGeo(unittest.TestCase):
    def test_capital(self):
        self.assertIn("南京", jiangsu_geo.handle("江苏省会在哪"))

    def test_city_count_and_list(self):
        reply = jiangsu_geo.handle("江苏有哪些地级市")
        for name in ["南京", "苏州", "徐州", "连云港", "宿迁"]:
            self.assertIn(name, reply)
        self.assertIn("13", reply)

    def test_neighbors(self):
        reply = jiangsu_geo.handle("江苏和哪些省接壤")
        for name in ["山东", "安徽", "浙江", "上海"]:
            self.assertIn(name, reply)

    def test_city_where(self):
        self.assertIn("南京", jiangsu_geo.handle("南京在哪里"))

    def test_province_of_city(self):
        self.assertIn("江苏", jiangsu_geo.handle("苏州是哪个省的"))

    def test_region_yes(self):
        self.assertIn("苏南", jiangsu_geo.handle("苏州在苏南吗"))

    def test_region_no_corrects(self):
        reply = jiangsu_geo.handle("徐州在苏南吗")
        self.assertIn("不是", reply)
        self.assertIn("苏北", reply)

    def test_coast_yes(self):
        self.assertIn("沿海", jiangsu_geo.handle("连云港靠海吗"))

    def test_coast_no(self):
        self.assertIn("不沿海", jiangsu_geo.handle("南京靠海吗"))

    def test_river_yes(self):
        self.assertIn("沿江", jiangsu_geo.handle("南京沿江吗"))

    def test_coastal_city_list(self):
        reply = jiangsu_geo.handle("江苏有哪些沿海城市")
        for name in ["连云港", "盐城", "南通"]:
            self.assertIn(name, reply)

    def test_unknown_returns_none(self):
        self.assertIsNone(jiangsu_geo.handle("火星在哪里"))
        self.assertIsNone(jiangsu_geo.handle("时光机在江苏哪里"))


if __name__ == "__main__":
    unittest.main()
