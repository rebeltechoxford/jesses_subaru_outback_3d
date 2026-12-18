# Thermal surface materials

Open `#epb-wrap` or select **Parking brake → Tank → Thermal finishes**. Switch between the two chamber finishes and the formed shield sample. **Installed view** places the sample among the existing parts. **Close-up** returns to surface detail. Use **GLB ↓** while a finish is selected to save all three samples together. Other parking views keep their original download.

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
