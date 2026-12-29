"""Repeat the diagnostic trial: give ten correct contracts straight to the checks.

  python run_trial.py
Every refusal is a mistake of the checks, because all ten requests are clear.
"""
import json

from run_models import ROOT, load
from src.workflow import decide


def main():
    trial, directory = load("trial_v1.json"), load("directory.json")
    results = []
    for case in trial["cases"]:
        now = decide(case["expected"]["contract"], case["request"], directory)
        observed = {"decision": now["decision"], "reasons": now["reasons"]}
        results.append({**case, "observed_now": observed,
                        "same_as_first_run": observed == case["observed_2026_12_27"]})
        print(f"{now['decision']:<7} {case['request']}  {'; '.join(now['reasons'])}")
    refused = sum(r["observed_now"]["decision"] == "REFER" for r in results)
    same = sum(r["same_as_first_run"] for r in results)
    print(f"{refused}/{len(results)} clear requests refused; "
          f"{same}/{len(results)} results are the same as on 27 December")
    path = ROOT / "outputs" / "trial_v1.json"
    path.write_text(json.dumps({"trial_version": trial["version"], "refused": refused,
                                "results": results}, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    main()
