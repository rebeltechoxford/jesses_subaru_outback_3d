# Phase 06 · Lower crankcase and upper pan interface

**20 December 2026 · Inspection preview**

[Underside at cylinder 2](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p2&bearing=bays&cycle=80#engine-crank) · [E12 paths at cylinder 4](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p4&bearing=tools#engine-crank) · [Opening and seal checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/case-windows.json) · [Socket sweep](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/rod-fit.json)

Opened all six crank bays in both the installed engine and the inspection model. Comparing the pan seal to the block exposed 1,244 mm² of unsupported sealant at four corners. Extended the casting there and verified full support in the sampled sections. In Inspect journals, choose a pin and open Underside to see the actual seal meshes and the moving rod.

The E12 paths view switches to one of three pair study angles. Green shows a clear simulated approach. Amber marks interference, and the dot marks the first case crossing along the axis. The tool test assumes the pan is absent. It does not demonstrate a removal procedure.

## What Subaru shows

- [Subaru ME-03422–23](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206), [ME-03424](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=207) and [ME-03437–38](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) show the underside, rod access and upper pan interface. [104-H6 photo 210](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) and [photos 215–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the openings and extension access on a physical engine.
- The 2010 New Car Information [block drawing ME-04340](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62), [angled rod section ME-04343](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=65) and [web drawing ME-04344](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=66) constrain the reconstruction. The scaled dimensions are estimates. The [HAZET 880-E12](https://www.hazet.de/en/products/hand-tools/nut-driver/socket/product/ean-4000896039197) provides the external socket envelope used in the [rod study](phase06-rods.md).

Photo 210 shows alternating offsets, open bays and material left at each main. The approximate gap to pitch ratio of 43 to 80 pixels gives 26.4 mm at the model pitch of 49.2 mm. The model uses 26 mm, 5 mm corner radii and alternating 81 and 94 mm lateral extents. These are working dimensions. The second bay ends early around provisional coolant centers at ±87, −73 mm. Reserving a 23.5 mm radius at both reduces its area from 4,528 to 3,369 mm².

## How the dimensions were checked

For reproducibility, the drawing estimates in `scripts/check_case_windows.py` use PDF page numbers starting at one. Coordinates below are in pixels from the upper left of each clipped, resized image. Render the clips with PyMuPDF in page points, preserve proportions and limit each image to 890 pixels on the long edge.

- Page 62, clip (49,161,555,404), scale 3. The projected six pitches span 403 pixels. The 125 pixel drop from the crank center to the lower face suggests 91.56 mm.
- Page 65, clip (210,360,490,627), scale 4. The projected deck span is 728 pixels. At an assumed 404 mm across the decks the 170 pixel drop gives 94.34 mm. The wrist pin (155,366), crankpin (372,433) and crank center (419,366) suggest 126.26 mm between pin centers using 45.5 mm of throw. The bolt line (755,634) to (833,688) differs from the rod axis by 17.54°. Retained the existing 125 mm and 17.5° as estimates.
- The illustrations have no dimensioned lower face datum. Moving the entire pan and oil system on this evidence would also change other installed interfaces. With the face at −106, −94.34 or −91.56 mm, the projected outer approach center for cylinder 1 A is at X 122.82, 108.14 or 104.64 mm. Cylinder 4 B gives −156.71, −137.43 or −132.84 mm. Even the centerlines remain outside the ±94 mm long ends. The inclined tool adds another 13.66 or 16.42 mm to the required half span. Leave the rails intact pending evidence.

## Geometry and seal checks

The previous floor closed the openings from Z −106 to −92 mm. `scripts/case_windows.py` cuts through to the cavity, keeping the side walls and bridges. It also shares the upper pan outline with `scripts/oil_layout.py`. Four additional shoulders up to 8 mm high support the outboard sealant. The shoulder profiles are inferred. Preserving the exact −106 mm datum before Blender export eliminated two rounding overlaps without relaxing the oil check.

| Check | Final export |
| --- | --- |
| Installed vs inspection castings | Zero nearest vertex deviation to six decimals on both banks. Each bank is one connected solid. |
| Floor and bridges | All six inset probes pass through 16 mm with zero residual volume. Both lateral probes at all seven bridge positions retain material. |
| Sealant | 1,244.443 of 3,204.763 mm² previously lacked block support. Zero unsupported area in the final block and flange samples at −105.95 and −106.75 mm compared with the bead at −106.35 mm. |
| Transfer seals | All ten midsections supported on the block. Closest gap to the openings is 2.3487 mm by the coolant pair. |
| Passage cores | Nearest coolant, pressure and return gaps of 9.7, 4.4 and 30.2325 mm. All 42 ports retained, no wet display contacts. Net cut discrepancy −3.64 mm³. |

These checks compare projected sections and solid intersections. They cannot determine gasket compression, casting strength or leak rate.

## Tool access

All twelve E12 envelopes now fit when seated, up from nine. Six straight approaches clear, up from zero. The 360-position crank checks, timing, valves, 213 oil hardware pairs, 42 ports, material audit and desktop and mobile viewer checks passed. Neither 3,640-position coupled wheel sweep found contact. Minimum wheel gaps stayed at 94.355 and 84.7503 mm. The earlier mount, bridge and brake pipe limits remain open.

| Cylinders | Pair angle | Clear approaches at that angle | Blocked at that angle |
| --- | ---: | --- | --- |
| 1 and 4 | 280.49° | 1 B, 4 A | 1 A on LH, 4 B on RH |
| 2 and 5 | 79.51° | 2 A, 5 B | 2 B on RH, 5 A on LH |
| 3 and 6 | 160.49° | 3 B, 6 A | 3 A on LH, 6 B on RH |

The one-degree sweep evaluates twelve axes through a revolution. Five approaches clear at 111 sampled angles each and cylinder 2 A at 84. No pair has a common angle for all four bolts. The installed and study cases agree at the paired poses for both the travel and seated envelope checks.

## Release verification

- Regenerated the passage and case exports. Compared the installed and inspection GLBs to the preceding revision. Geometry changes are confined to the two castings in each. In visible Blender the underside scene uses the exported banks, seals and internals.
- Ran the case window, passage, oil, wet fit, installed engine, rod, case, timing and valve checks. Six exhaust contacts retained, no detached engine meshes, 4,326 kinematic rows and 180 inter-body frames. The material audit found 1,737 mapped geometries with 1,363,820 nonzero UV triangles across 20 assets.
- Ran the engine motion and support sweeps and mount limit checks. The shell still touches the clevis ears at ±2.247° about the crank. About the mount pin, the coil reaches the bridge at +1.451° and the intake reaches the brake pipe at −2.9039°. Those limits are separate from wheel clearance.
- Built and ran npm tests plus the journal and anatomy browser suites at 390 and 1350 pixels and the engine suite at 390, 1024 and 1350 pixels. Checked all thirteen journal positions, eight views, persisted observations, export and return. Rebuilding after the sweep gave the identical app bundle. Published the tested preview to the existing restricted Site and confirmed its address and audience.

## Outstanding

No rod has two demonstrated straight approaches. The other six tool paths intersect the case walls. Check the actual extension, inclination, cap orientation, opening ends, port and seal locations and lower face height against a measured block. Two drawing estimates give 91.56 and 94.34 mm from the crank axis to the pan face. The model retains 106 mm until the datum is resolved. This preview cannot establish service access or leak tightness.

Next, trace the case bolts, washers, seats and removal dependencies using ME-03430–03433 and 104-H6 photos 219–221. Check the rear journal insert against ME-04340. Keep the brace and straight socket paths on hold for new evidence or a relevant geometry change.

[Crankshaft acceptance criteria](crankshaft-roadmap.md) · [Phase 16](phase16.md)
