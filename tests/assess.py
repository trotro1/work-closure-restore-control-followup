"""Assess saved receipts against separately frozen expectations; no reader import."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(value, expected, name):
    indexed = {row["id"]: row for row in value}
    require(len(indexed) == len(value) and set(indexed) == set(expected), f"{name}: case set mismatch")
    return indexed


def assess(receipt):
    i_expected = json.loads((ROOT / "expected/independence.json").read_text())
    c_expected = json.loads((ROOT / "expected/controls.json").read_text())
    h_expected = json.loads((ROOT / "expected/history.json").read_text())
    declared = json.loads((ROOT / "config/declared_run.json").read_text())
    require(receipt["declared_check"] == declared, "declared config/revision mismatch")
    independence = rows(receipt["independence"], i_expected, "independence")
    controls = rows(receipt["controls"], c_expected, "controls")
    history = rows(receipt["history"], h_expected, "history")
    for id, row in independence.items():
        require(row["input_sha256"] == sha(ROOT / "fixtures/independence" / f"{id}.json"), f"{id}: input SHA mismatch")
        require(row["observed"] == i_expected[id], f"{id}: independence oracle mismatch")
    require(independence["I02"]["input_sha256"] == independence["I03"]["input_sha256"],
            "different ground truths must have identical visible input")
    require(independence["I02"]["observed"] == independence["I03"]["observed"], "equal inputs yield different result")
    positive = json.loads((ROOT / "fixtures/independence/I01.json").read_text())
    negative = json.loads((ROOT / "fixtures/independence/I03.json").read_text())
    positive["certificate"] = None
    require(positive == negative, "I03 must differ from I01 only in certificate")
    flips = {id for id, row in independence.items() if row["observed"] != row["relax_missing_rule"]}
    require(flips == {"I02", "I03"}, "rule isolation changed wrong cases")
    for id in flips:
        require(independence[id]["relax_missing_rule"] == i_expected["I01"], f"{id}: relaxed rule did not expose allow")
    declarations = {x["id"]: x for x in json.loads((ROOT / "fixtures/control_declarations.json").read_text())}
    for id, row in controls.items():
        require(row["declared"] == declarations[id], f"{id}: declaration mismatch")
        require({k: row[k] for k in c_expected[id]} == c_expected[id], f"{id}: control oracle mismatch")
        require(row["checker_revision"] == declared["checker_revision"], f"{id}: revision mismatch")
        require(row["configuration_sha256"] == sha(ROOT / row["declared"]["config"]), f"{id}: config digest mismatch")
        path = row["declared"]["input"]
        require(row["input_digest"] == (sha(ROOT / path) if path else None), f"{id}: control input digest mismatch")
    require(json.loads((ROOT / "fixtures/controls/byte_only.json").read_bytes()) ==
            json.loads((ROOT / "fixtures/independence/I01.json").read_bytes()), "byte-only semantic mutation changed values")
    require(controls["C02"]["byte_only_comparison_to_I01"]["state"] == "fail" and
            controls["C02"]["declared_semantic_check"]["state"] == "pass", "digest-only distinction missing")
    require(controls["C08"]["byte_only_comparison_to_I01"]["state"] == "fail" and
            controls["C08"]["declared_semantic_check"]["state"] == "pass", "wrong-check distinction missing")
    for id, row in history.items():
        require(row["input_sha256"] == sha(ROOT / "fixtures/history" / f"{id}.json"), f"{id}: input SHA mismatch")
        require(row["observed"] == h_expected[id], f"{id}: history oracle mismatch")
    # H8/H9 vary only pending applicability, recomputed digest, and descriptive fields.
    a = json.loads((ROOT / "fixtures/history/H8.json").read_text())
    b = json.loads((ROOT / "fixtures/history/H9.json").read_text())
    for key in ("id", "description"):
        a.pop(key)
        b.pop(key)
    a["reference"].pop("expected_sha256")
    b["reference"].pop("expected_sha256")
    a["holder"]["document"]["policies"][0]["applies_to_pending"] = True
    require(a == b, "H8/H9 unexpected additional difference")
    return {"status": "PASS", "independence_cases": len(independence), "control_declaration_cases": len(controls),
            "history_existing_cases": 6, "history_added_cases": 3, "relaxed_rule_flips": sorted(flips),
            "same_visible_pair": ["I02","I03"], "pair_check": True,
            "positive_delta_check": "I01/I03 differ only in certificate",
            "history_delta_check": "H8/H9 differ in pending applicability and its digest, plus labels"}


if __name__ == "__main__":
    try:
        outcome = assess(json.loads(Path(sys.argv[1]).read_text()))
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}, indent=2))
        sys.exit(1)
    print(json.dumps(outcome, indent=2))
