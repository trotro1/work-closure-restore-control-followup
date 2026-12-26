"""Synthetic checks for dated restore-isolation evidence. No live verification."""
from copy import deepcopy
from datetime import date
import hashlib
import json
from pathlib import Path
import tempfile

import restore_reader

CHECK_ID = "restore-independence"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_result(state, rule=None):
    return {"check_id": CHECK_ID, "state": state, "rule": rule}


def check_independence(case, config, relaxed_rule=None):
    """A named local evidence-contract check, separate from the reliance reading."""
    try:
        cert = case["certificate"]
        if cert is None:
            return check_result("pass") if relaxed_rule == "R-ISO-MISSING" else check_result("fail", "R-ISO-MISSING")
        if cert["verified"] is not True:
            return check_result("fail", "R-ISO-VERIFIED")
        if cert["result"] != "pass":
            return check_result("fail", "R-ISO-RESULT")
        if cert["holder_id"] != case["holder_id"]:
            return check_result("fail", "R-ISO-HOLDER")
        if cert["scope"] != case["visible"]["scope"]:
            return check_result("fail", "R-ISO-SCOPE")
        procedure = case["visible"]["procedure"]
        if procedure["digest"] != digest(canonical(procedure["spec"])) or cert["procedure_sha256"] != procedure["digest"]:
            return check_result("fail", "R-ISO-PROCEDURE")
        if cert["restore_config_sha256"] != digest(canonical(case["restore_config"])):
            return check_result("fail", "R-ISO-CONFIG")
        as_of = date.fromisoformat(config["as_of"])
        if not date.fromisoformat(cert["tested_at"]) <= as_of <= date.fromisoformat(cert["valid_until"]):
            return check_result("fail", "R-ISO-TIME")
        return check_result("pass")
    except (KeyError, TypeError, ValueError):
        return check_result("inconclusive")


def read_check(data, config, relaxed_rule=None):
    try:
        case = json.loads(data)
    except (ValueError, UnicodeError):
        return check_result("inconclusive")
    return check_independence(case, config, relaxed_rule)


def evaluate(case, config, relaxed_rule=None):
    check = check_independence(case, config, relaxed_rule)
    if check["state"] != "pass":
        reliance = "NOT EVALUABLE"
    else:
        visible = deepcopy(case["visible"])
        # No ground-truth isolation boolean is accepted from the input.
        # Synthetic evidence contract controls what is projected into the unchanged reader.
        visible["holder"]["outside_restore"] = True
        reliance = restore_reader.decide(visible)
    with tempfile.TemporaryDirectory() as tmp:
        outcome = restore_reader.dispatch(Path(tmp) / "sink.txt", reliance)
    return {"check": check, "outcome": outcome}
