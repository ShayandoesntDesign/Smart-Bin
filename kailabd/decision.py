from .config import AppConfig
from .domain import Classification, Decision, DecisionStatus


class DecisionEngine:
    def __init__(self, config: AppConfig):
        self.config = config

    def evaluate(self, classification: Classification, *, controller_ready: bool = True) -> Decision:
        if not 0 <= classification.confidence <= 1:
            return Decision(DecisionStatus.REJECTED, classification.category, None, "invalid_confidence")
        if classification.confidence < self.config.confidence_threshold:
            return Decision(DecisionStatus.REJECTED, classification.category, None, "low_confidence")
        destination = self.config.categories.get(classification.category)
        if destination is None:
            return Decision(DecisionStatus.REJECTED, classification.category, None, "unknown_category")
        if destination in self.config.bins_full:
            return Decision(DecisionStatus.REJECTED, classification.category, destination, "compartment_full")
        if not controller_ready:
            return Decision(DecisionStatus.FAULT, classification.category, destination, "controller_unavailable")
        return Decision(DecisionStatus.APPROVED, classification.category, destination, "approved")
