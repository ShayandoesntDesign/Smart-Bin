"""Optional local API. All sorting requests pass through KailaService."""
from .service import KailaService


def create_app(service: KailaService, camera):
    try:
        from fastapi import FastAPI, HTTPException
    except ImportError as exc:
        raise RuntimeError("Install requirements-app.txt to run the local API") from exc

    app = FastAPI(title="KailaBD Smart Bin V1", version="0.1.0")

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "mode": service.controller.status().get("mode", "unknown")}

    @app.get("/api/v1/status")
    def status():
        return {"controller": service.controller.status(), "mode": service.controller.status().get("mode", "unknown")}

    @app.get("/api/v1/operations")
    def operations(limit: int = 20):
        return {"items": service.database.recent(max(1, min(limit, 100)))}

    @app.post("/api/v1/simulate/classify-sort")
    def classify_sort():
        try:
            image = camera.capture()
            operation = service.classify_and_sort(image)
            return operation.__dict__
        except (ConnectionError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/v1/safe-stop")
    def safe_stop():
        return service.controller.stop()

    return app
