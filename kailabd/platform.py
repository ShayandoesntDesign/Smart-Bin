"""Batch 1 platform data model and replaceable local authentication services."""
from datetime import datetime, timedelta, timezone
import json
import sqlite3
from pathlib import Path
import uuid
import os
import warnings


ROLES = {"admin", "operations", "location_admin"}


class PlatformDatabase:
    def __init__(self, path: str | Path = "data/platform.db"):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        self.migrate()

    def migrate(self):
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS platform_schema(version INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS locations(id TEXT PRIMARY KEY, name TEXT NOT NULL, address TEXT, contact TEXT, status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS bins(id TEXT PRIMARY KEY, location_id TEXT NOT NULL REFERENCES locations(id), device_identifier TEXT NOT NULL UNIQUE, hardware_profile TEXT, firmware_version TEXT, configuration TEXT NOT NULL DEFAULT '{}', status TEXT NOT NULL DEFAULT 'registered', last_seen TEXT, registered_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS compartments(id TEXT PRIMARY KEY, bin_id TEXT NOT NULL REFERENCES bins(id), compartment_index INTEGER NOT NULL CHECK(compartment_index BETWEEN 1 AND 4), category_mapping TEXT NOT NULL DEFAULT '{}', capacity TEXT, fill_level REAL, status TEXT NOT NULL DEFAULT 'active', UNIQUE(bin_id, compartment_index));
        CREATE TABLE IF NOT EXISTS operations(id TEXT PRIMARY KEY, bin_id TEXT NOT NULL REFERENCES bins(id), location_id TEXT NOT NULL REFERENCES locations(id), classification TEXT, confidence REAL, compartment_id TEXT REFERENCES compartments(id), status TEXT NOT NULL, reason TEXT, measured_weight_grams REAL, estimated_quantity INTEGER, model_version TEXT, device_info TEXT, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, name TEXT NOT NULL, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','operations','location_admin')), location_id TEXT REFERENCES locations(id), status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL);
        """)
        if self.db.execute("SELECT COUNT(*) FROM platform_schema").fetchone()[0] == 0: self.db.execute("INSERT INTO platform_schema VALUES(1)")
        self.db.commit()

    def close(self): self.db.close()

    def create_location(self, name, address="", contact=""):
        now = datetime.now(timezone.utc).isoformat(); item_id = uuid.uuid4().hex
        self.db.execute("INSERT INTO locations VALUES(?,?,?,?,?,?,?)", (item_id, name, address, contact, "active", now, now)); self.db.commit(); return item_id

    def create_bin(self, location_id, device_identifier, hardware_profile=None, firmware_version=None):
        item_id = uuid.uuid4().hex; now = datetime.now(timezone.utc).isoformat()
        try:
            self.db.execute("BEGIN")
            self.db.execute("INSERT INTO bins VALUES(?,?,?,?,?,?,?,?,?)", (item_id, location_id, device_identifier, hardware_profile, firmware_version, "{}", "registered", None, now))
            for index in range(1, 5): self.db.execute("INSERT INTO compartments VALUES(?,?,?,?,?,?,?)", (uuid.uuid4().hex, item_id, index, "{}", None, None, "active"))
            self.db.commit()
        except Exception:
            self.db.rollback(); raise
        return item_id


class AuthService:
    def __init__(self, database: PlatformDatabase, secret: str):
        if not secret or secret == "change-me": raise ValueError("secure JWT secret required")
        self.database, self.secret = database, secret

    def create_user(self, name, username, password, role, location_id=None):
        if role not in ROLES: raise ValueError("invalid_role")
        from passlib.hash import bcrypt
        user_id = uuid.uuid4().hex; now = datetime.now(timezone.utc).isoformat()
        self.database.db.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)", (user_id, name, username, bcrypt.hash(password), role, location_id, "active", now)); self.database.db.commit(); return user_id

    def issue_token(self, username, password, minutes=30):
        import jwt
        from passlib.hash import bcrypt
        row = self.database.db.execute("SELECT id,password_hash,role,location_id,status FROM users WHERE username=?", (username,)).fetchone()
        if not row or row[4] != "active" or not bcrypt.verify(password, row[1]): raise PermissionError("invalid_credentials")
        now = datetime.now(timezone.utc); return jwt.encode({"sub": row[0], "role": row[2], "location_id": row[3], "exp": now + timedelta(minutes=minutes), "iat": now}, self.secret, algorithm="HS256")

    def authenticate(self, token):
        import jwt
        try: return jwt.decode(token, self.secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError as exc: raise PermissionError("token_expired") from exc
        except jwt.InvalidTokenError as exc: raise PermissionError("invalid_token") from exc

    def authorize_location(self, claims, location_id):
        if claims["role"] == "admin": return True
        if claims.get("location_id") != location_id: raise PermissionError("location_forbidden")
        return True


def jwt_secret_from_environment():
    secret = os.getenv("KAILABD_JWT_SECRET")
    if not secret:
        warnings.warn("KAILABD_JWT_SECRET is unset; development-only JWT secret is being used", RuntimeWarning)
        return "development-only-change-me"
    return secret
