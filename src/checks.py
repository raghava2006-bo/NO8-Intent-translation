"""Semantic checks: is a well-formed contract also meaningful?

semantic_errors: do names exist, is the service right, is the start before the end?
wording_errors:  does the contract name the same action, groups and place as the request?
time_errors:     does the contract have the same days and times as the request?

These checks catch the mistakes listed here. They do not prove a contract is correct.
"""
import re

from src.when import CLOCK, DAY, DURATION, read_days, read_times

DENIAL = re.compile(
    r"\b(deny|denied|block|blocked|ban|banned|stop|prevent|forbid|refuse|no|not|never|cannot)\b"
    r"|n['\u2019]t\b|\bcut off\b|\bkeep\b.*\b(off|out|away)\b", re.IGNORECASE)
# "No, allow guests": the denial word stands alone, so its meaning is not certain.
LONE_DENIAL = re.compile(r"\b(?:no|not|never|stop)\s*(?:[,.;:!?]|$)", re.IGNORECASE)

# Where the request names an exception. A clause runs to the next comma or full stop.
EXCEPTION = re.compile(r"\b(?:except|excluding|apart from|other than|but not)\b[^,.;]*",
                       re.IGNORECASE)
# "..., though the e-sports club can still use it": an exception, but only to a denial.
STILL_ALLOWED = re.compile(r"\b(?:though|although|but)\b[^,.;]*\b(?:can|may)\s+still\b[^,.;]*",
                           re.IGNORECASE)
# Other ways to join two rules. Their meaning is not certain, so they are referred.
UNCLEAR_JOIN = re.compile(r"\b(?:but|though|although|unless|while|whereas|however)\b",
                          re.IGNORECASE)
# What can follow a verb when its order is turned round to ask something.
ASKED = r"(?:not\s+|just\s+|still\s+)*(?:the|a|an|every|each|it|{names})\b"
# A sentence may start with "Do" only as an order: "Do not allow ...".
STARTS_AS_QUESTION = re.compile(
    r"(?:^|[.;!?]\s+)(?:(?:does|is|are|should|must)\b|(?:will|would)\b(?!\s+you\b)"
    r"|do\b(?!\s+(?:not\s+)?(?:allow|let|give|grant|permit|enable|open|keep|block|deny)\b))")
SERVICES = {"https", "http", "ssh", "ftp", "telnet", "rdp"}

# The only words the checks understand, besides names, days and times. A request with any
# other word may hold a condition, an unknown group or a new way of saying no, so it is
# referred. Do not add a word here unless a contract can express what it means.
ALLOWING = set("""allow allowed let give grant granted permit permitted enable open use access
    reach enter get can could may should need needs""".split())
KNOWN_WORDS = ALLOWING | set("""
    deny denied block blocked ban banned stop prevent forbid refuse no not never cannot
    don't doesn't can't couldn't shouldn't mustn't won't isn't aren't
    do does must will would be is are able please you we
    a an the to into onto of on in at for from between and using it
    who their just still though although but
    except excluding apart other than
    every each week day everyday daily weekday weekdays weekend weekends""".split())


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


def other_words(contract, request, directory):
    """Words left after taking out names, days and times."""
    text = request.lower().replace("\u2019", "'")
    for pattern in (CLOCK, DURATION, re.compile(rf"\b{DAY}\b")):
        text = pattern.sub(" ", text)
    text = re.sub(r"\bset (?:it|this|that) up\b", " ", text)
    # "cut off" and "keep ... off" are understood as phrases; "off" alone is not.
    text = re.sub(r"\bcut off\b", " ", text)
    text = re.sub(r"\bkeep\b(.*?)\b(?:off|out|away)\b", r" \1 ", text)
    names = [contract["source_group"], contract["destination"], *contract["exceptions"],
             *names_in(request, directory["groups"]), *names_in(request, directory["destinations"])]
    found = set(re.findall(r"[^\W_]+(?:'[a-z]+)?", text))
    return found - set().union(*(words(name) for name in names))


def question_errors(request, directory, says_no):
    """Refer questions about access. Only a question that asks for permission is a request.

    Kept:     "Can/Could/May GUESTS use ...", "Can/Could we ...", "Can/Could/Will/Would you ..."
    Referred: "Do/Are/Should/Will GUESTS ...", "Can't GUESTS ...", "Who can ...", and any
              other sentence with a question mark.
    """
    text = " ".join(request.lower().replace("\u2019", "'").split())
    names = {name.lower().split()[0]
             for name in [*directory["groups"], *directory["destinations"]]}
    asked = ASKED.format(names="|".join(re.escape(name) for name in sorted(names)))
    permission = re.search(rf"\b(?:can|could|may)\s+{asked}", text)
    other = (re.search(rf"\b(?:do|does|is|are|should|must|will|would)\s+(?:we\b|{asked})", text)
             or re.search(r"\b(?:do|are|should|must)\s+you\b|\b(?:is|are)\s+(?:access|use)\b", text)
             or re.search(rf"(?:\b[a-z]+n't|\bcannot)\s+(?:we\b|you\b|{asked})", text)
             or STARTS_AS_QUESTION.search(text)
             or re.search(r"\b(?:can|could|may|should|would|will)\b.*\bneeds?\b", text)
             or re.search(r"(?:^|[,.;:!?]\s*)who\b|\bwho\s+(?!is\b|are\b)", text))
    if other:
        return ["question_unclear: this asks about access, it does not request it"]
    if permission and says_no:
        return ["question_unclear: a permission question with a denial word"]
    polite = re.search(r"\b(?:can|could)\s+(?:we|you)\b|\b(?:will|would)\s+you\b", text)
    if "?" in text and not permission and not polite:
        return ["question_unclear: a question mark, but no request for permission"]
    return []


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
    denials = DENIAL.findall(main)
    says_no = len(denials) > 0
    if len(denials) > 1:
        errors.append("action_unclear: request has more than one denial word")
    elif LONE_DENIAL.search(main):
        errors.append("action_unclear: a denial word stands alone")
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
        if STILL_ALLOWED.search(clause) and (contract["action"] == "allow"
                                             or DENIAL.search(clause)):
            errors.append("exception_unclear: 'can still' does not fit this rule")
    if UNCLEAR_JOIN.search(main):
        errors.append("exception_unclear: the request joins two rules")

    # 5. No other place or service may be mentioned.
    for name in names_in(request, directory["destinations"]):
        if name != place:
            errors.append(f"destination_left_out: {name}")
    for service in sorted(in_request & SERVICES - {contract["service"]}):
        errors.append(f"service_mismatch: request says {service}")

    # 6. Every other word must be one the checks understand.
    others = other_words(contract, request, directory)
    if not says_no and not others & ALLOWING:
        errors.append("action_unclear: request has no allow or denial word")
    if says_no and others & {"need", "needs"}:
        errors.append("action_unclear: no need for access is not a denial")
    errors += question_errors(request, directory, says_no)
    if not says_no and "must" in others:
        errors.append("action_unclear: 'must' is a duty, not permission")
    if not says_no and re.search(rf"\bfrom\s+(?:the\s+)?{re.escape(place)}\b", request,
                                 re.IGNORECASE):
        errors.append("action_unclear: access from the destination, not to it")
    unknown = sorted(others - KNOWN_WORDS - SERVICES)
    if unknown:
        errors.append(f"unsupported_wording: {', '.join(unknown)}")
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
