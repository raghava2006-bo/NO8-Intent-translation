import json
import unittest
from pathlib import Path

from src.checks import wording_errors

DATA = Path(__file__).parent.parent / "data"
DIRECTORY = json.loads((DATA / "directory.json").read_text(encoding="utf-8"))


def contract(action="allow", group="guests", place="library portal", exceptions=()):
    return {"action": action, "source_group": group, "destination": place,
            "service": "https", "days": ["Mon"], "start_time": "09:00",
            "end_time": "10:00", "exceptions": list(exceptions)}


class WordingTest(unittest.TestCase):
    def errors(self, request, **fields):
        return wording_errors(contract(**fields), request, DIRECTORY)

    def test_denial_changed_to_allow_is_caught(self):
        for request in ("Do not let guests use the library portal",
                        "Guests shouldn't use the library portal",
                        "Keep guests off the library portal",
                        "Block guests from the library portal"):
            self.assertEqual(self.errors(request, action="deny"), [], request)
            self.assertIn("action_mismatch: request has a denial word but action is allow",
                          self.errors(request, action="allow"), request)

    def test_allow_changed_to_deny_is_caught(self):
        request = "Let guests use the library portal"
        self.assertEqual(self.errors(request), [])
        self.assertIn("action_mismatch: action is deny but request has no denial word",
                      self.errors(request, action="deny"))

    def test_but_not_is_an_exception_not_a_denial(self):
        request = "Let guests use the library portal, but not hostel residents"
        self.assertEqual(self.errors(request, exceptions=["hostel residents"]), [])

    def test_word_containing_no_is_not_a_denial(self):
        self.assertEqual(self.errors("Let guests use the library portal from noon"), [])

    def test_invented_names_are_caught(self):
        request = "Let guests use the library portal"
        self.assertIn("name_not_in_request: exam server",
                      self.errors(request, place="exam server"))
        self.assertIn("name_not_in_request: robotics staff",
                      self.errors(request, group="robotics staff"))

    def test_name_in_another_word_order_is_accepted(self):
        request = "Let AIML students in their final year use the library portal"
        self.assertEqual(self.errors(request, group="final-year AIML students"), [])

    def test_widened_group_is_caught(self):
        request = "Let final-year AIML students use the library portal"
        self.assertEqual(self.errors(request, group="AIML students"),
                         ["group_left_out: final-year AIML students"])

    def test_dropped_exception_is_caught(self):
        request = "Block guests from the library portal, except the e-sports club"
        self.assertEqual(self.errors(request, action="deny"), ["group_left_out: e-sports club"])


if __name__ == "__main__":
    unittest.main()
