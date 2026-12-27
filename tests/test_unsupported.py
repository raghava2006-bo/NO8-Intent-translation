"""Requests that say more than a contract can hold must be referred.

A model could turn each of these into a normal-looking contract, so the checks are
tested directly with that contract. The parser is not used here.
"""
import json
import unittest
from pathlib import Path

from src.checks import contract_errors

DIRECTORY = json.loads(
    (Path(__file__).parent.parent / "data" / "directory.json").read_text(encoding="utf-8"))
WHEN = ", Monday 09:00-10:00"


def contract(action):
    return {"action": action, "source_group": "guests", "destination": "library portal",
            "service": "https", "days": ["Mon"], "start_time": "09:00",
            "end_time": "10:00", "exceptions": []}


class UnsupportedTest(unittest.TestCase):
    def refused(self, request, reason, actions=("allow", "deny")):
        for action in actions:
            with self.subTest(request=request, action=action):
                found = " ".join(contract_errors(contract(action), request + WHEN, DIRECTORY))
                self.assertIn(reason, found)

    def test_conditions_are_referred(self):
        for request in ("Allow guests to use the library portal if they have a pass",
                        "Allow guests with a pass to use the library portal",
                        "Let guests use the library portal when a librarian is there"):
            self.refused(request, "unsupported_wording")

    def test_unknown_group_beside_a_known_one_is_referred(self):
        for request in ("Allow guests and the chess club to use the library portal",
                        "Allow the chess club and guests to use the library portal",
                        "Allow guests and staff to use the library portal"):
            self.refused(request, "unsupported_wording")

    def test_unlisted_denial_wording_is_referred(self):
        for request in ("The library portal is off limits to guests",
                        "Guests are barred from the library portal",
                        "Keep the library portal closed to guests"):
            self.refused(request, "unsupported_wording")

    def test_two_denials_are_referred(self):
        for request in ("No guests should be blocked from the library portal",
                        "Do not keep guests off the library portal"):
            self.refused(request, "action_unclear", actions=("deny",))

    def test_missing_action_is_referred(self):
        self.refused("Guests, library portal", "action_unclear", actions=("allow",))

    def test_words_in_another_script_are_referred(self):
        self.refused("Allow guests to use the library portal \u092f\u0926\u093f", "unsupported_wording")

    def test_no_or_stop_as_a_separate_word_is_referred(self):
        for request in ("No, allow guests to use the library portal",
                        "Stop, guests can use the library portal",
                        "Guests can use the library portal, no"):
            self.refused(request, "action_unclear")

    def test_duty_is_not_permission(self):
        self.refused("Guests must use the library portal", "action_unclear", actions=("allow",))

    def test_reversed_direction_is_referred(self):
        self.refused("Allow access from the library portal to guests", "action_unclear",
                     actions=("allow",))

    def test_exception_that_is_also_denied_is_referred(self):
        request = "Block hostel residents from the library portal, but guests can still not use it"
        broken = {**contract("deny"), "source_group": "hostel residents", "exceptions": ["guests"]}
        self.assertIn("exception_unclear",
                      " ".join(contract_errors(broken, request + WHEN, DIRECTORY)))

    def test_valid_controls_still_pass(self):
        for action, request in (
                ("allow", "Allow guests to reach the library portal"),
                ("allow", "Please let guests use the library portal"),
                ("allow", "Guests may access the library portal"),
                ("allow", "Could you give guests access to the library portal"),
                ("deny", "Do not allow guests to reach the library portal"),
                ("deny", "Guests cannot use the library portal"),
                ("deny", "Keep guests off the library portal"),
                ("deny", "Guests should be blocked from the library portal")):
            with self.subTest(request):
                self.assertEqual(
                    contract_errors(contract(action), request + WHEN, DIRECTORY), [])


if __name__ == "__main__":
    unittest.main()
