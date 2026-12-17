# Physical bench test plan — not performed
Gate 0: verify board, datasheets, pin map, E-stop ratings, fusing, guards.
Gate 1: logic-only USB power; READY/STATUS; invalid command; emulate four position and full-bin inputs.
Gate 2: actuator disconnected; open NC E-stop loop; prove driver energy path drops independently of firmware; test broken wire/reset.
Gate 3: with reviewed driver and current-limited supply, verify enable/direction/step timing with instrumentation.
Gate 4: guarded unloaded mechanism; home, four positions, repeatability, timeout, stop; verify no auto-restart.
Gate 5: gradually apply measured representative loads; test jams, sensor disconnection, full-bin, communication loss, thermal rise. Record current, temperature, cycle time and failures.
Do not proceed if a gate fails.
