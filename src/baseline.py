"""Controlled-language parser: fixed grammar, no AI, no randomness.

Grammar:
  ACTION GROUP to reach [the] DESTINATION, DAYS HH:MM-HH:MM[, except [the] GROUP]
  ACTION = Allow | Deny | Block | Do not allow
  DAYS   = one day name | weekdays | weekdays except DAY
"""
import re

from src.schema import DAYS

DAY_NAMES = dict(zip(
    ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"], DAYS))
DAY = "|".join(DAY_NAMES)

GRAMMAR = re.compile(
    r"(?P<action>do not allow|allow|deny|block) "
    r"(?P<group>[^,]+?) to reach (?:the )?(?P<dest>[^,]+), "
    rf"(?P<days>weekdays except (?:{DAY})|weekdays|{DAY}) "
    r"(?P<start>[0-9]{2}:[0-9]{2})[-\u2013](?P<end>[0-9]{2}:[0-9]{2})"
    r"(?:, except (?:the )?(?P<exception>[^,]+?))?\.?",
    re.IGNORECASE)


def parse_days(text):
    text = text.lower()
    if text in DAY_NAMES:
        return [DAY_NAMES[text]]
    excluded = DAY_NAMES.get(text.removeprefix("weekdays except "))
    return [day for day in DAYS[:5] if day != excluded]


def official_name(text, names):
    """Use the directory's spelling if the name is known; otherwise keep the text."""
    text = text.strip()
    return next((name for name in names if name.lower() == text.lower()), text)


def parse(request, directory):
    """Return a contract, or None if the request is outside the grammar."""
    match = GRAMMAR.fullmatch(" ".join(request.split()))
    if match is None:
        return None
    destination = official_name(match["dest"], directory["destinations"])
    exception = match["exception"]
    return {
        "action": "allow" if match["action"].lower() == "allow" else "deny",
        "source_group": official_name(match["group"], directory["groups"]),
        "destination": destination,
        "service": directory["destinations"].get(destination),
        "days": parse_days(match["days"]),
        "start_time": match["start"],
        "end_time": match["end"],
        "exceptions": [official_name(exception, directory["groups"])] if exception else [],
    }
