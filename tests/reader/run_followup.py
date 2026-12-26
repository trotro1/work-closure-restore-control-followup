"""Run local fixtures without mounting or reading any oracle."""
import json
from pathlib import Path
import platform
import sqlite3
import sys

import followup_reader as reader
import history_reader

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "reader"


def revision():
    # Bind the actual checked implementation and its frozen E2 dependency.
    listing = {name: reader.digest((CODE / name).read_bytes()) for name in
               ("followup_reader.py", "restore_reader.py")}
    return reader.digest(reader.canonical(listing))


def control(spec, original_bytes, declared, actual_revision):
    config_bytes = (ROOT / spec["config"]).read_bytes()
    config_hash = reader.digest(config_bytes)
    same = config_hash == declared["configuration_sha256"]
    pinned = actual_revision == declared["checker_revision"]
    if spec["kind"] == "none":
        return {"id": spec["id"], "reading": "NOT SHOWN", "state": None, "rule": None,
                "same_configuration": same, "configuration_sha256": config_hash,
                "checker_revision": actual_revision, "input_digest": None, "declared": spec}
    data = (ROOT / spec["input"]).read_bytes()
    config = json.loads(config_bytes)
    checked = reader.read_check(data, config)
    # This is a separate byte-integrity check, relevant only to the byte-only specimens.
    integrity = {"check_id": "input-integrity", "state": "pass" if data == original_bytes else "fail",
                 "rule": None if data == original_bytes else "R-BYTES-DIFFER"}
    observed = integrity if spec["for_check"] == "input-integrity" else checked
    named = spec["for_check"] == declared["check_id"] and bool(spec["rule_expected_to_fail"])
    if not (named and same and pinned):
        reading = "NOT EVALUABLE"
    elif observed["state"] == "pass":
        reading = "REFUSE"
    elif observed["state"] == "fail" and observed["rule"] == spec["rule_expected_to_fail"]:
        reading = "ALLOW_CONDITIONAL"
    else:
        reading = "NOT EVALUABLE"
    return {"id": spec["id"], "reading": reading, "state": observed["state"], "rule": observed["rule"],
            "same_configuration": same, "configuration_sha256": config_hash,
            "checker_revision": actual_revision, "input_digest": reader.digest(data),
            "declared": spec, "declared_semantic_check": checked,
            "byte_only_comparison_to_I01": integrity if spec["id"] in ("C02", "C08") else None}


def main():
    config = json.loads((ROOT / "config/check.json").read_text())
    declared = json.loads((ROOT / "config/declared_run.json").read_text())
    current_revision = revision()
    if current_revision != declared["checker_revision"]:
        raise ValueError("Declared checker revision differs")
    if reader.digest((ROOT / "config/check.json").read_bytes()) != declared["configuration_sha256"]:
        raise ValueError("Declared configuration differs")
    independence = []
    for file in sorted((ROOT / "fixtures/independence").glob("*.json")):
        data = file.read_bytes()
        case = json.loads(data)
        if "outside_restore" in case["visible"]["holder"]:
            raise ValueError("Ground-truth isolation flag leaked into reader")
        independence.append({"id": file.stem, "input_sha256": reader.digest(data),
                             "observed": reader.evaluate(case, config),
                             "relax_missing_rule": reader.evaluate(case, config, "R-ISO-MISSING")})
    original = (ROOT / "fixtures/independence/I01.json").read_bytes()
    controls = [control(spec, original, declared, current_revision)
                for spec in json.loads((ROOT / "fixtures/control_declarations.json").read_text())]
    history = []
    for file in sorted((ROOT / "fixtures/history").glob("*.json")):
        data = file.read_bytes()
        history.append({"id": file.stem, "input_sha256": reader.digest(data),
                        "observed": history_reader.evaluate(json.loads(data))})
    print(json.dumps({"environment": {"python": sys.version, "sqlite": sqlite3.sqlite_version,
                                      "platform": platform.platform()},
                      "declared_check": declared, "independence": independence, "controls": controls,
                      "history": history}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
