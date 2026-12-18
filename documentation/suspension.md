# Phase 03 • Suspension preview

This is the first suspension preview. The [brake and clearance revision](brakes.md) supersedes the earlier hub planes, component counts, pivot layout and limits on steering checks.

[Axle overview](../screenshots/suspension-1350.png) · [Front mounting plate](../screenshots/front-mount-390.png) · [Rear mounting plate](../screenshots/rear-mount-1350.png) · [Expanded hub](../screenshots/hub-1350.png)

Open `#suspension` or choose Suspension from the system list. Choose Front or Rear, then Left, Both or Right. Left means the driver's side on this US vehicle. Select a mesh or choose an assembly in the list. Upper mounts reuses the Phase 02 seats. Hub and bearing separates the knuckle, bearing and hub along the wheel axis. Spread is a display control. The hub unit is represented with illustrative internal geometry. The view does not describe how to service it.

## Sources and modeling assumptions

| Reference | What it establishes |
| --- | --- |
| [2010 Outback SPC-6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/1.%20General%20Information%20Section.pdf#page=13) and [SPC-8](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/1.%20General%20Information%20Section.pdf#page=15) | 2,740 mm wheelbase, 1,550 mm tracks, front MacPherson strut and rear double wishbone |
| [Front FS-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=2) and [rear RS-3/4](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=29) | Strut, rear damper, arms, links, bushings and stabilizer layout |
| [Front DS-5 and rear DS-6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=184) | Hub unit and axle interfaces. Race diameters and internal details remain illustrative |
| [WT-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=47) and [WT-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=48) | P225/60R17, 17 × 7J, 100 mm pitch circle and +48 mm offset for this model, plus a valve and transmitter |
| [Body reference checks](body-datums.md) | Forward hole pair 13 spans 1,136 mm on BS-85, with a 1 mm conflict on BS-67. Pair 54 spans 1,069 mm. The separate 1 mm discrepancy in the transmission mount chain does not affect these spans |

The nominal tire radius is 350.9 mm before loading. The model places the wheel planes at ±775 mm and the nominal mounting faces at ±823 mm. The hub study omits the brake rotor stack. Its mounting face is a wheel reference plane pending an independent measurement of the brake and hub surfaces. Coil profiles, spring indexing, offsets from the forward holes to the other six holes, bearing internals, bracket sections and pivot axes remain estimates. No kinematics or wheel alignment is solved. The steering rack is still in its own coordinate system.

## What passed

The linked master reopens with 696 suspension meshes, 900 structure meshes, 644 exterior meshes and 738 separate steering meshes. The wheel check compares 20 stud axes to the earlier wheel lug centers in the wheel plane. The maximum difference is below 0.001 mm between model files. Ten upper fastener axes pass through the corresponding modeled seat centers. Four of those seat locations belong to factory pairs. These are internal consistency checks.

Static triangle tests against the four tires and barrels exposed both rear trailing arms crossing the barrels. After moving the arms inboard, only the valves and grommets cross the unperforated rims. The model lacks valve holes. Spokes, full suspension travel, steering lock, exhaust clearance and actual vehicle fit still require separate checks. An early rear cap occupied the same plane as the body plate. The current cap sits underneath it.

The Node 24 build and tests passed. Chrome checked the axle and corner selectors, all six detail choices, wheel visibility, hub separation, reset, body and factory dimension navigation and prior steering features at 1350 × 900, 1024 × 768 and 390 × 844. These are desktop browser viewports. Physical phones, tablets and headsets remain untested.
