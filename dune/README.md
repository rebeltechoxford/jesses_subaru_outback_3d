# Dune H6 • Cockpit preview

A private viewer build on a separate fork of the Outback Phase 11 preview. The original viewer stays independent. This is a visual concept. It has no structural analysis, collision safety validation or vehicle interface.

## Try it

* **Dash** shows the C127. **Keys** fills the view with the 15-button keypad. Tap Prev or Next for race, engine and touring screens. Lights switches the scene to night lighting. The indicators light the flanking display LEDs. The other accessory keys demonstrate switch states only. The visual demo opens with the ignition on and the engine running. To restart after switching off, select Park or Neutral, enable ignition and press Start.
* In **Driver**, **Radio**, **Dash** or **Keys**, select D or R at rest. Hold Gas and Brake to simulate changing speed. Hold PTT to see the radio change from RX to TX. No RF, CAN, powertrain or audio connection is present. All numbers are synthetic.
* Direct fragments are `#orbit`, `#cockpit`, `#driver`, `#dash`, `#keys`, `#radio`, `#midland`, `#side`, `#aerials` and `#rear`.

## Build from the fork root

Install the root dependencies and the extra build tools with `npm install --no-save --package-lock=false occt-import-js@0.0.23 three-mesh-bvh@0.8.3`. Download and extract *C127 USB* and *41400 15 BUTTON CAN KEYPAD 3 X 5 HORIZONTAL* from [MoTeC Technical Support](https://motec.zendesk.com/hc/en-gb/articles/14041810521871-MoTeC-STP-Files) into the same folder. Run `node dune/convert-motec.cjs path/to/extracted/folder`. This generates the ignored viewer mesh. The raw CAD stays out of the repository.

The [Midland GXT67 Pro](https://midlandusa.com/products/gxt67-pro-gmrs-5-watt-walkie-talkie) has a custom shell, dock, knob, antenna, grille and keys. For this private build, place the manufacturer’s [2000-square front texture](https://cdn.shopify.com/s/files/1/0531/2856/0817/files/GXT67_PRO_Front.jpg?v=1726509682) in `dune/midland.jpg`. The screen shows the channel in the photo. The shell depth and mounting are estimated. Each radio image is separate from the CC0 downloads and is excluded from Git.

Run `node dune/build.cjs --audit` and serve dune/build locally. After assembly the browser console reports the cage sweep. Run `node dune/build.cjs` again for a release without the audit dependency.

## Parts and limits

* The [C127](https://www.motec.com.au/products/C127) USB and [41400](https://www.motec.com.au/products/15%20Button%20Keypad) use the manufacturer mounting meshes at 1:1 in metres. The visible screen, key graphics, caps, switch mapping and simulated telemetry are original viewer additions.
* The [ID-5200A and supplied HM-232](https://www.icomjapan.com/lineup/products/ID-5200A/) use modelled geometry. The main body and controller match published dimensions excluding protrusions. Place this [ID-5200 front view](https://tomeidenshi.co.jp/online/feature/ID-5200/20260422173521_51553.png) in `dune/id5200.png` for the private build. The radio uses that family faceplate with a simulated US screen overlay. Mic, hanging lead, mounting and knob depths are estimated. Two flexible VHF whips and a GMRS stubby have deck mounts, leads and feed-throughs. There is no RF simulation or assumed connection to the handheld.
* Two [Mint racing buckets](https://mint.gg/free-3d-models/racing-bucket-seat) at 19,332 triangles each with custom six-point webbing and cam locks. Seat fit, slots, webbing and anchors are illustrative.
* Grab3D and Mint props were offered under CC0. Tripod legs and the extra pedal were filtered from the viewer. Lighting, gear, brackets, scale, seat placement and tube layout are visual approximations. The rear spare is copied from the donor model. The metal ripples are cosmetic TIG-style mesh details.

- [sports steering wheel](https://grab3d.com/models/vehicles/sports-steering-wheel/)
- [jerry can](https://grab3d.com/models/props/jerry-can/)
- [headlight](https://grab3d.com/models/vehicles/headlight/)
- [tail light](https://grab3d.com/models/vehicles/tail-light/)
- [work lamp](https://grab3d.com/models/tools/work-lamp/)
- [spotlight](https://grab3d.com/models/electronics/spotlight/)
- [side mirror](https://grab3d.com/models/vehicles/side-mirror/)
- [rearview mirror](https://grab3d.com/models/vehicles/rearview-mirror/)
- [automatic gear selector](https://grab3d.com/models/vehicles/automatic-gear-selector/)
- [car pedals](https://grab3d.com/models/vehicles/car-pedals/)
- [handbrake lever](https://grab3d.com/models/vehicles/handbrake-lever/)
- [shovel](https://grab3d.com/models/tools/shovel/)
- [toolbox](https://grab3d.com/models/tools/toolbox/)


## Checks

The final static cage pass compared 244 tube, joint and bead meshes against 5,694 other meshes. After world-space bounds filtering, 259 pairs received triangle-surface checks. There were zero surface crossings. This tests the assembled visual pose only. It does not test internal containment, self-contact at welded joints, clearances through suspension movement, seat or occupant fit, structural loads, weld integrity or the legality of a road conversion.

Browser checks cover desktop and phone camera presets, lights, driver controls, PTT, keypad selections, display changes and gear visibility. The fork is a preview.

## Startup preview

From the fork root, run npm ci --prefix dune and node dune/pack.cjs before node dune/build.cjs. The packer uses the full viewer's part selection and transforms, bakes average base colors and simplifies the chassis from 3,598,538 to 781,970 triangles in 101 batches. Standard mode loads this 4.56 MB file first, then two gear requests at a time. Use ?safe for just the chassis and cage with no accessory requests or environment map. Full detail loads the original textured assembly and remains the basis of the earlier static collision review. Simplification can change clearances and fine features. Standard mode has no independent collision certification.

The build repacks all 14 accessory GLBs for both modes before delivery. The 66 embedded images total 3,932,160 pixels instead of 276,824,064 (15 MiB vs 1,056 MiB as one RGBA8 copy, excluding mipmaps and other resources). Textures are limited to 512 px for cockpit color maps, 256 px for other colors and 128–256 px for material maps. Radio textures are capped at 1024 px. All original asset files stay in place. The build verifies buffer contents after repacking and rejects more than five million embedded accessory pixels. Standard mode also uses fewer weld segments, compact triangle indices and a lower display resolution cap.

Chrome desktop and phone layouts passed controls and camera smoke tests. Two deliberately failed chassis responses triggered the retry link and a successful reload. Switching to full detail loaded the original system files.
