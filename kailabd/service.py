import uuid
from .classifier import DevelopmentClassifier
from .database import Database
from .decision import DecisionEngine
from .domain import Classification, DecisionStatus, Operation
from .hardware import Controller


class KailaService:
    def __init__(self, engine: DecisionEngine, controller: Controller, database: Database, classifier=None):
        self.engine, self.controller, self.database = engine, controller, database
        self.classifier = classifier or DevelopmentClassifier()

    def classify_and_sort(self, image: bytes | str, classification: Classification | None = None) -> Operation:
        classification = classification or self.classifier.classify(image)
        decision = self.engine.evaluate(classification, controller_ready=self.controller.status()["connected"])
        request_id = uuid.uuid4().hex[:12]
        if decision.status is DecisionStatus.APPROVED:
            result = self.controller.sort(decision.destination, request_id)
            status, reason = result["status"], result["reason"]
        else:
            status, reason = decision.status.value, decision.reason
        op = Operation(request_id, classification.category, classification.confidence, decision.destination, status, reason)
        self.database.record(op)
        if status in {"fault", "uncertain"}:
            self.database.fault(reason, reason, request_id)
        return op
