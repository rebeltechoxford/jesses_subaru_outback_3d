# Phase 04 · ABS and brake routing

**Digital model · 18 December 2026 UTC.** The February 2010 US Outback 3.6R Limited model uses a vehicle-frame study of the VDC hydraulic unit and braking connections. It combines [local brake controls](brake-control.md) with [linked wheel travel](linked.md). No physical survey or hydraulic validation is implied.

[Ports](../screenshots/abs-unit-1350.png) · [Pipe runs](../screenshots/abs-lines-1350.png) · [Front](../screenshots/abs-front-390.png) · [Rear](../screenshots/abs-rear-390.png) · [Blender](../blender/systems/BrakeRouting.blend) · [Neutral GLB](../dist/assets/abs.glb) · [552 results](../dist/abs-sweep.csv) · [Contact records](../abs-report.json)

## Phase 05 registration

The [engine fit](phase05.md) supersedes the initial position at (−298, −297, 658) mm. We moved the estimated block forward and outboard, changed all six lines and constrained the rear pass lookup to the rear axle region. Both shoe contacts now land on the right rail rib. The 103 contacts between the old ABS study and the projected engine fell to zero. Verify mount positions, all six sheet openings and the cold pipe gap on the actual car.

## Viewer

Open `#abs` or **13 ABS & brake lines**. VDC unit shows capped pipe stubs to expose the six ports. All lines shows full routing. Use the selector or pick a pipe to isolate a route visually. Front and Rear show the hose in orange and the wheel speed lead in blue with the surrounding hardware ghosted. Choose a side and hub height. The front also has a steering wheel slider. Closest goes to the smallest sampled hose or wire distance to the tire or rim barrel for that corner. Pick a lead to open the corresponding VDC drawing. Real finish removes the tracing colors. The neutral download contains the 214 new meshes separately from the surrounding car.

## Factory references and model decisions

Subaru's [VDC-5 drawing, VDC00809](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=219) identifies four top ports and two facing the pump motor. VDC-7 and [VDC-8](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=222) show the bracket, connector and installed unit. The block, housing, socket lock, motor and isolator shapes also follow the photographs below.

| Factory callout | Connection | Modeled endpoint |
| --- | --- | --- |
| 2 | Secondary inlet | Forward master cylinder outlet |
| 3 | Front LH outlet | Left front strut clip and caliper |
| 4 | Front RH outlet | Right front strut clip and caliper |
| 5 | Primary inlet | Master cylinder outlet nearer the booster |
| 6 | Rear RH outlet | Right rear union and caliper |
| 7 | Rear LH outlet | Left rear union and caliper |

The VDC port identities are documented. Master outlet assignment, line bends, tube diameters, hardware dimensions, circuit lengths and support positions remain estimates. The unit center is at (−390, −595, 658) mm and the booster datum is at (308, 447, 719) mm with X left, Y aft and Z up. These are placement estimates. The body master is unchanged. The viewer overlays the studies. The six ports are external connections only. There is no hydraulic simulation, ECU logic, valve sequence or internal gallery model.

[BR-7 and BR-8](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=337) distinguish front, center and rear pipes and the separate hoses. [BR-36 and BR-37](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=366) show the mounting clips, caliper unions and supports. The preview uses uninterrupted pipe meshes with external connector sleeves. It simplifies the front strut stay and rear hose bracket. Inspect port clocking, clips and crossing locations on the car before relying on these paths.

[VDC-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=217), [VDC-20](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=234) and [VDC-22](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=236) informed the pickup, knuckle attachment, front strut clip and rear upper arm support. Leads end at the local harness connectors. [VDC-23/24](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=237) places the encoder in the wheel bearing. The existing inboard bearing lip stands in for that face. The model targets 1.10 mm to this proxy at all four wheels, inside the [VDC-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=216) reference intervals of 0.77–1.43 mm front and 0.64–1.56 mm rear. Both meshes move together with the carrier. The underlying encoder face and individual magnetic poles are unmeasured. The front harness uses the blue identifier. Rear color identification follows the catalog photos where the manual repeats the RH label.

## Sweep and corrections

The shared steering rack solve and wheel rotation checks were rerun. The reference model retained its minimum 2.52 mm front side-frame and 8.17 mm rear sill tire gaps. The [Phase 03 watchlist](phase03-watchlist.md) remains open.

| Closest modeled surface to tire or rim barrel | Front | Rear |
| --- | ---: | ---: |
| Hose | 13.24 mm | 24.52 mm |
| Wheel speed lead | 8.06 mm | 53.66 mm |

All four minima occur at +50 mm hub displacement. The left front hose minimum is at −576° steering wheel rotation and the left lead minimum at +576°. Signs reverse for the right. The rear study uses zero steering. Distances are from triangulated hose and lead surfaces. The table excludes fittings. The component contact tests include fittings.

- Repositioned the front hose and lead bows after wheel contact at compression. Moved the rear hose away from its mounting cup and routed the center pipes clear of floor and suspension members. Revised the motor-side exits, the master feed crossing, the booster placement at the pedal and the pickup depth.
- Recomputed 520 front and 32 rear wheel poses. Tested 1,040 front and 256 rear independent left and right combinations for linkage constraints. Collision testing reuses each distinct wheel pose. The 66,240 valve and TPMS rotations and 6,624 spoke rotations were also checked against the new assembly. The stationary ABS pickup is distinct from the rotating TPMS sensor.
- The moving paths preserve sampled centerline length between attachments. The solver bows the flexible spans in estimated guide directions. It uses the linked knuckle and rear upper arm matrices. It does not solve material stiffness, torsion, strain, minimum bend radius, connector load or dynamic tire deflection. A swept clearance is not a service limit. The solved envelope is discrete.
- There are 20 recorded static interface pairs. Six line ends meet the valve block. Twelve are tube and sleeve overlaps at six inferred sheet crossings and two are bracket feet contacting the right rail rib. The original sheet meshes **still intersect** those routes. No unverified production holes were cut. The contact list also includes simplified fittings, clips, bonded or supported hose ends and bolted seats. These interfaces need section measurements. No remaining hard-line crossing between separate circuit meshes or crossing of the placed controls with the tested body was detected.
- All 214 new meshes passed closed-solid checks in the source copy, reopened package and GLB. Chrome at widths 390, 1024 and 1350 px exercised port selection, tracing, finishes, corner selection, steering, travel, closest samples, CSV download and navigation. Physical mobile and XR checks remain open.

## Reproduction

Use the [linked prerequisites](linked.md#reproduce) and an existing fitted vehicle export. Run `scripts/linked_sweep.py` for LH then RH, `node scripts/report-linked.mjs` and `scripts/linked_spin.py` for each side. Run `python scripts/abs_routes.py`. Assign the JSON object from `.work/abs/neutral.json` to `routes` and run [abs_study.py](../blender/scripts/abs_study.py) in the same visible Blender MCP call. Keep the local root set to the repository. The source snapshot is disposable.

```sh
blender -b .work/abs-source.blend --python-exit-code 1 -P blender/scripts/package_abs.py
blender -b blender/systems/BrakeRouting.blend --python-exit-code 1 -P blender/scripts/package_abs.py
python scripts/check_abs.py static
python scripts/check_abs.py LH
python scripts/check_abs.py RH
python scripts/export_abs.py
npm run build
npm test
```

## Parts and photographs

Reviewed on 18 December 2026 UTC. Photos inform appearance and attachment type. They supply no calibrated XYZ dimensions.

- [Outback ABS catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/antilock_brake_system.html), [hydraulic unit and support](https://www.subarupartsdeal.com/parts/subaru-hydraulic-unit-assembly-v-cont~27596aj00c.html), [pump and top ports](https://www.ebay.com/itm/166478516677) and [motor and side plugs](https://www.ebay.com/itm/389231762872). Confirm the exact installed module label and revision on the vehicle.
- [Outback piping catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/brake_piping.html) lists front LH/RH 26590AJ070 and 26590AJ060, rear LH/RH 26591AJ090 and 26591AJ080. See the [rear hose drawing](https://www.subarupartsdeal.com/parts/subaru-brake-hose-rear-left~26591aj090.html).
- [Front sensor and retainers 27540AJ01A](https://www.subarupartsdeal.com/parts/subaru-sensor-assembly-abs-front~27540aj01a.html) and [left rear pickup 27540AJ05A](https://www.subarupartsdeal.com/parts/subaru-sen-sub-ay-rr-lh~27540aj05a.html). The catalog distinguishes 27540AJ04A for the right rear. Confirm supersessions and installed parts independently.
