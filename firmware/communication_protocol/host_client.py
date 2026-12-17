"""Minimal USB serial host client. Install pyserial before use."""
import time, uuid
import serial

class KailaClient:
    def __init__(self, port, baud=115200, timeout=1):
        self.ser=serial.Serial(port, baudrate=baud, timeout=timeout)
        time.sleep(2)

    def send(self, command):
        self.ser.write((command+"\n").encode("ascii")); self.ser.flush()

    def read(self):
        return self.ser.readline().decode("ascii",errors="replace").strip()

    def status(self):
        self.send("STATUS"); return self.read()

    def sort(self, destination, timeout=12):
        if destination not in (1,2,3,4): raise ValueError("destination must be 1..4")
        rid=uuid.uuid4().hex[:12]; self.send(f"SORT,{destination},{rid}")
        deadline=time.monotonic()+timeout; ack=False; events=[]
        while time.monotonic()<deadline:
            line=self.read()
            if not line: continue
            events.append(line)
            if line.startswith(f"ACK,{rid},"):
                if ",ERR," in line: raise RuntimeError(line)
                ack=True
            if line.startswith("DONE,") or line.startswith("EVENT,FAULT,"):
                return {"request_id":rid,"acknowledged":ack,"terminal":line,"events":events}
        # Do not automatically retry: the physical outcome is uncertain.
        raise TimeoutError(f"Outcome unknown for {rid}; query STATUS before retry. {events}")

    def stop(self): self.send("STOP"); return self.read()
    def reset(self): self.send("RESET"); return self.read()
    def close(self): self.ser.close()
