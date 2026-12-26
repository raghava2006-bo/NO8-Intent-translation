"""Run all saved cases, or one request.

  python run.py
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
    if len(sys.argv) > 1:
        print(json.dumps(process(" ".join(sys.argv[1:]), directory), indent=2))
        return 0

    cases = load("cases_v1.json")
    results = []
    for case in cases["cases"]:
        actual = process(case["request"], directory)
        passed = actual == case["expected"]
        results.append({**case, "actual": actual, "passed": passed})
        reason = "; ".join(actual["reasons"]) or "-"
        print(f"{'PASS' if passed else 'FAIL'}  {case['id']:<12} {actual['decision']:<7} {reason}")

    count = sum(r["passed"] for r in results)
    print(f"{count}/{len(results)} cases match the expected output")
    output = {"system": "baseline", "cases_version": cases["version"],
              "directory_version": directory["version"], "results": results}
    path = ROOT / "outputs" / "baseline_cases_v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if count == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
