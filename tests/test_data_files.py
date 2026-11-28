import unittest

from chat.skills.knowledge._data import load_json


class TestDataFiles(unittest.TestCase):
    def test_tech_history_data(self):
        data = load_json("tech_history.json")
        self.assertEqual(len(data["events"]), 18)
        self.assertEqual(len(data["eras"]), 3)
        for event in data["events"]:
            for key in ("name", "inventor", "year", "desc"):
                self.assertIn(key, event)
            self.assertIsInstance(event["year"], int)

    def test_jiangsu_geo_data(self):
        data = load_json("jiangsu_geo.json")
        self.assertEqual(len(data["cities"]), 13)
        names = {city["name"] for city in data["cities"]}
        self.assertEqual(len(names), 13)
        self.assertEqual(data["province"]["capital"], "南京")
        for city in data["cities"]:
            self.assertIn(city["region"], {"苏南", "苏中", "苏北"})
            self.assertIsInstance(city["river"], bool)
            self.assertIsInstance(city["coast"], bool)


if __name__ == "__main__":
    unittest.main()
