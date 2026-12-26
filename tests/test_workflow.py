import json
import unittest
from pathlib import Path

from src.schema import schema_errors
from src.workflow import process

DIRECTORY = json.loads(
    (Path(__file__).parent.parent / "data" / "directory.json").read_text(encoding="utf-8"))


class WorkflowTest(unittest.TestCase):
    def accept(self, request):
        result = process(request, DIRECTORY)
        self.assertEqual(result["decision"], "ACCEPT", result["reasons"])
        return result["contract"]

    def refer(self, request, reason):
        result = process(request, DIRECTORY)
        self.assertEqual(result["decision"], "REFER")
        self.assertIsNone(result["contract"])
        self.assertIn(reason, result["reasons"])

    def test_denial_words_give_deny(self):
        for words in ("Deny", "Block", "Do not allow"):
            contract = self.accept(f"{words} guests to reach the exam server, Friday 08:00-18:00")
            self.assertEqual(contract["action"], "deny")
            self.assertEqual(contract["source_group"], "guests")

    def test_narrow_group_is_kept(self):
        contract = self.accept(
            "Allow final-year AIML students to reach the GPU lab, Tuesday 10:00-16:00")
        self.assertEqual(contract["source_group"], "final-year AIML students")

    def test_weekdays_and_exception(self):
        contract = self.accept("Block hostel residents to reach gaming sites, "
                               "weekdays except Wednesday 20:00-23:00, except the e-sports club")
        self.assertEqual(contract["days"], ["Mon", "Tue", "Thu", "Fri"])
        self.assertEqual(contract["exceptions"], ["e-sports club"])

    def test_one_minute_window_is_accepted(self):
        self.accept("Allow guests to reach the library portal, Monday 09:00-09:01")

    def test_bad_times_are_referred(self):
        self.refer("Allow guests to reach the library portal, Monday 17:00-09:00",
                   "start_not_before_end: 17:00-09:00")
        self.refer("Allow guests to reach the library portal, Monday 09:00-24:00",
                   "schema: end_time must be HH:MM")

    def test_unknown_names_are_referred(self):
        self.refer("Allow pilots to reach the library portal, Monday 09:00-10:00",
                   "unknown_group: pilots")
        self.refer("Deny guests to reach the exam server, Monday 09:00-10:00, except pilots",
                   "unknown_exception: pilots")

    def test_free_wording_is_referred(self):
        self.refer("Give them access to the server tomorrow", "outside_grammar")
        self.refer("", "outside_grammar")

    def test_schema_rejects_missing_field(self):
        self.assertTrue(schema_errors({"action": "allow"}))


if __name__ == "__main__":
    unittest.main()
