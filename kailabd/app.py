import logging
from .camera import SimulatedCamera
from .config import AppConfig
from .database import Database
from .decision import DecisionEngine
from .hardware import ProtocolController
from .protocol import SimulatedEsp32
from .service import KailaService
from .api import create_app


class Application:
    def __init__(self, db_path="data/kailabd.db"):
        self.logger = logging.getLogger("kailabd")
        self.database = Database(db_path)
        self.esp = SimulatedEsp32()
        self.controller = ProtocolController(self.esp)
        self.camera = SimulatedCamera()
        self.service = KailaService(DecisionEngine(AppConfig()), self.controller, self.database)
        self.api = create_app(self.service, self.camera)
        self.started = True
        self.database.event("startup", "simulation application started")

    def shutdown(self):
        if self.started:
            self.controller.stop()
            self.database.event("shutdown", "simulation application stopped")
            self.database.close()
            self.started = False
