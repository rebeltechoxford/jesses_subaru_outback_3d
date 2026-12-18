# Phase 03 • Running gear inspection

**Historical inspection.** The [surface pair review](phase03-fits.md) supersedes the contact and reverse-ray counts below. The linked per-part register now describes the revised geometry.

**Model review remains open.** This is a geometry review of the February 2010 US Outback 3.6R Limited AWD study. [Open Phase 03 checks](phase03-watchlist.md) carry into Phase 04.

Open `#review` to choose an axle, side and component. The arrow buttons step through the list. Switch between three-quarter, outboard, inboard, front, rear, above and below. Drag to orbit freely. **Show assembly** highlights the selected part in orange and draws nearby parts in translucent gray. **Isolate** returns to the individual part. Use `#wells` for the surrounding sheet metal and `#clearance` for the steering sweep.

[Isolated hub](../screenshots/review-1350.png) · [Installed hub](../screenshots/mounted-1350.png) · [Rim](../screenshots/valve-1350.png) · [Front well](../screenshots/fitted-front-1350.png) · [Rear well](../screenshots/fitted-rear-1350.png) · [Per-part contact register](phase03-contacts.csv)

## Findings and corrections

The original 1,434 running-gear and fitted-wheel occurrences included 650 meshes with boundary edges, two unattached bellows sections and one self-crossing upright. Open edges included cosmetic surfaces and unclosed seams as well as visible holes. All four wheels share mesh data. Counts refer to occurrences, including repeated hardware and visual details.

- **Wheels and hubs.** Closed the casing around the tire cavity, backed the spokes and reshaped their roots, built open pilot and stud passages through the mounting disks, separated the bearing from the upright, and cut an angled passage for each valve. All 20 wheel studs still register with the wheels. The modeled valve bore radius of 6.4 mm and its angle are estimates.
- **Suspension.** Revised the arm ends, stabilizer paths, bushings, fastener passages, spring seats and upper tower openings. Added 56 meshes, including caliper supports, rear fork and toe connections, clamp feet, pivot pins and dust boot seats. Machined the pivot seats and shaped forged ears around pin axes. The inferred arm and rack coordinates remain subject to an actual survey.
- **Brakes.** Checked the stepped front and rear discs, twin front pistons, single rear piston and parking hardware against the drawings and photographs below. Relieved the front splash shield near the joint and revised the caliper bridge, fingers, ears and rear plate. Retained the 316 × 30 mm front and 290 × 18 mm rear rotors.
- **Display.** Single-corner views now include the relevant half of the anti-roll bar, capped at the symmetry plane. When the wheel is absent, its sensor stays hidden unless the sensor itself is selected.

## Test evidence

| Check | Scope and observed result |
| --- | --- |
| Mesh coverage | 1,350 suspension and brake meshes plus 140 wheel meshes, checked against 1,365 shell and structure meshes. Excludes legacy exterior brake proxies, the unregistered steering library and other vehicle systems. |
| Solid surfaces | Zero meshes flagged for boundary edges, nonmanifold edges, degenerate faces, inconsistent winding, nonpositive volume or detected internal triangle crossings. Topology was checked after welding coincident vertices within 0.001 mm for analysis. |
| Directional visibility | Each isolated mesh received probes from 6 face, 12 edge and 8 diagonal directions. All 38,740 part and direction combinations had visible surfaces in each run. Dense samples supplement 96 browser views of flanges, uprights, disc hats and springs. |
| Attachment screen | Zero isolated parts or disconnected groups in the surface contact and 2 mm proximity graph. This graph tests adjacency. It cannot establish mechanical retention. |
| Full wheel sweep | Zero tire or barrel crossings with the shell or structure in the [528 rigid poses](../clearance-report.json). Smallest one-sided vertex samples remain 17.54 mm at the front side frame and 23.83 mm at the rear sill. |
| Rotation | No valve or sensor contacts with the tested stationary gear at 120 positions per wheel, three degrees apart. All 48 spoke tests passed across one 72° pattern per wheel. |
| Structural checks | Thirteen closed panels and reinforcements passed aperture and topology checks. Six shields passed surface interference checks. The hub, wheel and strut axes, 15 factory spans and 9 diagonal checks passed. |
| Viewer | Node 24 build and tests passed. Chrome at 1350 × 900, 1024 × 768 and 390 × 844 reached all 1,490 IDs and passed the detail controls, assembly toggle, axle changes and earlier feature checks. |

Both the Blender snapshot and a clean import of the three viewer GLBs produced the same 2,181 unique intersecting or touching mesh pairs. That includes 2,061 within component groups, 108 between groups and 12 with the surrounding frame. The 12 frame contacts are the modeled front arm ears, rear bush seats of the front arms and stabilizer clamp feet. The original geometry produced 3,199 pairs. The contact register lists every pair by occurrence and also lists nearby surfaces. It records first hits on the reverse face of triangles (29 rays in the source, 50 in the import). These sparse ray observations did not correspond to a failed winding or volume test.

### Limits and next inspection

Triangle overlap includes coincident faces, joined casting details, fitted fasteners, seals and overlapping schematic solids. It does not measure penetration depth. Contacts inside the rear link joints, caliper hardware, bearing stack and spring seats still need comparison with physical sections. The 2 mm screen can join parts that have a small gap. Finite viewing directions and sampled poses cannot guarantee correctness from every angle or between samples. The sweep does not solve coupled arm motion, steering rack articulation, compliance, flexible hoses or tire deformation. Actual clearances and part shapes remain unverified. No physical device or XR validation was performed.

## Reproduce

Follow the visible Blender workflow in [the Blender README](../blender/README.md). The two viewer checks work with the exported assets in a checkout with a writable `.work` directory. Run from the repository root. To regenerate the CSV, also run the source inspection on the local working snapshot.

```text
blender --background --disable-autoexec --factory-startup --python-exit-code 1 --python blender/scripts/inspect_running.py -- --viewer --angles
blender --background --disable-autoexec --factory-startup --python-exit-code 1 --python blender/scripts/check_clearance.py -- --viewer
blender --background --disable-autoexec .work/brake-source.blend --python-exit-code 1 --python blender/scripts/inspect_running.py -- --angles
node scripts/report-inspection.mjs
npm run build
npm test
```

## Works Cited

Retrieved December 18, 2026 UTC. The drawings establish layout and nominal dimensions. The photographs guide visible contours and hardware arrangement. No image was used as a dimensioned scan.

- Subaru US 2010 service manual, [FS-3 front suspension](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=2>) and [RS-3 rear suspension](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=29>). Compare the [replacement front arm photograph](https://www.ebay.com/itm/157406890881) and [2010 rear suspension diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/rear_suspension.html).
- [DS-5 front axle](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=184>), [DS-6 rear axle](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=185>), [front hub catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/front_axle.html) and [wheel and valve diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/disk_wheel.html).
- [BR-4 front brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=334>), [BR-5 rear brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=335>) and [PB-2 parking brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375>). Photographs of [26300AG02A front rotor](https://www.subarupartsdeal.com/parts/subaru-brake-disk-front~26300ag02a.html), [26700AJ010 rear rotor](https://www.subarupartsdeal.com/parts/subaru-brake-disk-rear~26700aj010.html) and [26292AG051 front caliper](https://www.subarupartsdeal.com/parts/subaru-disk-brake-kit-pad-less-front-left~26292ag051.html).
- [Wheelhouse drawings and references](wheelhouses.md) and [brake size evidence](brakes.md).
