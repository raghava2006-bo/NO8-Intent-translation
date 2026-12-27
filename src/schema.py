"""Contract fields and their valid values. Checks form only, not meaning."""
import re

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
FIELDS = ["action", "source_group", "destination", "service", "days",
          "start_time", "end_time", "exceptions"]
TIME = re.compile(r"([01][0-9]|2[0-3]):[0-5][0-9]")


def schema_errors(contract):
    """Return a list of problems. An empty list means the form is valid."""
    if not isinstance(contract, dict) or set(contract) != set(FIELDS):
        return ["schema: wrong or missing fields"]
    errors = []
    if contract["action"] not in ("allow", "deny"):
        errors.append("schema: action must be allow or deny")
    for field in ("source_group", "destination"):
        if not isinstance(contract[field], str) or not contract[field]:
            errors.append(f"schema: {field} must be text")
    # service is null when the destination is not in the directory
    if contract["service"] is not None and not isinstance(contract["service"], str):
        errors.append("schema: service must be text or null")
    days = contract["days"]
    if (not isinstance(days, list) or not days
            or any(day not in DAYS for day in days) or len(set(days)) != len(days)):
        errors.append("schema: days must be a list of unique day names")
    for field in ("start_time", "end_time"):
        if not isinstance(contract[field], str) or not TIME.fullmatch(contract[field]):
            errors.append(f"schema: {field} must be HH:MM")
    exceptions = contract["exceptions"]
    if (not isinstance(exceptions, list) or any(not isinstance(e, str) for e in exceptions)
            or len(set(exceptions)) != len(exceptions)):
        errors.append("schema: exceptions must be a list of unique text")
    return errors
