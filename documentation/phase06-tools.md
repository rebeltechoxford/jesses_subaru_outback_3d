# Phase 06 · E11 harness and pressure switch tool fit

See the [cover and photo registration study](../documentation/phase06-cover.md) for the revised perimeter, 39 bolt locations and separate two-axis sweep. The counts here reflect the revised geometry.

Engineering preview for the February 2010 US Outback 3.6R Limited. The installed model has 8,345 selectable parts. Six new E11 parts share one set of meshes between Wiring, Engine and Electrical. The connector, terminal, conductor end, traced wire, tape and clip can be isolated or sliced. [Inspect the installed branch](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=loom#anatomy) and use Next to follow the terminal, clip and coil harness.

**The switch tool path remains blocked in the model.** A bare switch follows the earlier offset path with 0.694 mm minimum clearance. That simulation omits the tool and disconnected lead. A technician would need to reach the hex before any withdrawal. These studies cannot establish a repair procedure.

## Compare the profiles

[Subaru LU(H6DO)-14 and LU-02560](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=285), the [36D pan catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/oil_pan.html), [25240KA040 photographs](https://www.subarupartsdeal.com/parts/subaru-switch-assembly-oil-pressure~25240ka040.html) and [21311AA140 photos](https://www.subarupartsdeal.com/parts/subaru-oil-cooler-complete~21311aa140.html) establish the parts and their neighborhood. The oblique views do not settle center spacing, axis tilt, seal compression, cooler diameter or hex width. The model retains the previous 26 mm estimate and parallel axes. I found no dimensioned Subaru CAD for this interface.

Red shows a tool intersecting one or more surfaces. Orange marks affected parts. A blue tool has no detected surface crossing at the selected sample. The slider samples every millimeter for straight approaches and Next jumps between landmarks.

| Open a study | Main dimensions in mm | Seated result | Approach or registration |
| --- | --- | --- | --- |
| [Original straight proxy](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=socket#anatomy) | Ø34 × 56 | 12 contacts | One static envelope |
| [Ko-ken 4300H-26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=special#anatomy) | Ø35 to 27, 57 long, 19 hex depth | Mount and first four cooler plates | All 161 positions blocked |
| [Ko-ken 4300M-26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=deep#anatomy) | Ø35 to 32, 77 long, 27 hex depth | Nine cooler and three filter surfaces | All 161 blocked |
| [Stahlwille 540/26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=foot#anatomy) | 45 wide, 47 long, 8 jaw thickness, 27.6 offset | RH crankcase at 0° | All six hex positions blocked |
| [4300H-24 comparison](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=small#anatomy) | Ø32.5 to 27, 57 long, 17 hex depth | Five cooler surfaces | 140 blocked. Only 118–138 mm clear |

The [4300H table](https://yaretools.com/en/shop/applications/automotive-tools/1-2-socket-for-oil-pressure-switches/) and [section drawing](https://yaretools.com/wp-content/uploads/2026/03/4300H-s-768x768.webp), [4300M catalog](https://koken.in/wp-content/uploads/2024/03/KOKEN_202308ENSP.pdf#page=110) and [540/26 product drawing and photos](https://stahlwille.com/en_us/products/detail/886718) constrain these reconstructions. Internal radii, bevels, taper stations, the crowfoot jaw outline, neck and 0.12 mm allowance per flat are estimates. [Aftermarket listings](https://www.sparepartstore24.co.uk/oen-25240ka040) include a 24 mm wrench size. That comparison omits the installed switch because its modeled hex would not fit. No substitute part or tool is recommended.

## Where contact occurs

The tool mouth sits 2 mm outboard of the seat at crank-local (−164, −166, −119) mm. Both 26 mm sockets overlap the cooler at 0–46 mm out. The switch socket touches the filter from 23–118 mm and the chain-case seal and aluminum cover from 108–160 mm. The deep socket reaches the filter at 0–118 mm and the seal at 94–160 mm plus the casting from 96–160 mm. Removing the filter geometry alone cannot resolve the seated interference. The crowfoot results by 60° step are 1, 3, 5, 7, 5 and 2 contacts. No extension or ratchet was tested.

- [Axis pitch](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=tilt#anatomy) rotates the seated 4300H-26 around the local Y axis at the seat. All 31 steps from −15° through +15° retain at least one contact. The switch is omitted. This is a sensitivity check with a fixed opening.
- [Axis spacing](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=spacing#anatomy) tests a hypothetical seat farther along the radial line from the filter axis. At each setting the viewer shows the earliest pose with the largest number of simultaneous contacts. The original switch, boss and port are excluded here. The installed model stays unchanged.

| Spacing in mm | 53.85 installed | 55 | 56 | 57 | 58 | 59 | 60 | 61 | 62 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Blocked out of 161 | 161 | 161 | 134 | 122 | 28 | 21 | 13 | 9 | 23 |

At 57 mm the seated socket clears but the approach is still blocked. At 61 mm the chain-case seal and aluminum cover still interfere. At 62 mm the RH cover area also intrudes. A radial shift would require new evidence for oil feed alignment, thread position and surrounding castings. The measurements most likely to distinguish these cases are a square-on photograph with a scale, the installed hex across flats, the two center coordinates, face depths, cooler profile and the seal edge relative to the mounting face.

## Reproduction and limits

Run `scripts/check_systems.py` to stage packaged assets. Then run `check_route_e11.py`, `check_installed_access.py`, `check_extraction.py`, `check_e11.py`, `check_switch_tools.py` and `check_steering06.py` from the scripts directory by path with the repository as working directory. Rebuild the evidence pages with `scripts/system_pages.py` before the web build. Run the access, anatomy and systems browser tests. See [the earlier filter and switch study](../documentation/phase06-access.md) for the access curve.

The tool check uses FCL triangle contacts against the installed assembly with the under cover and E11 branch removed. It tests the modeled 26 mm tool cavities against the six switch pieces separately. It samples discrete positions. It does not measure service clearance under load, establish torque access, account for deforming seals or model a continuous angled insertion. Neighboring tool contact counts are intersected meshes, not distinct faults.

The engine-to-wheel sweep covers 3,640 states with zero contacts in that test. The independent mount sensitivity check retains the existing clevis, pipe and structural warnings at larger roll angles. The earlier Phase 03 watchlist and Phase 16 measurement register remain open.
