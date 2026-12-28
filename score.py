"""Compare the parser and both models, without and with the checks.

  python score.py
Reads the saved raw answers, so the models are not run again. The expected answers come
from the data file and never from the checks.
"""
import json
from collections import Counter
from statistics import median

from run_models import CASES, ROOT, load, raw_path
from src.baseline import parse
from src.models import MODELS, read_reply
from src.schema import FIELDS
from src.workflow import decide, refer


def same(field, left, right):
    """The order of days and of exceptions does not matter."""
    if field in ("days", "exceptions"):
        return sorted(left) == sorted(right)
    return left == right


def candidates(system, cases, directory):
    """Return {id: (kind, contract)} for one system, and its timing record if it has one."""
    if system == "parser":
        found = {}
        for case in cases:
            contract = parse(case["request"], directory)
            found[case["id"]] = ("refer" if contract is None else "contract", contract)
        return found, None
    saved = json.loads(raw_path(system).read_text(encoding="utf-8"))
    requests = {case["id"]: case["request"] for case in cases}
    if {r["id"]: r["request"] for r in saved["results"]} != requests:
        raise SystemExit(f"{raw_path(system).name} is for other requests. Run run_models.py again.")
    return {r["id"]: read_reply(r["raw"]) for r in saved["results"]}, saved


def score(found, cases, directory, use_checks):
    count, fields, rows = Counter(), Counter(), []
    for case in cases:
        kind, contract = found[case["id"]]
        expected = case["expected"]
        if kind == "contract":
            result = decide(contract, case["request"], directory, use_checks)
        else:
            result = refer(["malformed_reply" if kind == "malformed" else "translator_refused"])
        accepted = result["decision"] == "ACCEPT"
        wrong = []
        if accepted and expected["decision"] == "ACCEPT":
            wrong = [f for f in FIELDS if not same(f, contract[f], expected["contract"][f])]
            fields.update(wrong)
        if accepted:
            outcome = ("correct_accept" if expected["decision"] == "ACCEPT" and not wrong
                       else "wrong_accept")
        else:
            outcome = "false_referral" if expected["decision"] == "ACCEPT" else "correct_referral"
        count[outcome] += 1
        count["malformed"] += kind == "malformed"
        rows.append({"id": case["id"], "category": case["category"], "outcome": outcome,
                     "wrong_fields": wrong, "reasons": result["reasons"], "candidate": contract,
                     "expected": expected})
    return count, fields, rows


def main():
    data, directory = load(CASES), load("directory.json")
    cases = data["cases"]
    total = len(cases)
    clear = sum(case["expected"]["decision"] == "ACCEPT" for case in cases)
    report = {"cases_version": data["version"], "total": total, "should_accept": clear,
              "should_refer": total - clear, "systems": []}
    print(f"{total} requests: {clear} should be accepted, {total - clear} should be referred\n")
    print(f"{'system':<14}{'checks':<8}{'correct':>9}{'wrong':>9}{'wrong of':>10}{'false':>10}"
          f"{'correct':>10}{'all':>8}{'bad':>6}")
    print(f"{'':<14}{'':<8}{'accept':>9}{'accept':>9}{'accepted':>10}{'referral':>10}"
          f"{'referral':>10}{'right':>8}{'JSON':>6}")
    for system in ["parser", *MODELS]:
        if system != "parser" and not raw_path(system).exists():
            print(f"{system:<14}not run yet")
            continue
        found, saved = candidates(system, cases, directory)
        for use_checks in (False, True):
            n, fields, rows = score(found, cases, directory, use_checks)
            accepted = n["correct_accept"] + n["wrong_accept"]
            right = n["correct_accept"] + n["correct_referral"]
            print(f"{system:<14}{'with' if use_checks else 'without':<8}"
                  f"{n['correct_accept']:>6}/{clear}{n['wrong_accept']:>6}/{total}"
                  f"{n['wrong_accept']:>7}/{accepted:<2}{n['false_referral']:>7}/{clear}"
                  f"{n['correct_referral']:>7}/{total - clear}{right:>5}/{total}{n['malformed']:>6}")
            report["systems"].append({"system": system, "checks": use_checks, **n,
                                      "accepted": accepted, "right": right,
                                      "wrong_fields": dict(fields), "rows": rows})
        if saved:
            times = [r["seconds"] for r in saved["results"]]
            print(f"{'':<14}first answer {times[0]:.1f} s (loading {saved['results'][0]['load_seconds']:.1f} s), "
                  f"then median {median(times[1:]):.1f} s, "
                  f"memory {(saved['loaded_memory_bytes'] or 0) / 1e9:.1f} GB")
    path = ROOT / "outputs" / f"scores_{CASES}"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
