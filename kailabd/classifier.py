from pathlib import Path
from .domain import Classification


class DevelopmentClassifier:
    """Deterministic test classifier; not a trained production model."""

    def classify(self, image: bytes | str | Path) -> Classification:
        if image is None or (isinstance(image, (bytes, bytearray)) and not image):
            raise ValueError("invalid_image")
        return Classification(category="plastic", confidence=0.80, model="development-placeholder")
