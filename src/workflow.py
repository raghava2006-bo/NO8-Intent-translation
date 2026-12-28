"""Request -> contract -> schema check -> semantic checks -> ACCEPT or REFER."""
from src.baseline import parse
from src.checks import contract_errors
from src.schema import schema_errors


def refer(reasons):
    return {"decision": "REFER", "contract": None, "reasons": reasons}


def decide(contract, request, directory, use_checks=True):
    """Accept or refer one contract, whichever system wrote it.

    Without the checks, only the schema is tested. That shows what the checks add.
    """
    errors = schema_errors(contract)
    if not errors and use_checks:
        errors = contract_errors(contract, request, directory)
    if errors:
        return refer(errors)
    return {"decision": "ACCEPT", "contract": contract, "reasons": []}


def process(request, directory, use_checks=True):
    contract = parse(request, directory)
    if contract is None:
        return refer(["outside_grammar"])
    return decide(contract, request, directory, use_checks)
