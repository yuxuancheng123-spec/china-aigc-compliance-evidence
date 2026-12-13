"""Regression checks for malformed evidence, including direct evaluator calls."""
from copy import deepcopy

import pytest

from src.evaluator import evaluate_control, load_controls
from src.validator import validate_runtime_evidence

CONTROLS = {c["control_id"]: c for c in load_controls()}
LABEL = CONTROLS["CTRL-AIGC-VISIBLE-LABEL-EXISTENCE"]
PROMINENCE = CONTROLS["CTRL-AIGC-VISIBLE-LABEL-PROMINENCE"]
SCENARIO = "output_matches_explicit_label_scenario"


def label_record():
    attribution = {"reviewer_role": "researcher", "reviewed_at": "2026-10-16"}
    return {
        "output_is_ai_generated": True,
        "output_is_user_facing": True,
        SCENARIO: True,
        "visible_label_present": True,
        "human_confirmations": {SCENARIO: dict(attribution, confirmed=True, value=True)},
        "human_reviews": {"label_prominence": dict(attribution, completed=True, result="pass")},
    }


@pytest.mark.parametrize("field", ["reviewed_at", "reviewer_role"])
@pytest.mark.parametrize("blank", [" ", "\t\n", "\u3000"])
@pytest.mark.parametrize("stage", ["confirmation", "review"])
def test_blank_attribution_blocks_closure(field, blank, stage):
    data = label_record()
    assert validate_runtime_evidence(data)["valid"]
    assert evaluate_control(PROMINENCE, data)["status"] == "pass"
    if stage == "confirmation":
        data["human_confirmations"][SCENARIO][field] = blank
    else:
        data["human_reviews"]["label_prominence"][field] = blank
    assert not validate_runtime_evidence(data)["valid"]
    result = evaluate_control(PROMINENCE, data)
    assert result["status"] == "review"
    assert field in result["review_reason"]


@pytest.mark.parametrize("value", [1, 0, "false", None])
def test_malformed_trigger_cannot_authorize_or_exclude(value):
    data = label_record()
    data["output_is_ai_generated"] = value
    assert evaluate_control(LABEL, data)["status"] == "review"
    data = label_record()
    data["human_confirmations"][SCENARIO]["value"] = value
    assert evaluate_control(LABEL, data)["status"] == "review"
    data[SCENARIO] = value
    assert evaluate_control(LABEL, data)["status"] == "review"


@pytest.mark.parametrize("field", ["generated_content_attribute", "service_provider_name_or_code", "content_id"])
def test_blank_metadata_fails_without_mutating_input(field):
    control = CONTROLS["CTRL-AIGC-METADATA-LABEL"]
    data = dict(output_is_ai_generated=True, generated_content_attribute="1",
                service_provider_name_or_code="provider", content_id="id")
    assert evaluate_control(control, data)["status"] == "pass"
    data[field] = " \t "
    original = deepcopy(data)
    assert evaluate_control(control, data)["status"] == "fail"
    assert data == original
