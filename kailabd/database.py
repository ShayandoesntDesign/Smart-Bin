import sqlite3
from pathlib import Path
from .domain import Operation


class Database:
    def __init__(self, path: str | Path = "data/kailabd.db"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.execute("CREATE TABLE IF NOT EXISTS operations (request_id TEXT PRIMARY KEY, category TEXT, confidence REAL, destination INTEGER, status TEXT, reason TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.connection.commit()

    def record(self, operation: Operation) -> None:
        self.connection.execute("INSERT OR REPLACE INTO operations(request_id,category,confidence,destination,status,reason) VALUES(?,?,?,?,?,?)", (operation.request_id, operation.category, operation.confidence, operation.destination, operation.status, operation.reason))
        self.connection.commit()

    def recent(self, limit: int = 20) -> list[dict]:
        rows = self.connection.execute("SELECT request_id,category,confidence,destination,status,reason,created_at FROM operations ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(zip(("request_id", "category", "confidence", "destination", "status", "reason", "created_at"), row)) for row in rows]

    def close(self) -> None:
        self.connection.close()
