# Phase 06 · EGR actuator and E18 connector · 21 December 2026

[Valve and hose](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18#engine-timing) · [Earlier lead](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18&e18=old#engine-timing) · [Latch](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18&e18=pull&pose=40#engine-timing) · [Separated](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18&e18=pull&pose=end#engine-timing) · [Wire colors](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18&e18=pins#engine-timing) · [Copper](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18&e18=pins&cut=1&pose=2#engine-timing) · [Checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/egr-fit.json)

The earlier E18 lead crossed the actuator by 113.82 mm³ and the LH loom by 195.21 mm³. Both overlaps are gone in the 40-part comparison. The vent stays at least 6.30 mm from the new hardware over 25 sampled positions. Select E18 in Throttle access to compare the lead, release the catch or trace each wire into its socket.

## Reading the comparison

**Earlier** highlights the old branch in orange. **Revised** restores the trial. Drag the slider to pull the translucent vent cuff from 0 to 24 mm. The readout covers the nearest surface of the full 40-part trial. The separate **Vent** control retains the earlier hose and lead collision for comparison.

**Unplug** isolates the loose valve with the continuing loom omitted. The first 40 increments rotate the tab through 10° and the next 20 move the connector 20 mm along the socket axis. Reverse the slider to reseat the trial. These movements illustrate the model only. No installed wrench, hand or release path has been validated.

**Pins** exposes all six terminations. **Next** steps through circuits. **Copper** removes the wire jackets. The selected blade is gold and the receptacle is orange. Conductors end at the short transition to the bundled lead. The model does not trace the circuits through the vehicle.

## Evidence

The [2010 Outback parts diagram](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_auxiliaries/emission_control_egr.html) lists 14710AA710 for 36D. The [BRF 2010 EZ36D assembly](https://baza.drom.ru/moskva/sell_spare_parts/klapan-egr-subaru-legacy-2010-14710aa710-brf-ez36d-g18385885954.html) shows the pipe and valve. [Same-number donor photographs](https://baza.drom.ru/sankt-peterburg/sell_spare_parts/klapan-egr-subaru-tribeca-14710aa710-wxf-3.6-ez36d-g16101289050.html) and a [second view](https://baza.drom.ru/g17880703649.html) inform the square base, four ties, ribbed bridge, stepped cap and rectangular socket. These photos have no dimensional scale.

[Subaru H6 FU-02133 and FU-04674](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=38) put electrical separation after pipe and valve removal. The preview isolates the freed assembly. [WI-25520](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=141) identifies dark gray E18 and the six wire codes. Wire gauge, insulation thickness, stripe coverage, conductor fill, terminal shape, latch pivot, seal and installed clock angle are estimated.

Viewed into the modeled valve socket with the latch up, the top row is 3, 2, 1 and the bottom row is 6, 5, 4. Looking into the opposing plug reverses left and right. The model checks row positions against all six exported blade, terminal, jacket, seal and core centers. Confirm connector orientation on the actual part before any wiring work.

| Pin | WI code | Jacket and stripe |
| --- | --- | --- |
| 1 | BL | Black with blue |
| 2 | YL | Yellow with blue |
| 3 | BOr | Black with orange |
| 4 | YR | Yellow with red |
| 5 | YL | Yellow with blue |
| 6 | Y | Yellow |

## Reproduction and limits

Run from the repository root with the existing geometry environment.

1. Run `python scripts/egr.py`, then launch Blender in background factory mode with `--python-exit-code 1 --python blender/scripts/egr.py`. The export checks manifold edges and emits an isolated inspection scene in `.work/egr06/EGR.blend`.
2. Run `python scripts/check_release_sweep.py --e18` followed by `python scripts/check_egr.py`. The audit checks SHA-256 digests for all five trial GLBs against the sweep. [The report](../dist/egr-fit.json) uses crank millimeters and degrees.
3. Run `npm run build`, `npm test` and `node scripts/test-release.cjs` with the configured Playwright environment. The packer reuses identical embedded engine images. The restored downloads must match the Blender exports byte for byte.

The exported trial passed 565 nearby pair checks, 62 interface checks, 41 latch poses, 21 connector positions and 7,280 coupled steering and suspension poses. With E4 attached to the engine, its closest gap is 6.55 mm in 50 roll poses. Holding E4 stationary causes contact in 11 of 50. Real harness slack and engine travel need verification.

- A 91-position angular scan checks the head and connector against neighboring geometry while retaining the reference valve axis. At 0° the preheater interferes. The 60° trial leaves 4.04 mm to the LH engine coupler. This is a packaging estimate.
- No candidate solid overlap exceeded 0.001 mm³. The largest intended seat gap was 0.150 mm. A 2 mm pull with the catch locked intersects the retaining feature by 2.895 mm³. Minimum sampled latch clearance was 0.0475 mm. The released pull cleared by 0.085 mm and ended at 9.60 mm. These small geometry margins cannot establish physical fit or electrical continuity.
- The fixed-envelope minimum with E4 following the engine was 13.21 mm to the starter feed. The two coupled sweeps each cover 3,640 poses of the engine and trial packs against the running gear. Their closest gaps were 94.36 mm about the crank axis and 84.75 mm about the support axis. They do not resolve the separate wiring sensitivity.
- The local build and both test suites passed with 28,574 mapped E18 triangles. Chrome exercised 390, 1,024 and 1,350 px layouts, direct links, color stepping, previous views and the downloaded E18 digest. The visible Blender window opened the separate file. The MCP add-on did not respond.
- The private distribution uses 262,388,052 bytes of static files after image reuse. Sources retain the full GLBs. The original connector, loom and valve remain available for comparison.

Phase 06 remains open. The installed 8,442-part assembly is unchanged. Next, inspect the 1,793.27 mm³ overlap between the reference EGR pipe and valve. Check the pipe bore, flange and gasket seats, fasteners, heat clearance and removal path against the manual and photos. Keep the steering return, hose release, crankshaft checklist and Phase 03 watchlist open.
