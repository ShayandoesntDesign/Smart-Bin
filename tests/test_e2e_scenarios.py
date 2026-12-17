import pytest
from kailabd.app import Application
from kailabd.camera import SimulatedCamera
from kailabd.config import AppConfig
from kailabd.database import Database
from kailabd.decision import DecisionEngine
from kailabd.domain import Classification
from kailabd.hardware import ProtocolController, SimulatedController
from kailabd.protocol import SimulatedEsp32
from kailabd.service import KailaService


def service(tmp_path, config=None, esp=None):
    controller = ProtocolController(esp or SimulatedEsp32())
    return KailaService(DecisionEngine(config or AppConfig()), controller, Database(tmp_path / "db.sqlite")), controller


def test_01_successful_classification_and_sorting(tmp_path):
    s, _ = service(tmp_path)
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).status == "completed"


def test_02_low_confidence_does_not_sort(tmp_path):
    s, c = service(tmp_path)
    assert s.classify_and_sort(b"image", Classification("plastic", .2)).reason == "low_confidence"
    assert c.esp.seen == set()


def test_03_invalid_image_rejected(tmp_path):
    s, _ = service(tmp_path)
    with pytest.raises(ValueError, match="invalid_image"):
        s.classify_and_sort(b"")


def test_04_camera_disconnection(tmp_path):
    camera = SimulatedCamera(connected=False)
    with pytest.raises(ConnectionError, match="camera_unavailable"):
        camera.capture()


def test_05_full_compartment_rejected(tmp_path):
    s, c = service(tmp_path, AppConfig(bins_full={1}))
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).reason == "compartment_full"
    assert c.esp.seen == set()


def test_06_esp32_disconnection(tmp_path):
    esp = SimulatedEsp32(connected=False)
    s, _ = service(tmp_path, esp=esp)
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).reason == "controller_unavailable"


def test_07_malformed_controller_response_is_uncertain(tmp_path):
    esp = SimulatedEsp32(malformed=True)
    s, _ = service(tmp_path, esp=esp)
    op = s.classify_and_sort(b"image", Classification("plastic", .9))
    assert op.status == "uncertain"
    assert op.reason == "malformed_controller_response"


def test_08_controller_timeout_is_uncertain_and_not_retried(tmp_path):
    esp = SimulatedEsp32(timeout=True)
    s, c = service(tmp_path, esp=esp)
    op = s.classify_and_sort(b"image", Classification("plastic", .9))
    assert op.status == "uncertain"
    assert len(esp.seen) == 0
    esp.timeout = False
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).status == "completed"


def test_09_duplicate_command_rejected(tmp_path):
    esp = SimulatedEsp32()
    first = esp.command("SORT,1,duplicate")[0]
    second = esp.command("SORT,1,duplicate")[0]
    assert first.startswith("ACK") and "DUPLICATE" in second


def test_10_sorting_fault_recorded(tmp_path):
    esp = SimulatedEsp32(fault="JAM")
    s, _ = service(tmp_path, esp=esp)
    op = s.classify_and_sort(b"image", Classification("plastic", .9))
    assert op.status == "fault" and op.reason == "JAM"
    assert s.database.faults(1)[0]["code"] == "JAM"


def test_11_stop_during_operation_inhibits_next_motion(tmp_path):
    esp = SimulatedEsp32()
    s, c = service(tmp_path, esp=esp)
    assert c.stop()["status"] == "stopped"
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).reason == "STOPPED"


def test_12_emergency_stop_requires_explicit_reset(tmp_path):
    esp = SimulatedEsp32(stopped=True)
    s, c = service(tmp_path, esp=esp)
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).reason == "STOPPED"
    assert c.reset()["status"] == "ready"
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).status == "completed"


def test_13_recovery_after_fault_requires_clearing_fault_then_reset(tmp_path):
    esp = SimulatedEsp32(fault="JAM")
    s, c = service(tmp_path, esp=esp)
    assert c.reset()["status"] == "fault"
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).status == "fault"
    esp.clear_fault()
    assert c.reset()["status"] == "ready"
    assert s.classify_and_sort(b"image", Classification("plastic", .9)).status == "completed"


def test_14_application_restart_preserves_operation(tmp_path):
    path = tmp_path / "restart.db"
    app = Application(path)
    op = app.service.classify_and_sort(b"image")
    app.shutdown()
    restarted = Application(path)
    assert restarted.database.recent(1)[0]["request_id"] == op.request_id
    restarted.shutdown()
