# Hydraulic rack and steering column preview

This installation represents the February 2010 US 3.6R Outback at neutral. Geometry is in vehicle millimeters, positive X left, positive Y rearward, positive Z upward.

## Evidence

- [2010 US chassis manual PS-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=451) specifies a 375 mm wheel, 3.2 turns lock to lock and integral rack-and-pinion steering with a rotary control valve. The wheel uses a 171 mm centerline radius and a 16.5 mm rim section radius.
- [PS-01102](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=453) identifies the column, stalks, cable, wheel, switch gear, paddles and airbag module. The rim, switches, hub and airbag cover replace the early silhouette only in the integrated view. Wheel center [410, 1182, 966] is a provisional fit to the cabin. The dash, wheel rake and reach still need measurements.
- [PS-01063](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=455) identifies the rotary valve, pinion, rack, paired assist pipes, bushings, boots and tie rods. The reconstructed cylinder shares the Phase 03 shaft at Y 168 and Z 377. Its upper and lower valve unions meet the proposed hose routes at [259, 177, 459] and [259, 177, 436] respectively. Port assignment, hard line bends and outside diameter of 6.2 mm are estimates.

## Checks and limits

Run `python -B scripts/rack_install.py` with the project geometry environment to produce `.work/steering06/rack.json` before assembling the combined pack. Keep the original motion rack, tie rods, boots and frame saddle.

The original 63 meshes passed pre-export volume and triangle checks. Successive revisions corrected contacts at the brake booster, pedal bracket, diagnostic socket and left rear duct. The pipes were separated and routed clear of the exhaust. The current generator adds two stud shanks and a dashboard shell. An estimated 98 mm opening resolves the four former dashboard crossings. Check this against a measured column surround. See [the installed review](steering06.md) for the hose sensitivity results.

The shaft, castings and closed hard line envelopes describe placement. The rack teeth, pinion teeth, internal hydraulic channels, working universal joints and electrical internals are simplified or absent. Overlapping seats remain at the universal joints, fitting bosses, sleeves and controls. Existing dynamic tests of the moving bar and wheels do not validate these added parts over travel. Confirm fastener depth, gland dimensions, hose polarity, clearances and finish against the car before using this geometry for service.

## Rebuild and check

Use the project geometry Python environment with the scripts directory and motion libraries on PYTHONPATH. Use Blender 4.5.3 for the export. Run from the repository root. The inlet GLB and EngineExterior material library must be present. Use the retirement list in the manifest exactly once.

```sh
python scripts/rack_install.py
python blender/scripts/steering06.py
blender -b --factory-startup -P blender/scripts/steering06.py
python scripts/register_system.py steering06 '["ez.centre.pump.inlet","ref.steering.silhouette","ref.dash"]'
npm run build
python scripts/check_systems.py
python scripts/check_steering06.py
python scripts/check_installed_access.py
python scripts/audit_materials.py --systems
python scripts/system_pages.py
npm test
node scripts/test-anatomy.cjs
node scripts/test-oil.cjs
node scripts/test-systems.cjs 06 11 12
```

The systems check stages missing packed GLBs and rejects divergent local stages. The installed access test includes the mirrored parts omitted from earlier engineering sweeps. The steering test writes contact and movement JSON under the ignored steering06 work directory.

The seven system packs contain 1,786 meshes and retire 45 earlier occurrences. The audit found 78 material slots, 141 embedded images and 690,504 mapped triangles on 1,316 geometries. The PBR and texture-coordinate checks do not verify colors or surface finishes. The 15 earlier cross-pack contact entries were unchanged. Steering contacts against the base car are screened separately.

The browser checks covered the full model, Engine, visibility, selection, slices, direct pump and battery links, six Next steps and evidence pages at 1,350 and 390 pixels. Oil views also passed at 1,024 pixels. These are Chrome viewports. Physical mobile devices and Quest remain untested for this revision.
