from kailabd.config import AppConfig
from kailabd.database import Database
from kailabd.decision import DecisionEngine
from kailabd.domain import Classification
from kailabd.hardware import SimulatedController
from kailabd.service import KailaService


def test_low_confidence_does_not_sort(tmp_path):
    controller = SimulatedController()
    service = KailaService(DecisionEngine(AppConfig()), controller, Database(tmp_path / "db.sqlite"))
    op = service.classify_and_sort(b"image", Classification("plastic", .2))
    assert op.status == "rejected"


def test_simulated_end_to_end_records_operation(tmp_path):
    db = Database(tmp_path / "db.sqlite")
    service = KailaService(DecisionEngine(AppConfig()), SimulatedController(), db)
    op = service.classify_and_sort(b"image", Classification("plastic", .9))
    assert op.status == "completed"
    assert db.recent(1)[0]["destination"] == 1


def test_full_bin_rejects(tmp_path):
    config = AppConfig(bins_full={1})
    service = KailaService(DecisionEngine(config), SimulatedController(), Database(tmp_path / "db.sqlite"))
    assert service.classify_and_sort(b"image", Classification("plastic", .9)).reason == "compartment_full"


def test_database_migration_is_idempotent_and_records_events(tmp_path):
    db = Database(tmp_path / "db.sqlite")
    assert db.version() == 1
    db.migrate()
    assert db.version() == 1
    db.event("startup", "simulation started")
    db.fault("TEST", "simulated fault", "req-1")
    assert db.faults(1)[0]["code"] == "TEST"
