"""Malformed contracts must be refused with a reason, and must never crash the program."""
import unittest

from src.schema import schema_errors

GOOD = {"action": "allow", "source_group": "guests", "destination": "library portal",
        "service": "https", "days": ["Mon"], "start_time": "09:00", "end_time": "10:00",
        "exceptions": []}


class MalformedTest(unittest.TestCase):
    def test_good_contract_has_no_errors(self):
        self.assertEqual(schema_errors(GOOD), [])

    def test_not_a_contract(self):
        missing = {key: value for key, value in GOOD.items() if key != "service"}
        for value in (None, "allow guests", 5, [], [GOOD], {}, missing, {**GOOD, "note": "hi"}):
            self.assertEqual(schema_errors(value), ["schema: wrong or missing fields"], value)

    def test_wrong_values(self):
        bad = {
            "action": ["permit", "ALLOW", "", None, True, ["allow"], {}],
            "source_group": ["", None, 5, {}, ["guests"]],
            "destination": ["", None, 5, {}, ["library portal"]],
            "service": [5, [], {}],
            "days": [None, "Mon", [], ["Monday"], ["Mon", "Mon"], [["Mon"]], [{}], [None]],
            "start_time": [None, 900, "9:00", "24:00", "09:60", "9 am", "09:00\n", []],
            "end_time": [None, 1000, "9:00", "24:00", "09:60", "9 am", "10:00\n", []],
            "exceptions": [None, "guests", [None], [{}], [["guests"]], ["guests", "guests"]],
        }
        for field, values in bad.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    errors = schema_errors({**GOOD, field: value})
                    self.assertEqual(len(errors), 1)
                    self.assertIn(field, errors[0])


if __name__ == "__main__":
    unittest.main()
