from kailabd.app import Application


def test_application_startup_shutdown_and_restart(tmp_path):
    path = tmp_path / "app.db"
    app = Application(path)
    assert app.started and app.controller.status()["connected"]
    op = app.service.classify_and_sort(b"image")
    assert op.status == "completed"
    app.shutdown()
    restarted = Application(path)
    assert restarted.database.recent(1)[0]["request_id"] == op.request_id
    restarted.shutdown()
