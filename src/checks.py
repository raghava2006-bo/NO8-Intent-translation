"""Semantic checks: is a well-formed contract also meaningful?

Version 1 checks names and time order. Checks that compare the contract with
the request wording (denial words, scope) are not implemented yet.
"""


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
