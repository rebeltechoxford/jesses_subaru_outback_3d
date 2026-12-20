# Phase 06 · Inspecting the crankshaft journals

**20 December 2026 · Inspection preview**

[Crankshaft](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=m1#engine-crank) · [Rear main](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=m7&bearing=split#engine-crank) · [Rod shells](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p3&bearing=split#engine-crank) · [Mesh audit](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/journals.json)

Inspect all seven main journals and six crankpins. Tap a journal or pin on the shaft, isolate it or compare its fitted and separated bearing halves. Record now keeps 131 optional fields in this browser. [Review and restore JSON files](phase06-journal-restore.md) with matched part identities. Blanks stay unknown. No bearing selection or repair approval.

## From a journal to a record

In Engine → Crank and pistons choose Inspect journals in the case display. The station list runs from the timing end to the transmission end. M1–M7 use LH and RH halves. P1–P6 use the rod and cap sides. The model follows the selected throw as the crank turns. Split offsets each shell 55 mm along its local axis for visibility. This is an illustration. The shaft remains a single forging even when the viewer isolates one surface.

Record pauses motion. Its 131 entries comprise three shaft observations, eight for each main and twelve for each crankpin including the cap and two bolt positions. The export includes labels and identifiers for both shells at each station. The browser stores a single local draft. Unknowns export as null, and an explicit zero stays zero where meaningful. A comma or period works as the decimal separator. Invalid fields block export. Input checks concern format only. Keep copies of exports outside the browser. Storage can be cleared. A stale draft stops a later write, although simultaneous writes are still possible. Cloud sync and service validation remain open.

## Evidence and scope

- [ME(H6DO)-120](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=228) sends crankshaft work to the cylinder block. [ME-96 to 101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=204) covers access, piston and rod groups and the case split. [ME-03430](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) leaves the shaft with the LH case. [ME-03431 and 03432](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) belong to assembly. Keep separate state and checks for each direction.
- [ME-113](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=221) distinguishes the rod bearing checks from the main bearing checks. [ME-114](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=222) covers crack inspection, shaft bend and journal wear. ME-00598 illustrates the gauge setup and ME-00184 shows diameter inspection. The viewer stores reported results without calculating form from sparse readings.
- [ME-115](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=223) covers main bearings and endplay. Its reference to the center conflicts with the flanged rear pair inferred from [ME-03958, item 17](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123). Keep endplay shared across the shaft. Separate the #1/3/5 group, #2/4/6 group and #7 in future fit work.
- [Subaru 104-H6 photos 219–221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) show the exposed shaft, crank throws, oil holes and case halves. The pictures do not determine internal drill angles, bearing sizes, shell thickness or working clearance.

## Independent checks

[The checker](../scripts/check_journals.py) reads the same ez36-internals.glb that Full model places at the engine datum. It transforms the actual vertices, checks the alternating station positions and throw phase, and tests each shell against its radial and axial envelope. Main halves lie on opposite sides of X = 0. Rod halves face their own wrist pins. Cap halves face away. The recorded centers use vehicle coordinates at cycle zero. The spacing, widths, shell profile, counterweights and installed location remain estimates.

The mesh spans 64.000 mm at main journal vertices but 63.9657 mm across flats. Crankpins span 52.000 and 51.9722 mm. Polygon error alone rules out using this model as a gauge. Confirm thrust location, journals, shell sizes, clearances and bearing condition on the actual engine. See [Phase 16](phase16.md).

The radial bounds in the [report](../dist/journals.json) use projected shell triangle edges against a circle enclosing the journal. Around 0.010 mm of modeled radial separation is an intentional rendering allowance. These bounds do not measure oil film or diametral service clearance.

Verified 39 unique journal, pin and shell identities in the installed asset. Repeated the 360-position case sweep against ten case solids and 1,218 installed meshes with no detected contacts. The build, npm tests, Chrome engine and anatomy checks, desktop picking and phone-width inspection tests passed. The assembled geometry did not change. Both previous coupled sweep results carry forward.

Reproduce from the repository root with the existing motion and Playwright dependencies.

```
python -B scripts/check_journals.py
python -B scripts/check_engine_case.py
npm run build
npm test
node scripts/test-engine.cjs
node scripts/test-anatomy.cjs
node scripts/test-journals.cjs
```

Chrome tests covered 1350 and 390 px with an additional 1024 px engine pass. The journal test switches all 13 stations, checks four display modes, taps a crankpin on desktop, rejects malformed entries, tests a real zero and an unknown separately, reloads the draft, verifies the exported map and returns to the case. Native iOS and Quest remain untested. The live Blender inspection used a new scene with the 167 shipped internal meshes, isolating the 27 shaft features and a separated rear pair. Previous scenes remain intact.

## Original handoff · superseded by the [rod checks](phase06-rods.md)

Next, compare the twelve rod cap fasteners and six split lines with ME-03421–03429 and Subaru 104-H6. Audit the installed model for bolt holes, cap seating, orientation, access and original-position tracking before any removal animation. Keep the mount brace parked for new evidence.
