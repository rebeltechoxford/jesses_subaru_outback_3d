# Thermal surface materials

The [front exhaust study](front-exhaust.md) extends this rear assembly to the cylinder head flanges. The scope notes below concern the rear package.

## Installed H6 finishes

Open `#epb-exhaust` for the [installed assembly](../screenshots/finish-overview-1350.png). **Lift shields** removes the four covers from the view. In the selector, choose one of seven installed details and use **Show context** or **Reverse**. The two separate optional samples remain under **Optional samples**. Original photos stay on the source sites.

The [2010 H6 manual, EX-2 and EX-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=237) distinguishes the upstream converter covers from the [chamber, rear pipe and mufflers](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=238). The [3.6R exhaust catalog](https://subaru.oempartsonline.com/v-2010-subaru-outback--3-6r--3-6l-h6-gas/exhaust--mufflers) also calls out front pipe and converter covers separately. There is no upstream converter mesh in the current rear exhaust study. Do not treat the center chamber as a converter.

| Component | Applied appearance and basis |
| --- | --- |
| [Front tunnel cover](../screenshots/finish-front-1350.png) | Pale pressed sheet with folded edge. [EI-25](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=280) item 1, [OBK CVT/5AT cover 59024AJ01A](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/under_cover_exhaust_cover.html) and [2013 3.6R underside photos](https://bringatrailer.com/listing/2013-subaru-outback-3/) near the twin pipes. |
| [Tank cover](../screenshots/finish-center-1350.png) | [BS-28](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010-2014%20Legacy%20Outback%20BM%20BR%20Body%20Repair%20Manual%20%28L2460BE%29.pdf#page=28) item 8 and [FU-58](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=57) distinguish the non-turbo center shield from both fuel tank protectors. Used pressed metal on the cover with a folded finish on the ribs and tabs. Finish inferred from adjacent shields. Fasteners and tank protectors retain their own finishes. |
| [Left](../screenshots/finish-LH-1350.png) and [right](../screenshots/finish-RH-1350.png) muffler covers | [EI-25](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=280) and [catalog drawing 1](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/under_cover_exhaust_cover.html) identify separate covers 59024AJ02A and 59024AJ03A. The front sheet finish is an estimate for both. The available underside views do not show their full faces. |
| [Chamber](../screenshots/finish-chamber-1350.png) | [2011 3.6R underside](https://bringatrailer.com/listing/2011-subaru-outback-4/) and [2013 3.6R chamber](https://bringatrailer.com/listing/2013-subaru-outback-3/) show transverse ribs, a raised seam and localized discoloration. Six pressings and spots use a normal map. The simplified cylindrical envelope remains a geometry estimate. |
| [Rear tube and split](../screenshots/finish-tube-1350.png) | [2013 3.6R rear assembly](https://bringatrailer.com/listing/2013-subaru-outback-3/) shows exposed pipe with mottled finish. Applied distinct heat tint, darker welds and flange surfaces. Retained separate fasteners. |
| [Mufflers](../screenshots/finish-silencer-1350.png) | [Used right 3.6 L muffler](https://www.ebay.com/itm/276816619612) shows a light rolled shell with seams, discoloration and bright outlet. The left finish is inferred by symmetry. |

These references establish component identity and broad appearance. Exact alloy, coating, factory roughness, oxidation and Jesse’s installed condition remain unverified. The photos show other cars. No woven tape or deep dimple texture was assigned to the installed parts.

### Reproduce the installed materials

1. Generate twelve 512 px maps with `python -B scripts/h6_surfaces.py`. Keep the maps separate from the sample library.
2. With the mount and parking scenes present in visible Blender, run [h6_finishes.py](../blender/scripts/h6_finishes.py) via MCP after regenerating the base geometry. It assigns UV coordinates, packs the textures and exports both GLBs and disposable copies.
3. Package the copies using the corresponding frame and parking scripts. Use `-- --frames-only` for the existing linked master. Reopen each package and run [check_h6_finishes.py](../blender/scripts/check_h6_finishes.py) in background Blender. Run linked sweep, pose report, both spin checks, ABS and parking regressions, register exports, build and tests.
4. For this pass the world-space triangle arrays were identical before and after material assignment for all 906 frame and 324 parking parts. All four main cover meshes and the 42 exhaust parts passed material checks. The full sweep results and remaining checks are in the [parking study](epb.md#clearance-evidence).

## Optional samples

Open `#epb-wrap` or select **Parking brake → Tank → Optional samples**. Switch between the two chamber finishes and the formed shield sample. **Installed view** places the sample among the existing parts. **Close-up** returns to surface detail. Use **GLB ↓** while a finish is selected to save all three samples together. Other parking views keep their original download.

| [Basalt twill](../screenshots/thermal-wrap-1350.png) | [Embossed alloy](../screenshots/thermal-foil-1350.png) |
| --- | --- |
| Diagonal three-over-three weave with fiber variation, four overlap courses per repeat and a helical UV seam | Staggered embossing, shallow rings, brush marks and patches of varying roughness |

The [DEI exhaust wrap sheet](https://www.designengineering.com/content/sell/Wrap-Ti.pdf) and [embossed aluminum reference](https://www.tmraluminum.com/market/embossed-aluminium-heat-shield/) informed the appearance. Both patterns are original approximations. The samples use the existing H6 center chamber and tunnel shield. They establish neither the equipment on Jesse’s car nor the construction of a particular catalytic converter. Surface relief uses normal maps. The samples add no thickness to the engineering geometry. Clearance reports and thermal performance are independent of these display choices.

## Reuse in Blender

Use **File → Append**, open [Thermal.blend](../blender/materials/Thermal.blend), then **Material**. Both materials are marked as assets. Open the library directly in Material Preview to inspect the three UV examples. A nominal 152.4 mm UV tile contains base color, tangent-space normal and packed roughness and metallic maps. Both non-color maps use linear data. The [portable GLB](../dist/assets/thermal.glb) embeds the six 1024 × 1024 PNGs. The viewer fetches it only when a finish is selected.

For a cylinder, unwrap the circumference to a whole number of U repeats. Choose the integer closest to circumference divided by 152.4 mm. For the twill, advance V by 0.25 over one revolution to join successive courses. For the foil, leave V level. Adjust the scale for different part diameters. The stamped shield uses a separate projection along its folded section.

## Rebuild

1. Run `python -B scripts/thermal_surfaces.py` with NumPy, SciPy and Pillow. The seeded surface generator writes maps to the local work folder.
2. With the parking scene present in visible Blender, run [thermal_materials.py](../blender/scripts/thermal_materials.py) via MCP. It creates a separate sample scene and exports the GLB and disposable source copy.
3. Run [package_thermal.py](../blender/scripts/package_thermal.py) in background Blender on `.work/thermal-source.blend` and again on the isolated library. Verify both assets and all packed images. Run `npm run build` and `npm test`. Inspect both views at mobile, tablet and desktop widths.
