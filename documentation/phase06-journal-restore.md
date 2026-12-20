# Phase 06 · Transfer a crankshaft inspection

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Pin 4 record](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p4&sheet=1#engine-crank) · [Main 7 record](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=m7&sheet=1#engine-crank) · [Resume inspection](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=inspect&resume=1#engine-crank)

## Move a record between browsers

1. On the source device, open **Crank and pistons → Inspect journals → Record**. Choose **Export JSON**. One file covers all seven main journals, all six crankpins and three shared observations.
2. Transfer the file privately. On the destination, open **Record** at any station. Export a copy of the current draft first if you want an undo point.
3. Choose **Import JSON**. Check the engine and session before applying the readings. The file contains model part identities and lacks a vehicle identifier or a session signature.
4. For each conflict choose **Local** or **File**. The form shows the station, field, units and both values. New readings start selected. Uncheck individual additions to omit them. Use **Cancel** to leave the draft unchanged.
5. Select **Apply** to save the selected values as one local draft. The count refers to the whole file. The number beside the open journal counts that station and shared fields only.

| Content in the file | Action |
| --- | --- |
| Blank | Keep the local reading or leave the field unknown |
| Explicit zero where supported | Treat as a measured value |
| Same value, including decimal comma in the local draft | Keep the local entry |
| Different known value | Require a choice |
| Different units, incomplete identity map or invalid value | Reject the entire import |

The transfer covers observations only. Use the [main bearing](phase06-tray.md) and [rod](phase06-rod-tray.md) tray files for practice progress. [Resume](phase06-recovery.md) keeps view positions locally. No inspection result selects a bearing grade or authorizes a repair.

## Interruption and conflict handling

When another tab saves during review, the stale tab stops before applying the selected readings. Export any local draft you need, use **Load saved copy** and review the file again. Browser storage can fail or be cleared. If the footer shows **Memory only**, export before leaving. The stored value comparison protects against a previously completed write. Simultaneous writes can still race.

Unreadable local storage pauses editing and import. Keep the original file. The current version accepts exported JSON up to 128 KiB. It requires the field labels and identities of the current 131-field export. Object key order may vary. The order of each bearing pair and its sides matters. The earlier 113-field export at Git revision 0e6f2ca lacks the rod and bolt identity map. A missing map is rejected even though both files use the v1 schema name.

## Evidence

The original [Subaru journal inspection illustrations](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=222) and [technician photos 219–221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) remain the mechanical references. File validation uses dist/journals.json, rod-practice.mjs and the installed EZ36 internals. No new dimensions, service limits or bearing selections were introduced.

Verified all 131 fields against the current journal schema and 63 distinct part IDs against the installed engine export. Rejected 91 invalid files in automated tests. Chrome checked fresh-profile transfers, partial selection, cancel, loaded-page offline import, reload, export and a competing edit at 390, 1024 and 1350 px. Build, milestone tests and the Site checkout regression suite passed. The installed geometry and motion are unchanged. Existing sweep results were rechecked without regenerating the coupled sweeps.

- The installed model check covers 13 shaft surfaces, 26 bearing halves and 24 rod, cap and bolt identities. The visible Blender session remained on the 179-mesh rod study.
- Run `npm run build` and `npm test`. The [file tests](../scripts/test-journal-file.mjs) fill every field, export, review and compare a complete round trip. Failure cases include swapped halves, side order, replaced hardware, invalid labels, unsupported versions, duplicate keys, excessive precision and invalid condition codes.
- Run `node scripts/test-journal-restore.cjs` with Chrome and the project Playwright environment. The test uses generated readings in disposable profiles, checks an actual download and file selection, applies a partial transfer, reimports after disconnecting, reconnects and compares the exported document. It checks a long review in landscape, an edit in a second tab and unchanged practice storage. The narrow and tablet widths use emulated touch.
- The [journal](../scripts/test-journals.cjs) and [recovery](../scripts/test-recovery.cjs) regression tests cover navigation, the two trays, damaged local data, record export and installation positions. No user readings or private files are test fixtures.

## Remaining work

Only the 131-field EZ36 v1 export with matching hardware is supported. The original 113-field prototype omitted rod hardware and cannot establish that match. Files carry model identities only. Confirm the engine and session yourself. Automatic synchronization, offline launch and physical iPhone, iPad and Quest 2 tests remain open. Phase 16 retains tool access, real seal geometry, M7 thrust identification, measured clearances and expert review. Keep the Phase 03 watchlist open.

Next in Phase 06, study independent crankshaft placement into the LH bearing shells and the subsequent RH case approach. Trace the factory assembly drawings and photos separately from removal, check shell identity, support assumptions, bearing and web clearances and the rear seal sequence. Keep service sign-off disabled. Carry unmeasured fit and handling questions into Phase 16.
