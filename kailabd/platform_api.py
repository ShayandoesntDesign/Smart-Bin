from fastapi import FastAPI, Header, HTTPException
from .platform import AuthService, PlatformDatabase


def create_platform_app(database: PlatformDatabase, auth: AuthService) -> FastAPI:
    app = FastAPI(title="KailaBD Platform V1")

    def claims(authorization: str | None):
        if not authorization or not authorization.startswith("Bearer "): raise HTTPException(401, "missing_bearer_token")
        try: return auth.authenticate(authorization[7:])
        except PermissionError as exc: raise HTTPException(401, str(exc)) from exc

    @app.get("/api/v1/platform/locations/{location_id}/bins")
    def bins(location_id: str, authorization: str | None = Header(None)):
        user = claims(authorization)
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        rows = database.db.execute("SELECT id,location_id,device_identifier,status FROM bins WHERE location_id=?", (location_id,)).fetchall()
        return {"items": [dict(zip(("id", "location_id", "device_identifier", "status"), row)) for row in rows]}

    @app.get("/api/v1/platform/locations/{location_id}/compartments")
    def compartments(location_id: str, authorization: str | None = Header(None)):
        user = claims(authorization)
        try: auth.authorize_location(user, location_id)
        except PermissionError as exc: raise HTTPException(403, str(exc)) from exc
        rows = database.db.execute("SELECT c.id,c.bin_id,c.compartment_index,c.category_mapping,c.status FROM compartments c JOIN bins b ON b.id=c.bin_id WHERE b.location_id=?", (location_id,)).fetchall()
        return {"items": [dict(zip(("id", "bin_id", "compartment_index", "category_mapping", "status"), row)) for row in rows]}
    return app
