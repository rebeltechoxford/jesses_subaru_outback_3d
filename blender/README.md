# Blender workflow

Open master/Subaru_Outback_2010_Master.blend for the reference layout. Its relative link points to systems/Steering.blend. Edit the latter visibly via Blender MCP. The materials/Automotive.blend library contains six reusable starter assets. The original browser download remains the regression fixture.

## Reproduce the initial import

1. From the root, run node scripts/stage-steering.cjs after building. The inventory keys identify mesh occurrences in baseline c33c8c8 only. Do not assign these positional keys to reordered or new geometry.
2. Use scripts/import_baseline.py in a clean visible default Blender session. It saves a separate Baseline-review.blend. Keep the editable steering file intact.
3. Run scripts/pulley.py on that review file only to reproduce the replacement and export. It writes dist/assets/pulley.glb. Check changes before promoting geometry to Steering.blend. Inspect the four openings in Material Preview. Use npm test to exercise the result.
4. To refresh a package, save the steering system first. Run scripts/datums.py from the visible saved Steering.blend session. It creates a temporary packaging snapshot. Use Blender with --background --disable-autoexec .work/datum-source.blend --python-exit-code 1 --python blender/scripts/validate_package.py from the repository root for isolated validation and export only. This regenerates the master and materials library. Preserve edits to those files before regenerating.
5. Reopen the master and verify the relative link. Return to the visible modeling session. Update the validation inventory as geometry changes.

The default master does not locate the rack in vehicle coordinates. The linked section is named Unregistered for this reason.
