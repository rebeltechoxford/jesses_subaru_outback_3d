# Phase 07 · EZ36D cooling preview

February 2010 U.S. Outback 3.6R Limited with the five-speed automatic. Vehicle millimeters, X left, Y rearward, Z upward. This assembly uses the existing engine, thermostat casing, water pump, sender and cooler hardware. The pressure cap and recovery system are exterior studies.

## References

| Reference | Constraint |
| --- | --- |
| [2010 US CO(H6DO)-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=246) | 689.8 × 349.2 × 16 mm downflow core with corrugated fins, two 320 mm rotors, main five blades and sub seven, each 200 W. Nominal recovery volume 0.45 L. Capacity does not establish the tank envelope. |
| [CO-02609, 02604, 02628](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=248) | Heater circuit, two upper radiator hoses and one lower hose, pressure cap, drain, upper stays, lower cushions, ATF connections, overflow bottle and fan controller. |
| [CO-02570](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=269) | Recovery bottle beside the left fan, overflow hose and fastener. |
| [Cooling catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/engine_cooling.html) and [hose photograph](https://www.subarupartsdeal.com/parts/subaru-hose-radiator-inlet~45161aj080.html) | October 2009 to May 2010 applications 45161AJ070 and Outback-specific 45161AJ080 inlet branches, 45161AJ160 outlet. The hose photograph shows the molded S bend. |
| [3.6 H6 replacement fan photograph](https://partifyusa.com/products/subaru-legacy-outback-engine-cooling-fan-assembly-motor-blade-shroud-control-unit-dual-fan-assembly-3-6l-h6-su3115133) | Visual comparison only for the black shroud, pale rotor material, motor supports and controller. Exact supplier details and finishes remain estimated. |

## Installed trial

The radiator center is [0, −765, 636]. The ATF union ends are [−245, −693, 463.5] and [80, −693, 463.5], pointing rearward. The factory AC-2 core specification is 264 × 100 × 27 mm. The modeled core field matches that rotated envelope. The heater core including its end tanks sits at [0, 340, 790] with heater nipples at X ±60, Y 288 and Z 781. Preserve a single heater core for HVAC. Packaging, fan pitch, depths, tube and fin counts, plumbing, wire routing and attachment hardware are estimates. In particular the modeled rear crossover to the two hot inlets is a provisional connection to the existing water outlet. The small throttle preheater branches, internal radiator oil cooler, hose crimp details, electrical pins, internal thermostat action and radiator support interfaces need further work. The core and plumbing illustrate component envelopes, without fluid simulation or pressure validation.

## Reproduction and checks

Run Blender 4.5 in background with blender/scripts/cooling07.py from the repository root. This writes blender/systems/Cooling07.blend and .work/cooling07/cooling07.glb. Check using scripts/check_cooling07.py in the established Python environment with scripts and .work/motion/lib on PYTHONPATH. Use the verified GLB in dist/assets. The check prefers the staged GLB when present. It checks volumes, nominal dimensions, 360 poses per rotor and static contacts against loaded vehicle assets. Static screen covers the main body, structures, engine, front mount, ABS, exhaust and tank. Contacts at the water outlet and heater neck are intended. The screen does not validate pressure integrity, operating deflection, service motion, hose bend life or interference with systems introduced later. Recheck hot and cold fit with real mounting stations and hose sections in Phase 16.

Final iteration raises the heater above the 5AT envelope, clears the grille and ABS lines and aligns the upper radiator stays. Across the 223 parts the as-exported proximity graph connects at a 0.27 mm threshold. Rotor clearance is sampled in one-degree increments. The 267 internal surface contacts include fits and molded joints. Hidden joint penetration remains unmeasured.
