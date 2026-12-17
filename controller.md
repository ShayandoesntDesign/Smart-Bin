# KailaBD logical interface contract

Counts are logical channels, not GPIO counts. Start with one selector and one logical release function; the mechanism may implement release without a separate actuator.

| Direction | Signal | Count | Required behavior |
|---|---|---:|---|
| In | Selector position | 1 decoded value | 1–4 aligned, 0 between, invalid on contradictory feedback; physical encoding open |
| In | Reference | As needed | Establish known position at startup or after interrupted motion; may share position sensing |
| In | Travel limits | As needed | Independent overtravel protection for bounded travel |
| In | Item present | 1 | Held item before release, clears after it leaves |
| In | Full status | 4 | Available, full or invalid per compartment |
| In | Exit event | 4 | Fresh passage events; detect unexpected destination |
| In | Stop / guard feedback | 1 each | Report protective stop; actual protective path independent of firmware |
| In | Driver fault | Per drive | Stop on fault; monitor driver readiness if available |
| In | Gate feedback, motion/current feedback | As needed | Verify gate closure if powered; detect stalled motion or overload |
| In | Reset request | 1 logical | Deliberate recovery after inspection; no automatic restart |
| Out | Move / stop | 1 logical | Destination request to motion layer, zero means stop |
| Out | Release | 1 logical | One request after stable alignment; actuator layer owns timing and safe return |
| Out | Normal drive permit | Per drive | Default disabled; separate from hardware protective stop |
| Both | USB serial | 1 link | Job, heartbeat, status, acknowledgement and result |

Sensor adapter: normalize and debounce inputs, latch fresh exit edges per cycle, report invalid or stale signals. Physical diagnostics depend on chosen sensors; a plausible stuck reading is not always detectable. Actuator adapter: translate requests into driver-specific signals, enforce safe startup, bounded movement and release timing. Neither adapter is wired or implemented here.

## State flow

```text
IDLE --> VALIDATION --> MOVING --> POSITION_VERIFICATION
             |                       ^        |
             +--- already aligned --+        v
                                           RELEASE
                                              |
                                              v
                                    DELIVERY_VERIFICATION
                                              |
                                       success -> IDLE
VALIDATION or pre-release: full -> IDLE; no item at validation -> IDLE
Any state: interlock or critical feedback fault -> FAULT
Active job: link loss, jam timeout, alignment loss or bad delivery -> FAULT
FAULT -> deliberate recovery and reference check -> IDLE (future implementation)
```

## Laptop protocol proposal

Windows opens the COM port at 115200, 8 data bits, no parity, one stop bit. Send newline-delimited commands: `PING`, `STATUS`, and `SORT 1042 3`. `ACK 1042` acknowledges acceptance; `RESULT 1042 OK` confirms verified delivery. Send heartbeats during jobs; a disconnected host cannot receive results, so query status and last result on reconnect. Use a session identifier and increasing job IDs to detect retries; never automatically replay across a reset. A failure after release may leave delivery uncertain. Production reset/recovery and the live command parser are not implemented. The prototype serial console accepts only `RUN` and `TEST <scenario>`.

## Motor-free acceptance test

Press Simulate and inspect serial output. The suite starts automatically. `RUN` repeats it; `TEST JAM` runs one case. Valid destinations 1–4 must pass. INVALID must reject; FULL must decline before release; SENSOR, JAM, LINK, STOP and ALIGN must fault without release; NO_EXIT and WRONG must fault after release. Each case checks final state and virtual outputs off. Timing (500 ms link timeout, 1200 ms motion, 100 ms stable position and 800 ms delivery) is a virtual test fixture, not product tuning. Restart simulation to clear a manually observed fault; each scripted case uses a fresh controller. Test suite does not validate electrical faults, actual motor stopping or physical passage sensing.

## Live protocol (supersedes the proposed protocol and old console commands above)

ASCII at 115200 baud, 8 data bits, no parity, one stop bit. Send LF or CRLF.
Frames longer than 95 bytes before LF, invalid bytes, unknown commands and invalid
numeric syntax are rejected. A corrupt or incomplete frame never authorizes motion.

| Command | Response / effect |
|---|---|
| `STATUS` | `STATUS <token> <state> stopped=… armed=… heartbeat=… last=… result=…` |
| `RESET <token>` | Explicitly clear the virtual fault/stop and reset the virtual plant while not busy. `RESET_OK <new-token>` arms a fresh session; send PING before SORT. |
| `PING <token>` | `PONG`. Send every 100 ms; timeout is 500 ms. A late ping does not re-arm. |
| `SORT <token> <id> <destination>` | `ACK <id>` only on acceptance, then a separate terminal result. Destination must be 1–4. |
| `STOP` | Latches software stop and turns off virtual outputs. Replies `STOPPED`; an active job also gets its terminal result. Not a physical emergency stop. |
| `RUN` | Run both firmware suites when not busy. Inspect `PASS`/`FAIL`; `TESTS_END` only marks the end. |

`RESULT <id> <OK\|REJECT\|FAULT\|UNCERTAIN> <reason>`: OK requires destination passage verification; REJECT means the request or its validation failed; FAULT means the accepted job failed before release; UNCERTAIN means release was requested but delivery cannot be trusted. ID 0 denotes an error without a usable job ID. State-name lines are diagnostic. A rejected duplicate does not replace or cancel the original job's result.

Use strictly increasing unsigned IDs 1–4294967295 within a token; the unique job key is `(token, id)`. The controller remembers the highest accepted ID in that session, not a result history. Boot and explicit reset generate fresh random tokens; the board starts disarmed after boot. Heartbeat expiry disarms the session and faults an active job. USB serial does not provide a reliable disconnect signal: interruptions shorter than the heartbeat timeout may be invisible. On reconnect, start with STATUS, never resend SORT automatically, and reconcile an outstanding job as unknown if its terminal result was lost. No persistent delivery journal exists, so a restart cannot report an interrupted job's previous result. A new session and new job must be a deliberate decision. The token separates sessions; it is not authentication.

Windows: `py -m pip install pyserial`, close other serial monitors, then use
`py kailabd_client.py COM5` for status, `--sort 3` for one explicit virtual sort,
`--suite` for firmware tests, `--drop` to withhold heartbeats, or `--stop` to latch stop.
Replace COM5 with your board's port. Opening a port may reset some ESP32 boards.
The test client never retries a SORT. In Schematik Simulate, send `RUN` to see the
logic tests and protocol tests, including synthetic restart and post-release loss.
Actual Windows USB timing and a hardware power-cycle are separate tests.
