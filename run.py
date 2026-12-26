"""Run all saved cases, or one request.

  python run.py
  python run.py --cases dev_v1.json
  python run.py "Deny guests to reach the exam server, Friday 08:00-18:00"
"""
import json
import sys
from pathlib import Path

from src.workflow import process

ROOT = Path(__file__).parent


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def main():
    directory = load("directory.json")
    name = "cases_v1.json"
    if len(sys.argv) == 3 and sys.argv[1] == "--cases":
        name = sys.argv[2]
    elif len(sys.argv) > 1:
        print(json.dumps(process(" ".join(sys.argv[1:]), directory), indent=2))
        return 0

    cases = load(name)
    written = [case for case in cases["cases"] if case["request"].strip()]
    skipped = len(cases["cases"]) - len(written)
    if skipped:
        print(f"Skipping {skipped} requests that are not written yet")
    results = []
    for case in written:
        actual = process(case["request"], directory)
        # compare only what the case specifies; development cases do not fix the reason text
        passed = all(actual[key] == value for key, value in case["expected"].items())
        results.append({**case, "actual": actual, "passed": passed})
        reason = "; ".join(actual["reasons"]) or "-"
        print(f"{'PASS' if passed else 'FAIL'}  {case['id']:<24} {actual['decision']:<7} {reason}")

    count = sum(r["passed"] for r in results)
    print(f"{count}/{len(results)} cases match the expected output")
    output = {"system": "baseline", "cases_version": cases["version"],
              "directory_version": directory["version"], "results": results}
    path = ROOT / "outputs" / f"baseline_{name}"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if count == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
