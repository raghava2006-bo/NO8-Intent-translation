"""Request -> contract -> schema check -> semantic checks -> ACCEPT or REFER."""
from src.baseline import parse
from src.checks import semantic_errors
from src.schema import schema_errors


def refer(reasons):
    return {"decision": "REFER", "contract": None, "reasons": reasons}


def process(request, directory):
    contract = parse(request, directory)
    if contract is None:
        return refer(["outside_grammar"])
    errors = schema_errors(contract) or semantic_errors(contract, directory)
    if errors:
        return refer(errors)
    return {"decision": "ACCEPT", "contract": contract, "reasons": []}
