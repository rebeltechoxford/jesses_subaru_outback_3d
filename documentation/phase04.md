# Phase 04 · Brakes and PBR material closeout

**18 December 2026 · Estimated digital model complete.** Stop before Phase 05. This supersedes the [earlier checkpoint](material-checkpoint.md). The February 2010 US 3.6R Limited remains the baseline. Actual vehicle measurements, missing internal detail and engineering sign-off stay open in [Phase 16](phase16.md).

## Scope and evidence

| Study | Modeled scope | Checks and limits |
| --- | --- | --- |
| [Controls](brake-control.md) · `#brake-control` | 157 parts covering pedal, linkage, booster, master cylinder, reservoir, pins, studs, seals and mounts | Local dimensions and spread controls. Firewall registration, master outlet assignment and internal hydraulics remain provisional. |
| [ABS and VDC](abs.md) · `#abs` | 214 parts covering the hydraulic unit, six ports, fixed pipes, flexible hoses, four pickups, leads, unions, clips and support hardware | Reran static and both side checks, 552 samples and export. Six inferred sheet passages remain intersecting. See 04-C. |
| [Wheel brakes](brakes.md) · `#brakes` | Four sets of discs, calipers, pistons, pads, shims, clips, boots, bleeders, brackets, fasteners and dust shields | Confirmed twin front and single rear pistons, rotor and hub dimensions, 20 stud axes and static wheel sections. All 1,350 running gear occurrences preserve previous triangle positions, normals and transforms. |
| [Parking brake](epb.md) · `#epb` | Motor, brackets, Bowden cables, rear connections, shoes, adjusters, springs, hardware and tank envelope | Reran both sides, 32 rear positions and 4,224 rotation checks. 15 modeled mount contacts. Rear exhaust to structure minimum 4.969 mm cold. |
| [Front exhaust](front-exhaust.md) · `#front-exhaust` | H6 banks, four converter sections, upstream pipes, heat shields and joints | Repeated 520 front checks. Left return pipe to shield hem 4.4421 mm. Right pipe to moving rack 20.912 mm. No thermal expansion or powertrain motion. |

The earlier [linked](linked.md) and [refined](phase03-watchlist.md) results were regression-tested. No new full suspension solve was required for texture-only edits. This is a visual and geometric study. Do not infer physical fit, service procedures, brake performance or a complete VIN-specific hardware list from the model.

## PBR audit

Use **All finishes** in Brake controls to download [the 11-asset inventory](../dist/materials.csv). See the [front exhaust assignment list](../dist/upstream-materials.csv) for individual parts. Values are unitless and describe estimated appearance. Zero map width means scalar material inputs. For textures, the inventory averages pixels and applies the glTF factor. Base color may come from a factor even with mapped normal and roughness.

- Added 1024 px turned tracks on eight disc faces and 512 px maps on 20 pad and shoe linings, 14 shield and backing pieces and 86 caliper casting parts. Packed color, normal and metallic/roughness images were verified in the reopened [Blender package](../blender/systems/Suspension.blend).
- [Audit](../scripts/audit_materials.py) checked 129 material slots across 11 GLBs, 63 embedded images, normal direction and length, packed roughness and metallic channels and texture area. All 500,484 mapped triangles across 432 distinct geometries have nonzero UV area. This proves mapping integrity within those checks. Color, wear, reflectance, seams and fidelity to Jesse's car still require visual validation.
- [Rotor](../screenshots/phase04-Frontrotor-1350.png), [caliper](../screenshots/phase04-Frontcaliper-390.png), [rear drum](../screenshots/phase04-Rearparking-1350.png), [controls](../screenshots/phase04-controls-390.png) and all three routing views were exercised at 390, 1024 and 1350 px using desktop Chrome. Physical mobile and XR tests remain open.

## Repeat and review

1. Generate wheel maps with `python -B scripts/brake_surfaces.py` using NumPy, SciPy and Pillow. In visible Blender MCP run [brake_finishes.py](../blender/scripts/brake_finishes.py) on the finished Brake survey. Package its disposable brake-source copy with `package_suspension.py -- --isolated`. This leaves the existing master unchanged.
2. Run `python -B scripts/audit_materials.py`, then `npm run build` and `npm test` on Node 24. Run [the Chrome checks](../scripts/test-phase04.cjs) with Chrome and playwright-core available. The test regenerates screenshots. See the linked study notes above for ABS, parking and upstream sweep commands.
3. On return compare any intervening work against the closeout commit recorded in Notion. Review material assignments and reference evidence, object IDs, geometry, tolerances and test changes before accepting another agent’s edits. Regenerate affected sweeps if contact surfaces, motion or routes changed. Update Git, Notion and the existing private Site. Keep unrelated diagnostics and personal records out of releases.
