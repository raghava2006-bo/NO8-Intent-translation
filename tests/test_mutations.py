"""Mutation tests: take a correct contract, break one thing, expect a complaint.

The correct contracts are the expected answers in data/, not the parser's output,
so free-wording requests are covered too.
"""
import json
import unittest
from pathlib import Path

from src.checks import contract_errors
from src.schema import DAYS, schema_errors

DATA = Path(__file__).parent.parent / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


DIRECTORY = load("directory.json")
CASES = [case for name in ("cases_v1.json", "dev_v1.json") for case in load(name)["cases"]
         if case["expected"]["decision"] == "ACCEPT"]


def mutations(good):
    """Yield (name, broken contract). Each one changes a single part of the meaning."""
    groups, places = DIRECTORY["groups"], DIRECTORY["destinations"]
    days, exceptions = good["days"], good["exceptions"]
    unused_days = [day for day in DAYS if day not in days]
    unused_groups = [g for g in groups if g != good["source_group"] and g not in exceptions]

    yield "wrong_action", {**good, "action": "deny" if good["action"] == "allow" else "allow"}
    yield "wrong_service", {**good, "service": "ssh" if good["service"] == "https" else "https"}
    yield "wrong_day", {**good, "days": unused_days[:1]}
    yield "extra_day", {**good, "days": days + unused_days[:1]}
    if len(days) > 1:
        yield "missing_day", {**good, "days": days[1:]}
    yield "wrong_start", {**good, "start_time": "00:01" if good["start_time"] == "00:00" else "00:00"}
    yield "wrong_end", {**good, "end_time": "23:58" if good["end_time"] == "23:59" else "23:59"}
    for group in unused_groups:
        yield "wrong_group", {**good, "source_group": group}
        yield "invented_exception", {**good, "exceptions": exceptions + [group]}
    for place, service in places.items():
        if place != good["destination"]:
            yield "wrong_destination", {**good, "destination": place, "service": service}
    if exceptions:
        yield "missing_exception", {**good, "exceptions": []}
        yield "swapped_groups", {**good, "source_group": exceptions[0],
                                 "exceptions": [good["source_group"]]}


class MutationTest(unittest.TestCase):
    def test_correct_contracts_still_pass(self):
        for case in CASES:
            with self.subTest(case["id"]):
                self.assertEqual(
                    contract_errors(case["expected"]["contract"], case["request"], DIRECTORY), [])

    def test_every_broken_contract_is_caught(self):
        for case in CASES:
            for name, broken in mutations(case["expected"]["contract"]):
                with self.subTest(case=case["id"], mutation=name):
                    self.assertEqual(schema_errors(broken), [])  # it must look valid
                    self.assertNotEqual(contract_errors(broken, case["request"], DIRECTORY), [])


if __name__ == "__main__":
    unittest.main()
