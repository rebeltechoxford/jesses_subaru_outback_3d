# Phase 05 • Engine fit and under cover

**Historical roll results.** See [the current harness and mount checks](phase05-handoff.md) for revised results and references. The under-cover regression still applies.

**18 December 2026 · Inspection preview.** [Installed cover](../screenshots/engine-apron-1350.png) · [Lowered](../screenshots/engine-apron-lowered-1350.png) · [Block and heads](../screenshots/engine-dimensions-1350.png) · [26 checks](../dist/engine-apron.csv) · [Dimensions](../dist/engine-dimensions.csv)

## Why the sheet came out

The body generator made a dark front patch and two upright end caps to hide the empty engine bay. The rear cap ran across the engine at vehicle Y −420.269 mm. The [factory front cover drawing EI-02699](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/10.%20Body%20Section%20%28Book%202%29.pdf#page=290), [Outback parts drawing](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/under_cover_exhaust_cover.html) and [56410AJ00B photos](https://www.ebay.com/itm/326787420887) show a horizontal front lip and rearward wings with an open center. The catalogue lists 56410AJ00A superseded by 56410AJ00B. Confirm installed revision and attachment holes on the vehicle.

The subframe asset already contains this arrangement. Retired `ref.apron0`, `ref.shield00` and `ref.shield01` from the generator, Blender and GLB. Retained all 641 other body occurrences. The [one-time migration](../blender/scripts/retire_front_closure.py) compares retained mesh and texture data. The body master links to the corrected source. The engine view reuses the actual 60 cover and fitting meshes from frames.glb.

## Regression evidence

[Fit script](../scripts/engine_fit.py) reconstructs the 14 retired triangles from bd06289 in memory, reproduces the same 26 named overlaps, then checks the active engine against all 2,861 structural and running meshes in the clearance set with no exemption for the sheet. All 26 have zero installed contacts. Each CSV row gives the closest active cover piece and the gap. Engine origin stays at (0, −267, 590) mm. The smallest distance to the cover is 110.6383 mm, from the cooler return to the edge. Over 85 axial filter positions the minimum filter-to-cover distance is 130.0546 mm. These checks omit wrench, hand and thread motion.

## Dimensional evidence

| Check | Before | Revised | Basis |
| --- | ---: | ---: | --- |
| Crank center to deck, each side | 185 | 202 mm | [ME-110](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=218) |
| Head thickness, each side | 129.8 | 124 mm | [ME-92](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=200), standard ±0.05 mm |
| Nominal cylinder bore | 92 | 92 mm | [ME-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) checked on all six meshes |
| Bore pitch | 104 | 98.4 mm | [EZ36D table](https://australiancar.reviews/subaru-ez36d-engine/), secondary reference |
| Outer chain cover fasteners | 33 | 39 | [ME-04264](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=160) and [H6 training](https://wiki.subenews.com/images/2/24/SubaruTechnicianBookletH6.pdf#page=50), positions inferred |

The change moved the valve covers 11.2 mm outward. Liner, gasket, head passage, coil and intake stations were updated together. The first refit intersected three intake runners with the front left brake line. Their upper bends now turn inward sooner. The pipe and six header interfaces stayed fixed. The lower chain cover, front mount pad and cooler crossover follow the front view and [ME-04263](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=159). The 65 mm mount pitch and head hole pattern are illustration-based.

The exported study spans **794.4 × 530.65 × 531.8061 mm** across, fore/aft and vertically. The CSV names the outermost parts. Whole-engine production envelope, exact installed crank position, gasket stack, bank offset, fastener lengths, mounts and accessories remain unverified. The 91 mm stroke is a specification for later internals.

## Clearances

- [Static and travel results](../engine-report.json) report zero engine contacts with the structure, ABS and brake controls. The closest gaps are 6.8715 mm to the RH rail, 6.8892 mm to the FL brake pipe and 206.2176 mm to the master cylinder group. The 520 steering and suspension poses give a 97.0212 mm minimum moving gap and a 54.885 mm lateral spin bound. The engine is fixed in that sweep.
- [Roll sensitivity](../dist/engine-roll.json) tests a separate rigid rotation about the assumed crank axis from −3 to +3 degrees in one-degree steps at neutral suspension. The smallest sampled gaps are 3.2244 mm to the LH motor bridge and 1.7549 mm to the RR brake pipe from the RH loom clamp. Verify this clamp and line first. Actual mount motion, translation, heat and simultaneous wheel travel are outside this sensitivity study. These angles are illustrative.
- The viewer's frame and brake gap views isolate the closest pair at each angle. Orange endpoints mark triangle distances. Re-run `scripts/check_engine.py`, `scripts/engine_fit.py`, `scripts/engine_roll.py`, `scripts/audit_materials.py`, the build, test suite and `scripts/test-engine.cjs` after geometry changes. [Rebuild instructions](phase05.md) and [Phase 16](phase16.md) apply.
