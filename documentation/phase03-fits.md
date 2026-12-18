# Phase 03 • Surface pair review

**Preview, 18 December 2026 UTC. [Open Phase 03 checks](phase03-watchlist.md) carry into Phase 04.** This report supersedes the contact counts in the [initial component inspection](phase03-review.md).

[Pair register](phase03-pairs.csv) · [Current contacts by part](phase03-contacts.csv) · [Clearance samples](../clearance-report.json) · [Desktop](../screenshots/pairs-1350.png) · [Phone](../screenshots/pairs-390.png)

Open `#contacts` and choose the axle, side and contact type. The pair number matches the CSV. Use **Swap colors** to see the other part through the translucent one. Orbit the pair or use the seven view presets. The numbers show shared volume before and after in mm³. Both displayed meshes use the revised geometry. The CSV includes the two full IDs, the reason, volumes, percentages of the smaller solid, frame estimates and the current triangle contact flag. IDs 2182–2207 are new contacts and have no baseline volume.

## Findings

| Classification | Original pairs | Current pairs including additions |
| --- | ---: | ---: |
| Fit corrected | 584 | 0 |
| Mating faces | 625 | 589 |
| Joined sections | 528 | 520 |
| Surface details | 316 | 302 |
| Flexible contact | 120 | 120 |
| Retained joint | 8 | 8 |
| **Total** | **2,181** | **1,539** |

We measured every pair in the baseline and remeasured it in the revised export. The 584 faults are affected pairs across repeated components. A single machining change can address several pairs. All 584 now have zero measured intersection volume at the recorded precision and no crossing triangles. Reshaping the surrounding parts also removed 84 incidental contacts. Of the remaining 1,513 original contacts and 26 additional ones, 914 have more than 0.01 mm³ of shared volume. The 26 new contacts are adjoining details of the caliper, wheel carrier and steering arm.

We assigned intent by part function and interface family using the diagrams and the [explicit rules](../scripts/interface-rules.json). A rigid rod passing through a solid sleeve needs a bore. A cast rib blending into a boss shares material by design. The tread, indicator paint, machined lips, stamped details, threads and several fastener features are separate meshes for visualization. Elastic lips, spring seats and joint details represent assembled contact. Their modeled overlap does not determine real preload. The 0.01 mm³ threshold groups very small volumes for reporting. It is not a machining tolerance. Of the original 2,181 pairs, 661 were at or below this threshold.

### Changes to the model

- Opened tie-rod adjusters, damper bodies, mounting collars and fasteners. Shaped piston shoulders and seals, the spring pans and the stabilizer saddles. Pair 157 is the left front adjuster and rod. Their shared volume fell from 18,159.32 mm³ to zero.
- Formed seats around the front ball joint, link mounts and rear ball sockets. Retained the existing pivot centers. Rebuilt both rear lower fork jaws and their bearing surfaces. Separated the inner and outer bearing lands and clearanced the hub keeper seats.
- Rebuilt the brake mounting ears, slide-pin passages and boots. Relieved the caliper around pistons and bleed screws and opened the parking shoe hardware seats. Added recesses for the tire pressure sensor and valve cap.
- A separate enclosure test found eight buried details on the front axle. Repositioned four caliper lands, moved the two steering arm ends to the outside of the bosses and seated two buried inserts in open pockets. The final containment pass checked 4,034 candidate directions and found no remaining fully buried solids in the 1,490 inspected occurrences. All 1,350 running gear solids have one connected component each. Composite wheel details can contain several pieces.

### Verification and limits

Blender and a fresh GLB import returned the same pair identities. Each pass tested 1,350 running gear and 140 fitted wheel meshes against one another and 1,365 surrounding meshes. All 38,740 part and direction combinations had visible hits per pass. The source returned 31 reverse-facing first hits and the import returned 40. No mesh failed the boundary, manifold, degeneracy, winding, volume or self-intersection checks. No isolated part or unsupported group remained in the 2 mm proximity graph. Proximity does not prove fastening. Twelve frame contact volumes use temporary end caps on the measurement copies only.

Both runs passed the 528 rigid poses, 480 sensor and valve rotations and 48 spoke samples. The smallest sampled tire-to-body or frame distances remained 17.54 mm front and 23.83 mm rear. The measurements use a one-sided vertex sample. This sweep does not simulate coupled pivots, rack travel under load, tire deformation or compliance. Local sections and operating clearances remain estimates. Physical fit, full travel between samples, actual devices and XR remain unverified.

## Reproduction

Use the visible [Blender workflow](../blender/README.md) through `finish_running.py`, then apply `interface_fits.py` in the visible brake survey. Run both inspection and clearance passes in the [earlier inspection](phase03-review.md) using the new snapshot. The tooling uses Blender 4.5.3, Node 24 and Python 3.14 with NumPy, trimesh 5.2.1 and manifold3d 4.0.0. Export the three baseline GLBs from commit `136b89c` to `.work/pairs/` and its `documentation/phase03-contacts.csv` to `.work/pairs/initial.csv`.

```sh
node scripts/report-inspection.mjs
python scripts/contact_volume.py .work/pairs .work/pairs/initial.csv .work/pairs/base.json
python scripts/contact_volume.py dist/assets documentation/phase03-contacts.csv .work/pairs/compared.json .work/pairs/initial.csv
python scripts/check_containment.py
node scripts/report-pairs.mjs
npm run build
npm test
```

## Works Cited

Retrieved December 18, 2026 UTC. The drawings establish layout and nominal dimensions. The photographs guide visible contours and hardware arrangement. No image was used as a dimensioned scan.

- Subaru US 2010 service manual, [FS-3 front suspension](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=2>) and [RS-3 rear suspension](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=29>). Compare the [replacement front arm photograph](https://www.ebay.com/itm/157406890881) and [2010 rear suspension diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/rear_suspension.html).
- [DS-5 front axle](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=184>), [DS-6 rear axle](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=185>), [front hub catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/front_axle.html) and [wheel and valve diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/disk_wheel.html).
- [BR-4 front brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=334>), [BR-5 rear brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=335>) and [PB-2 parking brake](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375>). Photographs of [26300AG02A front rotor](https://www.subarupartsdeal.com/parts/subaru-brake-disk-front~26300ag02a.html), [26700AJ010 rear rotor](https://www.subarupartsdeal.com/parts/subaru-brake-disk-rear~26700aj010.html) and [26292AG051 front caliper](https://www.subarupartsdeal.com/parts/subaru-disk-brake-kit-pad-less-front-left~26292ag051.html).
- [Wheelhouse drawings and references](wheelhouses.md) and [brake size evidence](brakes.md).
