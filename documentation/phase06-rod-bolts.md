# Phase 06 · Connecting rod bolt travel

20 December 2026 · US Outback 3.6R Limited · Engineering preview

[Bolt A at cap entry](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&cylinder=1&scope=boltA&sample=478#engine-crank) · [Bolt B at rod entry](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&cylinder=2&scope=boltB&sample=613#engine-crank) · [Lift from below](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&cylinder=2&scope=boltB&sample=0#engine-crank) · [Rod tray](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p1&rods=1#engine-crank) · [Path data](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/rod-bolts.json)

## Using the model

The rod tray now opens each matched cap and both bolt studies on its own pin. The camera follows the orange bolt through a section of the cap and rod. The other bolt stays seated for each independent check. Play or scrub from below the open sump to the flange seat. A and B identify existing tray positions and imply no tightening order.

In **Crank and pistons → Piston install**, choose **Bolt A** or **Bolt B**. The start position is the alignment pose when entering from another study. Use **Below pan** to replay the whole approach. Both sides keep the same pin number and slider position when switching between A and B. Changing cylinder starts from below the sump. The cutaway affects the visible rod end and cap only. Collision checks use the complete meshes. Opening a path from the [rod tray](phase06-rod-tray.md) leaves the practice session in its original tab.

## Evidence and limits

[Subaru ME-03437](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) identifies the inclined fastener positions at cap installation. [Technician photos 213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the split, bearing halves and external drive. The [2010 36D parts diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/piston_crankshaft.html) lists the connecting rod bolt 12109AA070. The translation, seat geometry and clearances are inferred from the model.

The 36D catalog quantity is twelve. No dimensioned trajectory appears in the drawing. This is a study of the modeled fastener alone at the [six cap installation endpoints](phase06-chain-lands.md). A longer socket, extension or hand occupying the same region could hit the case. The earlier [E12 study](phase06-rods.md) used paired removal angles, so its result cannot be inferred from these bolt paths. The preview does not animate threading or store tightening progress.

## Sweep definition

[The checker](../scripts/check_rod_bolts.py) resolves each bolt, cap, bearing pair and rod by original mesh ID. The shaft and earlier cylinders stay at the selected insertion endpoint. The current rod, other fastener, piston, mains, crank, both versions of the case, joint hardware, five casting returns and previously installed assemblies are obstacles. The displayed case distance is to the installed case and its joint hardware. The web distance is to the crank webs. Intentional contact at the final flange face is checked by triangle identity and solid intersection volume.

| Sample | Modeled motion |
| --- | --- |
| 0–360 | Rise 180 mm in 0.5 mm increments at 40 mm offset from the seat. |
| 361–760 | Advance along the modeled bolt axis in 0.1 mm increments. |
| 478 | The tip reaches the cap entrance. |
| 613 | The tip reaches the rod-side bore. |
| 760 | The flange meets its original seat. |

The exported surfaces give a 28.2 mm under-head length and a 28.8 mm modeled depth from seat to bore bottom. Radial differences from the smooth shank are 0.33 mm at the cap and 0.06 mm at the rod. These reconstruction values do not establish thread dimensions, wear limits or part suitability.

All 12 two-stage bolt paths passed 9,132 sampled positions. Six straight approaches hit the case, first at 80.75 mm on 2B and 92.25 mm on 1A, 3A, 4B, 5A and 6B, measured from the seated position. The other six cleared through 240 mm. All 36 deliberately displaced poses triggered contact. The smallest modeled distances were 6.55 mm to installed case hardware or castings and 2.55 mm to crank webs. The 360-angle rod check and 3,006 cap samples passed again. No installed geometry changed.

The straight alternative follows the axis from the seat through the first 40 mm shared with the accepted route. It then samples every 0.25 mm out to 240 mm or first obstruction. First hits are sampled distances measured outward. Both case representations detect the blocked paths. The shifted approach reaches the same axis through the open sump. Earlier straight-path failures are retained in [the report](../dist/rod-bolts.json).

| Bank | Cylinders | Straight path blocked | Straight path clear through 240 mm |
| --- | --- | --- | --- |
| RH | 1, 3, 5 | A at 92.25 mm | B |
| LH | 2, 4, 6 | B at 80.75 mm on 2, 92.25 mm on 4 and 6 | A |

Each position rejects three faults, a 0.65 mm lateral displacement at the cap, a 0.18 mm displacement inside the rod and 0.2 mm of flange overtravel. The clearance result is sampled and assumes support. The browser tests check 84 key poses, tray links, playback, returns and preserved cap and piston controls at 390, 1024 and 1350 pixels. The Blender review scene **BR | EZ36 rod bolt A** shows the cap entrance on cylinder 1. No installed mesh, mount or wheel geometry changed. The [previous vehicle sweeps](phase06-chain-lands.md) remain the applicable results.

## Reproduce

```powershell
python -B scripts/check_rods.py
python -B scripts/check_cap_travel.py
python -B scripts/check_rod_bolts.py
npm run build
npm test
node scripts/test-rod-bolts.cjs
node scripts/test-rod-tray.cjs
node scripts/test-chain-lands.cjs
node scripts/test-insertion.cjs
```

Phase 16 needs measured fasteners, tapped profiles, fracture surfaces, true crank positions and physical access checks. The smooth shank preview cannot establish thread fit, tightening, hand clearance or tool access. Six E12 paths at the earlier paired removal poses are still blocked. The M7 thrust discrepancy, fixed mount contacts, sealing and Phase 03 watchlist remain open.

Next in Phase 06, verify recovery across the existing main shell and rod trays, crank inspection record and installation previews. Exercise an interrupted practice session and reload with the same pin identities. Preserve unknown readings, keep practice separate from service decisions and report any offline or device gaps. Stay in Phase 06.

[Crankshaft roadmap](crankshaft-roadmap.md) · [Phase 16](phase16.md)
