# Smart Bin representative FMEA

This is a prioritized engineering assessment, not measured field data. Severity (S),
occurrence (O), and detectability (D) use 1–10: 10 is most severe, most likely, or
hardest to detect. RPN = S × O × D only where an assessment is useful; scores are
provisional and must be replaced with test evidence.

| ID | Failure mode / effect | Cause | Existing controls | Detection | S/O/D/RPN | Action | Evidence |
|---|---|---|---|---|---|---|---|
| FMEA-01 | Uncontrolled actuator movement / injury | No independent e-stop | Software STOP only | Not sufficient | 10/unknown/10 — not scored | Independent energy-interrupt safety circuit and guard | PROPOSED / OPEN DESIGN |
| FMEA-02 | Unsafe position after power loss | Brownout during travel | Simulation can fault/timeout | Physical position unknown | 10/unknown/10 — not scored | Define safe mechanical/electrical state and re-home | PROPOSED / OPEN DESIGN |
| FMEA-03 | Wrong compartment / contamination | AI confusion or mapping error | Confidence gate and mapping rejection in simulation | Logs and review | 8/unknown/5 — provisional | Real dataset, per-class evaluation, mapping validation | Simulation control confirmed; accuracy open |
| FMEA-04 | Duplicate actuation | Retry after uncertain response | Request IDs/no auto-retry in simulation | Duplicate response | 9/unknown/4 — provisional | Real reconnect protocol test | CONFIRMED IN SIMULATION |
| FMEA-05 | Data loss or split-brain state | Serverless SQLite/in-memory state | None for Vercel | Deployment test | 9/unknown/9 — not scored | Persistent backend/external DB decision | PROPOSED / OPEN DESIGN |
| FMEA-06 | Cross-tenant disclosure | Missing location filter | JWT authorization test | API isolation tests | 9/unknown/4 — provisional | Endpoint-by-endpoint authorization tests | CONFIRMED IN SIMULATION |
| FMEA-07 | Overflow from false sensor state | Fouling/calibration drift | No physical sensor selected | Physical inspection needed | 8/unknown/8 — not scored | Sensor selection and calibration validation | PROPOSED / OPEN DESIGN |
| FMEA-08 | Fire/electrical damage | Incorrect supply/wiring | Safety documentation only | Physical electrical test | 10/unknown/10 — not scored | Verified ratings, fusing, enclosure and e-stop review | PROPOSED / OPEN DESIGN |

No RPN is presented as a measured reliability result. Critical physical risks require
engineering review regardless of a numerical score.
