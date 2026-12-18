# Smart Bin risk audit and evidence summary

## Executive summary

The software simulation has meaningful automated evidence, but no physical prototype
has validated actuator, sensor, power, enclosure, emergency-stop or firmware behavior.
Vercel serverless deployment is not currently compatible with the local SQLite and
process-local simulation assumptions without an approved architecture change.

## Scope and branches inspected

- Current branch: `feature/design-system-foundation`, commit `f83247b`.
- Platform evidence: `feature/platform-v1-foundation`, commit `1c054f3`.
- Simulation baseline: `master`, tag `v1.0-simulation-mvp`, commit `7d69e61`.
- AI/dataset evidence: `feature/ai-model-integration`, commit `34ad84c`.
- Working tree was clean. No remote is configured.

## Evidence matrix

| Claim | Branch | Source | Test evidence | Classification |
|---|---|---|---|---|
| Confidence rejection prevents low-confidence sort | master and descendants | `kailabd/decision.py` | `tests/test_e2e_scenarios.py` | CONFIRMED IN SIMULATION |
| Timeout becomes uncertain without retry | master and descendants | `kailabd/protocol.py`, `hardware.py` | E2E scenario 8 | CONFIRMED IN SIMULATION |
| Duplicate request is rejected | master and descendants | `kailabd/protocol.py` | protocol/E2E tests | CONFIRMED IN SIMULATION |
| Four compartments created atomically | platform branch | `kailabd/platform.py` | `tests/test_platform.py` | CONFIRMED IN SIMULATION |
| Location-admin isolation | platform branch | `platform.py`, `platform_api.py` | explicit 200/403 API test | CONFIRMED IN SIMULATION |
| React design system/public shell | design branch | `frontend/src/design-system`, `App.tsx` | Vitest component tests | IMPLEMENTED — PHYSICALLY UNVERIFIED (not hardware-related) |
| Real AI accuracy | AI branch | no trained artifact | no real-image test | PROPOSED / OPEN DESIGN |
| Independent physical e-stop | all branches | safety docs only | no prototype | PROPOSED / OPEN DESIGN |
| Vercel persistence | none | no Vercel config/deployment | no deployment test | PROPOSED / OPEN DESIGN |

## Highest-priority blockers

1. Independent physical emergency-stop circuit.
2. Actuator power-loss safe state.
3. Verified controller, motor, driver, power, sensor and mechanical design.
4. Vercel/persistence architecture decision.
5. Camera-quality detection and real trained-model evidence.

## Documentation produced

- `docs/risk/RISK_REGISTER.md`
- `docs/risk/FMEA.md`
- `docs/risk/FAILURE_STATE_MODEL.md`
- `docs/operations/PREVENTIVE_MAINTENANCE.md`
- this report

No application, firmware, hardware, database or deployment code was modified.
