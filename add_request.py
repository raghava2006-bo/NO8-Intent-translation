"""Write development requests by answering questions. Saves after each one.

  python add_request.py                  next empty request, then the one after it
  python add_request.py dev-denial-1     write or replace one request
Type q at any question to stop.
"""
import json
import re
import sys

from check_data import DATA, problems
from src.baseline import parse
from src.schema import DAYS, TIME

FILE = DATA / "dev_v1.json"


class Stop(Exception):
    pass


def ask(question):
    answer = input(question).strip()
    if answer.lower() == "q":
        raise Stop
    return answer


def ask_text(question):
    while not (answer := ask(question)):
        print("  Please type something.")
    return answer


def ask_choice(title, options, optional=False):
    """Let the student pick from a numbered list."""
    print(title)
    for number, option in enumerate(options, 1):
        print(f"  {number}. {option}")
    while True:
        answer = ask("  Number (Enter for none): " if optional else "  Number: ")
        if optional and not answer:
            return None
        if answer.isdecimal() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print(f"  Type a number from 1 to {len(options)}.")


def ask_days():
    while True:
        answer = ask("Days (for example: Mon Tue, or weekdays): ").lower()
        if answer == "weekdays":
            return DAYS[:5]
        chosen = {word[:3].title() for word in re.split(r"[,\s]+", answer) if word}
        if chosen and chosen <= set(DAYS):
            return [day for day in DAYS if day in chosen]
        print("  Use: " + " ".join(DAYS))


def ask_time(question):
    while True:
        answer = ask(question)
        if re.fullmatch(r"[0-9]:[0-9]{2}", answer):
            answer = "0" + answer
        if TIME.fullmatch(answer):
            return answer
        print("  Use 24-hour time, for example 09:00 or 16:30.")


def ask_request(case, others, directory):
    """Ask for the sentence and check it against the wording type and duplicates."""
    while True:
        request = ask_text("Your request: ")
        if " ".join(request.lower().split()) in others:
            print("  You already have this request. Write a different one.")
            continue
        fits = parse(request, directory) is not None
        warning = None
        if case["wording"] == "free" and fits:
            warning = "This is the controlled pattern, but this one should be free wording."
        elif case["wording"] == "controlled" and not fits and case["category"] != "missing_or_unclear":
            warning = "This does not fit the controlled pattern."
        if warning is None:
            return request
        print("  " + warning)
        if ask("  Keep it anyway? (y/n): ").lower() == "y":
            return request


def ask_contract(directory):
    print("\nNow the correct answer, decided by you:")
    action = ask_choice("Action", ["allow", "deny"])
    group = ask_choice("Group", directory["groups"])
    place = ask_choice("Place", list(directory["destinations"]))
    days = ask_days()
    start = ask_time("Start time: ")
    end = ask_time("End time: ")
    exception = ask_choice("Exception group", directory["groups"], optional=True)
    return {"action": action, "source_group": group, "destination": place,
            "service": directory["destinations"][place], "days": days,
            "start_time": start, "end_time": end,
            "exceptions": [exception] if exception else []}


def show(contract):
    if contract is None:
        print("  REFER to a person")
        return
    extra = f", except {contract['exceptions'][0]}" if contract["exceptions"] else ""
    print(f"  {contract['action'].upper()} {contract['source_group']} -> "
          f"{contract['destination']}, {' '.join(contract['days'])} "
          f"{contract['start_time']}-{contract['end_time']}{extra}")


def write_case(case, cases, directory):
    """Fill in one case. Return True if the student confirms it."""
    print(f"\n=== {case['id']} ({case['wording']} wording) ===")
    if case["wording"] == "controlled":
        print("Pattern: Allow/Deny/Block GROUP to reach the PLACE, DAY 09:00-12:00[, except GROUP]")
    else:
        print("Write it the way a person would naturally say it.")
    if case["category"] == "missing_or_unclear":
        print("Leave out or blur something important. Expected answer: REFER.")
    if case["category"] == "unknown_name":
        print("Use a group or place that is not in the directory. Expected answer: REFER.")

    others = {" ".join(other["request"].lower().split()) for other in cases if other is not case}
    request = ask_request(case, others, directory)
    refer = case["expected"]["decision"] == "REFER"
    contract = None if refer else ask_contract(directory)
    new = {**case, "written_by": "student", "request": request,
           "expected": {"decision": case["expected"]["decision"], "contract": contract}}

    print(f"\nPlease check:\n  {request}")
    show(contract)
    mistakes = problems(new, directory)
    if mistakes:
        print("  Not saved: " + "; ".join(mistakes))
        return False
    if ask("Save? (y/n): ").lower() != "y":
        print("Not saved. Let's do it again.")
        return False
    case.update(new)
    return True


def save(data):
    """Write to a temporary file first, so a crash cannot damage the real one."""
    temporary = FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(FILE)


def main():
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"Fix the typing mistake near line {error.lineno} of dev_v1.json first.")
        return 1
    directory = json.loads((DATA / "directory.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    if len(sys.argv) > 1:
        todo = [case for case in cases if case["id"] == sys.argv[1]]
        if not todo:
            print(f"There is no request called {sys.argv[1]}.")
            return 1
    else:
        todo = [case for case in cases if not case["request"].strip()]

    print("Type q at any question to stop. Finished requests stay saved.")
    try:
        for case in todo:
            while not write_case(case, cases, directory):
                pass
            save(data)
            done = sum(bool(other["request"].strip()) for other in cases)
            print(f"Saved. {done}/{len(cases)} done.")
    except (Stop, KeyboardInterrupt, EOFError):
        print("\nStopped. Everything you saved is safe.")
        return 0
    print("\nNothing left to write here. Now run: python check_data.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
