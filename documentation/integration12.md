# Outback 3.6R · Phase 12 integration record

This is an engineering preview of the February 2010 US 3.6R Limited with navigation. All hidden routing, reconstructed joints and material properties remain estimates unless a linked source explicitly dimensions them. Phase 13 has not begun. Retain the [chassis watchlist](phase03-watchlist.md) and [measurement queue](phase16.md).

## Viewing the assemblies

Open [Full model](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/#anatomy), choose a system and select an assembly section. Tap a part to inspect it, hide it or isolate it. Slice follows the selected part or the visible set. Show hidden restores the full set and Reset removes cuts and returns the fans to zero. The six systems share installed parts without extra scene instances. The curated earlier motion and brake studies retain their original baselines for comparison.

| Review | Added | Superseded | What to inspect |
| --- | ---: | ---: | --- |
| [06 oil](phase06-open-pan.md) | — | — | [Rear returns](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=pan&rail=drains#engine-oil), upper-pan switch, filter access |
| [07 cooling](phase07.md) | 223 | 0 | [Fans](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=Cooling&section=fans#anatomy), radiator, hoses and heater |
| [08 fuel](phase08.md) | 161 | 2 | [Fuel delivery](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=Fuel%20delivery#anatomy), induction, EGR and breather |
| [09 exhaust](phase09.md) | 41 | 20 | [Left muffler](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=Exhaust&section=left%20muffler#anatomy), chamber, guards, hangers and joints |
| [10 automatic and AWD](phase10.md) | 770 | 18 | [Gear train](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=5-speed%20automatic&section=Gear%20train#anatomy), transfer, final drives, shafts, brake pipe and suspension replacements |
| [11 electrical](phase11.md) | 305 | 2 | [Electrical](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=Electrical#anatomy), wiring, lamps and pump access |
| [12 HVAC](phase12.md) | 179 | 0 | [HVAC](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?system=HVAC#anatomy), compressor, condenser, blower and heater |

The integrated total is 6,598 + 1,679 − 42 = **8,235**. The model contains approximated surfaces and missing fasteners. The numbers are selectable occurrences, not a parts catalog.

## Results and boundaries

- The 3,640 engine motion samples repeated with no tested moving corner contacts. The closest engine-to-moving-corner separation was 94.355 mm. The separate mount sensitivity, fixed structure, ABS and steering studies have narrower margins. This engine test uses the legacy linked suspension and cannot certify the replacements.
- An independent crankcase sweep covered 360 positions and Blender checked 180 frames. Timing ran 721 samples and valvetrain checks covered 2,163 samples. The pressure switch passage and upper pan returns clear the modeled oil hardware. The 310 filter poses cleared the engine and headers. The proposed cup margin is 2.4242 mm. A straight switch extraction contacts the filter at 40 mm. The proposed offset route has under 1 mm spare. These are model results only.
- The two cooling rotors and HVAC blower cleared 360 samples each. The revised front axle bars cleared 3,250 rack and height samples against the fitted structure. The first iteration failed in droop. The new section needs real dimensional evidence and a moving lower arm, boot and strain check.
- The [cross-system register](system-contacts.json) retains 15 contact pairs. The four cooler, three fan, four heater and three connector interfaces need fit-depth confirmation. The trim-to-floor overlap is unresolved. The two earlier crossover contacts were removed and now have explicit margin tests. Separate vehicle and internal contact lists count different populations and must not be summed. In particular, 367 transmission-study volume candidates and 220 external surface candidates still require joint-level review.
- Chrome passed the anatomy controls and each of the six evidence links, section selectors where available, and slicing at 1,350 × 900 and 390 × 844. The smaller test is desktop Chrome emulation. Native iOS, Quest, VR, AR, long-session memory pressure and offline installation have not been certified.
- The [six-pack audit](../dist/systems/materials.csv) found 67 PBR slots, 120 packed images, 1,222 normal-mapped mesh primitives and 552,894 triangles with nonzero UV area. The other 457 mesh primitives use uniform PBR factors. These are appearance studies.

## Reproduce

Use the project Python motion environment with NumPy, trimesh, manifold3d, SciPy, python-fcl, Pillow and Python-Markdown. Use the project Node installation, playwright-core, Chrome and Blender 4.5. The baseline viewer can be built from Git. No photo or vehicle identification data is required.

```powershell
$env:PYTHONPATH="$PWD/.work/motion/lib;$PWD/scripts"
python -B scripts/check_systems.py
python -B scripts/audit_materials.py --systems
python -B scripts/check_cooling07.py
python -B scripts/check_fuel08.py
python -B scripts/check_exhaust09.py
python -B scripts/check_drive10.py --all
python -B scripts/check_axle10.py
python -B scripts/check_electric11.py
python -B scripts/check_hvac12.py
python -B scripts/engine_motion.py
python -B scripts/check_access.py
python -B scripts/check_engine_case.py
blender -b --factory-startup --python-exit-code 1 -P scripts/check_crank.py
python -B scripts/system_pages.py
npm run build
npm test
node scripts/test-anatomy.cjs
node scripts/test-systems.cjs 07 08 09 10 11 12
```

The pack check expands missing GLBs from dist/systems and refuses to overwrite a different staged file. The manifest is the source of retirement IDs. Regenerate geometry only using the phase-specific instructions, then update the matching pack with scripts/register_system.py and its retirement list before retesting. Keep unmatched fit proposals separate from verified hardware. See the individual reports for factory drawings and photo sources.