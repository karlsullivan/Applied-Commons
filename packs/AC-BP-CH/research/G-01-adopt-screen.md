<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: screen for an open mobile poultry house design to adopt

Made on 2026-12-12 by Claude Code (claude-opus-5-5) for the maintainer, before revision A. Written up from the pack's research record (`A/sources/sources.md`, `A/sources/selection.md`, `A/design-basis.md`) and the AC database.

## What AC already holds

**Queries** (AC database, read-only): `library_records` for the poultry items and sources; `findings` for projects 176 and 177; library research tasks `design-audit:DES17` and `design-audit:DES19`.

**Records used and what each changed**

| AC record | What it holds | Effect on the design |
|---|---|---|
| X201 Mobile chicken tractor (records 705, 1909, 2092) | community scope and core candidate | The item this pack engineers: a house moved over pasture. `library_items` in the manifest. |
| X203 Roll-away nest box (records 707, 1911, 2095) | community scope and core candidate | Implemented: 8 roll-away nests outside the wall, floor at 8 deg to an egg channel collected from outside. |
| X209 Poultry predator fencing (records 713, 1917) | scope item | The house assumes an electric-netted paddock of at least 4 m2 per hen; the netting is not part of the pack. |
| X202 fixed house, X204 egg conveyor, X206 brooder, X207 feeder, X208 drinker | scope items | Consulted. Not built in: X204 is for flocks far above 60 hens; feeder and drinker are bought; winter housing (X202) is decision 2 in the design basis. |
| DES17 / SRC26 Atelier Paysan timber poultry house; project 176, findings 817 to 842 | open design, CC BY-NC-SA 3.0 FR | Not adopted: non-commercial licence, 250 hens, no structural or snow check. Finding 819 (slide-in steerable axle) is recorded as the option for frequent long moves; finding 824 (dirty eggs in nests, freezing drinkers in wet winters) supports outside-collected roll-away nests and a grazing-season limit. |
| DES19 / SRC28 Farm Hack mobile chicken coop; project 177, findings 739 to 752 and 768 to 776 | open design without build documentation | Not adopted. Finding 772 (floorless house, manure dropped on pasture) supports the floorless choice. |
| AUD02, AUD03 poultry housing audit backlog | audit tasks | Context only. |
| RES40 suitable poultry site, RES44 husbandry and biosecurity competence | resource needs | Site and keeper competence are assumed, not supplied by the pack. |
| Standard `ac-build-pack-docs` | | Applied: OKH manifest, nameplate, licences, STEP. |

**Gaps in AC:** no Estonian snow or wind values, no measured towing forces, no data on Estonian rules for movable animal shelters.

## Open designs screened

| Candidate | Licence | Result |
|---|---|---|
| L'Atelier Paysan mobile poultry house (DES17) | CC BY-NC-SA 3.0 FR (non-commercial) | not adopted |
| Farm Hack mobile chicken coop (DES19) | open, no build documentation | not adopted |
| NDSU plan 5400 range shelter (1933); Washington State College range shelter (1940) | not stated | not adopted: no nests, no snow design, old sizes |
| German commercial mobile houses (NRW organic advisory overview, 2023) | proprietary | features only, no drawings |

Decision: invent (`A/sources/selection.md`).

## German mobile-house features and the decision on each

| Feature | Decision |
|---|---|
| Roll-away nests with egg collection from outside | Adopted (X203): nest floor at 8 deg, outside egg channel and lids. |
| Skids for towing | Adopted: treated timber skids; a slide-in axle (finding 819) is the option for frequent long moves. |
| Pop holes in guides for an automatic opener | Adopted: guides fitted; opener or manual cord is a maintainer decision. |
| Covered run ("wintergarden") for housing orders | Not built; a maintainer decision. |
| Slatted or belt droppings floor | Rejected: the house is floorless and moved every 7 to 14 days. |
| Automatic egg conveyor (X204) | Rejected at 20 to 60 hens. |
| Wheeled chassis with axles | Rejected for revision A: skids are lighter, cheaper and need no metalwork. |
