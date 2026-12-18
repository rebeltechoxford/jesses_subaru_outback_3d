# Independent read: EZ36D crank, bearing and cylinder layout (2010 H6 service manual)

Source: the cached 2010 H6 engine section PDF (ignored `.work/datum03/h6.pdf`). Page references use the printed ME(H6DO)-N number, with the PDF page in brackets.
Renders and crops stayed in the ignored `.work/phase06/review/` folder. Written by an independent review agent that did not read the project docs or the model; reconciled in [Phase 06](../phase06.md).
I did not read the project docs, the `*.md` files or `ez36.py`.

## 1. Main journals: count, numbering and bearing types

| Item | Finding | Evidence | Confidence |
|---|---|---|---|
| Count | **7 main journals** | ME-5 [113] journal O.D. table "#1,#3,#5,#7" and "#2,#4,#6"; ME-115 [223] table; ME-15 [123] fig ME-03958 shows 7 bearing pairs. ME-114 [222] uses the "#1 and #7 crankshaft bearings" to support the crank as V-blocks, so those two are the end journals. | High |
| #1 end | **#1 is at the front (pulley/key end) and #7 at the rear (drive-plate end).** | Fig ME-03958 [123]: the shells are drawn in a row from the nose (Woodruff key (14), lower left) toward the drive plate (2) (upper right) as (15),(16),(15),(16),(15),(16),(17). The direction is drawn, not stated in text. ME-00600 [223] shows the end bearing next to the bolt-hole flange with #7-type thrust (see section 2), which supports #7 at the rear. | High (figure-implied; Subaru convention agrees) |
| Bearing types | **#1, #3, #5 = item (15); #2, #4, #6 = item (16); #7 = item (17).** | ME-15 legend [123]. ME-5 / ME-115: #7 standard shell is thinner (1.992–2.009 vs 1.996–2.013 mm), and #2/#4/#6 undersize shells are 0.004 mm thicker than #1/#3/#5. All journal O.D.s are the same (63.992–64.016 mm). | High |

## 2. Thrust bearing location: the text and figures disagree

| Source | Says | Confidence it reflects the EZ36 |
|---|---|---|
| Text, ME-115 [223] step 4: "measure the thrust clearance of crankshaft at **center bearing**" | #4 (centre of 7) | Low. This reads like carry-over wording from another engine's manual. |
| Fig ME-03958 [123] | Item (17) **#7 (rear)** is the only shell drawn with side flanges/thrust faces. #1–#6 are plain. | Medium-high |
| Fig ME-00600 [223] (the figure beside that same text) | The feeler gauge is inserted at the **end journal next to the bolt-hole flange (rear)**, not at the centre. | Medium (old figure number, but it shows the end bearing) |
| Spec table ME-5 / ME-115 | #7 has its own shell part and thickness class | Supports #7 being a special (flanged) bearing |

**Verdict:** the figures put the thrust at **#7 (rear)**. The text says "center bearing". I have not averaged these: the drawings and the separate #7 part support the rear location, and the text is the outlier. Thrust clearance is 0.030–0.115 mm.

## 3. Cylinder numbering and banks

| Item | Finding | Evidence | Confidence |
|---|---|---|---|
| #1, #3, #5 | **RH bank (passenger side, US car)** | ME-31 [139]: "When inspecting #1, #3 and #5 cylinders … remove the fuel pipe protector (RH) … rocker cover (RH)". For #2/#4/#6 you remove the battery and the LH protector/rocker cover (ME-31/32 [139–140]). | High |
| #2, #4, #6 | **LH bank (driver side)** | As above | High |
| Front pair | #1 (RH) and #2 (LH) are at the front. ME-15 numbers the pins 1–6 from the front, and the mains alternate under them (see section 5). | Figure-implied | Medium-high |
| Forward bank | **The RH bank is forward.** | Figs ME-03430 [209] and ME-03433 [208] show the RH half block deck (step 26 "Face the cylinder block (RH) up"), with FRONT to the right and the upper bolts at the top of the drawing. That orientation fits a view from the RH side. There are 7 bolt columns at a uniform ~30.6 pt pitch, which look like the 7 main-bearing positions. The three RH bores sit centred between columns 1–2, 3–4 and 5–6 counted from the front. So the RH pins are throws 1, 3 and 5, and the LH pins (throws 2, 4, 6) are offset rearward by one main pitch. | Medium-high (geometry from the drawing; the manual does not state it) |

Also: ME-110 [218] says the bore size stamp is on the "front upper face" of the block. Fig ME-00585 lists main marks #1–#7 and bore marks #1–#6, but it does not show which bank each bore is on.

## 4. Firing order and crankpin phasing

- **Ignition order: 1-6-3-2-5-4** (ME-2 [110]). High confidence.
- **Rotation: clockwise viewed from the front.** ME-32 [140] steps 8 and 11 say "Turn the crankshaft clockwise" and "Further turn the crank pulley clockwise", meaning the pulley is turned in its working direction. The manual never says "direction of rotation" explicitly. Medium-high confidence.
- Convention: φ = angle of the pin at #1 firing TDC, measured **against** the rotation direction (i.e. counter-clockwise from the front) from the RH cylinder axis. A pin reaches its own cylinder's TDC after the crank turns φ' (as derived below). The banks are 180° apart. Firing TDCs fall at 0/120/240/360/480/600 crank degrees.
  The working is φ_i = bank_i − θTDC_i, taken in the rotation direction (RH = 0°, LH = 180°).

| Cyl | Bank | Firing TDC (crank °) | Pin angle in rotation direction from the RH axis at #1 TDC |
|---|---|---|---|
| 1 | RH | 0 | 0° |
| 6 | LH | 120 | 60° |
| 3 | RH | 240 | 120° |
| 2 | LH | 360 | 180° |
| 5 | RH | 480 | 240° |
| 4 | LH | 600 | 300° |

Here "pin angle X" means the pin is X degrees ahead of #1's pin in the direction of rotation, so it gets to the RH axis X degrees earlier. Equivalently, it gets there (360 − X) degrees later.

- Consequences, with high confidence because they follow arithmetically from the firing order and the boxer layout:
  - Opposed pairs (1/2, 3/4, 5/6) are **180° apart**. This is a true boxer: no shared pins.
  - The pins in each bank are 120° apart.
  - Adjacent throws step by 60° in the angle sequence 1(0), 6(60), 3(120), 2(180), 5(240), 4(300).
- If rotation were the other way, every angle mirrors (3↔5 and 4↔6 swap 120°/240° and 60°/300°). The 180° opposed relationship does not change.
- Front-to-rear in throw order (1, 2, 3, 4, 5, 6), the pins sit at 0, 180, 120, 300, 240, 60.

## 5. Main between opposed pins, and bank stagger

- **There is a main journal between every pair of adjacent pins, including between the opposed pairs.** Seven mains and six pins, one pin per throw (ME-5, ME-15). The rods have individual thrust clearance (0.070–0.330 mm, ME-113 [221]), so there is one rod per pin, flanked by webs.
  - Layout: main1 – pin#1 – main2 – pin#2 – main3 – pin#3 – … – pin#6 – main7.
  - Confidence: high on the count; medium-high on the order, which is figure-implied.
- So the **bank stagger** (the fore-aft offset between #1 and #2 bore centres) is ≥ ½ pin width + web + main width + web + ½ pin width. That equals one crankpin width + one main width + two webs. The in-bank bore pitch is 2 × stagger.
- Scale estimate from the vector drawing ME-03430 [209], also seen in ME-03433 [208]:
  - The bore circles are 58.5 pt diameter at a 61.3–61.6 pt pitch.
  - The bolt columns are 30.6 pt apart.
  - Setting 58.5 pt = 92 mm bore gives an in-bank **pitch of about 96.6 mm**. The bolt-column / main pitch and **stagger come out at about 48 mm**.
  - The drawing is not guaranteed to be to scale, and the circle could be a chamfer or liner edge rather than the true bore.
  - **Best estimate: stagger 46–51 mm (nominal about 48 mm). In-bank pitch about 93–102 mm (nominal about 97 mm).** Confidence: medium.
- A hard lower bound that does not depend on the drawing: the in-bank pitch must be greater than the 92 mm bore plus a liner wall. That makes the stagger more than about 47 mm.
- **An 18 mm stagger is not physically plausible.** It would make the in-bank pitch 36 mm, which is well under the 92 mm bore. It would also have to fit a rod big end, a main journal and two webs into 18 mm. A 52 mm pin with a typical rod width of about 18–22 mm alone uses most of that. Confidence: high.

## 6. Procedure cross-checks

| Procedure item | Ref | Consistent with the section 4 phasing? |
|---|---|---|
| Rods/pistons come out in pairs **#1+#4, #2+#5, #3+#6**, with #1 set "at the mid point between TDC and BDC" | ME-98 [206], ME-100 [208] | **Yes.** Each pair is 60° apart in pin angle (0/300, 180/240, 120/60). The three pairs partition the six pins into angle-adjacent couples 120° apart, so three crank positions 120° apart serve all six. Opposed pairs (180°) would not group like this. This holds for either rotation direction, so it does not establish rotation. |
| #1 and #4 rods are pushed out of opposite sides (arrow left for #1 in ME-03426, right for #4 in ME-03428) | ME-99/100 [207–208] | Yes. #1 and #4 are in opposite banks. |
| "turning the crankshaft (ST) counterclockwise will remove the connecting rod cap" | ME-98 [206] | Neutral. The engine stands front-up and the turn is only a local action to release the cap. It does **not** say which way the engine runs, and it does not contradict clockwise running rotation. |
| Crank sprocket "Top mark" at 12 o'clock = #1 TDC; key at 3 o'clock | ME-67 [175] | Gives a reference for #1 TDC (key 90° from the mark). It does not pin down rotation. |
| Install pistons in order #1 to #6; the piston front mark faces the engine front | ME-105/106 [213–214] | No phasing information |

No contradiction found.

## 7. Rod length, compression height, pin offset

- **None found.** I searched the text for "compression height", "rod length", "center distance" and "offset". The only "offset" hit is about camshaft "offset wear" on ME-85.
- Related data:
  - Piston pin Ø 22 mm. Crank pin Ø 52 mm. Main Ø 64 mm. Bore × stroke 92 × 91 mm.
  - Piston grade point H = 37.3 mm. This is a measuring height on the skirt from the piston bottom (fig ME-00172), not the compression height.
  - Bore gauge heights are 10/45/80 mm from the deck.
  - "Standard height of cylinder block 202 mm" (ME-3, ME-110).
- If the 202 mm is measured from the split plane (crank axis) to the deck, it implies rod length + compression height + deck clearance ≈ 202 − 45.5 = **about 156.5 mm**. That is my inference, not a stated value. Confidence: low-medium.
- Rod section views (ME-03425 etc.) are schematic and not to scale.

## Disagreements to keep separate

1. **Thrust bearing:** the text says "center bearing" (#4). The figures ME-03958 and ME-00600, plus the special #7 shell, point to #7 at the rear.
2. **Bank forward/aft and journal numbering direction:** these come only from drawings (ME-03958 order, ME-03430/03433 geometry). No text states them.
3. **Rotation direction:** this is inferred from the "turn clockwise" service instructions, not stated as the engine's rotation.
