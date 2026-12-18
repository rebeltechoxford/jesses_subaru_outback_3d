# Body reference check • US Outback BR 3.6R / 5EAT

[Factory spans in the viewer](../screenshots/datums-1350.png) · [Rear pair](../screenshots/datum-rear-390.png) · [Right muffler shield](../screenshots/heat-RH-1350.png) · [Measurement register](../factory-grid.json)

## Coordinate system and confidence

The [Subaru L2460BE body repair manual, BS-63 through BS-65](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=63) defines the point numbers and the side sill flange reference line. [BS-84 through BS-87](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=84) constrain the cradle, suspension and transmission mount relationships. The vehicle-specific [US specifications, SPC-6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/1.%20General%20Information%20Section.pdf#page=13) give the 2,740 mm wheelbase, 1,550 mm tracks and 220 mm minimum road clearance.

Use Factory dimensions to select a pair. The line connects two real Blender mesh anchors projected through the assembly. The app computes the distance from the loaded GLB. Each width is a published relationship, and each fore-aft station is a projected distance derived from the table starting at 72. Heights use the sill joint. The model places 72 at Y −556 mm and the sill reference at Z 310 mm. Those two registration offsets remain estimates. The global axes point left, rearward and upward, with origin on the ground below the front axle. The minimum modeled structure height is approximately 220 mm. That alone cannot establish the sill height.

| Reference pair | Previous width | Revised width | What changed |
| --- | ---: | ---: | --- |
| 72 | 896 | 925 | Cradle front sockets and cups |
| 77 | 918 | 968 | Outer rear cradle sockets, rails and stays |
| 78 | 722 | 504 | Automatic rear transmission member and both wings |
| 88 | 1,146 | 1,250 | Forward stays of the rear frame |
| 89 | 872 | 948 | Rear frame leading mounts |
| 90 | 872 | 854 | Rear frame trailing mounts |

All values are millimeters. The [front tower table](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=67) gives 1,137 for 13, while BS-85 gives 1,136. The model uses the combined suspension table for consistency, with the 1 mm conflict left open. The #78 station uses the 72–77–78 chain. An alternate route through the front engine bracket in BS-87 gives a 1 mm difference. The 76 inner holes lack a full set of coordinates, so remain outside the 15-pair grid. The 93 points in BS-84 are sedan-specific and excluded. The [rear upper seat locations](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=72) distinguish the forward holes from the remaining estimated stud spacing. The original steering assembly remains separate.

The automated tests compare the exported anchors with the register and evaluate nine opposite-side diagonals from BS-65. The largest discrepancy is 0.581 mm. This is a consistency check on rounded factory dimensions, not a tolerance or a measurement of Jesse's vehicle. The 103 selectable points include 30 with factory pair references. Other bolt positions, bracket sections and physical fit remain estimates.

## Heat shields

The [service manual EI-25](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=280) shows separate handed rear covers. [EI-164/165, especially drawing EI-02525](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=420) confirms four fasteners per rear shield. The installed view places them beside the spare tire well, aft of the rear crossmember, with staggered bolt rows and stepped flanges. Scaling those relationships against the model's 854 mm rear cup spacing gave a narrower footprint than the replacement-item dimensions used in the previous pass. The two shields were rebuilt around those proportions. The illustration has perspective and carries no numerical shield outlines, so the footprints, thickness, heights and eight bolt axes are E. BS 86 constrains an exhaust cover mounting pair under the central tunnel. It does not dimension either rear muffler shield.

The nine main sheet meshes pass the closed-edge and hole-count checks. All six protective cover skins clear the other modeled groups in the triangle overlap check. This excludes their own hardware and does not evaluate missing exhaust pipes, vehicle damage or suspension travel. The [previous underbody notes](underbody.md) remain a historical record. No service manual pages are redistributed.
