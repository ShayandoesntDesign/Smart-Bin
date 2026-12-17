# Electrical design — provisional interface
**Not an approved schematic. Do not wire from this table alone.** Exact board, sensor models, driver and actuator are unknown.

| Function | Draft GPIO | Interface | Electrical status |
|---|---:|---|---|
| STEP | 26 | Step/dir driver input | Verify 3.3 V compatibility |
| DIR | 27 | Step/dir driver input | Verify |
| Driver enable | 25 | Digital output, active-low assumption | Verify driver datasheet |
| E-stop monitor | 33 | Conditioned input from NC safety loop | External conditioning/isolation required |
| Waste present | 32 | Digital input | Sensor output unknown |
| Position 1–4 | 13,14,18,19 | Digital inputs, active-low assumption | Sensor model unknown |
| Full 1–4 | 21,22,23,4 | Digital inputs, active-low assumption | Sensor model unknown; GPIO4 boot constraints to check |
| Status LED | 2 | Digital output | Board-dependent |

Logic supply must suit the exact ESP32 board. Actuator supply must be sized from measured running/start/stall current and driver requirements. Never power motors from ESP32 GPIO or 3.3 V. Sensor outputs may need level shifting or isolation.

E-stop: use a normally-closed latching device in a hardwired actuator-energy interruption chain, such as a correctly rated safety relay/contactor or verified STO input. ESP32 input is status monitoring only. A qualified engineer must verify ratings, reset behaviour and applicable safety requirements.

No motor, driver, PSU, fuse, wire gauge, connector, sensor part number or voltage/current rating is selected; a compatible final BOM cannot yet be issued.
