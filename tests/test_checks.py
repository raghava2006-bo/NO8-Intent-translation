import json
import unittest
from pathlib import Path

from src.checks import contract_errors, wording_errors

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


    def test_swapped_group_and_exception_is_caught(self):
        request = "Block guests from the library portal, except the e-sports club"
        self.assertEqual(self.errors(request, action="deny", exceptions=["e-sports club"]), [])
        self.assertIn("wrong_role: e-sports club is an exception in the request",
                      self.errors(request, action="deny", group="e-sports club",
                                  exceptions=["guests"]))

    def test_unclear_wording_is_referred(self):
        for request, action, reason in (
                ("Do not block guests from the library portal", "deny", "action_unclear"),
                ("Block guests from the library portal except pilots", "deny", "exception_unclear"),
                ("Let guests use the library portal unless it is full", "allow",
                 "exception_unclear"),
                ("Let guests use the library portal and the exam server", "allow",
                 "destination_left_out"),
                ("Let guests use the library portal over ssh", "allow", "service_mismatch")):
            found = " ".join(self.errors(request, action=action))
            self.assertIn(reason, found, request)


    def test_mentor_probes_are_caught(self):
        """The cases the mentor found on 27 December, which commit 7cdd8f6 accepted."""
        request = "Allow AIML students to reach the library portal, Monday 09:00-10:00"
        good = contract(group="AIML students")
        self.assertEqual(contract_errors(good, request, DIRECTORY), [])
        for change, reason in (({"days": ["Fri"]}, "days_mismatch"),
                               ({"start_time": "01:00"}, "time_mismatch"),
                               ({"end_time": "23:59"}, "time_mismatch"),
                               ({"service": "ssh"}, "wrong_service"),
                               ({"exceptions": ["guests"]}, "exception_not_in_request")):
            found = " ".join(contract_errors({**good, **change}, request, DIRECTORY))
            self.assertIn(reason, found, change)

        request = ("Allow guests to reach the library portal, Monday 09:00-10:00, "
                   "except AIML students")
        good = contract(exceptions=["AIML students"])
        self.assertEqual(contract_errors(good, request, DIRECTORY), [])
        swapped = contract(group="AIML students", exceptions=["guests"])
        self.assertIn("wrong_role", " ".join(contract_errors(swapped, request, DIRECTORY)))


if __name__ == "__main__":
    unittest.main()
