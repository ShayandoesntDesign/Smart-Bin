# Failure-state model

## Current evidenced states

The simulated protocol uses `READY`, `STOPPED`, `FAULT`, `ACK`, `EVENT`, `DONE`, and
uncertain host outcomes. The service records `completed`, `rejected`, `fault`, and
`uncertain` operation statuses. These claims are supported by simulation tests on the
`master` simulation baseline and its descendants.

The platform/database branches add persisted operation and fault records, but do not
establish physical device-state durability.

## Proposed target states

`NORMAL`, `WARNING`, `DEGRADED`, `FAULT`, `ESTOP`, `OFFLINE`, `MAINTENANCE`, and
`OUTCOME_UNKNOWN` are proposed labels, not current complete implementation.

- Critical fault, ESTOP, or uncertain outcome must inhibit automatic motion.
- Reset requires verified fault clearance; automatic resume/retry is prohibited.
- Operators must inspect the mechanism before physical recovery.
- Every transition should record device, location, timestamp, request ID and reason.

## Power loss

Known: simulation can model timeout/disconnection. Unknown: actual actuator behavior,
mechanical load, brake behavior, sensor state and safe position after power loss.
No physical safe-state claim exists. A real design must independently interrupt energy,
define a safe mechanical state, and require supervised re-home/recovery.

## Connectivity and reconnect

Known: simulated timeout/disconnect results in `uncertain`; the host does not
automatically replay the command. Proposed: reconnect should begin with status/session
reconciliation, use idempotency keys, and retain an event journal. A lost terminal
response does not prove whether a physical release occurred.

## Offline operation

Current software supports local simulation and local SQLite only. It does not provide
production offline event buffering/synchronization. Proposed offline operation needs
local safety decisions, durable idempotent events, conflict handling, and explicit
reconciliation before any reward or inventory consequence.
