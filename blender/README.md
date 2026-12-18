# Blender workflow

## 2026-12-18 UTC · Phase 03 review and Phase 04 H6 front exhaust

[FrontExhaust.blend](systems/FrontExhaust.blend) contains 285 parts and packed PBR textures. Regenerate after the installed H6 materials. [Reproduction and validation](../documentation/front-exhaust.md#reproduction).

## 2026-12-18 UTC · Phase 04 installed exhaust finishes

After rebuilding either study, follow [the installed finishes procedure](../documentation/thermal.md#reproduce-the-installed-materials). Subframes and ParkingBrake contain the packed installed PBR surfaces. The separate Thermal library contains optional samples.

## 2026-12-18 UTC · Phase 04 thermal materials

[Thermal.blend](materials/Thermal.blend) contains two reusable materials and three UV examples. [Generation and assignment](../documentation/thermal.md) use a separate sample scene.

## 2026-12-18 UTC · Phase 04 rear exhaust, tank dimensions and mount contacts

The isolated [parking study](systems/ParkingBrake.blend) has 324 closed meshes. Generate the center pipe and branches with the cable routes. See [reproduction](../documentation/epb.md#reproduction). Recheck catalog rescaling trials after any changes to the tank, underfloor, actuator or ABS.

## 2026-12-18 UTC · Phase 04 tank and parking brake fit

Regenerate the six-clamp routes before running [parking_study.py](scripts/parking_study.py) in visible Blender. Use [the reproduction steps](../documentation/epb.md#reproduction). Verify 282 meshes in the isolated package, then run both `parking_sweep.py` and `parking_register.py`.

## 2026-12-18 UTC · Phase 04 electronic parking brake

Use the [parking study reproduction steps](../documentation/epb.md#reproduction). In the visible Blender MCP session retain `BR | Brake survey` as input and build `BR | Parking drive`. Package the generated snapshot in background Blender. The [189-mesh package](systems/ParkingBrake.blend) includes four variant parts whose replaces keys suppress the originals in this view.

## 2026-12-18 UTC · Phase 04 ABS and brake lines

Use the [routing reproduction steps](../documentation/abs.md#reproduction). The visible `BR | ABS and lines` scene is independent. `systems/BrakeRouting.blend` and the neutral GLB contain only the 214 new occurrences. The viewer combines them with the existing studies and reads solved paths from `dist/assets/abs-travel.bin`.

## 2026-12-18 UTC · Phase 04 brake controls

Generate the [brake control preview](../documentation/brake-control.md) with `scripts/brake_control.py` via visible Blender MCP. The script builds a separate scene in local coordinates and writes a disposable copy for `scripts/package_control.py`. Only run the packager in background Blender on that copy or its isolated output `systems/BrakeControls.blend`. The master vehicle and suspension remain unchanged.

## 2026-12-18 UTC · Phase 03 linked travel

Open `systems/LinkedTravel.blend` to inspect the neutral study with its wheel collection hidden initially. This 1,499-part study is separate from the master. Generate its changed meshes with `scripts/linked_variant.py` via visible Blender MCP from the fitted brake survey. Use [the reproduction sequence](../documentation/linked.md#reproduce) to solve, sample, compare the Blender source to the GLB import and package the snapshot. The viewer replays solved poses. The Blender file does not contain a live physics simulation.

## 2026-12-18 UTC · Phase 03 fitted interfaces

After `finish_running.py`, run `scripts/interface_fits.py` via the visible Blender MCP in BR | Brake survey. Preserve the source scenes and start from a clean pre-fit snapshot if reopening. The temporary stock meshes used to repeat the edits are local to the live session. The code exports the GLB and brake-source copy only after its manifold check. Use `package_suspension.py` on the copy. Repeat the source and export checks and the [intersection and containment tests](../documentation/phase03-fits.md#reproduction).

## 2026-12-18 UTC · Phase 03 component inspection

Start from the original surface review in a visible Blender 4.5.3 session with the mount and brake surveys generated as below. Apply wheelhouses.py, wheel_solids.py, machine_fits.py and finish_running.py in order. These run on the authoring scenes. Use clean snapshots when starting a new iteration and preserve edits before regeneration. The last pass leaves BR | Brake survey active. Package disposable copies of frames-source, body-v3 and brake-source using package_frames.py, package_body.py and package_suspension.py. The final counts are 644 body, 906 structure and 1,350 running-gear meshes. See the [inspection steps](../documentation/phase03-review.md) for the mesh checks and CSV. The valve exception in the older notes is resolved.

## Phase 03 wheelhouse revision

See [wheelhouses](../documentation/wheelhouses.md) for the source order and reproducible export check. The current body revision requires BR | Surface review, BR | Mount survey and BR | Brake survey in the same visible session. Apply scripts/wheelhouses.py last, before packaging disposable snapshots. The side profiles depend on the original exterior_finish meshes. Regenerate from the source study for a new session. The floor reuses the three structural sheets. The revised structure has 906 meshes and the suspension has 1,294.

Open master/Subaru_Outback_2010_Master.blend for the reference layout. It links systems/BodyReference.blend, systems/Subframes.blend, systems/Suspension.blend and systems/Steering.blend. Edit the separate files visibly via Blender MCP. The materials/Automotive.blend library contains six reusable starter assets. The original browser download remains the regression fixture.

## Reproduce the initial import

1. From the root, run node scripts/stage-steering.cjs after building. The inventory keys identify mesh occurrences in baseline c33c8c8 only. Do not assign these positional keys to reordered or new geometry.
2. Use scripts/import_baseline.py in a clean visible default Blender session. It saves a separate Baseline-review.blend. Keep the editable steering file intact.
3. Run scripts/pulley.py on that review file only to reproduce the replacement and export. It writes dist/assets/pulley.glb. Check changes before promoting geometry to Steering.blend. Inspect the four openings in Material Preview. Use npm test to exercise the result.
4. The inlet generator applies once to the pre-inlet Steering.blend at commit 77b1629. It replaces 16 primitives and writes the inlet GLB. Do not reapply it to a current file. Preserve edits before regenerating assets.
5. Run scripts/datums.py from the saved Steering.blend session. For a fresh body build, confirm the project root R in both scripts. Run scripts/exterior.py in that visible session without a previous BR study loaded. Then run scripts/exterior_finish.py on the same active scene to apply materials and export. The earlier scripts/body.py is historical. Package the snapshot from exterior_finish.py with Blender using `--background --disable-autoexec .work/body-v3.blend --python-exit-code 1 --python blender/scripts/package_body.py` at the repository root. This replaces the body library. Skip this step to retain an edited body file.
6. For isolated master validation and export use `--background --disable-autoexec .work/datum-source.blend --python-exit-code 1 --python blender/scripts/validate_package.py`. This regenerates the master and materials library.
7. Reopen the master and verify all three relative links. Return to the visible modeling session. Update the validation inventory as geometry changes.

The default master does not locate the rack in vehicle coordinates. The linked section is named Unregistered for this reason.

The current body file contains 644 mesh occurrences, 21 packed surface maps and a daylight HDR environment. The web app loads the HDR separately. The packaging script isolates the generated scene on a disposable snapshot and checks unique occurrence IDs and texture packing. Preserve the system file before rebuilding. See [exterior evidence](../documentation/exterior-reference.md).

## Phase 02 front and rear structure

Open systems/Subframes.blend for the separate, visible structure study. The master excludes this collection by default. Enable 02 | Subframes in the Outliner and disable 02 | Body reference to inspect it. Keep the rack-local assembly excluded until a physical survey establishes its transform.

To regenerate, verify R and start with a visible Blender 4.5 session without an existing BR | Mount survey scene. Run scripts/structure.py once through MCP. It creates a new scene and writes dist/assets/frames.glb and a disposable .work/frames-source.blend. Preserve any hand edits to the system library first. From the repository root use Blender with `--background --disable-autoexec .work/frames-source.blend --python-exit-code 1 --python blender/scripts/package_frames.py` to isolate the snapshot, replace the library and add its relative link to the master if missing. Reopen the master and check all links. Run npm test for occurrence and datum checks.

The 103 anchorMM triples use Blender millimeters with X toward the driver, Y toward the rear and Z up. GLB coordinates are meters in the order X, Z, −Y. The [body reference register](../documentation/body-datums.md) constrains 30 anchors to factory pairs. Coordinates in the vehicle system retain estimated registration offsets. See [component references](../frame-parts.json) and [survey needs](../MEASUREMENTS_NEEDED.md).

The [underbody source notes](../documentation/underbody.md) explain the front shield photo comparisons, group filters and the limits of validation. The generator adds the floor and shields to the subframe collection. The current master already links that collection. Packaging replaces the system library, checks the nine principal sheet meshes and six protective covers, then checks the master. The body reference has a simplified underside, so keep it excluded for underbody studies.

## Suspension

Enable 03 | Suspension in the master for the new study. Keep the rack-local collection excluded. To regenerate on a working copy, verify R in scripts/suspension.py, retain the BR | Surface review and BR | Mount survey scenes and run the script once in visible Blender. It creates BR | Brake survey and exports dist/assets/suspension.glb. Before packaging, reproduce the [clearance report](../documentation/brakes.md) with Blender arguments `--background --disable-autoexec .work/brake-source.blend --python-exit-code 1 --python blender/scripts/check_clearance.py`. Rebuild the viewer after updating the report. The packaging command from the repository root is `--background --disable-autoexec .work/brake-source.blend --python-exit-code 1 --python blender/scripts/package_suspension.py`. This checks the wheel sections, writes systems/Suspension.blend and links it into the master. Preserve any hand edits before replacing the system file. Run npm test to compare the actual GLB axes to both earlier systems. See [verification limits](../documentation/suspension.md).
