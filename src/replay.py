"""Replay the checked-in synthetic diagnostics. Run python -m src.replay."""
from __future__ import annotations

import json

from src.evaluator import ROOT, evaluate_control, load_controls
from src.validator import load_yaml


def replay() -> dict:
    controls = {item["control_id"]: item for item in load_controls()}
    cases = load_yaml(ROOT / "examples" / "boundary-diagnostics.yml")
    if not cases or len({item["case_id"] for item in cases}) != len(cases):
        raise ValueError("Expected a nonempty diagnostic set with unique case IDs")
    rows = []
    for case in cases:
        # Exercise the evaluator directly: some records deliberately fail schema validation.
        result = evaluate_control(controls[case["control_id"]], case["evidence"])
        rows.append({
            "case_id": case["case_id"],
            "control_id": case["control_id"],
            "recorded_9694fb3": case["before_fix_9694fb3"],
            "changed_by": case.get("changed_by"),
            "expected": case["expected"],
            "actual": result["status"],
            "machine_result": result["machine_result"],
            "reason": result["review_reason"] or result["message"],
        })
    comparable = [r for r in rows if r["recorded_9694fb3"] is not None]
    changed = [r for r in comparable if r["recorded_9694fb3"] != r["expected"]]
    return {
        "cases": len(rows),
        "historical_cases": len(comparable),
        # Baseline outcomes that were wrong under the rules as written at the time.
        "historical_disagreements": sum(r["changed_by"] is None for r in changed),
        # Baseline outcomes that changed because a later legal design decision changed the rule.
        "design_changes": sum(r["changed_by"] is not None for r in changed),
        "current_disagreements": sum(r["actual"] != r["expected"] for r in rows),
        "results": rows,
    }


if __name__ == "__main__":
    report = replay()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(int(report["current_disagreements"] > 0))
