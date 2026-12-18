# Smart Bin risk register

Audit date: 2026-12-18. This register distinguishes simulation evidence from physical
validation. No failure rate or reliability statistic is inferred from passing tests.

Evidence legend: **CONFIRMED IN SIMULATION**, **IMPLEMENTED — PHYSICALLY UNVERIFIED**,
and **PROPOSED / OPEN DESIGN**.

| ID | Risk / consequence | Subsystem and scope | Evidence | Controls / detection | Recovery / validation | Priority / status |
|---|---|---|---|---|---|---|
| SAFE-01 | Actuator moves without independent emergency stop | Hardware; all branches | PROPOSED / OPEN DESIGN | Software STOP is not an e-stop | Engineer and bench-test independent energy-interrupt circuit | Critical / blocker |
| SAFE-02 | Power loss leaves mechanism unsafe | Power/mechanics; all branches | PROPOSED / OPEN DESIGN | No verified safe-state design | Verify actual actuator, brake/load, re-home and guarded state | Critical / blocker |
| SAFE-03 | Pinch/crush or exposed moving parts | Mechanical; all branches | PROPOSED / OPEN DESIGN | No prototype guarding evidence | Mechanical hazard review and supervised testing | Critical / blocker |
| HW-01 | Jam or stalled actuator | Mechanism; simulation only in `feature/v1-hardware-ai` | CONFIRMED IN SIMULATION | Fault/timeout states modeled | Physical position/current feedback and jam test | High / unverified physically |
| HW-02 | Sensor false full/empty | Sensors; all branches | PROPOSED / OPEN DESIGN | No selected sensor or calibration | Select, install and cross-check sensors | High / open |
| AI-01 | Similar materials misclassified | AI; `feature/ai-model-integration` | PROPOSED / OPEN DESIGN | Placeholder/stand-in only; no product model | Real licensed images, held-out evaluation and field audit | High / no real model |
| AI-02 | Dirty/blurred camera input silently degrades | Camera; all branches | PROPOSED / OPEN DESIGN | No real camera or quality gate | Add image-quality checks and cleaning procedure | High / open |
| ES-01 | Firmware reset during operation | ESP32; `master` simulation boundary | CONFIRMED IN SIMULATION only | Timeout/disconnect becomes uncertain; no auto-retry | Review and bench-test real firmware watchdog/recovery | Critical / physical evidence absent |
| ES-02 | Duplicate sort command | Host/protocol; `master` | CONFIRMED IN SIMULATION | Request IDs and duplicate rejection tested | Validate against real firmware/reconnect | High / physical evidence absent |
| NET-01 | Reconnect state desynchronization | Connectivity; all branches | PROPOSED / OPEN DESIGN | Uncertain outcome is recorded; durable reconciliation absent | Define status handshake and idempotent event sync | High / open |
| BE-01 | SQLite data loss under serverless deployment | Backend; platform branch `1c054f3` | PROPOSED / OPEN DESIGN | Local SQLite migrations only | Persistent host or approved external DB decision | Critical / Vercel blocked |
| BE-02 | Cross-location data leakage | Platform branch `feature/platform-v1-foundation` at `1c054f3` | CONFIRMED IN SIMULATION | JWT/location authorization; explicit 200/403 test | Re-test every endpoint and deployment | Critical / simulated only |
| FC-01 | Bin has not exactly four compartments | Platform branch `feature/platform-v1-foundation` | CONFIRMED IN SIMULATION | Atomic creation creates indices 1–4 | Migration/production DB audit | High / simulated only |
| DATA-01 | Contributor rights not documented | Self-collected pipeline; AI branch | IMPLEMENTED — PHYSICALLY UNVERIFIED | Permission statement hard gate in importer | Real contributor agreements and audit | High / no real images |
| DATA-02 | Leakage across train/test | Self-collected pipeline; AI branch | CONFIRMED IN SIMULATION | Session-grouped split test | Record physical-item IDs during collection | High / real data absent |
| OPS-01 | Cleaning/environmental degradation | Hygiene/enclosure; all branches | PROPOSED / OPEN DESIGN | Maintenance framework only | Prototype climate/cleaning validation | High / open |
| COM-01 | Spare-parts/vendor dependency | Commercial operations; all branches | PROPOSED / OPEN DESIGN | No BOM or supplier validation | Approved BOM and sourcing review | Medium / open |

## Critical blockers

Real actuator operation is blocked by SAFE-01, SAFE-02, SAFE-03 and verified hardware
design. Production serverless deployment is blocked by BE-01 until persistence and
process-state architecture are approved.
