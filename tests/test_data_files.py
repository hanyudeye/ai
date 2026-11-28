import unittest

from chat.skills.knowledge._data import load_json

EXPECTED_EVENT_KEYS = {
    "name", "aliases", "inventor", "year", "approx", "stage", "region", "desc",
}
EXPECTED_CITY_NAMES = {
    "南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港",
    "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁",
}
EXPECTED_PROVINCE_KEYS = {"name", "capital", "neighbors", "coast", "desc"}


class TestDataFiles(unittest.TestCase):
    def test_tech_history_data(self):
        data = load_json("tech_history.json")
        self.assertEqual(len(data["events"]), 18)
        self.assertEqual(len(data["eras"]), 3)

        eras = data["eras"]
        for era in eras:
            for key in ("name", "period", "region", "desc"):
                self.assertIn(key, era)

        tokens = set()
        for event in data["events"]:
            self.assertTrue(EXPECTED_EVENT_KEYS <= set(event), event.get("name"))
            self.assertIsInstance(event["year"], int)
            self.assertIsInstance(event["approx"], bool)
            self.assertIsInstance(event["stage"], str)
            self.assertTrue(event["stage"])
            self.assertIsInstance(event["aliases"], list)
            for token in [event["name"], *event["aliases"]]:
                self.assertGreaterEqual(len(token), 2, token)
                self.assertNotIn(token, tokens, f"重复的名称/别名：{token}")
                tokens.add(token)

    def test_jiangsu_geo_data(self):
        data = load_json("jiangsu_geo.json")
        self.assertEqual(len(data["cities"]), 13)

        province = data["province"]
        self.assertTrue(EXPECTED_PROVINCE_KEYS <= set(province))
        self.assertEqual(province["capital"], "南京")
        self.assertEqual(
            province["neighbors"], ["山东", "安徽", "浙江", "上海"]
        )
        self.assertIsInstance(province["coast"], bool)

        names = {city["name"] for city in data["cities"]}
        self.assertEqual(names, EXPECTED_CITY_NAMES)
        self.assertIn(province["capital"], names)

        tokens = set()
        for city in data["cities"]:
            self.assertIn(city["region"], {"苏南", "苏中", "苏北"})
            self.assertIsInstance(city["river"], bool)
            self.assertIsInstance(city["coast"], bool)
            for token in [city["name"], *city.get("aliases", [])]:
                self.assertNotIn(token, tokens, f"重复的名称/别名：{token}")
                tokens.add(token)

        coastal = {c["name"] for c in data["cities"] if c["coast"]}
        self.assertEqual(coastal, {"连云港", "盐城", "南通"})
        river = {c["name"] for c in data["cities"] if c["river"]}
        self.assertEqual(
            river,
            {"南京", "无锡", "常州", "苏州", "南通", "扬州", "镇江", "泰州"},
        )


if __name__ == "__main__":
    unittest.main()
