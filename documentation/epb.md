# Electronic parking brake · Phase 04 preview

Open `#epb` and choose **Actuator**, **Brackets**, **Cables** or **Drum**. In Cables or Drum choose a side and select **Closest**. Yellow marks the nearest pair of sampled surface points. Change travel to follow the gap from the cable to the knuckle or link stud. **Reverse** changes the viewing direction. **Real finish** restores materials. [Download the sweep](../dist/epb-sweep.csv).

## Evidence and scope

| Reference | What it supports |
| --- | --- |
| [2010 US chassis manual PB-2, PB-00127](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=375) | Drum inside rear disc, effective diameter 190 mm, lining 165.8 × 30 × 2.8 mm, primary and secondary shoes, operating lever, washer and retainer. Existing drum hardware remains the basis for the added parts. |
| [PB-3, PB-00212](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=376) and [PB-5 to PB-7](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=378) | One integrated two-cable actuator, upper and lower brackets, bushings, spacer, tank bracket, clips, electrical connection, cable passage and inner wire engagement. [PB-10](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=383) locates the release cap. |
| [2010 Outback catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/parking_brake_system.html) | 26002AJ00B covers August 2009 through March 2010 including the project build month. The catalog lists 26002AJ01E as its replacement. The unit installed on Jesse’s car is unconfirmed. |
| [Used assembly](https://www.ebay.com/itm/116557554898), [case underside](https://www.ebay.com/p/4008069636), [mounted bracket](https://www.ebay.com/itm/387766077559) and [26042AA030 clip](https://www.subarupartsdeal.com/parts/subaru-clamp-hand-brake-cable~26042aa030.html) | Family-level photographic references for case ribbing, side unions, sleeves, connector, offset stamped stays and crimped cable retention. Photos do not establish scale or revision. |

The separate [Blender study](../blender/systems/ParkingBrake.blend) contains 189 closed meshes, including four replacements for this view. Each side uses a copy of the shoe plate with a gland aperture and a copy of the secondary web with a lever pivot bore. The original parts stay in the earlier studies. [The neutral GLB](../dist/assets/epb.glb) includes the drive, mounts, casing, clips, ferrules and shoe connections. The viewer supplies neighboring hardware from the suspension and frame assets.

No new measured vehicle dimensions. The housing, stud patterns, seat depths, isolated mounts, bends, protective sleeves, clip stations, cable entry, inner guide and lever geometry are fitted estimates. The tank bracket terminates at a provisional floor seat pending the tank model. The wire guide is a routing assumption. The actuator exterior and connector stub represent the sealed assembly. Motor internals, downstream harness, apply stroke, shoe force, cable friction, stretch, twist and holding performance remain outside this check. This is a geometry preview for inspection.

## Clearance evidence

The base [linked model](linked.md) replayed 552 wheel poses and 1,296 left/right combinations. Each front corner has 65 steering inputs at four heights. Each rear corner has 16 heights at 5 mm intervals from −25 through +50 mm. The wheel rotation pass covers 66,240 valve/sensor and 6,624 spoke samples. The smallest tire-to-structure gaps remain 2.5151 mm front and 8.1727 mm rear. Keep the [Phase 03 watchlist](phase03-watchlist.md) open.

The parking study tested both sides at all 32 rear poses, including the changing ABS lead and hydraulic hose. It rechecked the 4,224 rear rotation samples against the new geometry. Those samples are a subset of 72,864. Only the rear spans move. Each stays on its own side and connects the fixed casing to its own moving gland. Their independent poses cover the 256 rear combinations. Front running gear is longitudinally separate.

| Free span at +50 mm | Nearest surrounding part | Gap | Tire or rim barrel |
| --- | --- | ---: | ---: |
| Left | Link stud head | 8.178 mm | 23.785 mm |
| Right | Link stud head | 7.577 mm | 23.653 mm |

Both minima occur at maximum sampled compression. At −25 through +40 mm the nearest obstacle is the knuckle. The free span is a 291 mm estimated centerline, solved per pose with a cubic curve and rendered with a 5.25 mm casing radius. The distances are mesh results for that span, excluding its own assembly, with no safety margin or physical tolerance implied.

No unexpected cross-assembly surface contacts were found in the sampled poses. The test allows the casing ends at the crimp and fixed run, existing web contacts at the shoe, spring and bars, and intentional installation overlaps at the provisional floor seats, studs and rear support ribs. Mount penetrations need section measurements. Internal static fits have no exhaustive volumetric certification. Recheck with the fuel tank, exhaust and heat shields and measure the cable bend radii and clip coordinates before any fit decision.

## Reproduction

1. Run the linked and [ABS](abs.md) regression with the project Python environment. Use the same NumPy, SciPy, trimesh and python-fcl installation for the parking study.
2. Run `python -B scripts/parking_routes.py`. In the visible Blender session with `BR | Brake survey` present, assign the generated `.work/epb/neutral.json` object to `routes` and execute [parking_study.py](../blender/scripts/parking_study.py) via MCP. The script regenerates only its separate parking scene and saves a disposable copy.
3. Run background Blender with `--python-exit-code 1 -P blender/scripts/package_epb.py` on `.work/epb-source.blend`, then again on the isolated package. Check the unique identifiers, manifold orientation, face areas and signed volumes.
4. Run `python -B scripts/parking_sweep.py` to generate the [pose report](../epb-report.json) and CSV. The script checks the allowed contacts and moving spans. Run `npm run build` and `npm test` under Node 24. Check navigation, side selection, all travel values, reverse, isolation, highlighted gap and download in Chrome.
