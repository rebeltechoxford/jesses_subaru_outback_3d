# Outback digital twin • engineering status

## 2026-12-18 UTC · 00 in progress, first 01 component preview

The steering module is reconstructed. No subsystem has passed the full completion checklist. The current browser assembly still uses the original 753 meshes, eight groups and 54 listings. Choose Power steering pump → Inspect pulley to load the Blender part. The 737 meshes in Steering.blend comprise 736 retained meshes plus one replacement for 17 visual primitives. Mesh counts are not service-part counts.

## Evidence and limits

- The US manual, page 12-2, supplies three grade A nominal dimensions. Wheelbase is 2,740 mm and each track is 1,550 mm. One brochure disagrees. See [sources](SOURCES.md).
- Five grade E dimensions are recorded in [the initial register](data/dimensions.json). Other geometry remains unaudited at dimension level. The 375 mm steering wheel transfer checks the inherited model. No physical measurements of this car have been made.
- The master origin is the ground projection of the front axle midpoint. Blender +X points toward the driver, −Y forward and +Z up. Three.js (x,y,z) becomes (0.1x,−0.1z,0.1y) meters. The GLB root already includes the factor. The pulley GLB is in meters and the viewer converts it once to legacy units.
- Wheel circles use unloaded nominal tire size. The steering collection retains its separate rack origin. Do not infer vehicle fit or clearances from this placement.
- PS-01065 shows four pulley openings, a shaped bracket, an elbow joint and a separate seal. The old pulley used solid layers and dark face discs. The new pulley has a bored hub and four through openings. Its face, groove profile, finish and bore are approximations. The shaft, bracket and inlet geometry need further work. The manual inspection page does not establish a complete internal rebuild procedure.

## Validation

The private Sites deployment succeeded on December 18, 2026 UTC. The pump pulley is a component preview. Phase 00 and Phase 01 remain open. Use the existing Site for every phase release as described in [AGENTS.md](AGENTS.md).

Node 24.24.0 installation, build, DOM and GLB checks passed. The belt path measured 1,627.988 mm in the model. Chrome on Windows exercised the preview, hide, restore, isolate, return and rack cutaway. The pulley test raycasts four openings and four solid webs and checks its exported placement, ID and dimensions.

Blender 4.5.3 LTS ran visibly via MCP. Baseline checks covered 753 unique IDs, group membership, materials and polygon presence across 256,092 polygons. The new pulley had zero nonmanifold edges. Isolated batch validation checked all 736 retained origins within 0.003 mm of the original export, packaged the linked master and exported six starter materials. The master reopened with 737 meshes. Transfer tolerances describe software checks only.

## Checklist and dependencies

- [x] Preserve baseline, record inventory, establish linked master and test one Blender component in Chrome.
- [ ] 00 → 01. Resolve rack placement, review the other seven groups, expand evidence records and test broader GLB round trips.
- [ ] 01. Replace the inlet joint and seal using H6 callouts 4 and 3. Check inlet routing before replacing the bracket and pulley shaft. Validate parts and procedures before enabling guided repair.
- [ ] 01 viewer. Implement factory and observed states, saved repairs, offline packages, private Supabase sync and conflict review. Test on iPhone, iPad and Quest 2. AR alignment and photorealistic review remain open.
- [ ] 02 structure → 03 suspension → 04 brakes. Recheck rack and tie rods against these assemblies.
- [ ] 05 engine exterior → 06 internals → 07 cooling → 08 intake and fuel → 09 exhaust → 10 automatic and AWD. Recheck accessories and all line paths.
- [ ] 11 electrical → 12 HVAC → 13 body → 14 cabin → 15 integration. Recheck every cross-system interface, motion, device budget and repair test.

## Works Cited

[Source register](SOURCES.md) · [Measurement requests](MEASUREMENTS_NEEDED.md)
