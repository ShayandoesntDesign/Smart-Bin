import pytest
import json
from kailabd.platform import AuthService, PlatformDatabase
from kailabd.platform_api import create_platform_app
from fastapi.testclient import TestClient


def setup(db):
    db.db.execute("INSERT INTO locations VALUES('loc-a','A','a','x','active','now','now')")
    db.db.execute("INSERT INTO locations VALUES('loc-b','B','b','y','active','now','now')")
    db.db.execute("INSERT INTO bins VALUES('bin-a','loc-a','dev-a',NULL,NULL,'{}','registered',NULL,'now')")
    db.db.execute("INSERT INTO bins VALUES('bin-b','loc-b','dev-b',NULL,NULL,'{}','registered',NULL,'now')")
    db.db.commit()


def test_schema_relationships_nullable_weight_and_four_compartments(tmp_path):
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db)
    for index in range(1, 5): db.db.execute("INSERT INTO compartments VALUES(?,?,?,?,?,?,?)", (f"c{index}", "bin-a", index, json_empty(), None, None, "active"))
    db.db.commit()
    with pytest.raises(Exception): db.db.execute("INSERT INTO compartments VALUES('c5','bin-a',5,'{}',NULL,NULL,'active')")
    db.close()


def json_empty(): return "{}"


def test_auth_expiry_invalid_token_and_location_isolation(tmp_path):
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db); auth = AuthService(db, "test-only-secret")
    auth.create_user("Admin", "admin", "fake-password", "admin")
    auth.create_user("A", "locadmin", "fake-password", "location_admin", "loc-a")
    claims = auth.authenticate(auth.issue_token("locadmin", "fake-password"))
    assert auth.authorize_location(claims, "loc-a")
    with pytest.raises(PermissionError, match="location_forbidden"): auth.authorize_location(claims, "loc-b")
    with pytest.raises(PermissionError, match="token_expired"): auth.authenticate(auth.issue_token("admin", "fake-password", minutes=-1))
    with pytest.raises(PermissionError, match="invalid_token"): auth.authenticate("bad.token")


def test_api_enforces_location_isolation_server_side(tmp_path):
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db); auth = AuthService(db, "test-only-secret")
    auth.create_user("A", "locadmin", "fake-password", "location_admin", "loc-a")
    client = TestClient(create_platform_app(db, auth)); token = auth.issue_token("locadmin", "fake-password")
    assert client.get("/api/v1/platform/locations/loc-a/bins", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    response = client.get("/api/v1/platform/locations/loc-b/bins", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403 and response.json()["detail"] == "location_forbidden"
