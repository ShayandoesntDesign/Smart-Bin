import pytest
from kailabd.protocol import SimulatedEsp32, parse_response


def test_protocol_round_trip_and_duplicate():
    esp = SimulatedEsp32()
    assert parse_response(esp.command("SORT,2,r1")[0])["request_id"] == "r1"
    assert parse_response(esp.command("SORT,2,r1")[0])["reason"] == "DUPLICATE"


def test_protocol_stop_reset_and_fault():
    esp = SimulatedEsp32()
    assert esp.command("STOP") == ["STOPPED"]
    assert "STOPPED" in esp.command("SORT,1,r2")[0]
    assert esp.command("RESET") == ["READY"]
    esp.fault = "JAM"
    assert "JAM" in esp.command("SORT,1,r3")[0]


def test_malformed_response_rejected():
    with pytest.raises(ValueError):
        parse_response("DONE,bad")
