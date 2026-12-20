# Phase 06 · Front mount roll and first contact (previous geometry)

[The rebuilt joint](../documentation/phase06-joint.md) supersedes these shell and sleeve dimensions and the original crank roll limits.

Engineering preview for the February 2010 US Outback 3.6R Limited. The moving and stationary meshes intersect in both hypothetical roll studies. The location of first contact changes with the axis. These are model results from an unloaded rigid rotation. They cannot establish actual travel limits or diagnose the car.

## Read the results

Angles follow the right-hand rule toward the rear of the car. Coordinates are vehicle millimeters with X left, Y aft and Z up. The gap column refers to the named pair in the neutral pose. It can be larger than the nearest gap anywhere in that system.

| Axis and direction | First sampled pair after refinement | Neutral gap | Contact bracket in degrees |
| --- | --- | ---: | --- |
| Crank, negative | Isolator shell and LH clevis ear | 5.50 mm | −1.5425 to −1.5426 |
| Crank, positive | Isolator shell and RH clevis ear | 5.50 mm | +1.5425 to +1.5426 |
| Front pin to rear support, negative | RH intake runner 0 and FL brake pipe | 8.16 mm | −2.9038 to −2.9039 |
| Front pin to rear support, positive | LH ignition coil 2 and LH motor bridge | 9.09 mm | +1.4509 to +1.4510 |

The first number in each bracket is the last refined clear pose. The second is the next sampled crossing. Four decimals indicate numerical resolution alone. The point in the viewer represents the midpoint of the closest surface points just before the crossing. The neutral-to-extreme samples follow each named pair, even if other parts are closer at some intermediate angles.

- **Crank axis.** Rotation about Y through (0, −267, 590) displaces the outer shell center relative to the stationary transverse pin. Its displacement is 4.846 mm at first contact. Tilting the shell also shifts its lower rim toward the ear. At ±3° the corresponding closed solids share about 732 mm³. These are real overlaps of the modeled hard parts.
- **Front pin to rear support.** The second axis runs from (0, −621, 410) to (0, 750, 385.3988). It holds the pin midpoint fixed and swings the upper engine farther laterally. At −3° RH runners 0 and 1 overlap the same FL pipe by approximately 0.637 and 0.040 mm³ respectively. At +3° the LH coil and its fastener cross the bridge and longeron, with an additional coil crossing at the bridge end. Those structural elements are open sheets, so there is no reliable shared volume for those five pairs.

## What the references support

[Subaru ME(H6DO)-44 and -45, ME-04441 to ME-04443](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=152) show a separate bracket on the cradle, a transverse bolt and an engine-side support. The [41032AJ010 front bracket photo](https://www.subarupartsdeal.com/parts/subaru-bracket-complete-engine-mount-front~41032aj010.html) and [opposite view of the two ears](https://e-subaru.pl/pl/poduszki-mocowania-silnika/3202-41032aj010-subaru-wspornik-mocowanie-lapa-poduszki-silnika-36-h6-legacy-outback-bracket-complete-engine-mount-front.html) support the two-ear arrangement. The [41022AJ01A photo](https://www.subarupartsdeal.com/parts/subaru-cushion-rubber-center~41022aj01a.html) shows the central sleeve, rubber and outer body. The [2010 mounting catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/engine_mounting.html) identifies other supports that also influence the actual roll axis.

The photos do not determine the ear spacing, bushing stiffness, static deflection, loaded roll axis or displacement. The [earlier mount registration](../documentation/phase05-handoff.md) also retains an unresolved 15.14 mm difference at the LH diagonal. Keep the dimensions provisional. Moving the engine to eliminate one conflict can bring the opposite bank or a brake line closer.

Prioritize the installed ear separation, shell width and pin-to-crank height. Record the RH runner-to-pipe and LH coil-to-bridge gaps at rest. A measured loaded transform referenced to the body would allow testing both translation and rotation together. Keep the Phase 03 watchlist and Phase 16 verification items open.

## Scope and reproduction

After packaging current assets, run `scripts/engine_motion.py`, `scripts/engine_mounts.py` and `scripts/check_mount_limits.py` in order with the project Python environment. The [contact data](../dist/mount-limits.json) include the signed axis, moving and stationary IDs, sampled gaps, all encountered pairs and extreme-pose shared volumes. An absent volume indicates an open-sheet crossing.

The refinement checks the same groups as the existing mount survey. The rigid arm and shell move against the fixed bracket, body and fixed ABS parts. The engine moves against the bracket, non-running structure and fixed ABS parts. The rigid front exhaust moves against the bracket. The inner sleeve and pin stay fixed. The compliant rubber is excluded from rigid collision tests. This study uses neutral suspension and the mount survey asset set. It does not replace the separate coupled wheel sweep or cover every additional system in the viewer.

Each of the four directions uses 31 samples at 0.1° spacing, including neutral. Integer positions must match the original contact lists. The first clear-to-contact interval is bisected to 0.0001°. A brief contact entirely between sampled positions can be missed. Zero gap reports a triangle crossing. Neither the clearance calculation nor the solid volume check estimates a physical contact force.
