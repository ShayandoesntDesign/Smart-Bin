# Preventive maintenance framework

The intervals below are provisional planning intervals, not manufacturer requirements.
They must be replaced after component selection and prototype evidence.

| Area | Suggested interval | Procedure / expected condition | Warning signs / escalation |
|---|---|---|---|
| Camera/optics | Before each test session | Inspect and clean lens; verify focus and unobstructed view | Blur, glare, condensation: stop collection and log |
| Sensors | Before supervised bench test | Inspect mounting, wiring and plausible readings | Stuck/noisy readings: isolate and inspect |
| Motor/actuator | Before each motion test | Inspect fasteners, travel clearance and heat | Jam, abnormal sound/current: stop energy and escalate |
| Mechanism/compartments | Daily prototype use | Remove waste, inspect obstruction and alignment | Pinch/obstruction/damage: lock out |
| Electrical/power | Before any energized test | Qualified inspection of ratings, insulation, fusing and e-stop | Heat, smell, exposed conductor: de-energize |
| Enclosure/environment | Weekly prototype review | Inspect moisture, dust, pests and seals | Water ingress/corrosion: isolate and redesign |
| Firmware | Per approved release | Record version, test evidence and rollback artifact | Unknown firmware: do not operate actuator |
| Backend/database | Daily during pilot | Check backups, migrations, errors and storage | Failed backup/migration: stop release |
| Connectivity | Each pilot session | Verify status/clock/reconnect behavior | Unknown outcome: never auto-retry |
| Hygiene | After each waste-handling session | Empty/clean compartments with PPE and safe isolation | Odor/pests/biohazard: follow site procedure |

## Safe isolation

Before physical maintenance: remove actuator energy through the approved independent
isolation/e-stop procedure, prevent unexpected restart, verify zero motion/energy, and
use appropriate PPE. Software STOP alone is not lockout or an emergency stop.

Record date, asset, technician, observations, action, parts and follow-up in a
maintenance log. No exact component replacement interval is known yet.
