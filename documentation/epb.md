# Electronic parking brake · Phase 04 preview

Open `#epb` and choose **Actuator**, **Brackets**, **Cables** or **Drum**. In Cables or Drum choose a side and select **Closest**. Yellow marks the nearest pair of sampled surface points. Change travel to follow the gap from the cable to the knuckle or link stud. **Reverse** changes the viewing direction. **Real finish** restores materials. [Download the sweep](../dist/epb-sweep.csv).

## Tank installation and mounting checks

Open `#epb-tank`. **Lift guards** hides the two lower protectors to reveal the bands, saddle and heat shield. Choose a clearance to see the two nearest points in yellow. **Hardware** adds context. [Mounts](../dist/epb-mounts.csv) records 15 estimated part centers in mm. [Gaps](../dist/epb-fixed.csv) records 12 static comparisons with point coordinates. [Sweep](../dist/epb-sweep.csv) records the moving spans. Coordinates use positive X left, Y aft from the front axle and Z up from the road.

[PB-00171 and PB-00173](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=378) show a remote drive on the right at the leading edge of the tank. Two clamp positions follow the leading run and four follow the outer paths. This corrects the earlier four-clamp layout that looped inward across the tank footprint. The right and left final cable supports retain the original exit axes. The front pair of actuator seats and rear isolated stay remain estimates. Bracket assignment, bolt axes and attachment to the body still need a measured section.

[H6 fuel system FU-05148](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=10) separates the two bands, two tank protectors and heat shield. [FU-04997 and FU-04998](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=57) place the shield in the tunnel between the protectors. [FU-05004](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=58) shows four band attachments. The pump and sender openings, pressed crown and stepped aft profile take visual cues from [an Outback-compatible tank photo](https://www.gastankdepot.com/isu3a-gas-tank-subaru-legacy-outback.html) and [an additional 3.6 L listing](https://bustedautoparts.com/legacy-outback-10-14-fuel-tank-2-5l-eng-w-o-turbo-10-12-3-6l-eng/). The [replacement catalog](https://www.finditparts.com/products/7982864/spectra-premium-su3a) lists 70 L and 1,041 × 787 × 343 mm. Those are aftermarket catalog values. The fitted envelope spans about 902 × 639 × 319 mm and has gross displacement of 70.878 L. Displacement includes shell, fittings excluded. The mismatch needs a vehicle scan or dimensioned drawing. No usable fuel volume, vapor space or internal geometry is verified.

| Nearest fitted surfaces | Gap in mm |
| --- | ---: |
| Lower actuator bracket bolt to tank | 9.459 |
| Actuator assembly to tunnel shield | 39.196 |
| Left casing to shield front attachment | 9.718 |
| Left sleeve to tank | 24.581 |
| Right sleeve to tank | 22.739 |

Apertures in the shoe plate and secondary web are specific to this installation. The tank, band and shield checks cover the installed preview. The base shell has a generic underfloor apron and a flat closing plane through the tank at Y 2315. The report logs these conflicts as `priorShellContacts`. The installation check trims only the part of `ref.apron1` aft of Y 1988 and substitutes the tank and covers for `ref.shield11`. The earlier body study retains its original placeholders. The detailed floor, rails, rear supports, liners and two aft muffler shields remain in the sweep. The ABS lines and sensor leads are included. Each of the 24 allowed contacts between the new assembly groups is checked by name. New tank meshes also have separate nonadjacent triangle checks.

The two central clip fasteners meet the shield attachment and band seat in this fit. Side clamp studs meet the rails, rear feet meet the support ribs, front band anchors meet the heel pan and rear ears meet the leading crossmember. The [mount table](../dist/epb-mounts.csv) checks mesh contact at all 15 interfaces, including the two cable glands. Its centers are bounding-box centers, unsuitable as drilling coordinates. The drawings establish layout only. Fastener engagement, real sheet stack, fuel filler plumbing, exhaust movement, thermal expansion and loaded cable behavior remain unverified.

## Evidence and scope

| Reference | What it supports |
| --- | --- |
| [2010 US chassis manual PB-2, PB-00127](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375) | Drum inside rear disc, effective diameter 190 mm, lining 165.8 × 30 × 2.8 mm, primary and secondary shoes, operating lever, washer and retainer. Existing drum hardware remains the basis for the added parts. |
| [PB-3, PB-00212](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=376) and [PB-5 to PB-7](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=378) | One integrated two-cable actuator, upper and lower brackets, bushings, spacer, tank bracket, clips, electrical connection, cable passage and inner wire engagement. [PB-10](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=383) locates the release cap. |
| [2010 Outback catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/parking_brake_system.html) | 26002AJ00B covers August 2009 through March 2010 including the project build month. The catalog lists 26002AJ01E as its replacement. The unit installed on Jesse’s car is unconfirmed. |
| [Used assembly](https://www.ebay.com/itm/116557554898), [case underside](https://www.ebay.com/p/4008069636), [mounted bracket](https://www.ebay.com/itm/387766077559) and [26042AA030 clip](https://www.subarupartsdeal.com/parts/subaru-clamp-hand-brake-cable~26042aa030.html) | Family-level photographic references for case ribbing, side unions, sleeves, connector, offset stamped stays and crimped cable retention. Photos do not establish scale or revision. |

The separate [Blender study](../blender/systems/ParkingBrake.blend) contains 282 closed meshes, including four replacements for this view. Each side uses a copy of the shoe plate with a gland aperture and a copy of the secondary web with a lever pivot bore. The original parts stay in the earlier studies. [The neutral GLB](../dist/assets/epb.glb) includes the drive, mounts, casing, clips, ferrules and shoe connections. The viewer supplies neighboring hardware from the suspension and frame assets.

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
