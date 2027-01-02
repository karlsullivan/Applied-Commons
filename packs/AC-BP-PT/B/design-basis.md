# Design basis: AC-BP-PT revision B

## Need and use

- **Capability:** protected cultivation and season extension.
- **Enables:** tomatoes, cucumbers and peppers in a short summer; salads and greens earlier in spring and later in autumn; a place for the propagation bench AC-BP-PB.
- **Replaces:** a bought steel-hoop tunnel or greenhouse.
- **Depends on:** graded timber, exterior plywood, greenhouse film (a bought product that wears out), water carried or piped in: no rain falls inside.

## When to build it

| You want | Do this |
|---|---|
| Earlier salads from one bed | A cold frame or a low tunnel of fleece on hoops |
| Tomatoes for a household | One module of 3 m, or this one of 6 m |
| Winter growing with heat | Not this: film loses heat as fast as it gains it |
| Shelter on a site with drifting snow, on a ridge, or by the sea | Not this without new calculations |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Growing food crops in soil or raised beds, unheated, with people working inside. |
| Required performance | Stands in the snow and wind below with the film on. Opens along both sides and at both ends for air. |
| Capacity and working envelope | 18.1 m2 for two modules. Path 420 mm between two rows of raised beds. A person of 1850 mm stands upright within 400 mm of the middle. |
| Height | 1.0 m at the eave, 2.5 m at the ridge. Fixed. A higher or wider frame needs new calculations. |
| Operating environment | Outdoors, all year, frost. Damp inside: service class 3. |
| Duty cycle | All year. Doors and sides moved daily in summer. |
| Accuracy and tolerances | Frames alike within 5 mm; tunnel straight within 15 mm. |
| Available materials and components | 45 x 95 C24, 22 x 100 boards, 12 mm birch plywood and deck screws from Estonian shops, December 2026. |
| Manufacturing constraints | Saw, drill, driver. No pipe bender, no welding, no concrete. |
| Maintenance requirements | Film, stubs and boards can each be changed without taking down the frames. |
| Safety requirements | Does not fall on people inside. Two ways out. Nothing burns inside. |
| Cost constraints | 652.20 EUR for the priced lines without film, 1089.46 EUR with a whole roll. Not priced: `CORD`, `LATCH`, `STONE`. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Straight frames.** Post, rafter, rafter, post. Plywood plates on both faces make the eaves stiff, so there is no tie across the path.
- **45 degrees.** Snow slides off film at this slope. The roof then carries 0.70 instead of 1.40 kN/m2 (S2 of `sources/sources.md`: peaked roofs shed snow better than round ones).
- **A frame every metre.** The film has little to span and one frame carries little.
- **Ground stubs.** Only short treated stubs stand in the soil, 700 deep. Two cleats at the foot hold them down: the soil on the cleats weighs more than the wind lifts (S8). A heel board under the surface stops the foot moving sideways (S10). A rotten stub is replaced beside the post.
- **Boards that hold film and frame.** Hip, middle and ridge boards keep the frames upright; diagonal boards in the end bays keep them from falling like dominoes.
- **Film clamped, not nailed.** Battens screwed over the film every 250 mm at the hips and round both ends.
- **Air.** Both sides roll up 730 mm high; a door in each end.
- **Modules.** Three more frames and 3 m of boards, stubs and film add 3 m.

## Loads

| Load | Value | Factor |
|---|---|---|
| Snow, sliding, both slopes or half on one | 0.70 kN/m2 on plan | 1.5 |
| Wind | 422 N/m2 at the ridge, inside pressure +0.2 or -0.3 | 1.5 |
| Own weight | 0.06 kN on each metre of frame | 1.35, or 0.9 where weight holds |

Timber: C24, service class 3, k_mod 0.65 with snow, 0.9 with wind, gamma_M 1.3.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- **Snow that does not slide.** If it freezes to the film, or lies so high at the sides that it cannot slide, the load doubles, from 0.70 to 1.40 kN/m2 on plan. Frame and eaves hold that in the heaviest zone (S17 to S19), with little to spare in the rafters. Drifts are not calculated. So snow is still swept at 150 mm, or the film comes off for the winter.
- **Wind with a door or side open** is not calculated. They are shut before a storm.
- The highest use is 0.97 (S18: the rafters under snow that sticks). The eave screws are used to 0.64 with sliding snow and wind (S3) and 0.88 with snow that sticks (S17): 30 screws in each member, set as drawn.
- Peat, loose sand and wet clay hold the stubs less: test T4 is a must there.
- Frost can lift the stubs (A5). Test T8 measures it.
- Crops hung from the rafters: 150 N on each frame, no more. This is not in the load cases.
- Service life is not known, and none is claimed.

## Acceptance criteria

1. The model checks C1 to C14 and the calculation checks S1 to S19 pass.
2. Tests T1 to T6 pass on the built tunnel, T7 after the first storm and snow, T8 twice a year.
3. An independent review is recorded and the maintainer releases the revision.
