import unittest

from chat import responses


class TestResponses(unittest.TestCase):
    def test_pick_returns_member_of_group(self):
        self.assertIn(responses.pick("greeting"), responses.RESPONSES["greeting"])

    def test_pick_formats_named_template(self):
        result = responses.pick("greeting_named", name="小明")
        self.assertIn("小明", result)

    def test_all_groups_are_non_empty(self):
        for group, items in responses.RESPONSES.items():
            self.assertTrue(items, f"{group} 不能为空")


if __name__ == "__main__":
    unittest.main()
