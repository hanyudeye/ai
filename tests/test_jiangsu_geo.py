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

    def test_bare_city(self):
        self.assertIn("南京", jiangsu_geo.handle("南京"))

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

    def test_river_no(self):
        self.assertIn("不沿江", jiangsu_geo.handle("盐城沿江吗"))

    def test_province_coast(self):
        self.assertIn("黄海", jiangsu_geo.handle("江苏靠海吗"))

    def test_non_capital_is_not_capital(self):
        reply = jiangsu_geo.handle("苏州是省会吗")
        self.assertIn("不是", reply)
        self.assertIn("南京", reply)

    def test_coastal_city_list(self):
        reply = jiangsu_geo.handle("江苏有哪些沿海城市")
        for name in ["连云港", "盐城", "南通"]:
            self.assertIn(name, reply)

    def test_combined_lists(self):
        reply = jiangsu_geo.handle("江苏有哪些沿海和沿江城市")
        self.assertIn("连云港", reply)
        self.assertIn("南京", reply)

    def test_relative_position_returns_none(self):
        self.assertIsNone(jiangsu_geo.handle("南京在苏州的南边吗"))

    def test_city_compound_hazards(self):
        for text in [
            "南京路在哪里",
            "常州人",
            "扬州炒饭",
            "苏州河在哪里",
            "我喜欢南京",
            "台州在哪里",
        ]:
            self.assertIsNone(jiangsu_geo.handle(text), text)

    def test_directional_place_compounds(self):
        for text in [
            "南京南站在哪里",
            "南京东路在哪里",
            "苏州北站在哪里",
            "南京中山陵在哪里",
        ]:
            self.assertIsNone(jiangsu_geo.handle(text), text)

    def test_region_collision_with_jiangsu(self):
        reply = jiangsu_geo.handle("江苏南京在哪里")
        self.assertIn("南京", reply)
        self.assertNotIn("属于苏南", reply)
        reply = jiangsu_geo.handle("江苏南通在哪里")
        self.assertIn("南通", reply)
        self.assertNotIn("属于苏中", reply)

    def test_relative_position_without_de(self):
        self.assertIsNone(jiangsu_geo.handle("南京在苏州南边吗"))
        self.assertIsNone(jiangsu_geo.handle("徐州在南京北边吗"))

    def test_region_still_works(self):
        self.assertIn("苏南", jiangsu_geo.handle("南京在江苏南部吗"))

    def test_river_synonyms(self):
        self.assertIn("沿江", jiangsu_geo.handle("南通靠江吗"))
        self.assertIn("沿江", jiangsu_geo.handle("南京临江吗"))

    def test_city_belongs_to_jiangsu(self):
        self.assertIn("江苏", jiangsu_geo.handle("苏州属于江苏吗"))

    def test_shi_suffixed_place_compounds(self):
        for text in [
            "南京市南站在哪里",
            "苏州市北站在哪里",
            "南京市中山陵在哪里",
            "南京市长江路在哪里",
            "南京市长江大桥在哪里",
            "常州市东站在哪里",
        ]:
            self.assertIsNone(jiangsu_geo.handle(text), text)

    def test_shi_suffixed_city_still_works(self):
        self.assertIn("南京", jiangsu_geo.handle("南京市在哪里"))
        self.assertIn("苏州", jiangsu_geo.handle("苏州市在哪里"))

    def test_unknown_returns_none(self):
        self.assertIsNone(jiangsu_geo.handle("火星在哪里"))
        self.assertIsNone(jiangsu_geo.handle("时光机在江苏哪里"))

    def test_negated_lists_return_none(self):
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不靠海"))
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不沿江"))
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不是沿海城市"))
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不在沿海"))
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不靠长江"))
        self.assertIsNone(jiangsu_geo.handle("江苏哪些城市不濒海"))


if __name__ == "__main__":
    unittest.main()
