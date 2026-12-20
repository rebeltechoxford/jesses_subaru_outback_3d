# Phase 06 · RH exhaust mounting interface

**Historical RH geometry record.** The [two-bank update](../documentation/phase06-threads.md) supersedes the six-position LH layout, smooth thread proxies and former part totals below.

Engineering preview for the February 2010 US Outback 3.6R Limited. RH means the passenger side on the US car.

## What the references establish

- [Subaru EX-02586 and part key, EX(H6DO)-2 to -3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=237) show one three-port gasket between the head and each front pipe. [EX-02538 and EX-02573, EX(H6DO)-6](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=241) show five nuts on the RH bank. Locations 6–7 are inboard and 8–10 are outboard. The outer pair at the front sit closer together than the rear two.
- The [2010 exhaust catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_mounting_cooling/exhaust.html) lists ten 902370009 flange nuts for the 36D and two 44011AG040 gaskets. The [gasket photographs](https://www.subarupartsdeal.com/parts/subaru-gasket-exhaust-pipe-front~44011ag040.html) show the asymmetric mounting ears, narrow webs, five mounting holes and three raised sealing edges. The [RH cylinder head photographs](https://www.subarupartsdeal.com/parts/subaru-head-assembly-cylinder~11039ac042.html) show relief around the machined pad, with the front port tucked back from the forward casting.
- These references establish the pattern. None provides a dimensioned drilling template. The exact front pipe revision and gasket thickness on the vehicle remain unconfirmed.

## Geometry

The former RH rectangular blank carried six stud groups. Its modeled forward edge was at Y −126 mm. The common perimeter in `blender/scripts/flange06.py` now follows the five ears and necks between the three openings. Its forward extreme is Y −115.5 mm at the outer ear, with more relief on the inner side. The nearest intended contact between each port and the head is its raised sealing ring. A continuous gasket carrier bridges all three rings. The previous inboard forward stud, nut and nut flange have been removed. The resulting front exhaust study has 283 selectable objects.

All coordinates below are provisional engine-local millimeters. X increases toward the vehicle's left. Y increases aft.

| Drawing positions | X | Y |
| --- | ---: | --- |
| RH 6, 7 | −223 | −52, +52 |
| RH 8, 9, 10 | −285 | −104, −43, +104 |
| Three port axes | −254 | −82, 0, +82 |

The profile fits the existing 82 mm port pitch. Port diameter 36 mm, mounting holes 11.2 mm, 12 mm exhaust plate thickness and 15 mm head-side pad thickness are estimates. The 1.9 mm gasket carrier sits between 2 mm raised rings with 0.05 mm relief per face. The actual gasket material stack, sealing load and thread form are unverified. The modeled nut and stud engage via simplified concentric surfaces. Each RH nut bearing face now lands on the plate. A 0.14 mm interference in the earlier bearing position was removed.

**Remaining work.** The LH head and flange still use the earlier six-position proxy. The five-fastener evidence applies to both banks. Check the LH casting, underside orientation and converter interfaces when transferring the pattern. Keep the remaining oil pressure switch, tool access and feed checks separate from the exhaust clearance result.

## Validation

- The isolated Blender package check passed closed edges, positive volumes and mapped finishes. The material audit reported 283 objects, 12 finishes and 63 mapped meshes with 105,432 textured triangles.
- The exported assembly passed the static body, hydraulic, rear joint and connected mesh checks. The gasket carrier meets exactly three raised rings. Solid intersections between the RH plate and all five bearing faces round to 0.00000 mm³ after correcting the seats. The minimum floor shield separation remains 4.4421 mm.
- The coupled front exhaust sweep covers 260 poses per side. The closest moving pair is the RH front pipe and steering rack at 20.912 mm. The spin envelopes retain at least 155.085 mm. This test does not certify wrench access.

For reproduction, run `blender/scripts/front_exhaust.py` in background Blender with the existing FrontExhaust.blend material library, then package the disposable .work/upstream-source.blend with `blender/scripts/package_upstream.py`. Run `python -B scripts/upstream_materials.py` and then `python -B scripts/upstream_sweep.py` with each argument in order — `static`, `LH`, `RH`, `merge`. The generator requires the original local thermal maps. Verify the paired engine export before treating the joint as integrated.
