# Phase 06 · Rear crankshaft seal guide and installer

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Guide seated](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&tool=guide&travel=24#engine-crank) · [Bolts seated](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&tool=guide&travel=44#engine-crank) · [Driver](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&tool=driver&travel=15#engine-crank) · [Section](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&tool=section&travel=34.5#engine-crank) · [Lip detail](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&tool=lip&travel=33#engine-crank) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/seal-tools.json)

Stage 5 of Crank install now shows the rear seal guide, two opposed fasteners, recessed installer and rigid seal. The cutaway follows the approach through the joined housing. The closest modeled seal-to-guide gap is 0.10 mm. The driver clears the casting by 0.78 mm. These are results for estimated tool shapes.

## Read the section

Under Crank and pistons, open Crank install and choose Rear seal. Guide advances the gold guide until it meets the crank face at 24 mm of slider travel. The opposed fasteners continue another 20 mm. Driver starts a separate 44 mm stroke with the orange seal. Switch between Driver, Section and Lip at the same stroke position. Section cuts the assembly through both fastener axes. The colors identify components. The cut surfaces belong only to this inspection view.

The [case fastener preview](phase06-case-install.md) establishes the preceding stripped assembly. The [seal and housing check](phase06-crank-installation.md) covers the moving ring against the case. This additional check covers tool fit. It assumes external support and leaves the installed geometry intact.

## Evidence and assumptions

The 2010 H6 [special tool drawings](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=129) identify guide 499597100 and installer 499587200. [ME-00570](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212) shows the guide attachment and installer after case closure. Compare the [Subaru tool tags](https://srs20assets.bosch-automotive.com/api/Subaru.service-solutions.com/Media/UserManagedItems/Documents/Global/Master_Index/en-US/WebPartZoneMain/Subaru%20Tool%20Tags-Sept%202022.pdf#page=17), [Subaru 104-H6 photo 220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) and [replacement crankshaft photo](https://subarak.pl/en/engine-block/1896-complete-crankshaft-for-subaru-h6-36-legacy-outback-tribeca-12200aa540.html). The photos do not establish the as-built center register or the tool dimensions.

The annotated factory view supports the two opposed drive plate bolts. Positions 0 and 4 are one opposed pair in the exported pattern. The code recovers the centers from both installed seats and compares them with the eight-hole map. The reconstructed 12 mm guide body reaches the existing seat planes. The hexes and seats come from the installed model. Shanks are smooth test solids. The 85.8 mm maximum guide diameter and the tapered edge are estimates.

The exported crank has a solid center. An inward post would intersect that solid. This trial puts the post toward the recessed driver. A photo of a replacement shaft suggests a possible central register. A 19 mm radius recess 7.5 mm deep cleared a separate 18 mm radius, 6 mm high test boss by about 1 mm. That alternate boss is absent from the installed model. A marked rear face and the actual tools are needed to identify the register and orientation.

The driver bears on the outer annulus of the rigid 86 × 103 × 10 mm seal model. Final contact occurs at local Y = 187 mm with the crank face at 189 mm. The tool planes follow the exported surfaces to within 0.00002 mm of those nominal coordinates after unit conversion. This corrects rounding only. No threads, clamp load, elastomer strain, actual sealing pressure or final seating depth were verified.

## Geometry checks

Run `python scripts/check_seal_tools.py` in the project geometry environment. It reads the installed engine, case, seam and internals. The 128 fixed pieces reduce to nine candidates in the rear tool envelope. The script writes `dist/seal-tools.json` and `dist/seal-tool-meshes.json`. Evaluate each 44 mm stroke at 0.25 mm increments including the endpoints. Check the guide and bolts against a continuous cylindrical envelope through the rear casting. For the wider driver, test the final 7 mm against the casting after bounding its aft extent. Intended contact occurs at the guide base, bolt seats and installer face.

| Tested pair | Minimum model gap in mm |
|---|---:|
| Rigid seal and guide | 0.100 |
| Fastener and crank opening | 0.309 |
| Seal and fastener | 0.415 |
| Installer and casting | 0.783 |
| Installer and crank outlet | 1.176 |
| Installer and guide | 1.299 |
| Installer and fastener | 1.610 |

The closest gap is small enough that measuring the real guide could change the result. The rigid model cannot determine how the sealing lip stretches. A 1 mm guide shift, 1 mm driver overtravel, inward post in the solid outlet and 0.5 mm off-axis seal all produced measurable intersection. No inference about oil retention follows from these checks.

## Replay and scope

The two 177-position studies found no unintended solid overlap at the tested interfaces. Four deliberately incorrect fits produced interference. Blender replayed 354 frames. The build, both regression suites and Chrome checks at 390, 1024 and 1350 px passed. Both 3,640-state coupled sweeps returned zero wheel contacts with minimum gaps of 94.355 and 84.7503 mm. The installed engine was unchanged.

The live Blender scene `BR | EZ36 rear seal tools` has ten solid sections. Frames 1–177 show guide and bolt travel. Frames 178–354 show installer and seal travel. Frame 316 gives the section at 34.5 mm on the second stroke. Browser checks include `scripts/test-seal-tools.cjs` and `scripts/test-crank-assembly.cjs`. The smaller browser sizes use touch emulation. Actual phone, tablet and headset checks remain open. The vehicle sweeps repeat the existing movement assumptions and do not validate seal compression or measured mount limits.

Confirm both tools on measured parts, including the direction of the guide post, center relief, drive plate bolt engagement, driver stop and lip behavior. No verified photos of both exact tools were available. Phase 16 retains the M7 thrust discrepancy, pressure wall, mount contacts, rod tool access, hardware validation and expert review. Phase 03 watchlist stays open. This preview does not authorize service.

Next in Phase 06, check the upper pan approach after piston installation. Trace the block-to-pan O-rings, sealing lands and bolt pattern against ME-03422, ME-03438, ME-03440 and Subaru 104-H6 photos 209–210. Check the path against the closed case and rotating group. Keep Phase 07 on hold until the Phase 06 acceptance review passes.
