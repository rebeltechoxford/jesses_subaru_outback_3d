# Phase 03 • Coupled steering and suspension

The [Phase 03 digital milestone](phase03-watchlist.md) adds FS-2 rear tire cases and finer steering checks. See [Phase 16](phase16.md) for physical acceptance.

**Engineering preview • 18 December 2026 UTC.** [Open Phase 03 checks](phase03-watchlist.md) carry into Phase 04. This is a kinematic model. It cannot certify tire clearance or establish a safe service limit on the actual car.

[Neutral axle](../screenshots/linked-1350.png) · [Steering lock](../screenshots/lock-1350.png) · [Split travel](../screenshots/roll-390.png) · [Rear axle](../screenshots/rear-linked-1350.png) · [Solved matrices, contacts and gaps](../linked-report.json) · [Blender assembly](../blender/systems/LinkedTravel.blend)

## Inspect the result

Use **Joints ↓** to download [30 pivot records](../dist/joint-register.csv), including the two split upper arm seats on each side. Coordinates retain three decimals for comparing exports. That precision is not a statement of physical accuracy.

Select **Suspension → Linked travel** or open `#linked`. The front steering wheel control runs from −576° to +576° in 18° increments. Set left and right hub heights independently. **Closest** shows the wheels, moves to the smallest sampled tire gap for the selected side or axle and marks the adjacent structure in orange. Positive wheel headings turn toward vehicle left. The left and right readouts are road wheel headings, even in a single corner view.

The [rigid sweep](wheelhouses.md), [part and pair inspectors](phase03-fits.md) and static pivot markers retain their original geometry for comparison. Use linked travel for the latest fits and gaps. The separate motion GLB replaces 112 occurrences and adds nine, including a moving rack, two upper strut pads and six rear bush components. LinkedTravel.blend opens at neutral with the wheel collection hidden. It is a separate assembly that reuses the original inspection meshes. Do not add its occurrence count to the master.

## Clearance and checks

| Result | Front | Rear |
| --- | ---: | ---: |
| Lowest sampled tire distance | 2.52 mm at the side frame | 8.17 mm at the sill |
| Hub displacement at minimum | +50 mm with that wheel outside the turn | +50 mm |
| Earlier rigid vertex samples | 17.54 mm | 23.83 mm |
| Individual wheel poses | 520 | 32 |
| Left/right combinations | 1,040 | 256 |
| Valve and sensor rotation samples | 62,400 | 3,840 |
| Spoke rotation samples | 6,240 | 384 |

The two studies use different motion and distance methods. The earlier wheel-height translation left out lateral and longitudinal wheel movement. The new minima use triangle distance from the tire casing mesh to the body shell and frame. The distances do not include tire deformation or manufacturing tolerances. The front gap is particularly sensitive to hardpoint error. We left the modeled side frame and sill in position. Measure both gaps on the actual car before relying on the result.

### What moved and what changed

- Both tie rods attach to one translating rack. The steering arm location and travel were fitted simultaneously to the two PS-2 wheel angles at the static height. The rack axis follows the modeled saddle. Its center spacing uses the rack study as a scale reference. The separate hydraulic and pinion assembly remains outside this collision model.
- Each front arm rotates about the line between its inner pivots. The solution preserves arm radius, tie-rod length and the upper strut seat while satisfying hub height. The strut telescopes and the coil changes axial span. A revised forged tie end clears the inside of the wheel. The pressed front arm clears the rotor and shield. The stabilizer passes under the rail. Changes also cover the arm bushing seat, upper spring seat and bellows.
- Each rear knuckle satisfies four link lengths, the upper wishbone hinge plane and the requested hub height. The two arms of the upper wishbone join two inboard bushings on one axis. The lower damper eye follows the rear lateral link. Revised sections clear the front lateral link support, lower eye, stabilizer link and rear wheel barrel. The lower fork, carrier, shock tabs and ball studs remain simplified.
- Each bar end rotates around the common bushing axis to preserve its drop-link length. The two half-bars can twist relative to one another at the centerline. The solver checks shared rack position and torsion-axis continuity across left/right combinations. No force balance, bushing stiffness, spring rate, mass transfer, hydraulic response or tire deformation is solved. Steering wheel rotation maps linearly onto the fitted rack stroke.

The collision test moves the groups at every wheel pose, rebuilding the stretched spring mesh. It compares groups with different motions, including the wheel, suspension, shell and frame. The report lists all returned contacts by part pair. Retained contacts are the common clevis and strut, loaded rubber seats, bushing and sleeve interfaces, boots, retaining lands and spring pads. [The test](../scripts/report-linked.mjs) rejects unexpected pairs. The individual poses are reused across independent height combinations. The rotation pass checks the five valve and sensor components every 3° and the five spokes every 6° over their repeating 72° pattern. These are discrete samples.

Both the Blender source and a clean GLB import passed 552 wheel and barrel replay checks, including endpoint checks for the tightest tire gaps. At neutral, both returned the same surface pair IDs across 1,499 inspected occurrences with 1,365 surrounding meshes. Each passed 38,974 directional probes at the part and direction level. There were 31 reverse-facing first hits in the source and 42 in the import. No inconsistent winding, nonpositive volume, boundary, self-crossing, degenerate face, isolated part or disconnected group was flagged. A 2 mm adjacency test does not demonstrate physical retention.

## Joint evidence register

All coordinates are study millimeters with X left, Y aft, Z up. Mirror X for the other side. These rows track the original 14 pivot references per side. No unsurveyed 3D point is treated as a measured factory coordinate.

| Joint | Current left study location | What was checked |
| --- | --- | --- |
| Front arm forward pivot | 465, −54, 264 | FS-3 longitudinal sleeve orientation. Location inferred. |
| Front arm rear pivot | 469, 304, 267 | FS-3 vertical bushing. Center and elastic response inferred. |
| Front ball | 740.27, 16.49, 275 | Projected from the modeled top center using 12°20′ kingpin inclination and 5°05′ caster from FS-2. Height inferred. |
| Steering arm | 711.77, 155, 339 | Lateral coordinate fitted. The tie ball center is 26 mm higher in this model. |
| Inner tie joint | 380, 168, 377 | Modeled rack saddle axis and assumed half span. Approximately ±75.00 mm rack stroke is a fitted result. |
| Rear damper eye | 519, 2840, 251 | RS-14 and RS-16 establish the lower attachment. Center estimated. |
| Upper arm inboard | 387, 2740, 512 | Midpoint of two bushings at Y 2721 and 2759. Spacing estimated. |
| Upper ball | 724, 2731, 461 | RS-13 and 20252AJ00A show the ball and split arm. Socket section estimated. |
| Front lateral inner | 387, 2510, 307 | Modeled adjustment axis. RS-15 confirms the cam arrangement. |
| Front lateral outer | 696, 2640, 323 | The photograph and RS-15 show the end stud. Length inferred. |
| Rear lateral inner | 387, 2950, 320 | RS-16 and the replacement link show the bushed end. Center estimated. |
| Rear lateral outer | 704, 2785, 242 | Pin through the outer joint. Fork width and bore remain estimates. |
| Trailing inner | 560, 2464, 264 | RS-3 identifies the trailing link. Body pivot estimated. |
| Trailing outer | 676, 2708, 282 | RS-3 carrier connection. Eye and pin section estimated. |

- **Factory constraints.** Fore/aft axle separation is 2,740 mm and the two tracks are 1,550 mm. The steering control uses 3.2 turns between locks. The static-height solve reaches 38.4° inner and 34.1° outer by construction. They are calibration targets. The 24 mm dimension in PS-00097 refers to the illustrated local tie-rod installation setting. It does not give the center-to-center span.
- **Catalog proxies.** The front and rear stabilizer link center distances use 63 and 106.5 mm respectively. The FEBEST replacement listing supports the 12 mm bore and 34 mm bushing OD used at the rear upper arm. A reseller gives 12.3 and 34.3 mm for that same reference. The manufacturer values take precedence here. These are replacement-part data. No press fit, bolt grade or allowable clearance can be inferred.
- **Unresolved.** The rear model starts at zero toe, within the FS-2 tolerance but offset from the nominal 10 arcminutes of total toe-in. At +50 mm it predicts roughly 3.53° inward yaw per rear wheel. At −25 mm it predicts roughly 2.09° outward. This large change demands a measured toe-versus-travel curve. A front wheel can exceed its static alignment angle when the suspension moves. The modeled heights are test inputs, not verified bump or droop stops. Confirm the rear upper pivot spacing, lower fork orientation and jaw width, rack center at both locks, steering arm reach, side frame and sill sections first.

## Reproduce

Run `blender/scripts/linked_variant.py` through Blender MCP in the visible, fitted brake survey. It writes a disposable snapshot under `.work/motion`. Use Blender 4.5.3, Node 24 and Python 3.14 with NumPy, SciPy, trimesh and python-fcl 0.7.0.11. Run from the repository root.

```sh
python scripts/linked_sweep.py LH
python scripts/linked_sweep.py RH
node scripts/report-linked.mjs
python scripts/linked_spin.py LH
python scripts/linked_spin.py RH
blender -b .work/motion/source.blend --python-exit-code 1 -P blender/scripts/inspect_running.py -- --linked --angles
blender -b --factory-startup --python-exit-code 1 -P blender/scripts/inspect_running.py -- --viewer --linked --angles
blender -b .work/motion/source.blend --python-exit-code 1 -P blender/scripts/check_linked.py
blender -b --factory-startup --python-exit-code 1 -P blender/scripts/check_linked.py -- --viewer
blender -b .work/motion/source.blend --python-exit-code 1 -P blender/scripts/package_linked.py
npm run build
npm test
```

## Works Cited

Retrieved December 18, 2026 UTC. Images were examined for orientation and connection type. They were not scaled as orthographic engineering drawings.

- Subaru US service manual, [FS-2 / FS-3](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=1>), [RS-3](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=29>), [RS-13 to RS-16](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=39>), [PS-2](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=451>) and [PS-32, PS-00097](<https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=481>). See also [body datum checks](body-datums.md).
- Catalog drawings for [front](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/front_suspension.html) and [rear suspension](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/rear_suspension.html). Product photographs of [20252AJ00A](https://www.subarupartsdeal.com/parts/subaru-rear-arm-assembly-upper-right~20252aj00a.html), [20250AJ04A](https://www.subarupartsdeal.com/parts/subaru-lateral-link-assembly-rear~20250aj04a.html), [20254FG020](https://www.subarupartsdeal.com/parts/subaru-bushing-b-lateral-link~20254fg020.html) and [20250FG021](https://www.subarupartsdeal.com/parts/subaru-lateral-link-assembly-front~20250fg021.html).
- [Front 20420AJ000 link cross-reference](https://www.niparts.com/Fac/12FD49/ABS/260742.html) and [rear 20470AJ010 link cross-reference, dimension A](https://netexparts.co.uk/images/product/steering-suspension/steering-suspension.pdf#page=304).
- [FEBEST SAB-B9R1](https://febest.com.au/sab-b9r1-febest-arm-bushing-rear-upper-arm.html), [Spareto listing](https://spareto.com/products/febest-control-arm-trailing-arm-bush/sab-b9r1) and [alternate reseller dimensions](https://www.avaruosad.ee/en/spare-parts/product/Febest/SAB-B9R1/).
