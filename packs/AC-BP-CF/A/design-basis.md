# Design basis: AC-BP-CF revision A

## Need and use

- **Capability:** protected cultivation and season extension.
- **Enables:** salads, spinach and radishes earlier in spring and later in autumn; hardening off seedlings before they go out.
- **Replaces:** a bought cold frame. Stands in for a polytunnel on one bed.
- **Depends on:** boards, battens, one bought polycarbonate sheet, someone who opens and shuts it every day.

## When to build it

| You have | Do this |
|---|---|
| An old window with whole glass in a sound frame | A box to its size, the window as lid. Glass breaks and cuts: not where children play |
| A bed that needs cover for a few nights | Fleece on hoops |
| A raised bed AC-BP-RB, or level soil in the sun, and a place for daily care | This pair |
| Nobody there on sunny days in spring | Not this: a shut frame overheats |
| Tomatoes and cucumbers to full height | A polytunnel, AC-BP-PT |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Growing and hardening off low food plants, unheated. |
| Required performance | Lets light in, keeps wind, rain and frost off, opens for air. Stands in the snow and wind below when shut. |
| Capacity and working envelope | 0.84 m2 in each box; plants to 250 mm in front, 400 at the back. |
| Height | 290 mm in front, 435 at the back, fixed. |
| Operating environment | Outdoors all year, on damp soil: service class 3. |
| Duty cycle | Lid opened and shut daily in spring and autumn. |
| Accuracy and tolerances | Box square within 5 mm; no way in for a 4 mm bit under the shut lid. |
| Available materials and components | 28 x 145 treated deck board, 45 x 45 batten, 10 mm polycarbonate sheet, deck screws; shops read in December 2026. |
| Manufacturing constraints | Saw, drill, driver. No joinery. |
| Maintenance requirements | Every board and the sheet can be changed with a driver. |
| Safety requirements | An open lid cannot fall on hands or be thrown over by a gust. No glass. |
| Cost constraints | 165.40 EUR for the priced lines of a pair. Not priced: `HSCREW`, `CORD`. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Low in front, high at the back,** front to the south: more light in, water off.
- **914 mm deep:** the back can be reached from the front without stepping in (S2).
- **Two boxes, not one.** One can be opened while the other stays shut, as S3 advises. Each is carried by two people without tools.
- **One sheet, two lids.** The sheet's channels run down the slope, so that water drains out of them.
- **Three rails down the slope** carry the snow from sheet to walls. The sheet spans under 460 mm.
- **On the raised bed** the boxes stand on the soil between its inside posts. Three bars across the bed's edge are screwed to bed and boxes. **On open ground** four stakes hold each box.
- **Prop and cord:** the prop swings from the lid and its notches sit on the front wall; the cord stops the lid from going over backwards.

## Loads

| Load | Value | Factor |
|---|---|---|
| Snow on the lid | 1.4 kN/m2, none slides off | 1.5 |
| Wind | 392 N/m2, lifting with a factor of 1.1 | 1.5 |
| A person leaning on a wall | 300 N | 1.5 |

Timber as C16, service class 3, gamma_M 1.3.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- The highest use is 0.87, at the lid's middle rail (S1).
- The sheet maker's table ends at 0.8 kN/m2. The step to 1.4 at the smaller width is a calculation (S3), not the maker's word. Another make may carry less.
- Nobody stands, sits or kneels on a lid.
- An open or propped lid in a storm is not calculated.
- How much warmer it is inside, and how many weeks are gained, is not calculated. The weeks named come from Iowa and Nebraska.
- Service life is not known, and none is claimed.

## Acceptance criteria

1. The model checks C1 to C12 and the calculation checks S1 to S10 pass.
2. Tests T1 to T6 pass on the built frames, T7 after the first storm and snow, T8 each autumn.
3. An independent review is recorded and the maintainer releases the revision.
