# KailaBD Software V1 Architecture

The authoritative project root is `E:\Smart Bin`.

## Current implemented flow

`classification -> confidence validation -> category mapping -> bin availability -> simulated controller -> SQLite operation record`

The flow is coordinated by `kailabd.service.KailaService`. Business rules are in
`kailabd.decision.DecisionEngine`; hardware is represented behind the controller
protocol in `kailabd.hardware`; persistence is isolated in `kailabd.database`.

The camera boundary is now defined by `kailabd.camera.SimulatedCamera`, which
explicitly reports unavailable or invalid capture states. `kailabd.api.create_app`
provides a local FastAPI surface for health, status, operation history, simulation
classification/sorting and safe stop. The API delegates sorting to `KailaService`;
it does not expose direct actuator commands.

## Safety boundary

The current controller is simulation-only. No unverified GPIO, motor, driver or
power-control path is exposed. A physical implementation must be added only after
the component inventory, electrical design, wiring and independent emergency-stop
circuit have been reviewed.

## Planned next modules

- FastAPI service layer with validated endpoints.
- Camera adapter and explicit unavailable-camera errors.
- Replaceable trained-model adapter alongside the development classifier.
- Versioned database migrations and event/error tables.
- Functional local dashboard consuming the API.
- Host serial adapter aligned with the documented ESP32 protocol.

## Current simulation integration

`kailabd.app.Application` is the coordinated simulation entry point. It initializes
configuration, SQLite migrations, the simulated ESP32, protocol-backed controller,
camera, service and FastAPI app, and records startup/shutdown events. The dashboard
is served at `/` and is explicitly labeled `SIMULATION MODE`.

The protocol adapter models `STATUS`, `READY`, `STOP`, `RESET`, `SORT`, `ACK`,
`EVENT`, `DONE` and `FAULT`. It is not a serial implementation and does not control
GPIO, motors or physical power.

## Acceptance status

Met in simulation: application startup/shutdown, SQLite initialization and records,
development classifier interface, confidence and destination decision logic, simulated
ESP32 protocol, host/controller abstraction, fault and timeout handling, API health /
status / history / faults / safe-stop behavior, simulation dashboard, and isolated
tests for all 14 required end-to-end scenarios.

Not started or not verified: real camera capture, trained AI model and accuracy,
real ESP32 serial operation, physical component compatibility, wiring, actuator
motion, emergency-stop bench testing, and production hardware readiness.
