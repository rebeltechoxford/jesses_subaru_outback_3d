# Phase 06 · RH head, upper pan and pressure switch

Engineering preview • February 2010 US Outback 3.6R Limited • 20 December 2026

[Move the switch and socket](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=coupled#anatomy) · [Separate the RH joint](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=flange#anatomy) · [Compare switch positions](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=axis#anatomy) · [Follow E11](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=loom#anatomy)

Choose **Closest** to stop at the smallest sampled gap. The cyan socket is transparent so the moving switch remains visible. Orange identifies the nearest neighbor. In the RH joint view, **Next** separates the plate and nuts, isolates the gasket and then exposes the switch beside the head.

## How the casting changed

[Subaru ME-03445, RH elevation](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=196) and [104-H6 photo 209](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=70) put the switch above and aft of the cooler pad. The earlier switch was forward. Scaling the drawing by the 92 mm bore or the modeled 98.4 mm pitch gives about 20 mm aft and 54–55 mm up. The oblique photo suggests roughly 17 and 65 mm. Neither source dimensions the seat. Registering the elevation directly on cylinder 1 also puts the pad at a different height from the current pan. These are independent checks on direction and neighborhood.

The modeled seat moved 25 mm aft and 5 mm up to crank-local XYZ (−164, −141, −114) mm. This puts it 11 mm aft and 57 mm above the retained cooler axis, with 58.05 mm center spacing. The fore-aft coordinate follows the bore registration. The vertical coordinate, face depth and parallel axes are fit assumptions. The model retains a full-size 26 mm hex proxy. A square-on image with a scale and measured center offsets, installation depth, nearby cover edge, hex and cooler dimensions would let us test this fit independently.

The rebuilt pan has a cast bridge, a stepped boss below the seal land, a relieved flange and a rerouted feed. The upper wall now terminates against the flange without the former 1 mm lap between two representations of the same casting. [RH head photos, 11039AC042](https://www.subarupartsdeal.com/parts/subaru-head-assembly-cylinder~11039ac042.html) informed the shoulder and recessed underside. The connected port geometry, shoulder relief, individual webs and stud coordinates are reconstructions. The exhaust study below explains the fastener count and outline.

## What clears in the model

| Test | Result |
| --- | --- |
| Straight approach, two 26 mm profiles | Both clear all 161 positions. Seated gap 1.658 mm to cooler mount. Minimum 0.50 mm at RH cover. |
| Switch and 4300H-26 together | 794 poses including 12 illustrative turns, withdrawal and descent. First minimum at 139 mm out against the RH cover seal. |
| Switch alone | 2.00 mm minimum on the 794 poses. The separate 323-pose engine check gives 2.201 mm excluding the mating boss. |
| Filter with cup | 601 poses. Minimum 2.551 mm to timing cover and 11.322 mm to E11. |
| Under cover installed | The filter and switch descent studies encounter the under cover at 129 and 213 mm. |
| Pan, switch, RH head and header joint | 28 selected solids, 378 pairs. Fifteen matching thread regions and three sealing interfaces classified separately. All other shared volumes below 0.01 mm³. |
| Oil system and block cavities | 225 oil hardware candidates without hard overlaps. Three fill meshes checked against 2,739 neighboring meshes without surface contact. |
| Coupled engine and wheel travel | 3,640 poses with no engine-to-wheel contact. Minimum 94.355 mm at LH coil 1. |
| Front exhaust travel | 520 poses. Minimum 20.912 mm to steering rack. |

**The clearance is conditional.** E11 is disconnected and the front under cover removed for the switch study. No ratchet, drive extension, loaded movement, hands, thread torque, seal deflection or accumulated manufacturing tolerances were modeled. A 0.50 mm margin may disappear on the car. This preview cannot establish a service procedure. The independent mount check still flags clevis, pipe or body contacts at ±2° and ±3°. The [two-bank update](../documentation/phase06-threads.md) supersedes the earlier LH flange and smooth stud results. The Phase 03 watchlist remains open.

## Reproduce the checks

After rebuilding and packaging the engine and exhaust, use `scripts/check_systems.py` to stage the installed packs. Run `check_rh_seat.py`, `check_passages.py` then `check_wet_fit.py`, `check_oil.py`, `check_gravity.py`, `check_extraction.py` then `check_switch_tools.py`, `check_cover06.py` and `check_route_e11.py` from scripts. The coupled tool path uses the exported switch poses. The two shell transforms stay rigidly linked. The volumetric check separately verifies matching stud and nut axes, sealing planes and the volume threshold on all other candidates. Retain the motion checks, material audits and browser tests in the release record.
