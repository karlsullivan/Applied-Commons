# Design basis: AC-BP-CH revision B

**DRAFT, NOT BUILD-READY.**

## Use

Night housing and laying for 50 laying hens on pasture in Estonia, April to October. The hens range by day on a paddock of at least 200 m2 (4 m2 per hen) fenced with electric poultry netting (X209). The house is towed to fresh grass every 7 to 14 days, empty of people, at walking pace, by a compact tractor or ATV in four-wheel drive. It is anchored at all four corners whenever parked.

The skids stand on the turf; no foundation. Ground screw anchors suited to the soil, each proof-loaded when set (T5).

## Flock rules

The flock is not certified. The values below are welfare guidance taken from two EU texts: the organic rules for laying hens (Commission Implementing Regulation (EU) 2020/464) and the laying-hen directive (Council Directive 1999/74/EC), which does not apply to establishments with fewer than 350 laying hens (Art. 1(2)). Where they differ, the more generous value is used.

| Rule | Value used | Source |
|---|---|---|
| Inside stocking | at most 6 hens/m2 of floor; 5.99 as built | Reg. (EU) 2020/464 Annex I Part IV point 3 (6 per m2 of usable area; the directive allows 9) |
| Perch | 180 mm per hen; 10.2 m provided for 9.0 m needed | Reg. (EU) 2020/464 Annex I Part IV point 3 (18 cm; the directive asks 15 cm) |
| Nests | at most 7 hens per nest; 8 nests | Reg. (EU) 2020/464 Annex I Part IV point 3; Directive 1999/74/EC Art. 4(1) point 1(c) |
| Outdoor | 4 m2 per hen, rotated | Reg. (EU) 2020/464 Annex I Part IV point 3 |
| Pop hole | 450 x 450 mm; at least 4 m per 100 m2 of floor | Reg. (EU) 2020/464 Art. 15(1)(d) (length); Directive 1999/74/EC Art. 4(1) point 3(b)(i) (at least 35 cm high and 40 cm wide) |
| Perch spacing | 300 mm clear between perches, 200 mm from walls | Directive 1999/74/EC Art. 4(1) point 1(d) |
| Ventilation | permanent eave vents 1.22 m2, 15 % of the floor | AC design rule (practical guidance: about 1/10 of the floor) |
| Roll-away nest | floor 8 deg to an egg channel; nest 300 x 350 mm, entrance 350 mm above ground | commercial practice about 7 deg; builders report more than 7 deg needed (research/G-01) |

The rules are met as built (results.md, welfare table). The pop-hole sill is 225 mm above ground, the height of the end sill on its skid: a hen steps it, so the house has no ramp. The organic rules ask for a ramp where pop holes are raised (Art. 15(1)(e)); an offcut of 45 x 195 laid from the sill to the ground serves where one is wanted.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Night housing, laying and roosting for a flock of laying hens on pasture, moved to fresh grass every 7 to 14 days. |
| Required performance | Carries the snow, wind, perch, nest and towing loads below with every strength and stiffness check at a utilisation of 1.0 or less; stays put when anchored; meets the flock rules above; keeps out foxes, martens and rats when shut. |
| Capacity and working envelope | 50 hens (20 to 60 by parameter); house 4300 x 2400 mm, 2292 mm high; 5 perches, 8 nests. |
| Operating environment | Outdoors in Estonia, April to October; service class 3 (EN 1995-1-1); snow s_k 2 kN/m2, wind v_b,0 23 m/s; ammonia and droppings inside. |
| Duty cycle | Occupied every night of the grazing season; towed every 7 to 14 days on level or gently sloping pasture; anchored whenever parked. |
| Accuracy and tolerances | Parts within 2 mm of length; base diagonals equal within 10 mm; nest floors at 8 deg so an egg rolls to the channel; no gap over 12 mm anywhere a predator could enter. |
| Available materials and components | Treated and untreated planed softwood, 18 mm birch plywood, trapezoidal steel sheet, welded mesh, perforated steel strap, bolts and screws from builders' merchants, ground screw anchors and ratchet straps (materials/procurement.md). |
| Manufacturing constraints | Hand-held power tools; the four steel plates cut and drilled to CH-005 (a metal shop or a drill press); no welding. Two people, 4 to 5 days. |
| Maintenance requirements | Checks at every move and after storms, monthly nest and hinge care, end-of-season cleaning and repainting, a skid rot check every 3 years (operation/maintenance.md). |
| Safety requirements | Anchor tension 5.3 kN (design) proven by a proof load of 6.7 kN on each anchor; towed at walking pace with nobody inside or on it; no CCA-treated timber; predator-proof when shut. |
| Cost constraints | Lowest-cost retail materials that meet these requirements. Priced so far: Total unknown: 1418.52 EUR for the priced lines, plus 21 line(s) without a price (SHEET, MESH13, STRAP40, FLAT60x8, H5x45, S6x160, CS5x40, RS48x35, B10x200, B12x130, SHACKLE, ANCHOR, RATCHET, HINGE, HASP, NESTPAD, FILLER, STAPLE, PEG, CORD, PAINT). Estonia, retail, prices checked 2026-12-12. |
| Acceptance criteria | The section "Acceptance criteria" below: tests T1 to T8 in commissioning/acceptance-tests.md. |

## Loads

| Action | Value | Basis |
|---|---|---|
| Snow | s_k 2 kN/m2, roof 1.60 kN/m2 (mu1 0.8) | EN 1991-1-3. Estonian NA value not seen; older Estonian practice 1.5 to 1.75 kN/m2; 2 used. To confirm. |
| Wind | v_b,0 23 m/s, terrain II, q_p 0.49 kN/m2 | EN 1991-1-4. Estonian NA value not seen; to confirm. |
| Roof point load | 1.0 kN | EN 1991-1-1, roof category H |
| Hens on perches | 2.5 kg every 150 mm plus a landing hen at 2 x | AC design rule |
| Nests | 2 hens per nest, pad and eggs, a person leaning on a lid | AC design rule |
| Towing | friction 0.7 on wet grass, x1.2 mass, x1.3 dynamic | AC design rule; test T6 measures it |

Combinations (EN 1990 Tables A1.2(A) and (B), recommended factors; the national annex may change them):

| Combination | Members and joints | Design action |
|---|---|---|
| Permanent + snow | battens, rafters | 1.35 G + 1.5 S, medium-term |
| Permanent + roof point load | battens | 1.35 G + 1.5 x 1.0 kN, instantaneous |
| Permanent + wind, snow accompanying | posts | 1.35 G + 1.5 W + 1.5 x 0.7 S, short-term |
| Wind uplift, permanent favourable | batten screws, gussets, post bolts, end walls, straps, rails | 0.9 G + 1.5 W, short-term |
| Hens and nests | perches, ledgers, nest units | 1.5 (hens + nest unit + eggs), long-term; a person leaning on a lid, 1.5 x 300 N |
| Towing | skids, tow plates | 1.5 x 1.3 (dynamic) x start-up pull; skids 1.5 x 1.3 x (house + hens) spanning the house length |
| Stability (EQU) | anchors, straps, plate bolts | 0.9 G stabilising, 1.5 W destabilising |

The anchor, strap, tow-plate and nest forces in this pack are design values; the wind uplift and horizontal forces listed per case in results.md are characteristic. The wind pressure coefficients used are listed in results.md.

## Choices

- **Floorless.** Droppings fall on the grass, the house is light, and moving it breaks the coccidiosis cycle (AC finding 772). Litter floors, droppings pits and manure belts belong to fixed or winter houses.
- **Skids, not an axle.** No metalwork, jack or tyres; field-proven under German steel-skid houses; suits 571 kg. A single slide-in steerable axle (AC finding 819) is the option for frequent long moves.
- **Monopitch on the long side**, low side over the nests, high side for headroom at the rear door.
- **Roll-away nests outside the wall**, collected from outside: clean eggs (AC finding 824) and no entry into the house.
- **Anchors always.** Unanchored, the empty house can move in gusts of about 14 m/s (51 km/h). Each anchor is proof-loaded to 1.25 times its design tension when set, because clay holds less when wet than on a dry test day (engineering judgement, not a value from a standard). The loss of one windward anchor is not designed for: the other would take twice the tension, so the straps and anchors are checked at every move and after storms.

## Limits

- Flock 20 to 60 hens (design/parameters.json limits).
- Grazing season. Not designed for snow drifts against the walls, a full snow load with hens shut in for weeks, or frost-free water.
- Towing on level or gently sloping pasture; not on roads.

## Maintainer decisions

1. Winter: (a) house parked in a barn or shelter; (b) a winter quarters building; (c) a revision B with a floor, insulation and frost-free water.
2. Automatic pop-hole opener (guides fit one) or the manual cord.
3. A covered run ("wintergarden") for bird-flu housing orders.

## Open

- Snow and wind: s_k 2 kN/m2 and v_b,0 23 m/s are above the indicative Estonian values (1.25 to 1.75 kN/m2 and 21 m/s, third-party tools); confirm from the national annexes.
- Estonian rules for a movable animal shelter.
- Graded treated timber (designed as C18) and the roof sheet supplier's span table for 500 mm batten spacing.
- End-wall racking: the perforated-shear-wall model (AWC SDPWS, not Eurocode 5) to be accepted or replaced by a reviewer, or the door and centre studs tied down.

## Acceptance criteria

commissioning/acceptance-tests.md T1 to T8: dimensions and rules as built, predator gaps, perch load, egg roll, anchor proof load 6.7 kN, tow test, rain, doors.
