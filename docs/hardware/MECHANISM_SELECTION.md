# Mechanism trade study
**Provisional first prototype candidate: single-axis indexed rotary chute/diverter.** One axis can address four repeatable outlets and uses four position confirmations. This is a candidate for bench prototyping, not a frozen mechanical design.

| Mechanism | Strengths | Risks |
|---|---|---|
| Rotating chute | One controlled axis; simple indexing concept | Waste snagging/bridging, cleanability, alignment, cable routing |
| Rotating diverter | Compact routing junction | Sensitive geometry; bridging and sealing |
| Servo gate | Simple control for light gates | Torque/duty/backlash/stall limits; four-way routing may require extra linkage |
| Tilting tray | Gravity-assisted, potentially simple | Spillage, variable centre of mass, return repeatability |
| Robotic picker | Flexible | Too complex/costly for v1 |

Before motor selection, measure: waste mass and envelope; chute dimensions and pivot radius; angular travel; friction; centre of mass; cycle time/duty; jam load; position tolerance; environmental exposure; and maintenance access.

Then calculate required torque/force, safety margin, motor torque-speed operating point, driver current/thermal limits, PSU transient capacity, wiring ampacity, travel profile and structural/bearing loads. No dimensions, torque, payload or motor rating are invented here.
