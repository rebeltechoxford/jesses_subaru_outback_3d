# Phase 08 • Fuel, air and evaporative emissions

**Preview for the February 2010 US Outback 3.6R.** The service drawings establish part identity and relative layout. All new occurrence dimensions and routing remain grade E. No measurements of Jesse's vehicle or fuel system pressure or leak tests were used.

## Source and geometry audit

- [H6 USDM fuel system](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=10) pp. 10–15 and 73–75 show saddle, separate openings, pickup, pump, dual springs, filter, float mechanism, sub-sender, filler and plumbing. The [parts catalogue](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/fuel_tank.html) supplements the tank drawing. Existing Phase 04 rings, bands, seals, covers and shields remain. In combined anatomy only, replace `epb.Fuel.saddle.tank.envelope` with `p08.fuel.tank`. Local pump wells and transfer passage allow inspection. The rest is an envelope. Raising the tunnel to clear the proposed propeller shaft removes approximately 5.06 L from the old outer envelope. Neither envelope measures tank capacity. Confirm saddle, pinion and transfer clearance with section measurements before acceptance.
- [FU(H6DO) intake and injection](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=2) pp. 2–4 and [IN(H6DO)](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=101) pp. 101–106 support the fuel rail connections, injector seals, air cleaner, filter element, sensor and induction duct. Existing manifold, injectors, rails and throttle host geometry remain. [Subaru H6 training photos](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=48) pp. 48–49 are supplementary engine-family visual evidence.
- [EC(H6DO)](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=86) pp. 86–99 shows the LH rear canister, purge valve and crankcase ventilation. The canister hoses rise above the proposed LH axle. Vacuum hose outlet, PCV routing, EGR, brackets, fittings, clips and service access remain approximations. Air and fuel lines are closed swept solids for selection. These meshes do not simulate flow.

## Reproduction and checks

Run at the project root using the existing motion dependencies. Stage GLB only after testing.

```powershell
$env:PYTHONPATH="$PWD/.work/motion/lib;$PWD/scripts"
python -B blender/scripts/fuel08.py
blender -b --factory-startup --python-exit-code 1 -P blender/scripts/fuel08.py
python -B scripts/check_fuel08.py
```

Blender checks manifold edges, winding and volume before writing `blender/systems/Fuel08.blend` and `.work/fuel08/fuel08.glb`. The export contains 161 unique parts, 12 PBR materials and 21 packed images. 116 meshes use the Phase 05 mapped finishes, including the replacement liner. Other parts use estimated solid PBR factors.

The exported static triangle test records 49 candidate pairs in `.work/fuel08/contacts.json` against the listed earlier assets. They include seals, conductor ends, press fits, bands, rail ports and manifold connections. A second pass used [FU-02133](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=38) to reorient the actuator and reroute the EGR pipe. It clears the stay and intake seat. A closed 1.6 mm reconstruction of the original RH liner has local passages around the neck and vent. Both exported intersections with the trim measure below 0.0001 cubic mm. Trim contacts at the existing floor, heel pan and hem still need joint measurements. Review these together with the mating parts. The combined drive and suspension check is separate. These static checks do not test containment, internal overlaps, dynamic hose flex, heat exposure or installation paths. Phase 16 needs measured routing and cutouts before a repair-ready claim.


The integrated Phase 12 screen caught two missed contacts with the Phase 07 crossover. The revised narrow resonator and breather route clear that pipe by 5.1724 and 15.9119 mm respectively at rest. The resonator and hose are 4.6051 mm apart. Their revised shapes and the 44 mm wide resonator envelope still need measurements.