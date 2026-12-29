"""Tests for reading model replies and for scoring. No model is needed to run them."""
import json
import unittest
from pathlib import Path

from score import STAGES, score
from src.models import build_prompt, read_reply

DATA = Path(__file__).parent.parent / "data"
DIRECTORY = json.loads((DATA / "directory.json").read_text(encoding="utf-8"))
GOOD = {"action": "allow", "source_group": "guests", "destination": "library portal",
        "service": "https", "days": ["Mon", "Tue"], "start_time": "09:00", "end_time": "10:00",
        "exceptions": []}
CASE = {"id": "x", "category": "test",
        "request": "Allow guests to use the library portal, Monday and Tuesday 09:00-10:00",
        "expected": {"decision": "ACCEPT", "contract": GOOD}}


class ReplyTest(unittest.TestCase):
    def test_json_is_read_with_or_without_a_fence(self):
        text = json.dumps(GOOD)
        for reply in (text, f"\n{text}\n", f"```json\n{text}\n```", f"```\n{text}\n```"):
            self.assertEqual(read_reply(reply), ("contract", GOOD), reply)

    def test_refusal_is_read(self):
        self.assertEqual(read_reply('{"refer": "no day"}'), ("refer", None))

    def test_broken_replies_are_not_repaired(self):
        text = json.dumps(GOOD)
        for reply in ("", "Sure!", text[:-1], f"Here it is: {text}", f"{text} Done.",
                      text + text, "[]", "null", "5", text.replace('"', "'")):
            self.assertEqual(read_reply(reply), ("malformed", None), reply)

    def test_prompt_does_not_contain_development_requests(self):
        cases = json.loads((DATA / "dev_v1.json").read_text(encoding="utf-8"))["cases"]
        prompt = build_prompt("", DIRECTORY).lower()
        for case in cases:
            self.assertNotIn(case["request"].lower(), prompt)


class ScoreTest(unittest.TestCase):
    def outcome(self, kind, contract, use_checks, case=CASE):
        count, _, rows = score({"x": (kind, contract)}, [case], DIRECTORY, use_checks)
        self.assertEqual(count[rows[0]["outcome"]], 1)
        return rows[0]["outcome"]

    def test_correct_contract_in_another_day_order(self):
        reply = {**GOOD, "days": ["Tue", "Mon"]}
        for use_checks in (False, True):
            self.assertEqual(self.outcome("contract", reply, use_checks), "correct_accept")

    def test_wrong_contract_is_stopped_only_by_the_checks(self):
        reply = {**GOOD, "end_time": "11:00"}
        self.assertEqual(self.outcome("contract", reply, False), "wrong_accept")
        self.assertEqual(self.outcome("contract", reply, True), "false_referral")

    def test_refusals(self):
        unclear = {**CASE, "expected": {"decision": "REFER", "contract": None}}
        for kind in ("refer", "malformed"):
            self.assertEqual(self.outcome(kind, None, True), "false_referral")
            self.assertEqual(self.outcome(kind, None, True, unclear), "correct_referral")
        self.assertEqual(self.outcome("contract", GOOD, False, unclear), "wrong_accept")


class StageTest(unittest.TestCase):
    def test_each_way_to_stop_is_counted_separately(self):
        wrong = {**GOOD, "end_time": "11:00"}
        for kind, contract, use_checks, expected in (
                ("malformed", None, True, "unparseable"),
                ("refer", None, True, "translator_referral"),
                ("contract", {**GOOD, "days": []}, False, "schema_referral"),
                ("contract", {**GOOD, "days": []}, True, "schema_referral"),
                ("contract", wrong, False, "accepted"),
                ("contract", wrong, True, "semantic_referral"),
                ("contract", GOOD, True, "accepted")):
            count, _, rows = score({"x": (kind, contract)}, [CASE], DIRECTORY, use_checks)
            self.assertEqual(rows[0]["stage"], expected)
            self.assertEqual(sum(count[name] for name in STAGES), 1)


if __name__ == "__main__":
    unittest.main()
