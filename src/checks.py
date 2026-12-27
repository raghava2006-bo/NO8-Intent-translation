"""Semantic checks: is a well-formed contract also meaningful?

semantic_errors: do names exist, is the service right, is the start before the end?
wording_errors:  does the contract name the same action, groups and place as the request?
time_errors:     does the contract have the same days and times as the request?

These checks catch the mistakes listed here. They do not prove a contract is correct.
"""
import re

from src.when import DAY, read_days, read_times

NOT = r"(?:\b(?:not|never|cannot|no longer)|n['\u2019]t)"
DENIAL = re.compile(
    r"\b(deny|denied|block|blocked|ban|banned|stop|prevent|forbid|refuse|no|not|never|cannot)\b"
    r"|n['\u2019]t\b|\bcut off\b|\bkeep\b.*\b(off|out|away)\b", re.IGNORECASE)
# "Do not block guests" says two opposite things to a word list, so it is referred.
DOUBLE_DENIAL = re.compile(
    NOT + r"\s+(?:be\s+)?(?:deny|denied|block|blocked|ban|banned|stop|prevent|forbid|refuse)\b",
    re.IGNORECASE)

# Where the request names an exception. A clause runs to the next comma or full stop.
EXCEPTION = re.compile(r"\b(?:except|excluding|apart from|other than|but not)\b[^,.;]*",
                       re.IGNORECASE)
# "..., though the e-sports club can still use it": an exception, but only to a denial.
STILL_ALLOWED = re.compile(r"\b(?:though|although|but)\b[^,.;]*\b(?:can|may)\s+still\b[^,.;]*",
                           re.IGNORECASE)
# Other ways to join two rules. Their meaning is not certain, so they are referred.
UNCLEAR_JOIN = re.compile(r"\b(?:but|though|although|unless|while|whereas|however)\b",
                          re.IGNORECASE)
SERVICES = {"https", "http", "ssh", "ftp", "telnet", "rdp"}


def semantic_errors(contract, directory):
    errors = []
    place = contract["destination"]
    if contract["source_group"] not in directory["groups"]:
        errors.append(f"unknown_group: {contract['source_group']}")
    if place not in directory["destinations"]:
        errors.append(f"unknown_destination: {place}")
    elif contract["service"] != directory["destinations"][place]:
        errors.append(f"wrong_service: {contract['service']} for {place}")
    for name in contract["exceptions"]:
        if name not in directory["groups"]:
            errors.append(f"unknown_exception: {name}")
    if contract["start_time"] >= contract["end_time"]:
        errors.append(f"start_not_before_end: {contract['start_time']}-{contract['end_time']}")
    return errors


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def names_in(text, names):
    """Names whose words all appear in the text, keeping only the most specific ones."""
    found = [name for name in names if words(name) <= words(text)]
    return [name for name in found if not any(words(name) < words(other) for other in found)]


def split_exceptions(request):
    """Split a request into its main rule and its exception clauses."""
    clauses = []
    for pattern in (EXCEPTION, STILL_ALLOWED):
        clauses += pattern.findall(request)
        request = pattern.sub(" ", request)
    return request, clauses


def wording_errors(contract, request, directory):
    errors = []
    main, clauses = split_exceptions(request)
    source, place, exceptions = (
        contract["source_group"], contract["destination"], contract["exceptions"])

    # 1. Denial words must match the action.
    says_no = DENIAL.search(main) is not None
    if DOUBLE_DENIAL.search(main):
        errors.append("action_unclear: request has two denial words together")
    elif says_no and contract["action"] == "allow":
        errors.append("action_mismatch: request has a denial word but action is allow")
    elif not says_no and contract["action"] == "deny":
        errors.append("action_mismatch: action is deny but request has no denial word")

    # 2. Every name in the contract must appear in the request (in any word order).
    in_request = words(request)
    for name in [source, *exceptions, place]:
        if not words(name) <= in_request:
            errors.append(f"name_not_in_request: {name}")

    # 3. Every group must be in the right role: main rule or exception.
    main_groups = names_in(main, directory["groups"])
    excepted = [group for clause in clauses for group in names_in(clause, directory["groups"])]
    for group in main_groups:
        if group in exceptions:
            errors.append(f"wrong_role: {group} is not an exception in the request")
        elif group != source:
            errors.append(f"group_left_out: {group}")
    for group in excepted:
        if group == source:
            errors.append(f"wrong_role: {group} is an exception in the request")
        elif group not in exceptions:
            errors.append(f"group_left_out: {group}")
    for group in exceptions:
        if group not in excepted and group not in main_groups:
            errors.append(f"exception_not_in_request: {group}")

    # 4. An exception the checks cannot understand is referred.
    for clause in clauses:
        has_day = re.search(rf"\b{DAY}\b", clause, re.IGNORECASE)
        if not names_in(clause, directory["groups"]) and not has_day:
            errors.append("exception_unclear: no known group or day after the exception word")
        if STILL_ALLOWED.search(clause) and contract["action"] == "allow":
            errors.append("exception_unclear: 'can still' does not fit an allow rule")
    if UNCLEAR_JOIN.search(main):
        errors.append("exception_unclear: the request joins two rules")

    # 5. No other place or service may be mentioned.
    for name in names_in(request, directory["destinations"]):
        if name != place:
            errors.append(f"destination_left_out: {name}")
    for service in sorted(in_request & SERVICES - {contract["service"]}):
        errors.append(f"service_mismatch: request says {service}")
    return errors


def time_errors(contract, request):
    errors = []
    days, times = read_days(request), read_times(request)
    if days is None:
        errors.append("days_unclear: cannot read the days in the request")
    elif set(days) != set(contract["days"]):
        errors.append(f"days_mismatch: request says {' '.join(days)}")
    if times is None:
        errors.append("time_unclear: cannot read the times in the request")
    elif times != (contract["start_time"], contract["end_time"]):
        errors.append(f"time_mismatch: request says {times[0]}-{times[1]}")
    return errors


def contract_errors(contract, request, directory):
    """Run every check. The same function is used for the parser and for the models."""
    return (semantic_errors(contract, directory)
            + wording_errors(contract, request, directory)
            + time_errors(contract, request))
