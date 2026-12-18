# Underbody reference and checks

This Phase 02 study represents a US 2010 Outback 3.6R Limited with a five-speed automatic. Choose Subframes in the viewer or open `#underbody`. The [complete view](../screenshots/underbody-1350.png), [isolated front cover](../screenshots/underbody-apron-1350.png) and [bracket view](../screenshots/underbody-mounts-1350.png) show the resulting model. Geometry has confidence E. The model contains no vehicle-specific measurements.

## Evidence used

| Assembly | Evidence and modeling decisions |
| --- | --- |
| Front splash shield | [2010 cover catalog, drawing 3](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/under_cover_exhaust_cover.html) and [a photo of the genuine replacement](https://www.ebay.com/itm/326787420887) show the open back, small center notch, flanged corners and unequal wings. [Oblique view](https://www.ebay.com/itm/135230656748) and [reverse view](https://www.ebay.com/itm/176942650170) of replacement shields help interpret the molded pockets. The two inboard recesses remain open. The modeled retainers are provisional. |
| Center shields | Drawing 2 shows handed panels with a forward tongue, longitudinal channels and outer clip row. The study mirrors the section and uses three bolt and ten clip locations on each side. The catalog quantities cover both sides. Side-specific contours need independent photos. |
| Transmission and exhaust covers | Drawing 1 shows two center variants. The model follows the CVT/5AT illustration with four mounting tabs. The 3.6R has separate left and right rear shields. The rib patterns and bend depths are estimates. |
| Floor and brackets | [Body panel catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/body_key_kit_bumper/body_panel.html) drawings 1, 4, 5, 6 and 9 establish the tunnel, raised rear pan, spare well, frame transitions, lower radiator support, rear suspension brackets and wheel-apron towers. The lower cradle receivers are constructed around existing nominal axes. The [component register](../frame-parts.json) distinguishes diagram references from inferred interfaces. |
| Rear ears | [2013 cradle](https://www.ebay.ca/itm/132709269469) and [2014 cradle](https://www.ebay.com/itm/132941771487) photos show formed returns and outboard tabs. These later examples guide shape only. The [2010 listings](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/suspension_axle_brake/rear_suspension.html) overlap in February. Neither installed revision has been verified. |

Photos and illustrations stay out of the distribution. Only the front shield and rear cradle details have direct photographic shape checks in this pass. The remaining surfaces follow diagrams, listed part envelopes and adjacent estimated geometry.

## Scale and visual checks

Listed item dimensions can include packaging or describe replacement parts. The following lengths guided overall shape. They do not define mounting locations.

| Reference | Listed plan size, converted to mm | Nominal modeled plan, mm |
| --- | --- | --- |
| [56410AJ00B](https://www.subarupartsdeal.com/parts/subaru-under-cover-front~56410aj00b.html) | 1,346 × 785 | 1,346 × 785 |
| [56411AJ011](https://www.subarupartsdeal.com/parts/subaru-under-cover-center-left~56411aj011.html) | 1,521 × 622 | 1,521 × 606 |
| [59024AJ01A](https://www.subarupartsdeal.com/parts/subaru-cover-complete-exhaust~59024aj01a.html) | 889 × 450 | 889 × 450 |
| [59024AJ02B](https://www.subarupartsdeal.com/parts/subaru-cover-exhaust-r-left~59024aj02b.html) | 693 × 549 | 632 × 538 |

The rear shields start behind the estimated rear cups. That leaves a shorter panel than the replacement listing suggests. Confirm the cup-to-muffler spacing and the front flange on the car before revising the length.

In the genuine front cover photo viewed at 940 px width, the silhouette spans roughly 846 px. The outer pocket centers are about 693 px apart, the inner pockets about 171 px and the center notch about 139 px wide. Dividing by the width gives 82%, 20% and 16%. The corresponding model ratios are 1,104/1,346, 278/1,346 and 216/1,346. These are approximate image proportions with perspective error. Depth and thickness remain inferred.

## Verification scope

- The linked structure contains 846 mesh occurrences in 29 groups. Mounts exposes 85 reference points, including holes, recesses, seat axes and provisional fastener centers. Points are projected through surfaces. Isolate the group to reduce overlap.
- The nine principal sheets use closed triangulated skins with perimeter and hole walls. Packaging checks signed volume, manifold edges and the expected hole count by Euler characteristic. It also tests the six main protective sheets for triangle overlap with other groups. It excludes the sheet's own hardware and intentional seams between adjacent floor pans. These tests do not check full-vehicle clearance.
- Ten body-side sockets take X and Y from their mating cradle, transmission and rear frame anchors. Their elevations and dimensions remain model assumptions. Positive X is toward the driver, positive Y rearward and positive Z upward from the ground below the front axle. The original steering geometry stays unregistered.
- The next checks need actual underside photographs with scale, frame datum dimensions, mounting-face heights and identification of the rear subframe revision. The model is unsuitable for fabrication or installation decisions.
