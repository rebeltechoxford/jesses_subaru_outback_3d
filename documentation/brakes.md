# Phase 03 • Brakes, pivots and wheel clearance

**Historical clearance record.** The [wheelhouse revision](wheelhouses.md) supersedes the counts, front seat height, inferred axis and viewer behavior below. The [archived report](https://github.com/rebeltechoxford/jesses_subaru_outback_3d/blob/12d5cc2/clearance-report.json) preserves the 144 original samples.

[Front assembly](../screenshots/brakes-1350.png) · [Rear assembly](../screenshots/rear-brake-1350.png) · [Spread](../screenshots/brake-spread-1350.png) · [Parking brake](../screenshots/parking-390.png) · [Pivots](../screenshots/pivots-390.png) · [Steering](../screenshots/steer-1350.png)

Open `#brakes` to compare axles and separate the caliper, pads, ventilated disc and hub. Select Rear for the internal parking brake. Choose Pivot centers for 28 estimated centers, including steering references. Open `#clearance` to see the tire, surrounding interference patches and sampled crossing points. Red indicates an intersection between meshes in this model. A clean sample cannot establish roadworthiness or minimum physical clearance.

## Hardware and evidence

The [2010 model lineup](https://www.centuryu.com/uploads/1/4/4/6/144698822/2010_outback.pdf#page=4) and the [front](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/front_brake.html) and [rear](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/rear_brake.html) parts catalogs identify the 3.6R package. The [US service manual BR-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=332) distinguishes the 17-inch front brake and ventilated rear from the smaller alternatives. [BR-4/5](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=334) show the sliding calipers, pin boots, clips, shields and parking hardware. These are the nominal new component dimensions in millimeters.

| Feature | Front | Rear |
| --- | --- | --- |
| Rotor | 316 × 30 | 290 × 18 |
| Piston bores | 2 × 42.8 | 1 × 40.4 |
| Pad | 130 × 53.5 × 11 | 95.5 × 34.8 × 11 |
| Disc reference | 26300AG02A | 26700AJ010 |
| Estimated overall height | 57 | 63.5 |

The rear has a 190 mm drum with 165.8 × 30 × 2.8 mm linings from [PB-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375). The view includes shoes, hold-downs, adjuster and return springs. It omits the remote electric actuator, cables and hydraulics. Dimensions for simplified castings, pads, vane patterns, the 7 mm mounting web and other contours remain estimates. Spread is an inspection aid only.

- [Front disc photo](https://www.subarupartsdeal.com/parts/subaru-brake-disk-front~26300ag02a.html) and [rear disc photo](https://www.subarupartsdeal.com/parts/subaru-brake-disk-rear~26700aj010.html) informed the stepped hat, rear drum, five stud holes, two ejector holes and rear plug. The [front caliper photo](https://www.subarupartsdeal.com/parts/subaru-disk-brake-kit-pad-less-front-left~26292ag051.html) shows twin bosses, slide ears and an open bridge.
- [Brembo front](https://www.bremboparts.com/america/en/catalogue/disc/09-A870-11) and [rear](https://www.bremboparts.com/america/en/catalogue/disc/09-C662-11) replacement data and AYD [front section](https://aydtr.com/Uploads/media/NewtoRange/Passenger_Vehicles/2024/08/ayd-newtorangebrakediscs-august-2024.pdf#page=27) and [rear section](https://aydtr.com/Uploads/media/NewtoRange/Passenger_Vehicles/2025/02/ayd-newtorangebrakediscs-february-2025.pdf#page=42) constrain a 58 mm pilot and the estimated hat heights. Rear catalogs differ by about 0.6 mm. The modeled mounting faces are at ±816 mm for the hub and ±823 mm outside the disc. The latter preserves the wheel offset. Confirm the actual stack before using any clearance.
- In the running gear viewer, the older body wheel's placeholder brake meshes are omitted to prevent double rendering. The independent exterior study still carries its original simplified wheels. The brake study uses the same wheel meshes and lug centers. It does not modify the rack-local steering assembly.

## Pivot checks

[FS-2/3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=1), [FS-22](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=21) and [replacement arm photographs](https://www.ebay.com/itm/157406890881) support a stamped, branched arm with a fore-aft sleeve, vertical rear bushing and outer ball joint. The front axis from the estimated top center to the revised ball center now projects to 5°05′ caster and 12°20′ kingpin inclination. Those two angle checks constrain a line. They cannot establish a unique joint height. The model assumes Z 275 mm. The left and right steering arms use mirrored outer positions, with a 155 mm rearward station. The inner tie-rod seats are estimated from the modeled rack saddle.

[RS-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=29), [RS-10](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=36), [RS-15](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=41) and [RS-16](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=42) locate the trailing link on the subframe, show the outer ball joint of the front lateral link and place the damper eye and stabilizer on the rear lateral link. The revised upper and forward lateral bushing centers are between their corresponding pairs of Phase 02 subframe ears within 0.001 mm in the files. All ten upper seat axes and 20 stud axes agree across the models. The diagrams lack a full XYZ survey. Inner and outer points remain estimates, including the four rear centers that agree with the model. See [body registration assumptions](body-datums.md).

## Sampled clearances

[Blender checks](../blender/scripts/check_clearance.py) produce the [complete report](../clearance-report.json). The tests use triangle intersections. They cannot detect full containment, measure a safety margin or predict deflection. The initial run found intersections at the caliper brackets, front ball joints, arm and stabilizer. After reshaping the carriers, moving the ball centers along the specified axes and revising the arm and bar paths, the following screens passed.

- Static tires and barrels against running gear, excluding the sensor group. The separate packaging check permits only valve stems and grommets to cross the undrilled rims.
- Rotor surfaces against pads, carriers, shields, suspension parts in the test and rear shoe hardware. The spoke surfaces clear the caliper, pad and shield meshes at 12 angular positions per wheel over one repeating 72° sector.
- At zero height offset, the tires and barrels clear the tested arms and stabilizers. The front wheels also clear representative tie-rod geometry at 17 steering positions per side. The sampled tie rods clear the arms and stabilizer. The check uses each side's constant rod length independently. At lock, the two estimated rack displacements differ by about 0.13 mm. Intermediate angles are interpolated independently, so this is not a coupled steering solution.

The [factory steering table PS-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=451) gives 38.4° inside and 34.1° outside for 225/60R17. Each front wheel uses 17 angles and four vertical offsets. Each rear wheel uses only the straight position and the same heights. Heights are illustrative rigid offsets. The body check uses the tire surface against the exterior and structural meshes at each position.

| Wheel offset | Samples | Body hits | Structure hits | Either |
| --- | ---: | ---: | ---: | ---: |
| −25 mm | 36 | 28 | 18 | 28 |
| 0 mm | 36 | 28 | 18 | 28 |
| +25 mm | 36 | 28 | 18 | 28 |
| +50 mm | 36 | 26 | 20 | 28 |
| Total | 144 | 110 | 74 | 112 |

Both fronts clear at straight ahead and static height. At steering angles the simplified floor, inner front surfaces, apron, rails and tabs intrude. The rear liner intersects both tires at every sampled height, including static. Some samples intersect multiple groups. The viewer draws a subset of crossing points on the offending surfaces. These findings apply to the model only. Keep them open until wheel wells, underbody registration, the actual pivot locations and rack travel can be checked. Full bump, rebound, tire distortion, hose routing and loaded steering motion remain outside this preview.
