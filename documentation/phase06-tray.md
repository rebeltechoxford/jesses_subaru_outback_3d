# Phase 06 · Main bearing tray and inspection recovery

20 December 2026 · 2010 US Outback 3.6R Limited · EZ36D · Practice preview

[Resume the tray](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&tray=1#engine-crank) · [M7 RH practice](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&tray=1&main=7&bank=RH#engine-crank) · [M1 LH practice](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&tray=1&main=1&bank=LH#engine-crank) · [Journal inspection](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=m7&bearing=pair#engine-crank)

The new Main bearing tray keeps all 14 halves tied to their original bank, saddle and journal. Take a shell out, use Review in 3D, mark the features you viewed and return it to its own seat. Flip the M7 view to compare both flange faces. Journal record opens the matching bank’s thickness field. The practice checklist and physical observations are separate.

## A walk through M7

1. Open **Crank and pistons → Main shells → Tray**. The front of the engine is on the left of the diagram. Each column has both halves of one main bearing. Choose **M7 · RH** on the bottom right.
2. Select **Take out**. The position changes to **Out**. **Show position** uses the existing stripped-bank view at the 180° end of the modeled roll. Reopen the tray to continue. The ordinary roll slider is free inspection and never changes the record.
3. Choose **Review in 3D**. Look around each part before choosing **Viewed**. Lining and groove use isolated views. The lip and port views show their seat relationships while the practice state remains Out. On M7, **Flip** switches between the front and rear thrust faces. Choosing another shell or detail exits the guided views without marking the current feature.
4. The last mark returns to the tray. **Return to M7 · RH** is available only when all five features have been marked. The control always uses that same shell, saddle and bank. **Reopen** lets you revise the marks. Clear all marks to undo taking out a shell. You can also toggle individual marks in the tray.
5. **Journal record** opens the observation sheet at the matching main and focuses the RH thickness field. The two tray buttons at each main link to the original halves. Keep physical measurements unknown until observed. No practice state can fill in a physical measurement or approve a bearing.
6. Open **Back up or restore practice → Save JSON** for a portable snapshot. Choose a compatible file and confirm **Replace practice** to restore the full tray, or cancel to keep the current copy. Save the current copy first if you need both. Use the journal’s separate export for physical observations.

## Identity and evidence

The [2010 US H6 manual, ME-101 step 31](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) calls for preserving the original bearing combinations. [ME-03958, items 15–17](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123) distinguishes grooved, plain and flanged sets. [Subaru 104-H6 photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) shows the split case. The practice checks and tray states are viewer choices. The drawing and [ME-115](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=223) still disagree about thrust placement.

| Model stations | Drawing item | Features to review per half | Total marks |
| --- | --- | --- | ---: |
| M1, M3, M5 | 15 | Lining, lip, oil openings and groove | 24 |
| M2, M4, M6 | 16 | Lining, lip and oil openings | 18 |
| M7 | 17 | Lining, lip, oil openings, groove and thrust faces | 10 |

The [practice model](../shell-practice.mjs) compares all 14 IDs to the ordered LH and RH entries in [journals.json](../dist/journals.json) and the installed positions in [main-shells.json](../dist/main-shells.json). Each M7 half belongs to the insert on its own bank. Other seats belong to the corresponding case casting. The [3D guide](../main-shells.js) reuses the same meshes and [validated inspection poses](phase06-shells.md). No new assembly or tool movement is implied.

## Recovery and boundaries

The [tray](../shell-tray.js) saves a complete practice snapshot under `ez36.main-shell-practice.v1` after each committed action. The resume link uses the last edited half. Links with explicit station and bank open that location instead. Navigation alone leaves the saved focus unchanged. The existing journal has a separate key and 131 optional fields.

A backup contains the schema, focus, shell IDs, corresponding journals and seats, status and viewed features. Import checks the entire set before prompting. It rejects missing positions, mismatched seats, unsupported features, duplicate marks and impossible combinations such as an incomplete returned half. The size limit is 64 KiB. Selecting a different position cancels an outstanding import. The file goes through the browser’s local file reader.

Unreadable stored data locks practice editing. A failed storage read or write uses memory and displays an export warning. A pre-write comparison detects a changed snapshot from another tab. Save the in-memory copy before loading newer data. This comparison cannot serialize simultaneous writes and provides no network synchronization.

## Checks

Verified 13 stations and 39 installed shaft and shell IDs. The unchanged main bearing geometry cleared 5,054 sampled roll positions again. All 52 practice checks passed, including reverse transitions, recovery and invalid data tests. Chrome tests at 390, 1024 and 1350 px covered guided views, offline edits after loading, reload, file restore and stale writes. The vehicle geometry did not change. Coupled sweep results carry forward from the shell release.

- Reran `python -B scripts/check_journals.py` and `python -B scripts/check_main_shells.py`. Neither generated report changed. Reviewed the visible Blender examples of all three shell types. No mesh, PBR map or vehicle transform changed.
- Ran `npm run build` and `npm test`. The [state tests](../scripts/test-shell-practice.mjs) exercise each transition, reopen, missing checks, swapped banks, invalid files, blocked storage, stale changes and preservation of the other 13 positions.
- Ran [the browser test](../scripts/test-shell-tray.cjs) with touch emulation at 390 and 1024 px and mouse input at 1350 px. Covered all 14 returns on the narrow layout and both M7 viewing directions, interrupted review, journal focus, JSON round trip, bad seat rejection and cancelled replacement on all three layouts. The tests use disposable browser contexts and synthetic readings. Also reran the main shell, journal, lift and case seam tests.
- The earlier coupled sweeps covered 3,640 poses each. Their wheel separation minima were 94.355 and 84.7503 mm. Mount travel limits and six blocked straight rod socket approaches remain on the watchlist.

## Open work

Practice saves locally in one browser. The JSON backup covers the tray only. Automatic cross-device sync, a cold offline launch, device testing and expert repair sign-off remain open. Verify the thrust location, lip geometry, pressure feeds and real bearing markings on a loose set and the actual case. A returned model shell establishes no fit, torque or service approval.

Next in Phase 06, extend original-position tracking to the six connecting rods, their cap and rod bearing halves, matched caps and twelve bolt seats. Use the existing pin records and underside study, keep blocked tool paths explicit and test interruption and recovery. Leave the real mount limits and rod access measurements on the Phase 16 list.
