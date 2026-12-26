"""Semantic checks: is a well-formed contract also meaningful?

semantic_errors: do the names exist, and is the start before the end?
wording_errors:  does the contract say the same thing as the request?
"""
import re

DENIAL = re.compile(
    r"\b(deny|denied|block|blocked|ban|banned|stop|prevent|forbid|refuse|no|not|never|cannot)\b"
    r"|n['\u2019]t\b|\bcut off\b|\bkeep\b.*\b(off|out|away)\b", re.IGNORECASE)
# "Allow A, but not B" is an allow request with an exception, not a denial.
EXCEPTION_PART = re.compile(r"\b(but not|except)\b.*", re.IGNORECASE)


def semantic_errors(contract, directory):
    errors = []
    if contract["source_group"] not in directory["groups"]:
        errors.append(f"unknown_group: {contract['source_group']}")
    if contract["destination"] not in directory["destinations"]:
        errors.append(f"unknown_destination: {contract['destination']}")
    for name in contract["exceptions"]:
        if name not in directory["groups"]:
            errors.append(f"unknown_exception: {name}")
    # HH:MM text sorts in time order
    if contract["start_time"] >= contract["end_time"]:
        errors.append(f"start_not_before_end: {contract['start_time']}-{contract['end_time']}")
    return errors


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def wording_errors(contract, request, directory):
    errors = []

    # 1. Denial words must match the action.
    says_no = DENIAL.search(EXCEPTION_PART.sub("", request)) is not None
    if says_no and contract["action"] == "allow":
        errors.append("action_mismatch: request has a denial word but action is allow")
    if not says_no and contract["action"] == "deny":
        errors.append("action_mismatch: action is deny but request has no denial word")

    # 2. Every name in the contract must appear in the request (in any word order).
    in_request = words(request)
    groups = [contract["source_group"], *contract["exceptions"]]
    for name in [*groups, contract["destination"]]:
        if not words(name) <= in_request:
            errors.append(f"name_not_in_request: {name}")

    # 3. Every directory group in the request must be in the contract. This catches
    #    a dropped exception, or "final-year AIML students" widened to "AIML students".
    for group in directory["groups"]:
        covered = any(words(group) <= words(name) for name in groups)
        if words(group) <= in_request and not covered:
            errors.append(f"group_left_out: {group}")
    return errors
