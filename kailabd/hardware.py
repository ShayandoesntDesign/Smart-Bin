from dataclasses import dataclass
from typing import Protocol
from .protocol import SimulatedEsp32, parse_response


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


class ProtocolController:
    """Hardware-abstraction adapter over the simulation protocol."""
    def __init__(self, esp: SimulatedEsp32):
        self.esp = esp

    def status(self) -> dict:
        try:
            response = parse_response(self.esp.command("STATUS")[0])
            return {"connected": True, "mode": "simulation", "ready": "READY=True" in response.get("value", "")}
        except ConnectionError:
            return {"connected": False, "mode": "simulation", "ready": False}
        except TimeoutError:
            return {"connected": True, "mode": "simulation", "ready": False, "degraded": "timeout"}
        except ValueError:
            return {"connected": True, "mode": "simulation", "ready": False, "degraded": "malformed_response"}

    def sort(self, destination: int, request_id: str) -> dict:
        try:
            responses = self.esp.command(f"SORT,{destination},{request_id}")
            parsed = [parse_response(line) for line in responses]
        except TimeoutError:
            return {"request_id": request_id, "status": "uncertain", "reason": "controller_timeout"}
        except (ConnectionError, ValueError):
            return {"request_id": request_id, "status": "uncertain", "reason": "malformed_controller_response"}
        terminal = next((item for item in parsed if item["kind"] in {"DONE", "FAULT"}), None)
        if terminal is None:
            return {"request_id": request_id, "status": "uncertain", "reason": "no_terminal_response"}
        if terminal["kind"] == "DONE":
            return {"request_id": request_id, "status": "completed", "reason": "delivery_confirmed", "destination": destination}
        return {"request_id": request_id, "status": "fault" if terminal["reason"] not in {"DUPLICATE", "STOPPED"} else "rejected", "reason": terminal["reason"]}

    def stop(self) -> dict:
        try:
            return {"status": parse_response(self.esp.command("STOP")[0])["kind"].lower()}
        except (ConnectionError, TimeoutError, ValueError):
            return {"status": "uncertain"}

    def reset(self) -> dict:
        try:
            result = parse_response(self.esp.command("RESET")[0])
            return {"status": result["kind"].lower(), "reason": result.get("reason")}
        except (ConnectionError, TimeoutError, ValueError):
            return {"status": "rejected", "reason": "reset_failed"}
