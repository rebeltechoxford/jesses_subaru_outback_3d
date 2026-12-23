# Phase 13 | Concealed systems preview | December 22, 2026

Resume in the existing local main checkout. Read agent_handoff.md, PROJECT_STATUS.md and documentation/phase13.md. This checkpoint supersedes the 288-part preview and the old Phase 11 starting note. The remote handoff branch contains this note only. Keep the local working tree and uncommitted work. Do not reset to the remote branch.

## Configuration and scope

February 2010 US Outback 3.6R Limited AWD with navigation and 5EAT. Keep the symmetric hood centered on the cluster, blue trim, black interior, raised display and separate repair library. Continue the entire cabin and firewall, including systems invisible with trim installed. Derive an inventory from the service manual contents, component drawings, wiring connector lists and actual installed occurrences. Track each physical interface, attachment, harness and moving envelope. Record missing evidence in Phase 16. All new shapes are estimated in vehicle millimeters. The preview is unsuitable for service or fabrication dimensions.

## What is installed

- 774 distinct cabin export IDs across nine files, including five console pieces superseded in the installed view. The new 486 comprise Doors13 (362), Tunnel13 (34) and Bridge13 (90). Use Cabin > Hidden systems, Behind dash, Foot controls, Speaker system, Shift and gearbox, Floor installation or the four door studies. Flip and the layer selector expose both sides.
- Doors include carriers and holes, hinges, impact beams, window drive and guides, cables, latch and actuator, boot, connector arrays, speaker motors and branch wiring. Stationary trials. Verify glass runs, clips, actual pin counts, switch options, weather barriers and lift/lock travel.
- The restamped floor and slotted selector replace the rod interference in Park. The approximately 751 mm modeled control run includes core, sheath, boot, retainers and gearbox lever. CS-26/31/48 and CS-01244 item 27 establish component relationships. Verify cable geometry, bracket interfaces, gate, interlock, range switch and every detent before animating.
- EI-18 EI-02692 supports the instrument beam and stays. ET-17 ET-00545 shows the premium amplifier location. Amplifier internals and mounting are illustrative. WI-64/65/251/257-259 and WI-25440 support six paired speaker circuits. R316 B4/10, B9/3, B6/2 and B7/8 serve D12, D2, D23 and D29 respectively. R317 C3/9 and C1/2 serve i158 and i159. Physical runs and colors are estimates. Intermediate connectors are labels, not individually terminated. Verify equipment, power, ground, signal input, rear bass channel and door continuities.
- SP(H6DO)-2 refers to SP(H4SO)-2 and SP-02085 for the 54-59 mm pad stroke. WI-140/241/242 support B315 cavities 1-6 to B135 B22/30/31/21/29/23 in order. Local leads stop at a bulkhead cut. Reconcile with the ECM trace system before representing a full connection.

## Checks and limitations

- npm test passed. scripts/test-cabin-view.cjs passed at 1200x790 and 390x844 in Chrome, including layer changes and steering reset. No physical phone test. Keep the existing private Site and access policy. Only publish tested builds through Codex Sites.
- Run scripts/check_cabin13.py with bridge13, doors13, hidden13, console13, tunnel13 and wheel13 separately. Installed set 7,878. No overlaps above 0.5 cubic mm for bridge, doors, hidden or remaining console parts against closed meshes. Open surfaces excluded from volume checks. scripts/check_door_shell13.py returned zero triangle pairs. scripts/check_hidden13.py returned no hits for 12 wiper drive pieces against 49 parts at 361 positions.
- The accelerator cleared 49 closed neighbors in 60 sampled positions from 0 to 59 mm pad chord travel. Wheel cleared 26 stationary neighbors every 10 degrees, 3 mm cover gap. Three fixed column overlaps persist at the lower cover/jacket, cover/sleeve and roll connector/shaft. Cross-check shaft height and B70.
- Six floor contacts persist at front and heel hems, both automatic cones and both exhaust pressings. Recheck the driver toe contour against the left cone. Its contact grew to 2054 cubic mm. Resolve using measured geometry. No global clearance or photorealism signoff.

## Next work for Claude

1. Write a coverage matrix by manual family with installed IDs, absent items, evidence level, attachment points, circuit endpoints and actual next test. Start the first missing interface in the same session. Prioritize lower bulkhead, pedal bracket and shaft seal registration against the installed booster, HVAC, floor and column. Keep the visible Blender workflow. Preserve older checkpoints.
2. Include air intake, drains, insulation, heater pipes, refrigerant expansion valve, blend doors and servos, floor and defrost branches, navigation and antenna feeders, junctions, body module, grounds, switch illumination, lighting, security, mirrors, key and immobilizer. Trace feed, control, load and return. Distinguish factory schematics from measured routes.
3. Inventory seats, rails, motors, heaters, occupant detection, restraints, pillar trims, roof, curtain bags, drains, headliner, rear console, sills, rear bench and folding catches, fuel door release, cargo, tailgate, washer, rear defrost, spare and tools. Verify option applicability. Include fasteners, membranes, seals and service access. Use reference photos and licensed scale assets. Keep earlier Phase 03, 05, 06 and 11 issues open.
4. Preserve private source material locally. Commit only owned changes. Update evidence, motion tests and the handoff after each coherent milestone. Leave future publishing for Codex. Do not change audience, purchase credits or restart scheduled Codex work.
