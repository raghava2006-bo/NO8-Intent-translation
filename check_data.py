"""Check data/dev_v1.json while writing it: progress, typing mistakes, duplicates."""
import json
import sys
from collections import Counter
from pathlib import Path

from src.checks import semantic_errors
from src.schema import schema_errors

DATA = Path(__file__).parent / "data"


def problems(case, directory):
    """Return the mistakes in one written case."""
    expected = case["expected"]
    contract = expected["contract"]
    if expected["decision"] == "REFER":
        return [] if contract is None else ["REFER needs \"contract\": null"]
    if expected["decision"] != "ACCEPT":
        return ["decision must be ACCEPT or REFER"]
    errors = schema_errors(contract) or semantic_errors(contract, directory)
    if not errors:
        service = directory["destinations"][contract["destination"]]
        if contract["service"] != service:
            errors.append(f"service for {contract['destination']} should be {service}")
    return errors


def main():
    try:
        cases = json.loads((DATA / "dev_v1.json").read_text(encoding="utf-8"))["cases"]
    except json.JSONDecodeError as error:
        print(f"Typing mistake near line {error.lineno}: {error.msg}")
        print("Usually a missing comma or quotation mark on that line or the one above.")
        return 1
    directory = json.loads((DATA / "directory.json").read_text(encoding="utf-8"))
    written = [case for case in cases if case["request"].strip()]
    done = Counter(case["category"] for case in written)
    for category, total in Counter(case["category"] for case in cases).items():
        print(f"{category:<20} {done[category]}/{total}")
    print(f"{'TOTAL':<20} {len(written)}/{len(cases)}\n")

    found = [(case["id"], text) for case in written for text in problems(case, directory)]
    repeats = Counter(" ".join(case["request"].lower().split()) for case in written)
    found += [("duplicate", text) for text, count in repeats.items() if count > 1]
    for name, text in found:
        print(f"FIX  {name}: {text}")
    if not found:
        print("No mistakes found in the requests written so far.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
