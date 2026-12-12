# Design basis: AC-BP-CH revision A

**DRAFT, NOT BUILD-READY.**

## Use

Night housing and laying for 50 laying hens on pasture in Estonia, April to October. The hens range by day on a paddock of at least 200 m2 (4 m2 per hen) fenced with electric poultry netting (X209). The house is towed to fresh grass every 7 to 14 days, empty of people, at walking pace, by a compact tractor or ATV in four-wheel drive. It is anchored at all four corners whenever parked.

Site: black loamy topsoil over clay. The skids stand on the turf; no foundation. Ground screw anchors in the clay, each pull-tested on site (T5).

## Flock rules

| Rule | Value used | Source |
|---|---|---|
| Inside stocking | at most 6 hens/m2 of floor; 5.99 as built | Regulation (EU) 2020/464 Annex I Part IV (organic laying hens) |
| Perch | 180 mm per hen; 10.2 m provided for 9.0 m needed | Reg. (EU) 2020/464 Annex I Part IV |
| Nests | at most 7 hens per nest; 8 nests | Reg. (EU) 2020/464 Annex I Part IV |
| Outdoor | 4 m2 per hen, rotated | Reg. (EU) 2020/464 Annex I Part IV |
| Pop hole | 450 x 450 mm; at least 4 m per 100 m2 of floor | Reg. (EU) 2020/464 Art. 15; 1999/74/EC Art. 4 (35 x 40 cm) |
| Perch spacing | 300 mm clear between perches, 200 mm from walls | Directive 1999/74/EC Art. 4 (applies from 350 hens; used as guidance) |
| Ventilation | permanent eave vents 1.22 m2, 15 % of the floor | AC design rule (practical guidance: about 1/10 of the floor) |
| Roll-away nest | floor 8 deg to an egg channel; nest 300 x 350 mm, entrance 350 mm above ground | commercial practice about 7 deg; builders report more than 7 deg needed (research/G-01) |

The rules are met as built (results.md, welfare table). The pop-hole sill is 225 mm above ground; Art. 15 asks for a ramp where pop holes are raised (open for revision B).

## Loads

| Action | Value | Basis |
|---|---|---|
| Snow | s_k 2 kN/m2, roof 1.60 kN/m2 (mu1 0.8) | EN 1991-1-3. Estonian NA value not seen; older Estonian practice 1.5 to 1.75 kN/m2; 2 used. To confirm. |
| Wind | v_b,0 23 m/s, terrain II, q_p 0.49 kN/m2 | EN 1991-1-4. Estonian NA value not seen; to confirm. |
| Roof point load | 1.0 kN | EN 1991-1-1, roof category H |
| Hens on perches | 2.5 kg every 150 mm plus a landing hen at 2 x | AC design rule |
| Nests | 2 hens per nest, pad and eggs, a person leaning on a lid | AC design rule |
| Towing | friction 0.7 on wet grass, x1.2 mass, x1.3 dynamic | AC design rule; test T6 measures it |

Combinations and the full assumption list: engineering/calculations/results.md.

## Choices

- **Floorless.** Droppings fall on the grass, the house is light, and moving it breaks the coccidiosis cycle (AC finding 772). Litter floors, droppings pits and manure belts belong to fixed or winter houses.
- **Skids, not an axle.** No metalwork, jack or tyres; field-proven under German steel-skid houses; suits 571 kg. A single slide-in steerable axle (AC finding 819) is the option for frequent long moves.
- **Monopitch on the long side**, low side over the nests, high side for headroom at the rear door.
- **Roll-away nests outside the wall**, collected from outside: clean eggs (AC finding 824) and no entry into the house.
- **Anchors always.** Unanchored, the empty house can move in gusts of about 14 m/s (51 km/h).

## Limits

- Flock 20 to 60 hens (design/parameters.json limits).
- Grazing season. Not designed for snow drifts against the walls, a full snow load with hens shut in for weeks, or frost-free water.
- Towing on level or gently sloping pasture; not on roads.

## Maintainer decisions

1. Winter: (a) house parked in a barn or shelter; (b) a winter quarters building; (c) a revision B with a floor, insulation and frost-free water.
2. Automatic pop-hole opener (guides fit one) or the manual cord.
3. A covered run ("wintergarden") for bird-flu housing orders.

## Open for revision B

- Snow and wind: s_k 2 kN/m2 and v_b,0 23 m/s are above the indicative Estonian values (1.25 to 1.75 kN/m2 and 21 m/s, third-party tools); confirm from the national annexes.
- A ramp to the raised pop hole.
- Estonian rules for a movable animal shelter.
- Graded treated timber (designed as C18) and the roof sheet supplier's span table for 500 mm batten spacing.

## Acceptance criteria

commissioning/acceptance-tests.md T1 to T8: dimensions and rules as built, predator gaps, perch load, egg roll, anchor pull test to 5.3 kN, tow test, rain, doors.
