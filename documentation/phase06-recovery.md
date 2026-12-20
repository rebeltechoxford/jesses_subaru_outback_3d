# Phase 06 · Interrupted crankshaft inspection

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Resume inspection](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=inspect&resume=1#engine-crank) · [Main shells](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&tray=1#engine-crank) · [Rod tray](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=inspect&rods=1#engine-crank) · [Pin 4 record](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p4&sheet=1#engine-crank) · [Cylinder 4 bolt B](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&cylinder=4&scope=boltB&sample=613#engine-crank)

## Try it

Resume opens the last main shell and bank, rod pin, journal station or piston installation sample in a new tab. A first visit offers starting positions. Practice tags, journal readings and view positions stay separate. A journal edit now checks for changes saved by another tab and protects unreadable data. Export a conflicting draft before choosing Load saved copy.

Open **Crank and pistons** and use **Resume** from **Inspect journals**, **Main shells** or **Piston install**. Open a saved entry and leave the menu open in the first tab. The menu updates when a second tab changes position. Direct links to a particular pin or shell still select that location.

| View | Reopens at | Stored separately |
| --- | --- | --- |
| Main shell tray | Main number and LH or RH half | Removal state and inspected features |
| Rod tray | Original pin | Matched rod, cap, bearings and two bolt tags |
| Inspection record | Main journal or crankpin | Observations across all stations |
| Installation | Cylinder, view and sample, paused | No practice credit or service sign-off |

The camera reframes the position. It does not retain a manual orbit, an unfinished gesture or a choice waiting for confirmation. Moving a slider saves its position. Playback checkpoints at roughly 750 ms intervals and flushes on pause, hiding the page or leaving. A process crash may lose the last fraction of playback. Saved links contain view coordinates only.

## Record protection

The journal retains its existing browser storage key and string draft format. The reader checks station fields and recognized condition labels. Invalid decimal drafts remain editable and block export until corrected. A missing reading exports as null. A typed zero remains numeric zero. An unreadable record stays untouched and editing pauses. If storage fails, a valid in-memory draft can still be exported before closing.

When another tab has already saved a different record, a subsequent edit in an older tab stays in that tab. Export the draft before reloading the saved copy. Loading requires confirmation when there are conflicting edits. This checks the stored value before a write. It cannot arbitrate simultaneous writes atomically. Site data clearing can erase the saved positions and all browser-only data.

## Evidence

The combined Chrome test resumed all four views at 390, 1024 and 1350 px. It recovered M7 RH, pin 4 and cylinder 4 bolt B at sample 613, checked the 131-field export, preserved zero and unknown readings and tested conflicting tabs, damaged storage and offline editing. Build and milestone tests passed locally and the Site checkout passed its regression suite. Geometry and kinematics are unchanged. The suite rechecked saved sweep evidence without regenerating the coupled sweep.

- Run `npm run build` and `npm test` with the project Node toolchain. The position tests reject out-of-range samples, invalid banks and stations, injected query strings and unsupported scopes.
- Run `node scripts/test-recovery.cjs` with Chrome, playwright-core and http-server available. It uses disposable contexts. At each width it checks first use, closes the installation tab, reloads the menu, reopens the four views and verifies the practice and observation stores independently. After reopening it advances bolt B to sample 615 and checks the original tab updates. Decimal comma conversion, a blank B entry, a zero and the matched bolt ID are explicit assertions. The test readings are synthetic.
- The offline check disconnects the loaded context, edits a field, verifies browser storage, reconnects and reloads. The 390 and 1024 px runs simulate touch in Chrome. The desktop run uses a mouse.
- Companion browser suites cover the journal, main and rod trays, piston installation and all twelve bolt views. A tablet rod-tray reload initially timed out while the bundle was being rebuilt. The complete standalone rerun on the finished bundle passed at all three widths.

The recovery tests use the existing EZ36 station map in dist/journals.json and the rod identities in rod-practice.mjs. The previously documented [Subaru drawing ME-03437](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) and [technician photos 213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) remain the cap references. The A and B labels are model positions. No tightening order or new service value is inferred.

See the [main tray](phase06-tray.md), [rod tray](phase06-rod-tray.md), [piston installation](phase06-piston-installation.md) and [bolt study](phase06-rod-bolts.md) for the model evidence and physical limits.

## Handoff

Recovery is local to one browser profile and Site. Editing after a network drop worked in a loaded page. Cold offline launch, cloud sync, conflict merging and physical iPhone, iPad and Quest 2 checks remain open. Phase 16 still needs vehicle measurements, seal and tool access checks, M7 thrust evidence and expert review. The Phase 03 watchlist stays open.

Next in Phase 06, add a reviewed file restore for exported journal readings. Check the version, units, original shaft, bearing halves and rod identities. Compare changes before accepting, preserve unknowns and keep practice tags separate. Test round trips in a fresh browser profile, invalid files and a competing edit during review. Keep repair decisions disabled.
