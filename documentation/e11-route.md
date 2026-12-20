# Phase 06 · E11 installed pressure-switch lead

The six installed objects connect the oil-pressure switch blade to the existing RH harness. The short removable [E11 sample](phase06-access.md) remains a separate study for terminal inspection. The installed branch is fixed at both ends. Never translate the full lead with the switch during a removal study.

## Evidence

- [WI-173, WI-25551](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=171) shows GOr between the oil-pressure switch and the engine harness on the 3.6 L model. [Wiring colors](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=4) identify green insulation and an orange stripe. [WI-247 and WI-248](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=245) identify E11 as one pole, white or natural, in grid B-1. E19 is the separate power-steering switch. E130 is the oil-level switch.
- [ME(H6DO)-18, ME-04149](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=126) shows the right side of the engine. The E11 tail at callout 8 sits by the RH exhaust control and pickup wiring. The branch follows the lower edge, passes the rocker-cover clip at *2 and rises between the No. 3 and 5 coils. The existing RH coil feed continues toward the rear stay at *1. [ME-04534](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=124) shows the upper route, injector connections and docking connector.
- [Subaru training photograph 206](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=70) shows dark wrapping and branch transitions across the heads. It does not establish a length for the exposed E11 wire. The [2010 catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_auxiliaries/intake_manifold.html) lists multiple harness assemblies. No installed harness revision or connector vendor has been inferred.

## Geometry and assumptions

The wire exits the tin crimp at (−209, −166, −122.1) mm in crank-local XYZ. It continues beneath the RH bank, turns toward the rear and rises to meet the underside of `ez.RH.coil.feed` at (−388, 29, 50.906) mm. This existing bundled feed meets `ez.RH.harness.trunk`. The shared segment appears once. The model does not trace an individual conductor inside the existing harness to the instrument cluster.

The new section measures 451.91 mm along 227 stations at approximately 2 mm spacing. The smallest centerline bend radius is about 12.34 mm. The 2.06 mm insulation OD, 5.6 mm wrapped OD, color shades, 0.92 mm core stub, sleeve, stripe width and 8 mm clip are reconstructed. Wire gauge, strain relief, slack, branch and tie locations, clip retention, actual pickup height and harness stay shape still need direct observations. The wire represents the insulation envelope. The exposed copper stub is limited to the end inside the terminal. The simplified clip uses a collar and a foot against the cover surface. No screw or new hole was assumed. This branch represents the estimated neutral pose only.

## Validation

Use the project Python environment with scripts and the motion libraries on PYTHONPATH. Stage packed assets with `scripts/check_systems.py`. Run `scripts/check_e11.py`, `scripts/check_extraction.py` and `scripts/route_e11.py` before exporting the installed pack. The route check ignores any earlier p06.e11 occurrences. Regenerate the sender pack using `blender/scripts/sender06.py`, register it, then run `scripts/check_route_e11.py` against the actual packed GLB.

| Export check | Model result |
| --- | --- |
| 15 internal volume pairs | Maximum 0.00000044 mm³ shared, below 0.01 mm³ threshold |
| Clip foot to rocker cover and wrap to RH coil feed | Both gaps below 0.0001 mm |
| Terminal to blade | 0.055 mm nominal gap, no contact-pressure simulation |
| Wrapped branch to RH cam gallery | 4.500 mm minimum stationary gap |
| Prescribed filter and cup path | 601 poses, minimum 8.121 mm to wire |
| Engine roll and independent shifts | 49 poses, minimum 27.669 mm to RH inner panel |

The motion test rotates the complete E11 pack about the crank axis from −3° to +3° in 1° steps with zero shift or one ±2 mm shift in each axis. It holds non-engine surroundings fixed and tests the E11 pack alone. This does not establish harness tension, switch tool fit, electrical continuity, heat durability or a safe removal procedure.
