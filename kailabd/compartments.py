from dataclasses import dataclass
from .domain import Classification, Decision, DecisionStatus
from .config import AppConfig


@dataclass(frozen=True)
class BinCompartmentMapping:
    bin_id: str
    category_to_compartment: dict[str, int]

    def validate(self):
        if any(value not in {1, 2, 3, 4} for value in self.category_to_compartment.values()):
            raise ValueError("invalid_compartment_id")


class CompartmentDecisionEngine:
    """Uses existing confidence logic, then resolves per-bin data safely."""
    def __init__(self, config: AppConfig, mappings: dict[str, BinCompartmentMapping] | None = None):
        self.config, self.mappings = config, mappings or {}
        for mapping in self.mappings.values(): mapping.validate()

    def evaluate(self, bin_id: str, classification: Classification, *, controller_ready=True) -> Decision:
        base = __import__("kailabd.decision", fromlist=["DecisionEngine"]).DecisionEngine(self.config).evaluate(classification, controller_ready=controller_ready)
        if classification.confidence < self.config.confidence_threshold:
            return base
        if bin_id not in self.mappings and classification.category not in self.config.categories:
            return Decision(DecisionStatus.REJECTED, classification.category, None, "manual_review_missing_compartment_mapping")
        if base.status is not DecisionStatus.APPROVED: return base
        mapping = self.mappings.get(bin_id)
        destination = mapping.category_to_compartment.get(classification.category) if mapping else self.config.categories.get(classification.category)
        if destination is None: return Decision(DecisionStatus.REJECTED, classification.category, None, "manual_review_missing_compartment_mapping")
        if destination not in {1, 2, 3, 4}: return Decision(DecisionStatus.REJECTED, classification.category, None, "invalid_compartment_id")
        return Decision(DecisionStatus.APPROVED, classification.category, destination, "approved")
