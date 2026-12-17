# Safety gates
1. Keep actuator disconnected during logic tests.
2. E-stop must be a hardwired NC actuator-energy interruption independent of firmware.
3. Verify disabled state on open E-stop loop, MCU crash/reset and USB loss.
4. Guard pinch/shear/crush zones; provide safe jam-clearing access.
5. Select fuse, wire and connectors only after current calculations.
6. Design sensor/wire-break faults to fail safe where practical.
7. No automatic restart after power restoration or E-stop reset.
8. Use current-limited supply and no waste for first actuator tests.
9. Separate liquid paths from electronics.
10. This prototype is not a machinery safety certification.
