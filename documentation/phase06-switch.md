# Phase 06 · Oil pressure switch and upper pan

19 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Switch section](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=switch#engine-oil) · [Contact open](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=switch&contact=open#engine-oil) · [Trace the feed](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=pan&rail=sense#engine-oil) · [Rear returns](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=pan&rail=drains#engine-oil) · [Measurements](../dist/oil-report.json)

## Change in the installed assembly

The previous solid pressure switch and mounting bridge contacted the front timing cover. The revised assembly mates to the upper pan. The mounting boss, port, switch shell, insulator and terminal retain their exterior part IDs. An estimated helical shank, oil inlet, diaphragm chamber and pierced spade replace the earlier solid shapes. Three new selectable parts represent the diaphragm, conductive spring and contact disk. The separate oil level switch remains in place.

![Switch section with contact open](../screenshots/oil-switch-open-1350.png)

Low pressure shows the contact against the housing. Pressurized opens the contact and flexes the center of the diaphragm while the rim stays in place. The lamp indicator assumes ignition on and intact wiring. The animation uses two endpoint positions. It cannot predict opening pressure, hysteresis, preload or deflection under load.

## Evidence

| Source | What it establishes |
| --- | --- |
| [US 2010 LU-14, drawings 02559, 02560 and 00129](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=285) and [ME-29](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=137) | Threaded switch with a liquid-sealed joint beside the cooler. The gauge uses the switch port in the upper pan. No hidden bore map is provided. |
| [2010 36D catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/oil_pan.html) and [switch photographs](https://www.subarupartsdeal.com/parts/subaru-switch-assembly-oil-pressure~25240ka040.html) | Upper pan 11120AA080, switch 25240KA040, molded insulator and pierced single blade. Check the physical car for any replacement. |
| [Subaru bulletin 02-162-15](https://static.nhtsa.gov/odi/tsbs/2015/SB-10093067-2280.pdf) | The later 041 supersedes 040. The thread pilot shown for 051 belongs to a different version. |
| [LU-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=273), [LU-8](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=279) | E11 pin 1 serves the warning lamp. The specification lists 14.7 kPa for the warning lamp and at least 980 kPa proof pressure. They are separate from the 160 kPa filter differential and the unknown pump relief setting. |
| [ST-07009 interchange](https://shengteng.de/index.php/de/produktansicht-32.html?article=st-07009&id=299) | Aftermarket 1/8-28 reference. The 26 mm hex, thread profile, engagement, internal stack and mounting coordinates remain estimates. |
| [ME-03422 and ME-03438](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214), [104-H6 photos 197–200](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=68), [209 and 210](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=70) | Upper pan, pump seats and ten sealed block interfaces. No view exposes the entire front rail or both internal rear outlets. |

## Seven upper-pan passages

The pan now has separate inspection volumes for suction, pump delivery, bearing supply, the proposed front sensing rail, coolant bridge and two rear gravity returns. The sense line runs from the left front transfer along the front wall to the switch. Both front seats register on the same pressure component in the block. A 3.0701 mm gap separates the modeled sensing and bearing passage surfaces inside the pan. This is a packaging result. The proposed circuit still needs physical tracing. Each rear channel starts under its block drain and opens into the upper pan cavity. These are free outlets inside the pan.

![Proposed sensing rail](../screenshots/oil-pan-feed-1350.png)

![Rear oil returns](../screenshots/oil-pan-drains-1350.png)

## Findings and regression checks

- The first build clipped the sensing elbow and extended the blade into the insulator. The joint now lies on a straight section, the blade meets the terminal stem and the upper-pan triangulation passes the Blender self-intersection screen. No detached exterior pieces were found. The 2,202 contact candidates include fitted joints.
- scripts/check_switch.py verifies the two front ports on one block component, two independent block returns, two free outlets, a 2.4 mm sensing probe, a 1.88 mm blade hole probe and 27 poses across 0.65 mm of illustrative motion. The 210 oil hardware candidates had no hard overlaps above 0.01 mm³. All 18 stationary fluid volumes passed the separate obstruction screen. Ten transfer interfaces and 13 nominal seal profiles still pass.
- The removal study moves the switch through 12 turns at 15° steps followed by straight travel to 45 mm. Straight withdrawal first touched the filter bead at 40 mm, with six flagged samples through 45 mm. A second 323-position study added 5 mm upward displacement over 15–30 mm after disengagement. It cleared with a modeled minimum of 0.6937 mm against the cooler mount during the initial turn. Neither path tests thread fit, wiring or tool clearance. Preserve both outcomes. This is unsuitable as a service procedure.
- Full sweep results include 520 neutral and 3,640 coupled corner poses with zero moving-corner contacts, coupled minimum 94.355 mm, 42 translation sensitivity cases, 360 case angles, 180 Blender frames, 721 timing angles and 2,163 valvetrain samples. The crank and chassis runs are separate. The 0.591 mm piston-plane margin, shifted ABS case at 1 mm, clevis and alternate-axis flags remain open. Filter extraction passed all 84 increments.
- The current engine contains 2,749 physical meshes. The whole vehicle viewer includes 6,600 selectable parts. The 28 oil inspection volumes are separate. Material audit covered 20 assets and 1,739 mapped geometries with 1,269,728 nondegenerate UV triangles.

## Rebuild

Follow [the oil baseline instructions](phase06-oil.md#reproduction). Run scripts/oil_layout.py against the saved undrilled inputs. Regenerate the exterior, package_engine, ez36_oil and ez36_galleries assets. Use the new exterior, hardware and inspection volumes together. The Blender workspace inspection is named BR | Phase 06 pressure switch.

Run check_engine, engine_fit, engine_roll, engine_motion, engine_mounts, check_engine_case, check_crank in Blender, check_valves, check_passages then check_wet_fit, check_oil, check_timing, check_timing_fit and audit_materials. Finish check_timing_fit before the Node suite reads the report. Run npm run build and npm test. Chrome tests cover oil, engine, passages, timing and anatomy. Desktop, phone and tablet widths are simulations. Physical iOS and Quest checks remain pending.

See [Phase 16](phase16.md) for further measurement work. Keep Phase 06 open.
