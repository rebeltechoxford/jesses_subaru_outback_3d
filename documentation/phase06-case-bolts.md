# Phase 06 · Block fastener evidence and access audit

**20 December 2026 · Historical pre-cut inventory**

See the [revised casting, fitted hardware and new clearance measurements](phase06-case-joint.md). The baseline below predates the correction.

Mapped fourteen transverse case bolts, twelve sealing washers, two rear plain washers and five upper positions. Checked all 56 numbered callouts across four Subaru drawings. The current eight vertical top fasteners are placeholders. All fourteen RH recesses stop behind 6 mm of casting and 10 mm of deck in both exports.

[Position map and measurements](phase06-case-bolts.csv) · [Audit script](../scripts/audit_case_bolts.py) · [Published underside geometry](phase06-bays.md)

## Physical identity

[Subaru ME-03429 and ME-03433](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) show the RH deck facing up and five arrows along the upper joint. [ME-03430](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) and [ME-03432](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) show different number sets for the same fourteen locations. [104-H6 photos 219–220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) and [photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) show the retained shaft and the exposed webs. The training text distinguishes the two rearmost washers. [Subaru ME-04340](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62) identifies the rear journal reinforcement.

The [2010 Outback parts catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/cylinder_block.html) shows the six-cylinder block on sheets 1 and 4. Callout 10941 maps to 10941AA020, quantity fourteen. The twelve 11034AA010 sealing washers correspond to M1–M6. Sheet 1 pairs the rear bolt with D01012, listed as 803010120, 10.5 × 18 × 2 mm. Its assignment to both M7 positions follows the training exception. Do not assign the plain washer dimensions to the other twelve.

Sheet 4 points to A70862 at the top. The mixed-engine listing shows six units, while the [superseding 808208960 listing](https://www.subarupartsdeal.com/parts/subaru-bolt-8x65x20~808208960.html) describes M8 × 65 × 20 and five units. Use the five arrow positions in ME-03433 on [both occurrences](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212). Treat this part assignment as provisional until the specific application and upper lengths are confirmed.

## Model dependencies

This is a map of viewer prerequisites. It omits service instructions, torque values and tool procedures.

- [ME-96–97](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=204) put the block study after engine removal, front pulley, cover and chain drive, both sprocket groups, camshafts and heads. The drive plate, crank position sensor and sensor plate are separate dependencies. Lower pan, oil cooler interface, pump, level switch, thermostat and pump cover precede underside access.
- [ME-98–100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206) account for the ten seals and six rod, piston and cap identities in three pairs. Track front orientation and cap assignment. The [socket study](phase06-bays.md) still leaves half the straight paths obstructed.
- The upper group and the fourteen cross bolts need different IDs. The RH case separates while the LH half retains the crank. The rear seal, shaft and indexed bearing halves are separate states. Keep the shaft constrained until its support is modeled.
- The reverse animation alone cannot represent reassembly. The [split face drawing](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) reverses the front arrow, and the [repeated numbered views](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=211) refer to the same fasteners at different stages. The rear seal appears after the upper group in the assembly drawings.

## What the exports contain

The CSV keys follow the front-to-rear journal numbers. High and low refer to crank-local Z. The ME columns are drawing labels. Both RH views put the front on the right. The seal-face view puts it on the left. This is why the script reverses the former when reading across the page.

1. Ran `python scripts/audit_case_bolts.py --manual <2010-US-H6-PDF>` from the repository after the passage build. The manual argument is optional for the geometric test. The source check compared the text positions of 56 labels and the vector centers of 28 holes plus five upper locations. No source PDF or vehicle record is bundled.
2. Probed from X −205 mm toward the RH split face at all fourteen existing sites. For every site, 10 mm of deck and 6 mm of casting obstructed the axis. The inner 5 mm radius probe from X −104 to −0.01 was unobstructed. The inspection and installed exports agreed. The recesses are empty and blind on the tool side.
3. The two drawings were independently scaled using the existing six-pitch 295.2 mm span. Half the vertical separation gives about 60–61 mm for M1–M6 and only 49.1–49.5 mm for M7. Absolute model Z is currently 59 mm throughout. The paired views agree on the smaller rear spacing. Their illustration scale cannot certify the dimensions.
4. Tested the average of the two inferred heights using the existing 8.4 mm radius over X magnitudes 105–186 mm. Both rear RH trials clear the liner. The same recess on the LH side intersects the liner by about 1,339 mm³ per opening and reaches the coolant core. This is a rejected trial. The current lower rear RH extension at Z −59 also lies only 1.38 mm from the modeled return. Core gaps are to reconstructed voids.
5. The existing vertical placeholders comprise eight bosses, eight seats and eight heads at X ±30 mm. The working upper joint estimates in Y/Z mm from the drawing are (−178.7,121.1), (−74.2,108.4), (23.6,108.4), (121.7,113.3) and (166.4,173.0). The rearmost location is high above the current roof. Check the raised support, bellhousing and adjacent hardware before choosing the boss shape.

## Next geometry pass

Next, rebuild the uncut case with separate RH access and LH thread geometry, including the tighter rear pair. Restore surrounding metal before replacing the old bores. Check the feed, rear drain, liner and water jacket first. Replace the eight top placeholders only after locating the five upper axes and rear ear. Keep Phase 07 closed.

The drawings place the rear pair closer to the crank axis. Simply mirroring the head recess at that height would cut through the LH liner and coolant. Verify bolt length, engagement, recess depth, washer dimensions, rear insert and upper boss locations. The audit changes no viewer geometry. Keep all unknowns on the [Phase 16 list](phase16.md). Repeat the case and passage, moving crank, seal, material, coupled and viewer tests after changing the solids.
