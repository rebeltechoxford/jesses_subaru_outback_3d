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

The radiator center is [0, −765, 636]. The ATF union ends are [−245, −693, 463.5] and [80, −693, 463.5], pointing rearward. The factory AC-2 core specification is 264 × 100 × 27 mm. The modeled core field matches that rotated envelope. The heater core including its end tanks sits at [0, 340, 790] with heater nipples at X ±60, Y 288 and Z 781. Preserve a single heater core for HVAC. Packaging, fan pitch, depths, tube and fin counts, plumbing, wire routing and attachment hardware are estimates. The Phase 06 head outlet correction removes the former rear crossover. Two independent hoses join the front head outlets to the radiator. A separate pipe runs from the rear chamber to the heater. The sender and its washer now sit above the LH branch. See [the head outlet inspection](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot#engine-timing) and [the installed checks](documentation/phase06-head-outlets.md).

## Reproduction and checks

Start with the pre-correction engine and cooling exports at 0aafc1d. Follow the head outlet build order. The Blender cooling generator now stages its GLB and blend in .work/hot06/new. Validate before promoting. Run scripts/register_system.py cooling07, scripts/check_cooling07.py, scripts/check_hot_outlets.py and scripts/check_systems.py. Only the reviewed assembly belongs in the vehicle pack.

The 220 cooling parts form separate radiator and heater groups of 200 and 20 parts at the 0.27 mm proximity threshold. Both fan rotors cleared 360 one-degree positions. The 261 internal contact candidates include fitted and molded joints. The Phase 06 local volume checks cover the changed plumbing. The rest of the joints still need review.

The working models exclude thermal expansion, pressure integrity, real hose compliance and fatigue. The radiator tank walls, internal ATF cooler, supports, heater attachments, throttle preheater hoses, electrical pins and exact outlet dimensions still need evidence. Phase 06 is open. This updates the existing preview of the cooling pack.
