# Phase 06 · Connecting rod identity and recovery

20 December 2026 · 2010 US Outback 3.6R Limited · EZ36D · Practice preview

[Resume rod practice](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=inspect&rods=1#engine-crank) · [Pin 4 LH](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p4&rods=1#engine-crank) · [Pin 1 E12 paths](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p1&bearing=tools#engine-crank) · [Pin 2 underside](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p2&bearing=bays&cycle=80#engine-crank) · [Joint checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/rod-fit.json)

The connecting rod tray maps 54 installed meshes to 36 positions. Each pin keeps its rod, matched cap, two shell halves and two bolt seats. Tap the split assembly to change the orange highlight. Tag all six positions on one pin, then match them to their original pin and position. The tray opens the underside, E12 tool study and pin record. Local practice and physical observations stay separate.

## Try a pin

1. Choose **Crank and pistons → Inspect journals** and select a pin. Open **Tray**. The pairs across the top follow the Subaru removal illustrations. The tray lets you choose any set independently.
2. Select **Tag in 3D** or choose one of the six items. Orange identifies the selected component. Tap a bolt, the cap or the beam to change the highlight. The bearing view separates both shell halves around the pin. Tapping a part changes focus only. Confirm with **Tag**.
3. After all six items in that set have tags, choose **Match in 3D**. Select the original pin and position. Picking another cylinder, the wrong shell or the other bolt seat leaves the tag unchanged. Matching records identification. It does not install, tighten or certify any part.
4. To correct a match, select the item and choose **Undo**. To remove a tag, first undo the matches on that pin. Other pins keep their progress. These are exercise rules. Removing or installing parts on the vehicle has different prerequisites.
5. **Underside** and **E12 paths** open the established case studies. **Pin record** focuses the current journal’s cap identity and front mark field. The record also links back to practice. Physical observations remain optional. The tray never populates them.
6. The resume link opens the last edited pin in the same browser. An explicit pin link overrides that selection. **Back up or restore practice** saves the six sets as JSON. Restoring a valid snapshot asks for confirmation before replacing all six sets. Export your current copy before replacing it if you need both.

## What the model represents

Subaru’s [ME-98](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206), [ME-99](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=207) and [ME-100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) identify the front reference, cap numbers and three cylinder pairs. [104-H6 photos 213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the fracture surfaces, bearing halves and underside tool approach. [ME-105](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=213) and [ME-106](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) distinguish piston orientation and reassembly from the removal pairs. A and B are viewer labels for bolt seats.

Each pin maps to one rod assembly with four meshes (big end, beam, eye and bushing), one cap, a rod-side bearing, a cap-side bearing and two bolts. The six recorded positions per pin therefore cover nine unique meshes. The pin itself is the station reference. [The identity model](../rod-practice.mjs) cross-checks both halves against the ordered [journal records](../dist/journals.json) and obtains the path results from [rod-fit.json](../dist/rod-fit.json). The [viewer](../rod-tray.js) reuses the existing split and installed studies. Side-by-side P1 and P4 examples were inspected in visible Blender using copies of the existing meshes.

The cap separation, bolt spacing and shell offsets are inspection poses from [the rod study](phase06-rods.md). The model simplifies a unique fracture to a plane. The actual front marks and hardware need physical evidence. The training images identify the form and pairing of the cap and beam. The recovery file cannot establish whether a physical cap is original.

## Socket limits remain visible

| Model pair | Midpoint angle | Straight approach that hits the case | Straight approach that clears |
| --- | ---: | --- | --- |
| P1 and P4 | 280.4863° | P1 A at LH, P4 B at RH | P1 B, P4 A |
| P2 and P5 | 79.5137° | P2 B at RH, P5 A at LH | P2 A, P5 B |
| P3 and P6 | 160.4863° | P3 A at LH, P6 B at RH | P3 B, P6 A |

These are digital crank angles in the stripped engine. A seated socket and the swept approach are checked separately. The [underside study](phase06-bays.md) uses an assumed socket transition and extension envelope. The integer-angle scan found no common clear pose for all four approaches of any pair. Matching remains a virtual identity exercise even when a tool path is blocked.

## Recovery and checks

Practice uses `ez36.rod-practice.v1` and the shared browser storage adapter. Each entry has a fixed pin, bank and original role-to-mesh mapping. Backups contain these identities, the last edited pin and progress states. An import must have all six sets and all 36 roles, a compatible schema, matching original identities and consistent state. Oversized files above 64 KiB, mixed incomplete and matched records, and unknown fields are rejected. A pre-write comparison catches a changed saved snapshot. Simultaneous updates are not serialized. Blocked writes fall back to memory with an export warning. Unreadable practice data locks changes.

All 1,260 wrong position combinations were rejected. The rod check found zero overlaps above 0.001 mm³ across 216 joint pairs and no moving contacts in 360 crank poses. The installed case comparison confirmed all twelve modeled sockets seat. Six straight approaches still intersect the case in the paired poses. Chrome checks passed at 390, 1024 and 1350 px with reload, offline edits after loading, backup and recovery. Vehicle geometry did not change, so the coupled sweep results carry forward.

- Ran `python -B scripts/check_journals.py` and `python -B scripts/check_rods.py`. All 13 journal stations and 39 shaft and bearing occurrences passed. The rod check included 24 installed case comparisons and 1,632 bottom approach candidates. Neither report changed.
- Ran `npm run build` and `npm test`. [The identity test](../scripts/test-rod-practice.mjs) checked all 54 mesh IDs, wrong pin and role combinations, complete and incomplete sets, reverse transitions and fresh reads after every write. Existing main bearing and journal data remained separate.
- Ran [the rod browser checks](../scripts/test-rod-tray.cjs) with emulated touch at 390 and 1024 px and mouse input at 1350 px. At 390 px the test tapped both bolts, cap and shank and completed all 36 matches. All three layouts exercised the pin record, interruption, offline edits, stale writes, incorrect matches, invalid file rejection, cancellation and JSON recovery. Also ran the engine, main tray and journal regressions.
- The last geometry release ran two 3,640-pose wheel sweeps with minimum modeled gaps of 94.355 and 84.7503 mm. This update changed the viewer and practice state only.

## Open work

Rod practice tests identity only. Confirm actual front marks, cap fracture faces, bolt and shell dimensions, the six blocked approaches and tool access on the real engine. The tray backup covers local practice only. Cross-device synchronization, cold offline launch, real device testing and expert repair review remain open. Keep mount travel and M7 thrust checks on the Phase 16 list.

Next in Phase 06, inspect the six piston and rod assemblies. Compare the current closed rings, pin retainers and crown marks with ME-105 figures ME-02066, ME-02067 and ME-03609 and available photos. Resolve front orientation on both banks, distinguish both oil rails and expander, and rerun the coupled sweeps for geometry changes. Keep real gap measurements separate from illustrated positions.
