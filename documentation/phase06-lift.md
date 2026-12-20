# Phase 06 · Rear seal travel and crank lift

**20 December 2026 · Inspection preview for the US Outback 3.6R**

[RH case up](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&stage=case#engine-crank) · [Rear seal](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&stage=seal#engine-crank) · [Crank lift](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift#engine-crank) · [Both banks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&rh=1#engine-crank) · [Lift report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/crank-lift.json)

Added three reversible inspection views using the installed engine geometry. The right bank faces up, the seal moves aft and the complete crank lifts with both shaft ends. The fourteen main shells keep their original bank and journal. A wrong-order test found 56.32 mm³ of overlap when the crank moved just 0.5 mm with the seal seated. The viewer keeps that combination unavailable.

## Exploring the preview

Choose **Crank and pistons → Seal & crank lift**. Each stage has its own slider. Selecting a stage sets earlier movements to their endpoints and later movements to zero. Scrubbing does not record a completed repair. Changing the stage does not invoke a physics simulation.

- **RH case** shows the split line horizontally, with the right bank above the left. At zero the stripped case is closed. The upper half and seven RH shells move as one group. The seal and crank remain in their initial positions.
- **Rear seal** frames the rear of the engine and highlights the seal in orange. [Inspect the last contact with the housing](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&stage=seal&travel=9.5#engine-crank) or [return to the seated position](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&stage=seal&travel=0#engine-crank). The shape is rigid in this study.
- **Crank lift** keeps the seal clear of the shaft end. [At zero lift](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=lift&stage=shaft&travel=0#engine-crank), the crank rests in the modeled LH seats. At full lift, the complete assembly clears both split planes. Tap an orange bearing half to identify its bank and main station. The selected part turns light blue. **Show RH** brings the upper bank back into view at its parked position.

## What the sources support

Subaru [ME-100 and ME-03429](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) establish RH-up orientation. [ME-101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) separates case opening, seal removal, shaft lift and bearing removal. [ME-104](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212) treats seal installation separately. [104-H6 photos 219 and 220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) show the shaft retained and out of the case. [Photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) shows the bare half. [ME-03958](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123) distinguishes the main bearing groups. These sources give the assembly relationships. The paths and separations are estimates.

The [special tool listing](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=127) identifies engine stand 18232AA000. The model rotates the assembly to match the drawing. It assumes that the LH half, the RH half and the crank are supported. The images do not establish support forces, tool envelopes, friction or attachment geometry. No physical stand was added. [ME-115](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=223) refers to the center bearing in text while the parts drawing distinguishes the rear station. The model keeps the disputed M7 thrust arrangement visible.

The earlier [rear joint study](phase06-rear-joint.md) gives the seal nominal size and [split-face study](phase06-seam.md) records the rear housing division. The earlier 140 mm RH cutaway still works. This preview extends the modeled gap so the entire shaft envelope fits between the two banks.

## Geometry checks

The study loads the existing installed engine, internal assembly, split castings and rear sections. No installed shape, nominal dimension, material or fastener changed. The 84 objects comprise 27 parts in each bank, 29 crank components including the snout and outlet, and one nominal 86 × 103 × 10 mm seal. Each shell is checked against its original journal and bank. All fourteen shells have a positive mesh gap. The gaps do not establish real bearing clearances.

| Motion in crank coordinates | Display range | Samples at 0.25 mm | Result |
| --- | ---: | ---: | --- |
| RH bank toward −X | 0–240 mm | 961 | No shaft hits or measurable overlap with the seal |
| Seal toward +Y | 0–44 mm | 177 | Peak shared volume 0.00000288 mm³ at a fitted surface, below the 0.001 mm³ test threshold |
| Crank toward −X | 0–120 mm | 481 | No surface hits with either bank or the withdrawn seal |

The viewer turns the crank frame so that negative X points up. The tested crank angle is zero. No intermediate collision result is inferred between samples. The final shaft radius bound is about 76.50 mm. The center lies midway between the split planes at full travel, giving about 43.50 mm on each side. The withdrawn seal sits 32 mm aft of the shaft end.

### Two checks that changed the interpretation

A bounding box alone suggested the outlet and housing could remain in contact through 12 and 10 mm of seal travel. The shaped lip and relieved faces clear sooner. The last sampled contact with the LH casting is at 3.50 mm, the outlet at 9.25 mm and the LH rear housing at 9.50 mm. A local search for a 0.001 mm mesh gap places the latter two crossings at about 9.37 and 9.50 mm. The viewer distinguishes contact from mere axial overlap. These are rigid mesh results, with no claim of physical precision.

As a negative control, the test moves the crank with the seal left seated. At just 0.5 mm the outlet and seal share 56.32 mm³. The viewer rules out that state by construction. This control checks sensitivity to a wrong dependency. It cannot verify damage or force on a real elastomer.

## Verification and reproduction

1. Start from the [split-face assets](phase06-seam.md) and `dist/seam-fit.json`. Run `python -B scripts/check_crank_lift.py` to regenerate `dist/crank-lift.json`. The script reads the shipped mesh triangles and part metadata. It needs the same geometry environment as the case tests.
2. Run `scripts/engine_motion.py`, `scripts/check_support_sweep.py` and `scripts/check_case_seam.py` for the installed sweeps and previous split-face regression. The known mount contacts at extreme roll remain separate from wheel clearance.
3. Run `npm run build` and `npm test`. The latter checks the viewer transform for all 1,619 states, the fourteen shell assignments, both shaft ends, input clamping and the negative control.
4. Run `node scripts/test-crank-lift.cjs` with Chrome and the project Playwright environment. The visible Blender scene **BR | EZ36 crank lift** shows the 84-part parked position reconstructed from the same exports. The live viewer restores vehicle orientation on exit and clears translated parts before timing views.

Checked 961 RH positions, 177 seal positions and 481 crank positions. No shaft collisions occurred in the modeled sequence. Both 3,640-position coupled sweeps found zero wheel contacts with minimum gaps of 94.355 and 84.7503 mm. The mount limits remain open. The 720° cycle and 1,792 mapped geometries passed the regression suite.

Chrome checked the lift, seal, engine and timing views at 390, 1024 and 1350 px. The seam, journals and anatomy checks covered 390 and 1350 px. The mobile-width test selected the M6 LH shell, verified its label and checked the change in surface color. These are desktop browser checks. Physical touch and headset validation remain open.

## Limits and next work

This is a stripped-engine inspection. The 240 mm case spacing, 44 mm seal travel and 120 mm lift are display distances. Verify the support fixture, grip and tool access, lip profile, seal deformation, crank support, shell retention and the disputed thrust position before any service use. Keep the 0.495 mm M7 oil wall, rod tool paths and installed motion limits on the Phase 16 list.

Next in Phase 06, inspect the fourteen main shells at their individual seats. Compare the locking lips, oil holes, grooves and thrust faces with ME-03958, ME-101 and the training photographs. Carry the bank and station IDs into a reversible shell inspection. Keep the service workflow locked pending real evidence.
