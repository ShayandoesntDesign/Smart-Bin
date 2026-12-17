from kailabd.camera import SimulatedCamera
from kailabd.config import AppConfig
from kailabd.database import Database
from kailabd.decision import DecisionEngine
from kailabd.hardware import SimulatedController
from kailabd.service import KailaService


def test_camera_disconnect_is_explicit():
    camera = SimulatedCamera(connected=False)
    try:
        camera.capture()
    except ConnectionError as exc:
        assert str(exc) == "camera_unavailable"
    else:
        raise AssertionError("disconnected camera captured an image")


def test_api_factory_requires_declared_optional_dependency(tmp_path):
    from kailabd.api import create_app
    service = KailaService(DecisionEngine(AppConfig()), SimulatedController(), Database(tmp_path / "db.sqlite"))
    try:
        app = create_app(service, SimulatedCamera())
    except RuntimeError as exc:
        assert "requirements-app.txt" in str(exc)
    else:
        assert app.title.startswith("KailaBD")
