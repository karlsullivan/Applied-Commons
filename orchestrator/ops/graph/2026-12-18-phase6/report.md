# Closeout phase 6: presentation refinement and technical closeout — report

Policy: `orchestrator/orchestrator/policies/presentation-refinement-closeout.md`. Deployed 2026-12-18 04:27 UTC: AC a6a0328..474a256 (ac-api image 6cb8a68), Apollo a13a957..d5bd198. Graph changes: updates 482 and 483 (`c6_tech.py`). The architecture is unchanged: needs → capabilities → technologies → designs.

## What changed, by section

| § | Change | Where |
|---|---|---|
| 1 | Research catalogue: one table of all 489 projects, 1.68 MB → 123 KB. The preliminary records are on 9 pages of 50, each with a filter, and every old `projects.html#p-…` link still resolves. | site |
| 1 | Technology index: by technical domain, by family (parent → kinds) and A to Z, with a filter. | site |
| 2 | Maturity (the recorded level) shown apart from the Applied Commons assessment (sourced, not yet sourced, or less than recorded). | site |
| 2 | Inherited knowledge: components and dependencies pass on only what describes the part (description, mechanism, hazards, failure modes, maintenance, requirements). Their findings and conclusions about their own uses stay on their own records, counted as withheld. Parents and references still pass everything that is sourced. Every inherited record keeps its path. | `knowledge.py` |
| 3 | LinuxCNC moved to CNC control systems and described as control software. Nine purchase-only records became purchase routes of their capabilities. Manual milling, drilling and grinding added, and CNC control added. | graph 482, 483 |
| 4 | `engineering-<id>.html` pages in four parts (design, construction, verification, downloads), with redirects from `pack-…` and `production-item-…`. Release requirements and the stage ladder head Verification, so release stays separate from physical validation. | site |
| 4 | All 38 methods have a title, equations and a worked example, each run by the tests. The function name is shown as supporting information. | calc, site |
| 5 | Need-driven research wording removed from the site. Research jobs lose `maslow_level` when claimed. Capability reviews get their subject's knowledge. | `main.py`, site |
| 6 | Aquaponics system revision B covers the following. | `systems/aquaponics` |
| | Balances: the aquaponics balance is now titled "Feed balance" (it was hard-coded as "Volume balance"); timber conversion keeps "Volume balance". | |
| | Energy: given as ranges, 25–50 W for the water pump and 30–55 W for the unit. | |
| | Air pump: moved from circulation to fish rearing. | |
| | Sizing: ten SRAC-based methods (circulation, air, biofilter media, plant area, settling, oxygen saturation, oxygen reserve, backup battery, heat loss, bicarbonate), applied to the 1,000 L reference unit. | |
| | Monitoring and alarm table. | |

Acceptance (`ops/graph/2026-12-18-phase6/jobinputs.py`) runs queued research and review jobs through the claim path against the live database and rolls everything back. PASS before the deploy and live after it.
- Research jobs 1797–1812 got their subject's knowledge, with parents passing findings and parts passing only descriptive items. For example, job 1801 (aqua-aponix-barrel) inherits 5 records, 57 items withheld.
- Capability reviews 1979 and 1982 received related knowledge.
- Pack and project reviews were built the same way.
- No job kept the need layer.

## Software defects

Found and fixed in this phase:
- Components and dependencies passed findings about their own uses into jobs on the designs that use them. Fixed in 6ba00f8.
- Capability review jobs received no subject knowledge. Fixed in 6ba00f8.
- Research jobs queued before the need layer was retired still carried `maslow_level`. Fixed in 6ba00f8.
- System pages labelled every balance "Volume balance". Fixed in 9a5ff01.
- Record-page labels mangled names that start with a non-ASCII letter ("µVerter" became "Mv"). Fixed in 9a5ff01.
- The calculation library changed without a new version, so every pack copy failed the library check and stopped the first deploy run. Fixed by library version 2 (474a256).

Open: none known. Mobile layout of the new pages is unchecked.

## Data mapping (not software defects)

- 186 of 489 projects have no technical subject. Their jobs get only the project's own findings.
- 119 of 195 technologies have no technical domain. They list under "Not yet assigned" in the technology index.
- The design-era pathway is still recorded on technologies, so 32 of them show "Approach: Tool or data", aquaponics among them. The pathway needs setting or dropping for technologies.
- Capability placements (aquaponics, hydroponics, the chicken house's link to protected cultivation, aeration and water treatment) go to the phase 7 register. They stay visible on the site until that register is applied.
- There are no technology records yet for aeration, solids separation or biological filtration. The aquaponics system files them under aquaculture and RAS.

## Technical assessment (not software defects)

- Four technologies have no knowledge recorded: mobile poultry housing, propagation benches, fixture tables and modular storage. Pack reviews for CH, PB, SH, ST and WB therefore inherit nothing about them.
- The new machining technologies (manual milling, drilling, grinding, CNC control) have no maturity assessment.
- Aquaponics: the sources disagree, and nothing has been measured.

  | Item | FAO TP589 (via AC findings) | SRAC |
  |---|---|---|
  | Media-bed feeding ratio | 50 g/m²/day | gravel and NFT 15–25 g/m²/day (454) |
  | Aeration, 1,000 L unit at 150 g feed/day | 5–8 L/min per m³ of water | 28 L/min, commercial blown-air rule (453) |
  | Power cut to 3 mg/L dissolved oxygen | practitioner reports: 2–6 h | 16 min at 30 kg/m³ and under 6 min at 120 kg/m³, 29 °C (452); calculated 26 min at 20 kg in 1,000 L at 26 °C |

  - The reference unit's stocking density is not in the findings read.
  - The oxygen uptake behind the calculation is derived from a single SRAC 452 scenario.
- None of the 38 calculation methods has been independently reviewed.

## Engineering validation

- No Applied Commons design has been built and tested. AC-BP-WB revision B is released for prototype construction only. Physical validation comes from the commissioning record of a build.
- There is no aquaponics pack. The system's figures are sourced or calculated, never measured.

## Still open

- Review 15 (AC-BP-SH B, job 1941) was found ungrounded. A decision is needed: record it as rejected and request a fresh review?
- Second technology reviews 1949–1982 are applied as they return. Safety-critical records whose second review says revise are held for the maintainer.
- Phase 7: one disposition register for all 214 capabilities, including the §3 placements above.
