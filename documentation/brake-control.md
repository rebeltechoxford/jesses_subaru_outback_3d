# Phase 04 · Brake controls

**Digital model · 18 December 2026 UTC.** Jesse authorized the transition from suspension to brakes. The [Phase 03 watchlist](phase03-watchlist.md) remains open. This assembly is local to the booster. It has no verified body position, pedal kinematics, vacuum response or hydraulic pressure model.

[Assembled](../screenshots/brake-control-1350.png) · [Spread](../screenshots/bc-spread-1350.png) · [Pedal](../screenshots/bc-pedal-390.png) · [Reservoir](../screenshots/bc-tank-390.png) · [Blender source](../blender/systems/BrakeControls.blend) · [GLB](../dist/assets/brake-control.glb)

## Inspect

Open `#brake-control` or select **12 Brake controls**. Pick any mesh to highlight and identify the part. Choose Pedal, Rod, Booster, Cylinder or Tank to focus the view. Spread separates the groups for inspection. Reverse changes the viewing side and Reset restores the complete assembly. The BR links open the applicable Subaru sheet. Parts opens the related catalog. Wheel brakes returns to `#brakes` and Linked travel opens `#linked`.

## Evidence

The local origin lies on the rear mounting face of the booster at the rod axis. X points left, Y aft and Z up in Blender. The export uses metres with glTF Y up. Dimensions below are nominal. The drawing does not establish the installed position in the vehicle.

| Feature | Evidence | Treatment |
| --- | --- | --- |
| Booster face to clevis center | [BR-29, figure BR-00076](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=359) | 136.5 mm along Y at rest, checked in the GLB |
| Tandem cylinder | [BR-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=332) | 23.8 mm effective diameter modeled as a straight bore and tested in the GLB |
| Vacuum booster | [BR-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=332) and [BR-9](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=339) | 208 and 229 mm effective diameters. External shell, rolled seam, rod bellows and studs are estimated. |
| Sealed reservoir | [BR-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=332) and [BR-6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=336) | 205 mL reference only. Includes tank, retainer, two feed seals, filter and cap. Internal usable volume is unknown. |
| Automatic brake pedal | [BR-10](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=340) and [BR-40](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=370) | Reconstructed arm, broad pad, support, pivot and switch. Pedal height and free play require an installed reference. |

The [master cylinder and vacuum booster catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/brake_system_master_cylinder.html) lists 26401AJ000 superseded by 26401AJ002 and 26402AJ01A superseded by 26402AJ201. The [pedal catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/steering_system_cable/pedal_system.html) lists 36012AJ09A and the automatic pad 36015GA121. These references are for comparison. Actual installed revisions and supersessions need confirmation. Sources reviewed 18 December 2026 UTC.

## Checks and limits

The 157 mesh occurrences include individual grip ribs and visual details. They do not represent 157 orderable parts. The meshes are closed solids. Simplified adjoining castings, bolt heads, pads and molded features may overlap within an assembly. The spread positions are illustrative and are unsuitable for deriving removal order, tolerances or a service procedure.

Run [brake_control.py](../blender/scripts/brake_control.py) in the visible Blender session via MCP. Its output is an independent scene and a local copy. Then run these checks from the repository root with Blender 4.5, Node 24 and Python with trimesh, NumPy, NetworkX and python-fcl.

```sh
blender -b .work/control-source.blend --python-exit-code 1 -P blender/scripts/package_control.py
blender -b blender/systems/BrakeControls.blend --python-exit-code 1 -P blender/scripts/package_control.py
python scripts/check_control.py
npm run build
npm test
```

The source and packaged scene each passed the manifold, winding, volume and face checks. After welding seam vertices the export passed volume and triangle checks, proximity connectivity at 0.52 mm and local clearance checks around the pin, mounting studs and pivot cheeks. Proximity is a screen for detached geometry. The controls were exercised in Chrome at 390, 1024 and 1350 px, including selection, exploded views, reset, and switching to the existing wheel and travel studies. The Phase 03 regression suite used stored travel results. The unchanged suspension did not undergo a new dynamics run.

## Historical follow-up

See [the completed routing study](abs.md), [parking brake](epb.md) and [Phase 04 closeout](phase04.md). The original plan follows.

Trace both outlet circuits against [BR-7 and BR-8](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=337) and the VDC drawings. Establish the hydraulic unit port identities and bracket orientation before routing pipes. Register the booster and pedal against the firewall and steering column. Add wheel-speed sensors, leads, flexible hoses and attachments to the moving collision model. Confirm parking actuator and cable routing, then audit the previous wheel-end hardware and all connections. Retain the [watchlist](phase03-watchlist.md) through integration.
