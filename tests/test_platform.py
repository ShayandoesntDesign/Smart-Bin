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


def test_bin_creation_atomically_creates_exactly_four_compartments_and_operation_api(tmp_path):
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db); auth = AuthService(db, "test-only-secret")
    auth.create_user("Ops", "ops", "fake-password", "operations", "loc-a")
    client = TestClient(create_platform_app(db, auth)); token = auth.issue_token("ops", "fake-password"); headers={"Authorization": f"Bearer {token}"}
    response = client.post("/api/v1/platform/locations/loc-a/bins", json={"device_identifier":"new-device"}, headers=headers)
    assert response.status_code == 200
    bin_id = response.json()["id"]
    assert db.db.execute("SELECT COUNT(*) FROM compartments WHERE bin_id=?", (bin_id,)).fetchone()[0] == 4
    operation = client.post("/api/v1/platform/locations/loc-a/operations", json={"bin_id":bin_id,"classification":"plastic","confidence":.9,"compartment_index":1,"status":"completed"}, headers=headers)
    assert operation.status_code == 200
    assert operation.json()["compartment_id"]


def test_only_admin_can_create_users_and_dev_secret_warns(monkeypatch, tmp_path):
    from kailabd.platform import jwt_secret_from_environment
    monkeypatch.delenv("KAILABD_JWT_SECRET", raising=False)
    with pytest.warns(RuntimeWarning): assert jwt_secret_from_environment()
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db); auth = AuthService(db, "test-only-secret")
    auth.create_user("Ops", "ops", "fake-password", "operations", "loc-a")
    client = TestClient(create_platform_app(db, auth)); token = auth.issue_token("ops", "fake-password")
    assert client.post("/api/v1/platform/users", json={"name":"x","username":"x","password":"fake","role":"operations"}, headers={"Authorization":f"Bearer {token}"}).status_code == 403


def test_crud_update_permissions(tmp_path):
    db = PlatformDatabase(tmp_path / "platform.db"); setup(db); auth = AuthService(db, "test-only-secret")
    auth.create_user("Admin", "admin", "fake-password", "admin")
    token = auth.issue_token("admin", "fake-password"); client = TestClient(create_platform_app(db, auth)); headers={"Authorization":f"Bearer {token}"}
    assert client.put("/api/v1/platform/locations/loc-a", json={"name":"A2"}, headers=headers).status_code == 200
    bin_id = db.create_bin("loc-a", "crud-device")
    assert client.put(f"/api/v1/platform/locations/loc-a/bins/{bin_id}", json={"status":"maintenance"}, headers=headers).status_code == 200
    compartment = db.db.execute("SELECT id FROM compartments WHERE bin_id=? LIMIT 1", (bin_id,)).fetchone()[0]
    assert client.patch(f"/api/v1/platform/locations/loc-a/bins/{bin_id}/compartments/{compartment}", json={"category_mapping":{"plastic":1}}, headers=headers).status_code == 200
