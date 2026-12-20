# Phase 06 · Front mount hardware and movement

Engineering preview · 2010 US Outback 3.6R Limited · 20 December 2026

[Compare the factory datums](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/systems/mount-datums.html) · [Front mount hardware](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=joint#anatomy) · [Engine roll](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=mounts#anatomy) · [Full model](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/#anatomy) · [Test record](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/systems/sender06.html)

Select **Through bolt** and drag the slider to see the bolt move through the sleeve with its nut removed. Orange identifies the moving part. Try **LH long** and **RH long** with the mount installed. The viewer stops at the first sampled crossing, with the moving bolt in red and its obstruction in blue. The last two entries compare the same paths with the front mount unit removed. **Wide** frames the whole joint.

## Drawing and photo review

The [2010 catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/engine_mounting.html) and [A410001281 H6 inset](https://www.subarupartsdeal.com/resources/encry/diagram/spd/2020/large/7accc86082141e1c93e78b551440b69b/999df3a9b8d2eae1dde2f5e75011db41.png) identify M000353 as the transverse bolt. The [901000353 listing](https://www.subarupartsdeal.com/parts/subaru-flange-bolt-m10x97~901000353.html) specifies M10 × 97. The old pin was a centered 82 mm cylinder, 11.88 mm across, projecting through its head. The revised 97 mm length is measured under the head, from X +40 to −57 mm. The axis goes through the center of the sleeve. Using the new shaft midpoint as a pivot would shift it by 8.5 mm.

The two long M000354 bolts use the catalog M10 × 70 envelope. The 0101S*B and 0101S*C callouts identify 010110200 and 010110307. Their 20 and 30 mm shanks, the head profiles and the seating dimensions are inferred. The modeled 902370047 flange nut has a smooth bore. Mating threads, locking features and manufacturing tolerances are omitted.

[ME(H6DO)-44 and -45](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=152) distinguish the engine-side unit from its bracket. The [41022AJ01A photo](https://www.subarupartsdeal.com/parts/subaru-cushion-rubber-center~41022aj01a.html) shows the two fixing eyes and relieved rubber around the sleeve. [41032AJ010](https://www.subarupartsdeal.com/parts/subaru-bracket-complete-engine-mount-front~41032aj010.html) and [the reverse angle](https://e-subaru.pl/pl/poduszki-mocowania-silnika/3202-41032aj010-subaru-wspornik-mocowanie-lapa-poduszki-silnika-36-h6-legacy-outback-bracket-complete-engine-mount-front.html) show the ears and stepped bolt seats. The revised arm meets both fasteners. The earlier arm ended between the heads. Its three ribs now terminate on the casting and the shell instead of filling the same volume.

## Fit in the exported model

The estimated ear span is 80 mm outside, 64 mm inside. The outer body is 48 mm wide and the stationary sleeve is 64 mm long. These dimensions leave an estimated 8 mm on each side of the shell and 7.56 mm of exposed shank past the nut. A first fit brought the RH bolt into the back of an ear even with the unit removed. The rear outline was tapered to match the narrower upper ear visible in the photos. The resulting outline is a fitted assumption. The pin center, crank, engine and six exhaust ports retain their original registration.

[BS-86 and BS-87](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=86) constrain point 93. The two long shanks originally crossed the uncut upper bow and one reinforcing rib. Each now passes through an estimated 11.2 mm aperture, leaving 0.601 mm sampled clearance to those sheets. Both remain open sheet models. The contact between the formed cradle flange and bow is still provisional. The detailed retaining plate and captive threads need separate inspection.

The [joint audit](../dist/mount-joint.json) covers all 528 pairs within the 28 mount components and five engine-side pieces. Every part belongs to the same connected group. The audit found 38 touching pairs within 0.001 mm. The largest residual shared volume at the exported seating planes was 0.00828 mm³, below the 0.01 mm³ numerical threshold. The separate sheet test measures surface separation.

| Hardware | Sampled straight movement after release |
| --- | --- |
| Transverse bolt, nut absent | 107 mm clear, 0.147 mm minimum sampled gap |
| Nut | 24 mm clear on the smooth shaft |
| Two cover bolts | 36 mm clear each |
| Two short saddle bolts | 25 mm clear each |
| LH long bolt | First hits the transverse head at 12.5 mm |
| RH long bolt | First hits the transverse nut at 7 mm |
| Long pair with engine-side unit and transverse hardware absent | 75 mm clear each |

[Path data](../dist/mount-paths.json) cover 1,106 positions after seating at half-millimeter spacing, including samples beyond the displayed stops. These are unloaded comparisons. They cannot establish tool access, thread disengagement or a safe engine support and removal procedure.

## Independent spacing check

The [transverse comparison](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/systems/mount-datums.html) uses the point 72 width of 925 mm, point 78 width of 504 mm and elevations in BS-63 through BS-65. It combines those values with the BS-86 and BS-87 diagonals and offsets for the automatic. The same-side, parallel-pair interpretation yields a spacing of 96.81 mm from the front and 0.34 mm from the rear. The rear solution would put both seats on the right. Allowing ±0.5 mm independently on each printed dimension still leaves disjoint ranges. This tests rounding only. No vehicle tolerance is implied. Recheck the callouts and measure the car before moving either seat.

Regenerate this independent comparison with scripts/check_mount_datums.py and verify it with scripts/test-mount-datums.cjs.

## Coupled movement

The 33-part joint passed 528 pair checks and the viewer covers ten sampled paths. Across 7,280 coupled steering, suspension and engine states the nearest wheel gaps were 94.355 mm for crank roll and 84.7503 mm for support-line roll. The refitted shell first crosses the ears near ±2.25° of assumed crank roll. The other assumed axis still brings the LH coil into the bridge near +1.45° and RH runners into the brake pipe near −2.90°.

All three installed engine checks now follow the anatomy viewer and drop the 18 superseded pitch-guide parts. Superimposing the legacy guide would produce 42 mount contacts and false bolt-to-eye strikes. The current bracket is tested independently against the engine, moving support and adjacent parts. The [crank sweep](../dist/engine-motion.csv) and [support-line sweep](../dist/support-sweep.csv) each cover 260 states per side at seven roll angles. Both cross-check all 520 neutral-roll samples. The latter includes the moving arm and shell. Each minimum above concerns the wheel and suspension groups only. The [first-contact study](../dist/mount-limits.json) tests the fixed surroundings separately.

The 64 mm sleeve, 48 mm shell, ear profiles and cover seats are fitted estimates. Measure the loaded supports and actual engine movement, resolve the LH 15.14 mm diagonal discrepancy and check the coil and brake line registration. Smooth fastener paths omit torque, tools and loads. Keep the earlier vehicle and Phase 03 checks open.

## Reproduction

Rebuild the exterior and front study from blender/scripts/ez36.py. Package the engine with package_engine.py and run node scripts/pack-engine.cjs before checking installed assets. The structure generator applies bow06.py before exporting the frames. The reviewed build applied that same function to the prior unmodified frames-source snapshot and ran package_frames.py with --frames-only. Only two of 906 structural meshes and five of 1,184 exterior engine meshes changed vertex positions.

Run check_systems.py, check_engine.py, engine_fit.py, engine_roll.py, engine_motion.py, check_mount_joint.py, engine_mounts.py, check_mount_limits.py, check_support_sweep.py, check_mount_paths.py and audit_materials.py from scripts in the project Python environment. Regenerate system_pages.py, build, run npm test and check the desktop and mobile access and anatomy views. The earlier mount-limit report below documents the previous geometry.
