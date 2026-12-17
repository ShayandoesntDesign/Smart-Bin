from dataclasses import dataclass
from enum import Enum


class DecisionStatus(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    FAULT = "fault"


@dataclass(frozen=True)
class Classification:
    category: str
    confidence: float
    model: str = "development"


@dataclass(frozen=True)
class Decision:
    status: DecisionStatus
    category: str
    destination: int | None
    reason: str


@dataclass(frozen=True)
class Operation:
    request_id: str
    category: str
    confidence: float
    destination: int | None
    status: str
    reason: str
