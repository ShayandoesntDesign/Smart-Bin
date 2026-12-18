import pytest
from kailabd.compartments import BinCompartmentMapping, CompartmentDecisionEngine
from kailabd.config import AppConfig
from kailabd.domain import Classification, DecisionStatus


def test_global_fallback_and_per_bin_override_are_independent():
    engine = CompartmentDecisionEngine(AppConfig(categories={"plastic": 1, "paper": 2}), {"bin-b": BinCompartmentMapping("bin-b", {"plastic": 4})})
    classification = Classification("plastic", .9)
    assert engine.evaluate("bin-a", classification).destination == 1
    assert engine.evaluate("bin-b", classification).destination == 4


def test_missing_mapping_is_safe_and_confidence_logic_is_reused():
    engine = CompartmentDecisionEngine(AppConfig(categories={}), {})
    assert engine.evaluate("bin-a", Classification("plastic", .9)).reason == "manual_review_missing_compartment_mapping"
    assert engine.evaluate("bin-a", Classification("plastic", .2)).reason == "low_confidence"


def test_invalid_compartment_rejected():
    with pytest.raises(ValueError, match="invalid_compartment_id"):
        BinCompartmentMapping("bin-a", {"plastic": 5}).validate()
