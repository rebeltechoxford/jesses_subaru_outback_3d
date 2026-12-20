# Phase 06 · E11 harness and pressure switch tool fit

See the [cover and photo registration study](../documentation/phase06-cover.md) for the revised perimeter, 39 bolt locations and separate two-axis sweep. The counts here reflect the revised geometry.

Engineering preview for the February 2010 US Outback 3.6R Limited. The installed model has 8,343 selectable parts. Six new E11 parts share one set of meshes between Wiring, Engine and Electrical. The connector, terminal, conductor end, traced wire, tape and clip can be isolated or sliced. [Inspect the installed branch](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=loom#anatomy) and use Next to follow the terminal, clip and coil harness.

**The fitted switch and modeled socket clear the sampled path.** The [joint motion study](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=coupled#anatomy) includes the socket during thread travel. The driver, lead and under cover are absent. The fitted dimensions need independent measurement.

## Compare the profiles

[Subaru LU(H6DO)-14 and LU-02560](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=285), the [36D pan catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/oil_pan.html), [25240KA040 photographs](https://www.subarupartsdeal.com/parts/subaru-switch-assembly-oil-pressure~25240ka040.html) and [21311AA140 photos](https://www.subarupartsdeal.com/parts/subaru-oil-cooler-complete~21311aa140.html) establish the parts and their neighborhood. The oblique views do not settle center spacing, axis tilt, seal compression, cooler diameter or hex width. The model retains the previous 26 mm estimate and parallel axes. I found no dimensioned Subaru CAD for this interface.

Red shows a tool intersecting one or more surfaces. Orange marks affected parts. A blue tool has no detected surface crossing at the selected sample. The slider samples every millimeter for straight approaches and Next jumps between landmarks.

| Open a study | Main dimensions in mm | Seated result | Approach or registration |
| --- | --- | --- | --- |
| [Original straight proxy](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=socket#anatomy) | Ø34 × 56 | Clear | One static envelope |
| [Ko-ken 4300H-26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=special#anatomy) | Ø35 to 27, 57 long, 19 hex depth | 1.66 mm | All 161 clear |
| [Ko-ken 4300M-26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=deep#anatomy) | Ø35 to 32, 77 long, 27 hex depth | 1.66 mm | All 161 clear |
| [Stahlwille 540/26](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=foot#anatomy) | 45 wide, 47 long, 8 jaw thickness, 27.6 offset | RH crankcase at 0° | Two of six positions clear, seated only |
| [4300H-24 comparison](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=small#anatomy) | Ø32.5 to 27, 57 long, 17 hex depth | 2.90 mm | All 161 clear with switch omitted |

The [4300H table](https://yaretools.com/en/shop/applications/automotive-tools/1-2-socket-for-oil-pressure-switches/) and [section drawing](https://yaretools.com/wp-content/uploads/2026/03/4300H-s-768x768.webp), [4300M catalog](https://koken.in/wp-content/uploads/2024/03/KOKEN_202308ENSP.pdf#page=110) and [540/26 product drawing and photos](https://stahlwille.com/en_us/products/detail/886718) constrain these reconstructions. Internal radii, bevels, taper stations, the crowfoot jaw outline, neck and 0.12 mm allowance per flat are estimates. [Aftermarket listings](https://www.sparepartstore24.co.uk/oen-25240ka040) include a 24 mm wrench size. That comparison omits the installed switch because its modeled hex would not fit. No substitute part or tool is recommended.

## Sensitivity to the tool axis

[Pitch](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=tilt#anatomy) varies the seated socket alone. At −15° through −5° the tool intersects surrounding geometry. From −4° through +15° the seated envelope clears. No angled engagement is implied.

[Spacing](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=spacing#anatomy) varies the distance from the cooler on the fitted radial line. The test removes the switch, boss and feed, leaving the newly cut pan and surrounding castings fixed.

| Spacing in mm | 55 | 56 | 57 | 57.5 | 58.05 fitted | 58.5 | 59 | 60 | 61 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Blocked out of 161 | 118 | 92 | 87 | 0 | 0 | 0 | 23 | 46 | 47 |

Moving closer to the cooler or farther toward the head can block the straight approach. The 4300H reaches the smallest sampled gap at 139 mm out and the deeper 4300M at 131 mm.

## Reproduction and limits

Run `scripts/check_systems.py` to stage packaged assets. Then run `check_route_e11.py`, `check_installed_access.py`, `check_extraction.py`, `check_e11.py`, `check_switch_tools.py` and `check_steering06.py` from the scripts directory by path with the repository as working directory. Rebuild the evidence pages with `scripts/system_pages.py` before the web build. Run the access, anatomy and systems browser tests. See [the earlier filter and switch study](../documentation/phase06-access.md) for the access curve.

The tool check uses FCL triangle contacts against the installed assembly with the under cover and E11 branch removed. It tests the modeled 26 mm tool cavities against the six switch pieces separately. It samples discrete positions. It does not measure service clearance under load, establish torque access, account for deforming seals or model a continuous angled insertion. Neighboring tool contact counts are intersected meshes, not distinct faults.

The engine-to-wheel sweep covers 3,640 states with zero contacts in that test. The independent mount sensitivity check retains the existing clevis, pipe and structural warnings at larger roll angles. The earlier Phase 03 watchlist and Phase 16 measurement register remain open.
