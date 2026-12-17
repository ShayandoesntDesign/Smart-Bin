from dataclasses import dataclass
from typing import Protocol


class Controller(Protocol):
    def status(self) -> dict: ...
    def sort(self, destination: int, request_id: str) -> dict: ...
    def stop(self) -> dict: ...


@dataclass
class SimulatedController:
    full_bins: set[int] | None = None
    stopped: bool = False

    def status(self) -> dict:
        return {"connected": True, "mode": "simulation", "stopped": self.stopped, "full_bins": sorted(self.full_bins or set())}

    def sort(self, destination: int, request_id: str) -> dict:
        if self.stopped:
            return {"request_id": request_id, "status": "rejected", "reason": "stopped"}
        if destination in (self.full_bins or set()):
            return {"request_id": request_id, "status": "rejected", "reason": "compartment_full"}
        if destination not in range(1, 5):
            return {"request_id": request_id, "status": "rejected", "reason": "invalid_destination"}
        return {"request_id": request_id, "status": "completed", "reason": "simulated_delivery", "destination": destination}

    def stop(self) -> dict:
        self.stopped = True
        return {"status": "stopped"}
