from dataclasses import dataclass, field


@dataclass
class SimulatedEsp32:
    delay: float = 0.0
    connected: bool = True
    fault: str | None = None
    stopped: bool = False
    timeout: bool = False
    malformed: bool = False
    seen: set[str] = field(default_factory=set)

    def command(self, line: str) -> list[str]:
        if not self.connected:
            raise ConnectionError("controller_disconnected")
        if self.timeout:
            raise TimeoutError("controller_timeout")
        if self.malformed:
            return ["NOT A VALID FRAME"]
        parts = line.strip().split(",")
        command = parts[0] if parts else ""
        if command == "STATUS":
            return [f"STATUS,READY={str(not self.stopped).upper()}"]
        if command == "READY":
            return ["READY" if not self.stopped else "STOPPED"]
        if command == "STOP":
            self.stopped = True
            return ["STOPPED"]
        if command == "RESET":
            if self.fault:
                return ["FAULT,RESET,FAULT_STILL_ACTIVE"]
            self.stopped = False
            return ["READY"]
        if command != "SORT" or len(parts) != 3:
            return ["FAULT,MALFORMED_COMMAND"]
        destination, request_id = parts[1], parts[2]
        if request_id in self.seen:
            return [f"FAULT,{request_id},DUPLICATE"]
        self.seen.add(request_id)
        if self.stopped:
            return [f"FAULT,{request_id},STOPPED"]
        if self.fault:
            return [f"FAULT,{request_id},{self.fault}"]
        if destination not in {"1", "2", "3", "4"}:
            return [f"FAULT,{request_id},INVALID_DESTINATION"]
        return [f"ACK,{request_id}", f"EVENT,{request_id},SORTING", f"DONE,{request_id},{destination}"]

    def clear_fault(self) -> None:
        self.fault = None


def parse_response(line: str) -> dict:
    parts = line.strip().split(",")
    if not parts or not parts[0]:
        raise ValueError("empty_response")
    kind = parts[0]
    if kind == "ACK" and len(parts) == 2:
        return {"kind": kind, "request_id": parts[1]}
    if kind == "DONE" and len(parts) == 3:
        return {"kind": kind, "request_id": parts[1], "destination": int(parts[2])}
    if kind == "FAULT" and len(parts) >= 2:
        return {"kind": kind, "request_id": parts[1] if len(parts) > 2 else None, "reason": parts[-1]}
    if kind in {"READY", "STOPPED"} and len(parts) == 1:
        return {"kind": kind}
    if kind == "EVENT" and len(parts) == 3:
        return {"kind": kind, "request_id": parts[1], "event": parts[2]}
    if kind == "STATUS" and len(parts) == 2:
        return {"kind": kind, "value": parts[1]}
    raise ValueError("malformed_response")
