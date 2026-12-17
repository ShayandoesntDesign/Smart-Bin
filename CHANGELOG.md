# Changelog
## 2026-12-17 — Initial package
Generated modular ESP32 firmware scaffold, four-destination command protocol, host-side Python client, simulated controller tests, mechanism trade study, electrical interface notes and safety requirements. Schematik and physical validation remain unperformed.

## 2026-12-17 — Camera and API simulation layer
Added an explicit simulation camera adapter, optional FastAPI application factory, health/status/history/safe-stop endpoints, and API/camera tests. No physical actuator endpoint was added.

## 2026-12-17 — V1 software foundation
Added the first integrated application foundation under `kailabd/`: configurable classification and decision logic, safe simulation controller, SQLite operation persistence and an end-to-end service workflow. Corrected project-root documentation to `E:\Smart Bin` and normalized test dependency line endings. Physical hardware and trained AI remain unverified.
