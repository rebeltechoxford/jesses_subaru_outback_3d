# Phase 06 · Exhaust tool access and engine roll

Engineering preview · February 2010 US Outback 3.6R Limited · 20 December 2026

[Exhaust tool fit](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=drive#anatomy) · [Roll contacts](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=mounts#anatomy) · [Thread motion](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=threads#anatomy)

Select **Straight entry** to see the first blocked position measured from the seat. The red tool and amber neighbor show one detected contact. Select **Offset entry** where available to see the bare socket move around the collector. Use **Ratchet swing** to rotate the handle independently and **Wide** to see its surroundings. The number follows the factory drawing. The last location in the list temporarily hides the filter to test its effect at position 8. This comparison does not change the installed model.

[The new front mount](../documentation/phase06-joint.md) supersedes the original roll results. In **Engine roll**, select one of the four locations. **Contact** returns to the first detected crossing. The orange part moves relative to the blue surface. The red dot marks the location of the last clear sample immediately before contact. Neither assumed roll axis represents measured vehicle motion.

## What changed on the car model

The ten previous modeled nuts measured 15.59 mm across the flats. The [2010 Subaru exhaust catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/exhaust.html) lists ten 902370009 nuts for the 36D with 902370010 as replacement. [FA1 988-1092.10](https://www.ak24parts.com/en/spareparts/fa1-988-109210) and the [902370009 interchange](https://www.autodoc.parts/car-parts/oem/902370009) support a 14 mm hex. The modeled 19 mm lip diameter also follows the FA1 equivalent. The 9 mm hex height, 1.44 mm lip height, chamfers and plated finish remain estimates. The plated finish now extends over the lip. The original nut dimensions and coating need inspection on the car.

[Subaru EX(H6DO)-4 to -6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=239) identifies the front under cover and exhaust assembly. The comparison uses EX-02573 numbering, omits the front under cover and retains the installed header and its shields. Both bank castings, the cooler axis, filter and vehicle structure keep their prior positions.

## Results by fastener

| EX-02573 | Straight approach | Offset study |
| --- | --- | --- |
| 1, 2, 3, 9, 10 | Both sockets and the extended deep setup clear all 241 positions | No offset needed for the tested straight line |
| 4 and 6 | Runner, collector or shield blocks all three setups | Short socket alone clears a 30 mm lateral shift with at least 1.704 mm sampled separation after the initial axial segment |
| 5 and 7 | Collector or shield blocks all three setups | 25 mm lateral shift gives 0.986 mm with the short socket and 0.736 mm with the deep socket on the offset segment |
| 8 | The spin-on filter blocks all three approaches. The short socket first touches at 14 mm out. | With the filter omitted all three straight paths clear. The short ratchet configuration still has no free handle angle. |

The handle can clear even when the socket cannot get there. For example, a long extension at position 4 allows a full simulated handle rotation while its shaft intersects the runner. The short socket at position 4 has only 14 consecutive clear handle samples from 92° through 105°. At position 6 it has 12 from 77° through 88°. The model does not establish a usable ratcheting stroke or a connected insertion path with the handle attached.

## Tool geometry and limits

- [Ko-ken 3400M-14](https://www.worldimporttools.co.jp/c/maker/koken/koken17/1202762) is modeled with a 27 mm length, 19.5 and 18.5 mm outside diameters and 11 mm hex depth.
- [Ko-ken 3300M-14](https://www.yen-g.com/Product/3300m-14mm-koken/) uses a 55 mm length, 20 and 18 mm diameters and 16 mm hex depth.
- [3760-150 extension](https://www.kokentool.jp/SHOP/KK3760-150.html) uses a 150 mm length and 18 mm head. The model inserts 10 mm into the deep socket for 195 mm overall reach.
- [3753N catalog drawing](https://www.hermestools.eu/katalogi/1477_HERMES_KOKEN%20katalog%20EN.pdf#page=92) constrains the 200 mm ratchet length, 30.5 mm head width and 15.7 mm head thickness. The square drive stays keyed while the head and handle rotate. Internal mechanisms and release hardware are omitted.

The tapers, internal relief, 0.12 mm allowance per flat, extension shaft and grip contours are approximations. The socket mouth sits 0.40 mm away from the flange. This is a sampled rigid geometry study. It omits hands, torque, deflection and simultaneous socket rotation with a moving nut. It cannot tell a mechanic whether to remove the filter or establish a safe repair procedure. Position 8 warrants a scaled photograph of the filter, cooler and front outboard nut together.

## Verification and reproduction

The drive report covers 33 configurations, including the three filter comparisons. It records 7,953 axial positions and 11,880 independent handle orientations. The offset study retains the filter, uses 16 mm of initial axial withdrawal, tests a wider cylindrical envelope around each candidate offset and samples the remaining path at intervals up to 0.5 mm. Six paths passed. The minimum reported in the viewer applies to that offset segment only. Unlisted alternatives were either outside this search or did not pass it. The viewer displays the first detected interfering part per sample. Clear samples cannot exclude contacts between samples.

After regenerating and packaging the upstream asset, run the upstream materials and 520-pose sweep. Stage all installed packs with `scripts/check_systems.py`. Run `check_rh_seat.py`, `check_exhaust_threads.py`, `check_exhaust_drive.py` and `check_drive_offsets.py` in order. Run `check_mount_limits.py` against the completed mount report. Regenerate `system_pages.py`, build, and run the milestone, access and anatomy tests. The new nut geometry retained the 16,200 clear thread samples and the six exhaust seal contacts. The 3,640 wheel and engine states retained a 94.355 mm minimum to the wheel group. The separate mount findings below remain open.
