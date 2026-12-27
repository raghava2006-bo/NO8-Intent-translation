"""Read the days and times in a request. Return None when they are unclear.

None means "refer to a person". These functions never guess.
"""
import re
from difflib import get_close_matches

from src.schema import DAYS

FULL_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
DAY_WORDS = dict(zip(FULL_NAMES, DAYS))
DAY_WORDS.update({"mon": "Mon", "tue": "Tue", "tues": "Tue", "wed": "Wed", "thu": "Thu",
                  "thur": "Thu", "thurs": "Thu", "fri": "Fri", "sat": "Sat", "sun": "Sun"})
DAY = rf"(?:{'|'.join(sorted(DAY_WORDS, key=len, reverse=True))})s?"
DAY_LIST = rf"{DAY}(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s+or\s+){DAY})*"
WITHOUT_DAYS = re.compile(
    rf"\b(?:except|excluding|apart from|but not|not)\s+(?:for\s+)?(?:on\s+)?({DAY_LIST})\b")
DAY_RANGE = re.compile(rf"\b({DAY})\s*(?:to|through|until|till|-|\u2013)\s*({DAY})\b")

# A contract repeats every week, so it cannot hold any of these.
MONTH = (r"(?:january|february|march|april|may|june|july|august|september|october"
         r"|november|december)")
NOT_WEEKLY = re.compile(
    r"\b(?:today|tonight|tomorrow|yesterday|every other|alternate|fortnight\w*|once|holidays?)\b"
    rf"|\b(?:next|this|first|second|third|fourth|last)\s+(?:{DAY}|week|month)\b"
    rf"|\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?{MONTH}\b|\b{MONTH}\s+\d{{1,2}}(?![\d:])")

CLOCK = re.compile(
    r"(?<![\d:.])(?:(?P<h12>\d{1,2})(?::(?P<m12>\d{2}))?\s*(?P<half>[ap])\.?m\b\.?"
    r"|(?P<h24>\d{1,2}):(?P<m24>\d{2})(?![\d:])|(?P<noon>\bnoon\b))")
JOIN = re.compile(r"\s*(?:-|\u2013|to|until|till|and)\s*")
OUTSIDE = re.compile(r"\b(?:outside|except|excluding|not|before|after)\s+(?:of\s+)?"
                     r"(?:from\s+|between\s+)?$")
NUMBERS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
NUMBERS.update({"a": 1, "an": 1})
DURATION = re.compile(rf"\s*for\s+(\d+|{'|'.join(NUMBERS)})\s+(hour|minute)s?\b")


def day_code(word):
    return DAY_WORDS.get(word) or DAY_WORDS[word.rstrip("s")]


def read_days(request):
    """Return the days in week order, or None."""
    text = request.lower()
    if NOT_WEEKLY.search(text):
        return None
    # A word that is nearly a day name, such as "wednesy", is probably a typing mistake.
    for word in re.findall(r"[a-z]+", text):
        if not re.fullmatch(DAY, word) and get_close_matches(word, FULL_NAMES, 1, 0.8):
            return None

    removed = set()
    for match in WITHOUT_DAYS.finditer(text):
        removed |= {day_code(word) for word in re.findall(rf"\b{DAY}\b", match[1])}
    text = WITHOUT_DAYS.sub(" ", text)

    found = set()
    for first, last in DAY_RANGE.findall(text):
        start, end = DAYS.index(day_code(first)), DAYS.index(day_code(last))
        if start >= end:
            return None
        found |= set(DAYS[start:end + 1])
    found |= {day_code(word) for word in re.findall(rf"\b{DAY}\b", text)}
    if re.search(r"\bweekdays?\b", text):
        found |= set(DAYS[:5])
    if re.search(r"\bweekends?\b", text):
        found |= set(DAYS[5:])
    if re.search(r"\b(?:every ?day|daily)\b", text):
        found |= set(DAYS)

    if not removed <= found or found == removed:
        return None
    return [day for day in DAYS if day in found - removed]


def minutes(match):
    """Turn one clock time into minutes after midnight, or None if it is impossible."""
    if match["noon"]:
        return 12 * 60
    if match["half"]:
        hour, minute = int(match["h12"]), int(match["m12"] or 0)
        if not 1 <= hour <= 12 or minute > 59:
            return None
        return (hour % 12 + (12 if match["half"] == "p" else 0)) * 60 + minute
    hour, minute = int(match["h24"]), int(match["m24"])
    return hour * 60 + minute if hour <= 23 and minute <= 59 else None


def read_times(request):
    """Return (start, end) as HH:MM, or None. Reads one window or a start and duration."""
    text = request.lower()
    clocks = list(CLOCK.finditer(text))
    if len(clocks) not in (1, 2) or OUTSIDE.search(text[:clocks[0].start()]):
        return None
    start = minutes(clocks[0])
    if start is None:
        return None
    after = text[clocks[-1].end():]

    if len(clocks) == 1:
        duration = DURATION.match(after)
        if duration is None or re.search(r"\bhalf\b|\bquarter\b", after):
            return None
        rest = after[duration.end():]
        if re.search(r"\b(?:hour|minute)s?\b", rest):
            return None
        amount = NUMBERS.get(duration[1]) or int(duration[1])
        end = start + amount * (60 if duration[2] == "hour" else 1)
    else:
        if not JOIN.fullmatch(text[clocks[0].end():clocks[1].start()]):
            return None
        # "1:00 to 3:00 pm" could start at 01:00 or 13:00.
        styles = {"12" if c["half"] else "24" for c in clocks if not c["noon"]}
        if len(styles) > 1 or re.search(r"\b(?:hour|minute)s?\b", text):
            return None
        end = minutes(clocks[1])
    if end is None or end >= 24 * 60:
        return None
    return tuple(f"{value // 60:02d}:{value % 60:02d}" for value in (start, end))
