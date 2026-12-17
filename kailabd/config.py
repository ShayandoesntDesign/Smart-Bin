from dataclasses import dataclass, field
from pathlib import Path
import json


@dataclass(frozen=True)
class AppConfig:
    mode: str = "simulation"
    confidence_threshold: float = 0.75
    categories: dict[str, int] = field(default_factory=lambda: {"plastic": 1, "paper": 2, "metal": 3, "organic": 4})
    bins_full: set[int] = field(default_factory=set)

    @classmethod
    def load(cls, path: str | Path | None = None) -> "AppConfig":
        if path is None:
            return cls()
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(mode=data.get("mode", "simulation"), confidence_threshold=float(data.get("confidence_threshold", .75)), categories=data.get("categories", cls().categories), bins_full=set(data.get("bins_full", [])))
