# Phase 06 · Crank and piston inspection preview

[Current Phase 06 registration and evidence](phase06-registration.md) · The installed engine and cutaway now use the same bore stations.

**19 December update** · [Current split case, cylinder controls and evidence](phase06-case.md). The notes below describe the first preview. Use [the private viewer](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/#engine-crank) for this release.

**18 December 2026 · first pass by Claude, preview only.** Starting point [880e0b3](https://github.com/rebeltechoxford/jesses_subaru_outback_3d/commit/880e0b37c9aed41174ed8199f2cfb606c8919696). This is an educational mechanism study. It is not a repair procedure. Nothing here gives torque, bearing grades, clearance limits, replacement rules or a removal order you can rely on.

## What to open

`#engine-crank` opens the new view directly. It is the same as `?detail=crank#engine`, or **EZ36D engine → Crank and pistons · Phase 06**. `&cycle=180` starts at a chosen angle when the host keeps query strings.

1. The view opens with the **RH bank removed** (only LH castings stay behind the mechanism), looking in from the front RH corner.
2. Drag **Crank** through the 720° cycle. Stop with **#1 TDC** and **#1 BDC**, or press **Turn**. The info line gives #1's stroke, piston travel from TDC and rod angle.
3. Tap any internal part. It reports the physical part, the feature, the source and a confidence letter. Scrubbing keeps the selection.
4. **Case display** switches between Open RH bank, Ghost case, Solid case and Mechanism only. Solid case shows what currently occludes the mechanism.
5. Use **Top** to see the main finding. Cyan lines are the bore axes this study uses. Pink lines are axes measured from the exported Phase 05 liner meshes. The white plane is the x = 0 case split, where Subaru separates the RH and LH block halves.
6. Downloads: **Checks** (`crank-report.json`), **Sweep** (`crank-sweep.csv`, 4,326 rows), **Sources** (`crank-reference.csv`) and **GLB** (`assets/ez36-internals.glb`).

Screenshots: [open](../screenshots/engine-crank-open-1350.png), [top](../screenshots/engine-crank-top-1350.png), [front axial](../screenshots/engine-crank-front-1350.png), [ghost](../screenshots/engine-crank-ghost-1350.png), [solid](../screenshots/engine-crank-solid-1350.png), [picked part](../screenshots/engine-crank-pick-1350.png), [phone](../screenshots/engine-crank-open-390.png).

## The most important finding

**Phase 05 placed the two banks 18 mm apart. This crank study assumes 49.2 mm.**

The 2010 H6 manual lists **seven main journals for six crankpins** (ME(H6DO)-5, ME-115, and items 15/16/17 in figure ME-03958 on ME-15). With seven mains there is a main bearing between every pair of adjacent pins, including between opposed cylinders #1/#2, #3/#4 and #5/#6. The stagger between opposed bores therefore has to hold one crankpin, one main journal and two webs. Eighteen millimetres cannot.

- The internal assembly uses **49.2 mm**. That is half the 98.4 mm bore pitch, which assumes equal pin spacing (E).
- [An independent reviewer](phase06-evidence/independent-read.md) scaled deck drawing ME-03430 by the 92 mm bore without seeing the model. They got about **48 mm** stagger and 96.6 mm pitch. They also concluded 18 mm is physically impossible.
- Each bank's bores move **15.6 mm** outward along the crank from the Phase 05 liners: RH forward, LH aft.

**The exterior was not changed in this pass.** Moving the liners moves the heads, ports, six header registrations, intake, coils, the loom clamp and every Phase 05 clearance result. That needs its own reviewed revision. Until then the conflict is drawn in the viewer and asserted by the tests, so it cannot quietly disappear.

## Reference table

Engine-local mm, origin at the Phase 05 crank midpoint, +X LH, +Y aft, +Z up. The full table with mesh mapping is [crank-reference.csv](../dist/crank-reference.csv), generated from [crank-reference.json](../crank-reference.json), which is the single source for the generator, sweep, viewer and tests.

Confidence: **A** printed factory value · **D** derived from factory values · **S** secondary source · **E** estimate.

| Item | Value | Conf. | Source |
| --- | --- | --- | --- |
| Crank centreline | Y axis at x = z = 0, through Phase 05 pulley hub (0, −268, 0) and rear seal (0, 182, 0) | D | Both measured from the exported meshes, 0.0000 mm off axis |
| Front / rear | #1 main and nose at −Y (pulley), #7 and drive plate at +Y | A/D | ME-03958 order 15,16,15,16,15,16,17 from the nose. Direction is drawn, not stated |
| Bank and numbering | #1, #3, #5 RH (−X); #2, #4, #6 LH; RH bank forward | A/D | ME-31 coil access; ME-03430/03433 bore positions |
| Stroke / throw | 91 / 45.5 mm | A/D | ME-2 |
| Bore | 92 mm (grades A 92.005–92.015, B 91.995–92.005) | A | ME-2, ME-110 |
| Deck, crank axis to head face | 202 mm | A | ME-3, ME-110 |
| Main journals | 7, Ø 63.992–64.016 | A | ME-5, ME-115 |
| Crankpins | 6, Ø 51.976–52.000 | A | ME-5, ME-113 |
| Main / rod shell thickness | 1.992–2.013 / 1.489–1.505 mm | A | ME-4, ME-5 |
| Piston pin | Ø 21.994–22.000 | A | ME-4 |
| Firing order | 1-6-3-2-5-4 | A | ME-2 |
| Crankpin phase (cycle 0°, atan2(z, x)) | #1 180°, #2 0°, #3 60°, #4 240°, #5 300°, #6 120° | D | Firing order plus boxer opposition. Matches the independent read exactly |
| Rotation | Clockwise from the front | D | ME-32 turns the crank clockwise for valve checks. A service direction, not a stated running spec |
| Pin and main pitch | 49.2 mm, mains at (j − 4) × 49.2, pins at (n − 3.5) × 49.2 | E | Seven mains plus the secondary 98.4 mm bore pitch |
| Rod length | 125 mm | E | [NASIOC t=2794771](https://forums.nasioc.com/forums/showthread.php?t=2794771): EZ30 rod 131.5 mm on the same 202 mm deck. Not in the manual |
| Compression height | 31 mm | D | 202 − 45.5 − 125 − 0.5. Inherits the rod uncertainty |
| Deck clearance at TDC | 0.5 mm | E | Assumed |
| Pin offset | 0 | E | None found in the manual |
| Thrust bearing | Not modelled | – | ME-115 text says centre (#4). Figures ME-03958 and ME-00600 point to #7. Kept open |
| Case split | x = 0 plane, crank stays in the LH half | A | ME-100, ME-101 |
| Widths, webs, counterweights, rod and piston shapes | See CSV | E | Visual estimates that pass the sweep |

**Cross-checks the phasing passes but cannot prove.** Rods come out in pairs #1+#4, #2+#5 and #3+#6 (ME-98 to ME-100). Each pair is 60° apart in this phasing, so each pair is reachable at one crank position. The same is true with rotation reversed.

## How it was checked

`scripts/check_crank.py` runs in Blender 4.5.3. It imports the **exported** GLBs, not the generator's scene, and drives every rigid body from the reference file.

| Check | Result |
| --- | --- |
| Exported pose at 0° equals the kinematic pose | All 167 objects within 0.001 mm. This caught a rod rotation sign error in the first generator run |
| Rod centre distance, from the mesh bushing and shells, over 721 angles × 6 | Max error 5.6e‑5 mm |
| Small end to wrist pin | Max 7.2e‑5 mm |
| Wrist pin off its bore axis | Max 5.0e‑6 mm |
| Stroke from the sweep | 91.000 mm on all six |
| Crown at TDC | 0.5 mm below the deck, never above |
| Wraparound | 360° and 720° equal 0° exactly; max piston step 0.85 mm per degree |
| Dead centres | TDC pairs 1/2 at 0°, 5/6 at 120°, 3/4 at 240°; each firing TDC lands on a mechanical TDC |
| Interference, every rigid-body pair, BVH triangle overlap at 2° (180 frames) | **0 contacts** |
| Pairs under 3 mm resampled at 0.25° with every vertex | Unchanged. Crank to each piston 1.7 mm (axial, web to pin boss). Rod shell to pin 0.024 mm and bushing to pin 0.035 mm are the modelled oil clearances |
| Python sweep vs browser JavaScript, all 4,326 rows | Agree within 0.001 mm (`npm test`) |

Clearances are vertex-to-surface distances, so they are upper bounds on the true minimum.

**Problems the sweep found in my own first geometry.** These are kept as evidence:

1. [Sweep 1](phase06-evidence/sweep-1-full-skirt.json), 54 contact pairs. The rod cap bolt heads were inside their own crankpin. Full-round piston skirts hit the opposed bank's crankpin near BDC: at 49.2 mm stagger the neighbouring pin edge is 40.2 mm from the bore axis, inside a 46 mm skirt. Fixed by moving the bolts outboard and using a slipper skirt (±35° thrust faces only). ME-03958 draws a relieved skirt.
2. [Sweep 2](phase06-evidence/sweep-2-long-pin.json), 18 pairs. A 74 mm wrist pin and its bosses reached the next web. Fixed with a 60 mm pin (about 0.65 × bore, estimated).

**Conflicts with Phase 05 that stay visible:**

- The Phase 05 crankcase is a **solid placeholder** with no crank cavity. At 0° it overlaps the crank, mains, every piston and most rods. Recorded in `phase05.placeholderOverlapsAtZero` and not suppressed. Hollowing it is a separate evidence-based revision for the next pass.
- Phase 05 liners extend to **36 mm** from the crank axis. In the 46–52 mm ring around each bore, the moving crank and the opposite bank's rods reach **80.15 mm**. A plain liner would have to end beyond that, or have reliefs. Real EZ36 bore skirts are probably shorter or notched. Not yet sourced.
- Phase 05 liners sit 15.6 mm from the bores used here (above).

## What is estimated and what would change it

The rod length is the weakest number that affects motion. It sets piston height, the rod angle (21.3° at 90° here) and the 80 mm liner-skirt result.

**Measurements that would settle the open items** (added to [Phase 16](phase16.md) as 06-A to 06-C):

1. Rod centre-to-centre length and piston compression height, from a part or a dimensioned catalogue drawing.
2. Bore centre spacing across banks (#1 to #2) and within a bank (#1 to #3), measured on a block half or deck photo with a scale. This one number decides whether the exterior moves 15.6 mm.
3. Which main bearing carries the thrust flanges: #4 or #7.
4. Liner skirt length and any notches, crankcase web positions and counterweight shapes.

## Reproduce

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b --factory-startup --python blender/scripts/ez36_internals.py
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b --factory-startup --python scripts/check_crank.py
python -B scripts/audit_materials.py
npm.cmd run build; npm.cmd test
node scripts/test-engine.cjs; node scripts/test-anatomy.cjs
```

The generator resolves paths from its own location, not `D:\`. It writes `dist/assets/ez36-internals.glb` and the isolated study `blender/systems/EngineInternals.blend`. The exterior, the master and `EngineExterior.blend` are untouched, and no Phase 05 check needed rerunning because no shared geometry changed. The check script needs the raw `dist/assets/ez36.glb`. The visible Blender MCP workflow was not available here. All Blender work ran in background mode, and the visual checks were done in Chrome.

## Hosting

The private preview is a claude.ai Artifact. The earlier Artifact script was replaced by `node scripts/stage-cloudflare.cjs` in e23c50b. The original Artifact packaging worked as follows:

- It omits the raw `ez36.glb`.
- It splits files over 14 MB into byte-exact parts (`ez36.bin`, `structure.glb`, `suspension.glb`), rebuilt in the browser with a length and SHA-256 check.
- It removes the doctype and `<html>` wrapper, which the host supplies.

The source checkout and the OpenAI Sites packaging are unchanged.

**Host limitations:**

- `<a download>` links do not work for viewers on this host. CSV and GLB downloads work locally and from the repo, not from the preview.
- Query strings do not pass through the link, so use `#engine-crank`, or choose views from the menu.
