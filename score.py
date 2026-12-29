"""Compare the parser and both models: schema only, and schema plus semantic checks.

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
from src.schema import FIELDS, schema_errors
from src.workflow import decide, refer


ARMS = {False: "schema only", True: "schema plus semantic checks"}
# Every request ends in exactly one of these. The first four are the ways to be referred.
STAGES = ["unparseable", "translator_referral", "schema_referral", "semantic_referral", "accepted"]


def stage(kind, contract, accepted):
    """Where one request stopped."""
    if kind == "malformed":
        return "unparseable"
    if kind == "refer":
        return "translator_referral"
    if schema_errors(contract):
        return "schema_referral"
    return "accepted" if accepted else "semantic_referral"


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
        stopped = stage(kind, contract, accepted)
        count[stopped] += 1
        rows.append({"id": case["id"], "category": case["category"], "outcome": outcome,
                     "stage": stopped,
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
    timing = []
    for system in ["parser", *MODELS]:
        if system != "parser" and not raw_path(system).exists():
            print(f"{system} is not run yet")
            continue
        found, saved = candidates(system, cases, directory)
        for use_checks, arm in ARMS.items():
            n, fields, rows = score(found, cases, directory, use_checks)
            report["systems"].append({
                "system": system, "arm": arm,
                **{name: n[name] for name in ("correct_accept", "wrong_accept", "false_referral",
                                              "correct_referral")},
                "right": n["correct_accept"] + n["correct_referral"],
                "stages": {name: n[name] for name in STAGES},
                "wrong_fields": dict(fields), "rows": rows})
        if saved:
            times = [r["seconds"] for r in saved["results"]]
            timing.append(f"{system}: first answer {times[0]:.1f} s (loading "
                          f"{saved['results'][0]['load_seconds']:.1f} s), later median "
                          f"{median(times[1:]):.1f} s, size loaded by Ollama "
                          f"{(saved['loaded_memory_bytes'] or 0) / 1e9:.1f} GB (not peak memory)")

    print(f"{'system':<14}{'arm':<29}{'right':>7}{'wrong accepts':>15}{'of accepted':>13}"
          f"{'false referrals':>17}")
    for r in report["systems"]:
        print(f"{r['system']:<14}{r['arm']:<29}{r['right']:>4}/{total}{r['wrong_accept']:>12}/{total}"
              f"{r['wrong_accept']:>10}/{r['stages']['accepted']:<2}{r['false_referral']:>14}/{clear}")
    print("\nWhere each request stopped")
    print(f"{'system':<14}{'arm':<29}{'not JSON':>9}{'translator':>12}{'schema':>8}{'semantic':>10}"
          f"{'accepted':>11}")
    for r in report["systems"]:
        n = r["stages"]
        print(f"{r['system']:<14}{r['arm']:<29}{n['unparseable']:>9}{n['translator_referral']:>12}"
              f"{n['schema_referral']:>8}{n['semantic_referral']:>10}{n['accepted']:>8}/{total}")
    print()
    print("\n".join(timing))
    path = ROOT / "outputs" / f"scores_{CASES}"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
