# Phase 06 · Rear main web and crank outlet

**20 December 2026 · Inspection preview published to the existing private Site**

[Cast-in iron](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=insert#engine-crank) · [M7 with shaft](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=journalfit#engine-crank) · [Rear web](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=rearface#engine-crank) · [Seal and outlet](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=rearseal#engine-crank) · [Joint checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/rear-joint.json)

Rebuilt the rear web and seal housing. The split case and installed engine now share two sintered iron inserts around the rear main bearing. Corrected the seal from 76 × 104 × 10 to 86 × 103 × 10 mm nominal, opened the eight drive holes and relieved the rotating shaft shoulder. Each bank now has 0.809 mm of modeled clearance to the outlet, with a conservative 0.808 mm lower bound through rotation.

## Exploring the model

Choose **Crank and pistons** and open the case menu. **M7 cast-in iron** hides the surrounding alloy and shows the two inserts around the modeled bearing halves. **M7 with shaft** adds the last journal, tail and rear outlet. **Rear web** hides the drive plate to expose the ribs. **Rear seal** isolates the housing, shaft and seal. Orange identifies the subject until a part is selected. The insert is a permanently cast feature of each bank. The material boundary does not indicate a removal operation.

## Evidence

[2010 New Car Information, ME-04340](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62) identifies sintered iron cast into the journal area. The shading at the seventh web and its two holes informed the split inserts. Subaru [104-H6 photographs 219 and 220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) show the retained shaft, rear seal and bare shaft profile. [Photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) shows the open web. [ME-00570](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212) shows the rear seal and drive bolt interface. [Subaru part 806786050](https://www.subarupartsdeal.com/parts/subaru-oil-seal~806786050.html) gives 86 × 103 × 10 mm nominal for the H6. [Subaru Parts](https://www.subaruparts.com/oem-parts/subaru-rear-main-seal-806786050) cross-lists the rear seal.

[ME-101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) specifies the LH half as the one retaining the crank while separating the case. The rear seal comes out before lifting the crank. [ME-102](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) shows the split-face sealant. [ME-115](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=223) distinguishes #7 in its bearing table and depicts a rear feeler gauge in ME-00600, while the prose refers to a center bearing. The iron reinforcement alone cannot identify the thrust face. The model retains M7 with disputed status. No fit decision, installation depth or service clearance is derived from the mesh.

## Geometry revisions

- Split the already drilled web into keyed iron and surrounding alloy on each side. The same parts are present in the section and installed exports. Estimated dimensions follow the drawing silhouette scaled by the modeled saddle and M7 bolt centers. The iron uses the existing ground steel texture as a visual approximation.
- Recut the rear bore to the seal's catalog outside diameter. The modeled seal spans Y 177–187 mm. The housing continues from Y 181. The double lip is illustrative. No interference fit, fluid pressure, spring load or deformation is simulated.
- The first larger shaft land touched both banks at its front shoulder. The corrected model keeps the 37.99 mm tail radius until Y 177.5, reaches a 43 mm radius by Y 178.3 and clears the stationary faces before reaching the first lip. The eight plate openings continue through the signal disc and into the outlet as estimated blind holes. The drive bolt threads and shaft recess still need physical evidence.
- Replaced the twelve round radial spokes with diagonal braces and two ladder patterns. The converter ears remain registered to the existing transmission pack. The twelve modeled seats have through bores. Their pattern, dimensions and the lower web division remain provisional. The shared rear assembly must be partitioned before the case separates.

## Intersection audit

Volumes below are sums of independent pairs, in mm³. They are not a total displaced volume. The baseline was commit 91dc9e6. The final comparison uses each shipped GLB in the same local frame.

| Interface | Before | After |
| --- | ---: | ---: |
| Bell flange against each bank | 7,678.39 | 0 |
| Ribs against each bank | 12,682.70 | 0 |
| Twelve pads against each bank | 6,930.39 | 0 |
| Seal housing against each bank | 9,775.18 | 0 |
| Seal against each bank | 6,918.92 | 0 |
| Bell flange against upper pan flange | 1,431.67 | 0.009348 |
| Ribs against upper pan flange | 793.23 | 0.001539 |
| Pads against upper pan flange | 673.40 | 0.001189 |

At the pan, the exported mating faces differ by 0.0000149 mm at Y 181. At Y 193, the transmission and engine exports differ by 0.00000465 mm after conversion from separate coordinate systems. The raw bell face pair measured 0.044133 mm³. The checker records each raw pair and registers only that common plane within 0.00001 mm. All other pairs retain their exported coordinates. The remaining maximum lies below the project's 0.01 mm³ review threshold.

## Validation

Both 3,640-position sweeps found no wheel contact. Closest gaps were 94.355 and 84.7503 mm. Tested 366 rear candidate pairs, twelve matched converter axes, eight drive holes, fourteen main bolts, five upper bolts, 42 ports, 208 oil pairs, 360 crankcase positions and the 720° cycle. The 1,760 mapped meshes passed the UV check. The rear seal has 2 mm to the signal disc. The largest residual after aligning the converter plane was 0.009348 mm³ at the pan flange.

The visible Blender review included 41 exposed parts at the rear and an isolated four-part view of the insert and bearing halves. The tested browser build passed the engine views at 390, 1024 and 1350 pixels and the new rear links, journal controls, observation storage and full-model selections at 390 and 1350. The release checkout matches all 107 distributed files after text line-ending normalization. The raw exterior GLB is distributed in lossless compressed form. The private deployment succeeded with the same URL and audience.

The full rotation check uses a circumscribed 256-sided envelope around the shaft profile. The static nominal rubber contact is separate. The clearance bound applies to the crankcase in this reconstruction. Each iron half has approximately 0.020 mm to the back of its modeled bearing. That gap represents the model's current display fit. It is unsuitable for selecting a bearing or inferring crush.

The lower M7 cross-bolt receiver remains 0.495 mm from the estimated pressure passage. After partitioning the material, the passage comparison recombines both solids for each bank. It checks the section copy independently. No additional pressure port or connection to another fluid appeared. The assembled model contains 8,362 parts, including the two new inserts. The pack comparison retains 15 previously reviewed cross-system contacts. Separate movement trials still encounter the isolator ears at ±2.247°, the LH bridge at +1.451° and a brake pipe at −2.9039°. A clear wheel sweep does not resolve those constraints.

## Rebuild and handoff

Use the existing local staging inputs described in the [upper joint notes](phase06-upper.md). Run `scripts/rear_joint.py` after `scripts/passages.py`. This stage requires Shapely 2.1 or newer for constrained triangulation on the iron-to-alloy surface at the oil drilling. The first fan triangulation lost UV area on export. The replacement preserves the port boundary. Build `ez36_case.py` before `ez36.py` and package the exterior. The rear stage supersedes the old bead-only cuts on the rear ring, pads and ribs. Verify the actual exported interfaces with `scripts/check_rear_joint.py`, along with the case, passage, timing, oil, material, crank and vehicle suites.

Confirm the insert contour, iron surface, seal lip, shaft shoulder, seating depth, case sealant path and actual bell pattern. The twelve existing mate axes remain estimates. M7 thrust remains disputed. The 0.495 mm oil wall, rod access, 0.71 mm alternator gap, intake height and mount limits still require evidence.

Next, trace the RH sealant path in ME-03431 and the RH separation sequence in ME-100–102. Partition the rear casting across the two banks and upper pan before animating any separation. Check that the LH half retains the crank and its bearings. Keep shaft support, shell identity and the rear seal as distinct states. Continue Phase 06 only.

[Crankshaft acceptance criteria](crankshaft-roadmap.md) · [Physical checks](phase16.md)
