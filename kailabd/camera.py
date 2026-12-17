from dataclasses import dataclass
from typing import Protocol


class Camera(Protocol):
    def capture(self) -> bytes: ...


@dataclass
class SimulatedCamera:
    connected: bool = True
    image: bytes = b"simulated-image"

    def capture(self) -> bytes:
        if not self.connected:
            raise ConnectionError("camera_unavailable")
        if not self.image:
            raise ValueError("invalid_image")
        return self.image
