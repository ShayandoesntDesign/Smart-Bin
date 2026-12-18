# KailaBD Smart Bin V1
Engineering starter package and V1 application foundation. The authoritative project root is `E:\Smart Bin`.

This package contains modular ESP32 firmware, a USB serial protocol, a Python host client, software-in-the-loop tests, and engineering documentation.

**Not completed:** no Schematik browser session was accessible, so no native Schematik project, schematic, platform BOM, simulator run, compilation or export is claimed. No physical hardware was connected or tested.

## Architecture
Laptop AI software -> USB serial -> ESP32 -> motor driver -> indexed rotary diverter/chute. Four logical destinations are configurable as IDs 1–4; waste categories remain a laptop-side mapping.

## Quick start
1. Open the project at `E:\Smart Bin`.
2. Install PlatformIO or Arduino IDE and the Espressif ESP32 board package.
3. Review `docs\hardware\SAFETY.md` and `ELECTRICAL_DESIGN.md`.
4. Run host tests: `py -m pip install -r requirements-test.txt` then `py -m pytest`.
5. Do not connect an actuator until the exact board, driver, motor, sensors, E-stop chain and pin map are reviewed.

## V1 software foundation

The `kailabd` package provides the initial configuration, classification interface,
decision engine, simulated controller, SQLite persistence and end-to-end service
workflow. The development classifier is a placeholder and is not a trained AI model.
Physical hardware mode remains disabled until the actual bill of materials and safety
circuit are verified.

The emergency stop must interrupt actuator energy through a correctly rated hardwired NC safety chain, independent of ESP32 firmware. A software STOP is not an E-stop.

## Frontend

The React + Vite + TypeScript frontend lives under `frontend/`. Shared components and
tokens are in `frontend/src/design-system/`; see `frontend/README.md` and
`docs/DESIGN_SYSTEM.md`.
