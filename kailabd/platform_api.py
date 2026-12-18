from fastapi import FastAPI, Header, HTTPException
import json
from .platform import AuthService, PlatformDatabase


def create_platform_app(database: PlatformDatabase, auth: AuthService) -> FastAPI:
    app = FastAPI(title="KailaBD Platform V1")

    def claims(authorization: str | None):
        if not authorization or not authorization.startswith("Bearer "): raise HTTPException(401, "missing_bearer_token")
        try: return auth.authenticate(authorization[7:])
        except PermissionError as exc: raise HTTPException(401, str(exc)) from exc

    def require(user, *roles):
        if roles and user.get("role") not in roles: raise HTTPException(403, "role_forbidden")

    @app.get("/api/v1/platform/locations/{location_id}/bins")
    def bins(location_id: str, authorization: str | None = Header(None)):
        user = claims(authorization)
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        rows = database.db.execute("SELECT id,location_id,device_identifier,status FROM bins WHERE location_id=?", (location_id,)).fetchall()
        return {"items": [dict(zip(("id", "location_id", "device_identifier", "status"), row)) for row in rows]}

    @app.post("/api/v1/platform/locations")
    def create_location(payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin")
        if not payload.get("name"): raise HTTPException(422, "name_required")
        return {"id": database.create_location(payload["name"], payload.get("address", ""), payload.get("contact", ""))}

    @app.put("/api/v1/platform/locations/{location_id}")
    def update_location(location_id: str, payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin")
        if not payload.get("name"): raise HTTPException(422, "name_required")
        database.db.execute("UPDATE locations SET name=?,address=?,contact=?,status=?,updated_at=datetime('now') WHERE id=?", (payload["name"], payload.get("address", ""), payload.get("contact", ""), payload.get("status", "active"), location_id)); database.db.commit()
        return {"id": location_id, "updated": True}

    @app.post("/api/v1/platform/locations/{location_id}/bins")
    def create_bin(location_id: str, payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin", "operations")
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        try: return {"id": database.create_bin(location_id, payload["device_identifier"], payload.get("hardware_profile"), payload.get("firmware_version"))}
        except KeyError as exc: raise HTTPException(422, "device_identifier_required") from exc

    @app.put("/api/v1/platform/locations/{location_id}/bins/{bin_id}")
    def update_bin(location_id: str, bin_id: str, payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin", "operations")
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        database.db.execute("UPDATE bins SET hardware_profile=?,firmware_version=?,status=?,configuration=? WHERE id=? AND location_id=?", (payload.get("hardware_profile"), payload.get("firmware_version"), payload.get("status", "registered"), json.dumps(payload.get("configuration", {})), bin_id, location_id)); database.db.commit()
        return {"id": bin_id, "updated": True}

    @app.patch("/api/v1/platform/locations/{location_id}/bins/{bin_id}/compartments/{compartment_id}")
    def update_compartment(location_id: str, bin_id: str, compartment_id: str, payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin", "operations")
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        mapping = payload.get("category_mapping")
        if not isinstance(mapping, dict): raise HTTPException(422, "category_mapping_required")
        database.db.execute("UPDATE compartments SET category_mapping=?,capacity=?,fill_level=?,status=? WHERE id=? AND bin_id=?", (json.dumps(mapping), payload.get("capacity"), payload.get("fill_level"), payload.get("status", "active"), compartment_id, bin_id)); database.db.commit()
        return {"id": compartment_id, "updated": True}

    @app.post("/api/v1/platform/locations/{location_id}/operations")
    def create_operation(location_id: str, payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin", "operations")
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        required = ("bin_id", "classification", "confidence", "status")
        if any(key not in payload for key in required): raise HTTPException(422, "operation_fields_required")
        row = database.db.execute("SELECT id FROM compartments WHERE bin_id=? AND compartment_index=?", (payload["bin_id"], payload.get("compartment_index", 1))).fetchone()
        if not row: raise HTTPException(422, "invalid_compartment")
        import datetime, uuid
        operation_id = uuid.uuid4().hex; now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        database.db.execute("INSERT INTO operations VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (operation_id, payload["bin_id"], location_id, payload["classification"], payload["confidence"], row[0], payload["status"], payload.get("reason"), payload.get("measured_weight_grams"), payload.get("estimated_quantity"), payload.get("model_version"), payload.get("device_info"), now)); database.db.commit()
        return {"id": operation_id, "compartment_id": row[0]}

    @app.get("/api/v1/platform/locations/{location_id}/operations")
    def operations(location_id: str, authorization: str | None = Header(None)):
        user = claims(authorization)
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        rows = database.db.execute("SELECT id,bin_id,classification,confidence,compartment_id,status,measured_weight_grams,created_at FROM operations WHERE location_id=?", (location_id,)).fetchall()
        return {"items": [dict(zip(("id","bin_id","classification","confidence","compartment_id","status","measured_weight_grams","created_at"), row)) for row in rows]}

    @app.post("/api/v1/platform/users")
    def create_user(payload: dict, authorization: str | None = Header(None)):
        user = claims(authorization); require(user, "admin")
        required = ("name", "username", "password", "role")
        if any(key not in payload for key in required): raise HTTPException(422, "user_fields_required")
        try: return {"id": auth.create_user(payload["name"], payload["username"], payload["password"], payload["role"], payload.get("location_id"))}
        except ValueError as exc: raise HTTPException(422, str(exc)) from exc

    @app.get("/api/v1/platform/locations/{location_id}/compartments")
    def compartments(location_id: str, authorization: str | None = Header(None)):
        user = claims(authorization)
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        rows = database.db.execute("SELECT c.id,c.bin_id,c.compartment_index,c.category_mapping,c.status FROM compartments c JOIN bins b ON b.id=c.bin_id WHERE b.location_id=?", (location_id,)).fetchall()
        return {"items": [dict(zip(("id", "bin_id", "compartment_index", "category_mapping", "status"), row)) for row in rows]}
    return app
