import sqlite3
from pathlib import Path
from .domain import Operation


class Database:
    def __init__(self, path: str | Path = "data/kailabd.db"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # FastAPI executes sync handlers in worker threads; SQLite access is
        # serialized by this small local service and must be thread-permitted.
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.migrate()
        self.connection.commit()

    def migrate(self) -> None:
        self.connection.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
        if self.connection.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 0:
            self.connection.execute("INSERT INTO schema_version(version) VALUES(0)")
        version = self.connection.execute("SELECT version FROM schema_version").fetchone()[0]
        if version < 1:
            self.connection.execute("CREATE TABLE IF NOT EXISTS operations (request_id TEXT PRIMARY KEY, category TEXT, confidence REAL, destination INTEGER, status TEXT, reason TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.connection.execute("CREATE TABLE IF NOT EXISTS system_events (id INTEGER PRIMARY KEY, event_type TEXT NOT NULL, message TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.connection.execute("CREATE TABLE IF NOT EXISTS fault_records (id INTEGER PRIMARY KEY, code TEXT NOT NULL, message TEXT NOT NULL, request_id TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.connection.execute("CREATE TABLE IF NOT EXISTS sensor_readings (id INTEGER PRIMARY KEY, sensor TEXT NOT NULL, value TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.connection.execute("UPDATE schema_version SET version=1")
            self.connection.commit()

    def record(self, operation: Operation) -> None:
        self.connection.execute("INSERT OR REPLACE INTO operations(request_id,category,confidence,destination,status,reason) VALUES(?,?,?,?,?,?)", (operation.request_id, operation.category, operation.confidence, operation.destination, operation.status, operation.reason))
        self.connection.commit()

    def recent(self, limit: int = 20) -> list[dict]:
        rows = self.connection.execute("SELECT request_id,category,confidence,destination,status,reason,created_at FROM operations ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(zip(("request_id", "category", "confidence", "destination", "status", "reason", "created_at"), row)) for row in rows]

    def close(self) -> None:
        self.connection.close()

    def version(self) -> int:
        return self.connection.execute("SELECT version FROM schema_version").fetchone()[0]

    def event(self, event_type: str, message: str) -> None:
        self.connection.execute("INSERT INTO system_events(event_type,message) VALUES(?,?)", (event_type, message))
        self.connection.commit()

    def fault(self, code: str, message: str, request_id: str | None = None) -> None:
        self.connection.execute("INSERT INTO fault_records(code,message,request_id) VALUES(?,?,?)", (code, message, request_id))
        self.connection.commit()

    def faults(self, limit: int = 20) -> list[dict]:
        rows = self.connection.execute("SELECT code,message,request_id,created_at FROM fault_records ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(zip(("code", "message", "request_id", "created_at"), row)) for row in rows]
