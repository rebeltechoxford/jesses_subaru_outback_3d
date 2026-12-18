# Electronic parking brake · Phase 04 preview

Open `#epb` and choose **Actuator**, **Brackets**, **Cables** or **Drum**. In Cables or Drum choose a side and select **Closest**. Yellow marks the nearest pair of sampled surface points. Change travel to follow the gap from the cable to the knuckle or link stud. **Reverse** changes the viewing direction. **Real finish** restores materials. [Download the sweep](../dist/epb-sweep.csv).

## Tank installation and mounting checks

Open `#epb-exhaust` for the rear exhaust or `#epb-tank` for the tank. Choose any numbered mount for its contact marker and associated diagram. **Lift guards** hides the two lower protectors to reveal the bands, saddle and heat shield. Choose a clearance to see the two nearest points in yellow. **Hardware** adds context. [Mounts](../dist/epb-mounts.csv) records 15 estimated part centers in mm. [Gaps](../dist/epb-fixed.csv) records 20 static comparisons with point coordinates. [Sweep](../dist/epb-sweep.csv) records the moving spans. Coordinates use positive X left, Y aft from the front axle and Z up from the road.

[PB-00171 and PB-00173](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=378) show a remote drive on the right at the leading edge of the tank. Two clamp positions follow the leading run and four follow the outer paths. This corrects the earlier four-clamp layout that looped inward across the tank footprint. The right and left final cable supports retain the original exit axes. The front pair of actuator seats and rear isolated stay remain estimates. Bracket assignment, bolt axes and attachment to the body still need a measured section.

[H6 fuel system FU-05148](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=10) separates the two bands, two tank protectors and heat shield. [FU-04997 and FU-04998](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=57) place the shield in the tunnel between the protectors. [FU-05004](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=58) shows four band attachments. The pump and sender openings, pressed crown and stepped aft profile take visual cues from [an Outback-compatible tank photo](https://www.gastankdepot.com/isu3a-gas-tank-subaru-legacy-outback.html) and [an additional 3.6 L listing](https://bustedautoparts.com/legacy-outback-10-14-fuel-tank-2-5l-eng-w-o-turbo-10-12-3-6l-eng/).

## Tank size and capacity

[Subaru SPC-9](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/1.%20General%20Information%20Section.pdf#page=16) specifies 70 L for the US Outback 3.6 with the five-speed automatic. That capacity constrains the cavity. It does not determine the shell's width, length or depth.

| Reference or model | Dimensions in mm | Interpretation |
| --- | --- | --- |
| [Spectra SU3A](https://www.rockauto.com/en/moreinfo.php?cc=1503999&pk=7322516&pt=6268) | 1,041 × 787 × 343 | Replacement part, 0.040 in steel |
| [42012AJ01A listing](https://www.subarupartsdeal.com/parts/subaru-tank-complete-fuel~42012aj01a.html) | 1,176.02 × 876.3 × 279.4 | Item dimensions converted from inches. No vehicle datums supplied |
| Previous shell | 902 × 639 × 319 | 70.878 L gross, approximately 69.39 L inside |
| Revised shell | 926 × 673 × 315.667 | 73.523 L gross, approximately 71.99 L inside |

For a sensitivity check, scale the revised shell about its bounding center, mapping each published triple onto X, Y and Z in order. With all neighboring geometry held fixed, those trials touched 26 and 49 modeled parts respectively. [The report](../epb-report.json) names the contacts under `installation.dimensions.scenarios`. This rules out a simple rescale of this reconstruction. Neither catalog identifies the extremities included in each dimension or locates them on the car. A different profile or corrected neighboring geometry could change the result.

The original estimate left too little room for fuel after allowing for the shell. I widened the shoulders, revised the rear cavity and lowered the aft crown. For both estimates, subtract exterior surface area times 1.016 mm from the displaced volume. The wall thickness comes from SU3A and is an assumption for the original part. At 1.50543 m² the new first-order allowance is about 1.53 L. The remaining 1.99 L above nominal capacity has to accommodate internal hardware, trapped volume and vapor space. Usable capacity and production dimensions remain open pending a dimensioned section or scan.

## Exhaust and cable checks

[EX-02587](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=238), [center pipe](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=243), [muffler](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=244) and [EI-02711](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=28) guide the arrangement. [Branch pipe photo](https://www.ebay.com/itm/174440162612) and [H6 replacement assembly photo](https://globalmuffler.ca/products/subaru-outback-3-6l-2010-2015-manifold-converters-resonator-y-pipe-and-both-side-mufflers) support the bends and split into two silencers. The chamber, pipe diameters, branch heights, flanges and muffler bodies approximate a cold installation. The model ends at the previous tip references and excludes the upstream converters, hanger dynamics and thermal growth.

**First physical check** — the lower leading member of the rear subframe is only 4.969 mm from the modeled center pipe. Verify the pipe position, hangers and movement envelope before drawing any fit conclusions. The smallest sampled suspension gap to the exhaust is 13.844 mm at the right flange and anti-roll bar.

| Minimum modeled bend radius in mm | Left | Right |
| --- | ---: | ---: |
| Fixed casing | 76.812 | 70.463 |
| Moving span at +50 mm travel | 61.397 | 61.297 |

The route solver matches tangents at the last support. It evaluates curvature from the first and second derivatives on 4,097 parameter samples per curve plus the fixed spline knots. Both fixed minima occur at the first bend out of the actuator. The free spans tighten most at +50 mm. The sweep CSV records the radii for each pose. The JSON also gives the positions. A supplier minimum radius and loaded cable trace are still needed to evaluate the bends.

## Installed gaps

| Nearest fitted surfaces | Gap in mm |
| --- | ---: |
| Lower actuator bracket bolt to tank | 9.459 |
| Actuator assembly to tunnel shield | 39.196 |
| Left casing to shield front attachment | 9.718 |
| Left sleeve to tank | 12.677 |
| Right sleeve to tank | 10.847 |
| Exhaust to tank | 80.270 |
| Exhaust to lower protectors | 96.496 |
| Exhaust to tunnel shield | 33.121 |
| Exhaust to muffler shields | 63.818 |
| Exhaust to actuator assembly | 84.463 |
| Exhaust to fixed casing, left / right | 32.098 / 366.192 |

Apertures in the shoe plate and secondary web are specific to this installation. The tank, band and shield checks cover the installed preview. The base shell has a generic underfloor apron and a flat closing plane through the tank at Y 2315. The report logs these conflicts as `priorShellContacts`. The installation check trims only the part of `ref.apron1` aft of Y 1988 and substitutes the tank and covers for `ref.shield11`. The exhaust study also replaces generic rear closures `ref.apron2`, `ref.shield20` and `ref.shield21` with the installed geometry. The earlier body study retains its original placeholders. The detailed floor, rails, rear supports, liners and two aft muffler shields remain in the sweep. The ABS lines and sensor leads are included. Each of the 24 allowed contacts between the new assembly groups is checked by name. New tank meshes also have separate nonadjacent triangle checks.

The two central clip fasteners meet the shield attachment and band seat in this fit. Side clamp studs meet the rails, rear feet meet the support ribs, front band anchors meet the heel pan and rear ears meet the leading crossmember. The [mount table](../dist/epb-mounts.csv) checks mesh contact at all 15 interfaces, including the two cable glands. Each yellow marker is the mesh contact nearest the modeled part center. The axis is inferred from the part role. The three drive seats, six cable supports, four band attachments and two glands all have contact. Their reported centers are bounding-box centers, unsuitable as drilling coordinates. The drawings establish layout only. Fastener engagement, real sheet stack, fuel filler plumbing, exhaust movement, thermal expansion and loaded cable behavior remain unverified.

## Evidence and scope

| Reference | What it supports |
| --- | --- |
| [2010 US chassis manual PB-2, PB-00127](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375) | Drum inside rear disc, effective diameter 190 mm, lining 165.8 × 30 × 2.8 mm, primary and secondary shoes, operating lever, washer and retainer. Existing drum hardware remains the basis for the added parts. |
| [PB-3, PB-00212](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=376) and [PB-5 to PB-7](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=378) | One integrated two-cable actuator, upper and lower brackets, bushings, spacer, tank bracket, clips, electrical connection, cable passage and inner wire engagement. [PB-10](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=383) locates the release cap. |
| [2010 Outback catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/parking_brake_system.html) | 26002AJ00B covers August 2009 through March 2010 including the project build month. The catalog lists 26002AJ01E as its replacement. The unit installed on Jesse’s car is unconfirmed. |
| [Used assembly](https://www.ebay.com/itm/116557554898), [case underside](https://www.ebay.com/p/4008069636), [mounted bracket](https://www.ebay.com/itm/387766077559) and [26042AA030 clip](https://www.subarupartsdeal.com/parts/subaru-clamp-hand-brake-cable~26042aa030.html) | Family-level photographic references for case ribbing, side unions, sleeves, connector, offset stamped stays and crimped cable retention. Photos do not establish scale or revision. |

The separate [Blender study](../blender/systems/ParkingBrake.blend) contains 324 closed meshes, including four replacements for this view. Each side uses a copy of the shoe plate with a gland aperture and a copy of the secondary web with a lever pivot bore. The original parts stay in the earlier studies. [The neutral GLB](../dist/assets/epb.glb) includes the drive, mounts, casing, clips, ferrules and shoe connections. The viewer supplies neighboring hardware from the suspension and frame assets.

No new measured vehicle dimensions. The housing, stud patterns, seat depths, isolated mounts, bends, protective sleeves, clip stations, cable entry, inner guide and lever geometry are fitted estimates. The tank bracket still terminates at a provisional floor seat. The wire guide is a routing assumption. The actuator exterior and connector stub represent the sealed assembly. Motor internals, downstream harness, apply stroke, shoe force, cable friction, stretch, twist and holding performance remain outside this check. This is a geometry preview for inspection.

## Clearance evidence

The base [linked model](linked.md) replayed 552 wheel poses and 1,296 left/right combinations. Each front corner has 65 steering inputs at four heights. Each rear corner has 16 heights at 5 mm intervals from −25 through +50 mm. The wheel rotation pass covers 66,240 valve/sensor and 6,624 spoke samples. The smallest tire-to-structure gaps remain 2.5151 mm front and 8.1727 mm rear. Keep the [Phase 03 watchlist](phase03-watchlist.md) open.

The parking study tested both sides at all 32 rear poses, including the changing ABS lead and hydraulic hose. It rechecked the 4,224 rear rotation samples against the new geometry. Those samples are a subset of 72,864. Only the rear spans move. Each stays on its own side and connects the fixed casing to its own moving gland. Their independent poses cover the 256 rear combinations. Front running gear is longitudinally separate.

| Free span at +50 mm | Nearest surrounding part | Gap | Tire or rim barrel |
| --- | --- | ---: | ---: |
| Left | Link stud head | 8.178 mm | 23.785 mm |
| Right | Link stud head | 7.577 mm | 23.653 mm |

Both minima occur at maximum sampled compression. At −25 through +40 mm the nearest obstacle is the knuckle. The free span is a 291 mm estimated centerline, solved per pose with a cubic curve and rendered with a 5.25 mm casing radius. The distances are mesh results for that span, excluding its own assembly, with no safety margin or physical tolerance implied.

No unexpected cross-assembly surface contacts were found in the sampled poses. The test allows the casing ends at the crimp and fixed run, existing web contacts at the shoe, spring and bars, and intentional installation overlaps at the provisional floor seats, studs and rear support ribs. Mount penetrations need section measurements. Internal static fits have no exhaustive volumetric certification. Recheck against the installed tank, exhaust and heat shields and measure the cable bend radii and clip coordinates before any fit decision.

## Reproduction

1. Run the linked and [ABS](abs.md) regression with the project Python environment. Use the same NumPy, SciPy, trimesh and python-fcl installation for the parking study.
2. Run `python -B scripts/parking_routes.py`. In the visible Blender session with `BR | Brake survey` present, assign the generated `.work/epb/neutral.json` object to `routes` and execute [parking_study.py](../blender/scripts/parking_study.py) via MCP. The script regenerates only its separate parking scene and saves a disposable copy.
3. Run background Blender with `--python-exit-code 1 -P blender/scripts/package_epb.py` on `.work/epb-source.blend`, then again on the isolated package. Check the unique identifiers, manifold orientation, face areas and signed volumes.
4. Run `python -B scripts/parking_sweep.py` to generate the [pose report](../epb-report.json) and CSV. The script checks the allowed contacts and moving spans. Run `python -B scripts/parking_register.py` for the mount and fixed-gap tables. Run `npm run build` and `npm test` under Node 24. Check navigation, side selection, all travel values, reverse, isolation, highlighted gap and download in Chrome.
