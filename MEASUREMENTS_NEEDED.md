# Measurements that would improve the model

## 2026-12-18 UTC · Phase 03 review and Phase 04 H6 front exhaust

Track remaining work together in [Phase 16](documentation/phase16.md). The nearest new modeled gap is 4.4421 mm at the left return pipe and front tunnel shield. Check hanger and engine movement against measured positions.

## 2026-12-18 UTC · Phase 04 rear exhaust, tank dimensions and mount contacts

Locate the tank seam, sump, rear step, saddle and extremities relative to the band seats and body datums. Identify what the catalog sizes include. Confirm thickness, internal displacement and vapor space. Measure the 15 centers and axes independently of the [model contacts](dist/epb-mounts.csv). Obtain minimum cable bend radii and loaded traces. Prioritize the cold and hot movement envelope at the center pipe below the rear crossmember, the right flange near the anti-roll bar and the forward shield tab beside the left casing.

## 2026-12-18 UTC · Phase 04 tank and parking brake fit

Resolve the [envelope discrepancy](documentation/epb.md#tank-installation-and-mounting-checks) with an installed tank scan or dimensioned drawing in the existing body coordinate frame. Check the shell seam, service covers, tunnel profile, exhaust sweep and band seats. Register the [15 modeled interfaces](dist/epb-mounts.csv). Prioritize the bracket bolt, left casing at the shield tab and right free span at the link stud. No drilling or routing decisions from estimated coordinates.

## 2026-12-18 UTC · Phase 04 electronic parking brake

Record the fitted actuator label, its three mounting seats and the tank and shield sections in a shared datum. Locate the cable clips and gland centers, measure exposed length and minimum bend radius through travel, and register the secondary lever, inner wire guide and strut interface. Prioritize the right cable near the link stud at compression. Check actual clearances and the [Phase 03 watchlist](documentation/phase03-watchlist.md).

## 2026-12-18 UTC · Phase 04 ABS and brake lines

Verify the [six sheet crossings and two VDC mounting feet](documentation/abs.md) with sections and fastener locations. Confirm the installed module, outlet clocking, actual encoder faces, hose free lengths on both sides of clips, cable slack and bend radii at full steering and travel. Check the master cylinder datum and connector assignment against the car. Carry forward the [Phase 03 watchlist](documentation/phase03-watchlist.md).

## 2026-12-18 UTC · Phase 04 brake controls

Carry the [Phase 03 watchlist](documentation/phase03-watchlist.md) through the braking work. Establish the booster face and axis, stud pattern and clocking relative to the firewall and column. Locate the pedal pivot, floor reference, rest angle and switch. Confirm master casting and reservoir envelopes, threaded outlets, vacuum path, VDC bracket and port layout. Verify brake hose anchors, steering travel, droop and compression with the installed parts before accepting routing.

## 2026-12-18 UTC · Phase 03 coupled motion

Prioritize rear toe versus wheel travel. The [current model](documentation/linked.md) predicts 3.53° inward per wheel at +50 mm and 2.09° outward at −25 mm. Confirm the rear upper arm inboard spacing, carrier and fork sections and suspension stop locations. Register the frame and sill profiles, steering arm, rack centerline, inner joint spacing and stroke in the body coordinate system. The sampled minimum tire gaps are sensitive to those inputs. The [joint register](dist/joint-register.csv) lists assumptions by side.

## 2026-12-18 UTC · Phase 03 fits

Measure the rear upper joint and lower fork at the pin axis, including jaw separation, eye thickness, bushing shoulder and travel stops. Then check the caliper mounting face offsets, guide pin bores and brake support castings, damper rod shoulder, spring pan heights and bearing seal stack. See the [modeled fits](documentation/phase03-fits.md). Register the rack and joint coordinates in the same body datum before solving the linked suspension.

## 2026-12-18 UTC · Phase 03 component inspection

Compare actual joint sections to the [contact register](documentation/phase03-contacts.csv), starting with the rear outer eye and fork, upper ball seats, brake carriers, bearing shoulder and spring seats. Measure valve bore size and angle, the arm pivots and the subframe-to-hub transform. Check the real casting sections before inferring service fits from these digital surfaces.

## Phase 03 model review

Check [the revised model](documentation/wheelhouses.md) against actual front and rear liner sections, clip and flap locations, side frame profile at outer lock, rear sill, upper arm relief, damper crown and fastener bores. Confirm the #13 width discrepancy of 1 mm between BS-67 and BS-85, body-to-ground transform, rack endpoints and wheel profile. The 17.54 and 23.83 mm samples are estimates from mesh vertices. They cannot establish available physical clearance.

## Wheel clearance findings

Prioritize the rear liner and tire section at static height, the front floor and apron at steering lock, the front and rear lower arm centers and both tie-rod ends. Measure the hub face, disc mounting web and inner wheel profile independently. Use the [sample locations](clearance-report.json) and [test scope](documentation/brakes.md) to distinguish geometric overlaps from actual vehicle observations.

## Factory span registration and suspension

Use the [body datum check](documentation/body-datums.md) for relative dimensions. Confirm the axle-to-72 distance, sill reference height at known load, remaining upper stud positions, bracket heights and actual rear frame revision. Measure each rear shield outline and all eight bolt centers relative to the rear frame. This supersedes the earlier replacement-envelope comparison below.

Record the actual wheel markings and loaded radii. Measure the rotor hat and hub mounting planes, upper spring seats, inboard and outboard pivots, joint axes, damper lengths, valve hole and transmitter. Check [suspension limits](documentation/suspension.md) before using any inferred clearance.

## Underbody panel checks

Verify the front shield notch width, wing asymmetry and actual use of the two open inboard recesses. Capture separate left and right center cover outlines and the sill-to-cover offset. Check the tunnel shield tabs, rear cup to muffler clearance and rear shield lengths. The current left shield is about 61 mm shorter than the listed replacement envelope. The [underbody evidence record](documentation/underbody.md) explains that discrepancy.

Survey the strut seat patterns, rear floor rail sections, wheel well depth and all ten bracket face heights in the same vehicle coordinate system. The viewer exposes 85 estimated construction points across the earlier frame and new underbody studies. These are separate from the dimension register.

## Subframe registration

Record the front and rear cradle attachment centers and mounting-face heights relative to the vehicle datums, including left/right and diagonal separation. Record rack mounting axes, clamp spacing, bore diameters and pinion angle independently. Confirm the H6 center eye axis, both engine stud centers and transmission support offsets. Identify the rear subframe revision from the actual vehicle or a build-specific lookup. The month alone is ambiguous. Keep identifying material private.

The 22 model anchors in Subframes.blend are estimated construction points. They are excluded from the measured register. Geometry around the holes and fasteners is illustrative and unsuitable for fit checks.

## Front lighting and fascia

The [two fitted pictures](documentation/exterior-reference.md#front-contour-and-optical-review) constrain appearance. Record lamp-to-hood and bumper gaps, lens perimeter and depth, reflector center spacing, fog bezel and mounting tabs separately if accessible. A matching paint code, calibrated diffuse and grazing-light photos, lens condition, tire sidewall evidence and a known scale would support the actual vehicle layer. Keep identifying photos private.

## Exterior surface validation

- Confirm the actual color, wheel finish, tire markings, roof options, trim, bumper accessories and visible condition separately from the silver factory reference.
- For precise comparisons, record level side, straight front, straight rear and both front corners at known camera heights and focal lengths. Keep the whole vehicle in frame and note tire loading. Keep owner evidence and identifying details outside the repository.
- Check front and rear overhang split, wheel center to arch lip, rocker height, flare widths, grille corners, lamp tip stations, D-pillar break and mirror projection. Measure grain and texture repeat with a scale in frame. The [image checks](documentation/exterior-reference.md) only compare proportions.

Record units, endpoints, method, uncertainty and date. Keep original owner photos and identifying records in private/ outside Git. Use existing service access and removed parts when available.

1. Pump face and side views with a scale in the same plane. Measure pulley OD, groove pitch, face opening diameter and center spacing, shaft bore and offset to the mounting face.
2. Inlet joint and seal. Capture elbow clocking, flange outline, bolt center to port center, bore and seal groove section. Check hose direction and clamp position against the actual car.
3. Vehicle survey. Record both rack mounts, firewall pass-through, axle centers and engine mounts in one coordinate frame. Include loaded hub heights and vehicle load.
4. Bracket faces, mounting hole locations, fastener lengths, hose centerlines and belt alignment. Recheck after engine and structure modeling.

Missing values stay unknown. Continue independent work on references and inspection tools.

## Phase 02 body registration

The nominal 4,780 mm length minus the 2,740 mm wheelbase leaves 2,040 mm across both overhangs. Verify the split with perpendicular axle-to-bumper projections. Obtain applicable body repair datum drawings for the front crossmember and both rack bushing centers. The rendered wheel arches and five-spoke markers do not establish suspension points or actual wheel design.
