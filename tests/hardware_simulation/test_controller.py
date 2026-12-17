from dataclasses import dataclass, field
import pytest

@dataclass
class Controller:
    estop: bool=True
    busy: bool=False
    full_bins: set=field(default_factory=set)
    seen: set=field(default_factory=set)
    position: int=0

    def command(self,line):
        if line=="STATUS": return f"STATUS,POS={self.position},ESTOP={'OK' if self.estop else 'TRIPPED'}"
        if line=="STOP": self.busy=False; return "STOPPED"
        if line=="RESET": return "RESET,OK" if self.estop else "ERR,ESTOP_ACTIVE"
        if not line.startswith("SORT,"): return "ERR,INVALID_COMMAND"
        p=line.split(",")
        if len(p)!=3: return "ERR,INVALID_FORMAT"
        dest=int(p[1]); rid=p[2]
        if rid in self.seen: return f"ACK,{rid},DUPLICATE"
        self.seen.add(rid)
        if dest not in (1,2,3,4): return f"ACK,{rid},ERR,INVALID_DEST"
        if not self.estop: return f"ACK,{rid},ERR,ESTOP_ACTIVE"
        if self.busy: return f"ACK,{rid},ERR,BUSY"
        if dest in self.full_bins: return f"ACK,{rid},ERR,COMPARTMENT_FULL"
        self.busy=True
        return f"ACK,{rid},ACCEPTED"

def test_initialization_status():
    assert "ESTOP=OK" in Controller().command("STATUS")

@pytest.mark.parametrize("d",[1,2,3,4])
def test_four_destinations(d):
    assert Controller().command(f"SORT,{d},id{d}").endswith("ACCEPTED")

def test_invalid_command():
    assert Controller().command("HELLO")=="ERR,INVALID_COMMAND"

def test_invalid_destination():
    assert "INVALID_DEST" in Controller().command("SORT,9,x")

def test_duplicate_id():
    c=Controller(); c.command("SORT,2,x")
    assert c.command("SORT,2,x")=="ACK,x,DUPLICATE"

def test_estop_blocks_sort_and_reset():
    c=Controller(estop=False)
    assert "ESTOP_ACTIVE" in c.command("SORT,1,a")
    assert c.command("RESET")=="ERR,ESTOP_ACTIVE"

def test_full_bin():
    assert "COMPARTMENT_FULL" in Controller(full_bins={4}).command("SORT,4,x")

def test_busy():
    c=Controller(); c.command("SORT,1,a")
    assert "BUSY" in c.command("SORT,3,b")

def test_stop():
    c=Controller(); c.command("SORT,1,a")
    assert c.command("STOP")=="STOPPED"
