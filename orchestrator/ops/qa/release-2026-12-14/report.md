# Semantic consolidation and capability map approval, 2026-12-14

Release report for the maintainer's instruction "Semantic Consolidation and Capability Map Approval" (2026-12-14). It also covers what the later "Architecture, Taxonomy and Consolidation Directive" asked of the same work: page consolidation (its section 7) and agent controls (its sections 6 and 8). Its taxonomy migration and map portfolio are the next rounds.

Graph revision 3339. Applied-Commons `apollo/semantic` (3f21dc4 to the commit holding this folder); Apollo `apollo/semantic` (35fd92a, 2bad261). Pieces 1 to 6 are deployed; pieces 7 and 8 are deployed by `~karl/ac-agents-7/deploy.sh`.

The same agent did the work, wrote the checks and wrote this report, so none of it is an independent review. Safety-critical content and every approval are the maintainer's.

## Changes

| Piece | What changed | Where |
|---|---|---|
| 1 | 13 maps approved, each decision note listing its exceptions | rev 2890 |
| 2 | Classification audit of every capability, implementation and project (read-only) | `ops/graph/2026-12-14-semantic/out/audit.md` |
| 3 | 9 maps corrected, then approved; 3 COMMS capabilities renamed to their function | rev 2960, 2978 |
| 4 | Technologies separated from capabilities: an implementation may name the technology it realises (migration 030). Demonstrated on workshop, timber, food, electricity and water: 24 technologies, 49 implementations moved under them, 11 duplicate capabilities retired | `ops/graph/2026-12-14-demonstration/` |
| 5 | The rest of the graph and the production library: `mech-machine-power` created, 6 technologies, 31 implementations moved, 9 more capabilities retired (23 in total), 3 food capabilities renamed and re-approved, library links repointed from retired capabilities, 17 duplicate projects merged (29 in total) | `ops/graph/2026-12-14-consolidation-5/`, rev 3339 |
| 6 | Site: capability catalogue titled Capabilities; technologies shown on their capability's page; "where it fits" traces on projects, entries and packs; preliminary projects, draft modules and equipment as catalogue entries; old addresses redirected; "Tested at" became "Site conditions" | Apollo 2bad261 |
| 7 | Agent controls (below) | this commit |
| 8 | Regression and this report | this folder |

## Agent controls

Implemented with existing mechanisms: the pause list, the admission step, the claim-time instruction refresh and the update and research validators.

| Control | Mechanism |
|---|---|
| Broad catalogue expansion suspended | Need briefs, candidate discovery, candidate assessment and catalogue audits join the paused job types (module synthesis, old-format build packs, progress, graph review, roadmap and standards work were already paused). Queued jobs of these types wait. A job the maintainer asks for (`maintainer_focus`) still runs. |
| Research addresses an existing capability requirement | Admission takes only a candidate that realises a capability on an approved map: 129 of the 396 assessed candidates qualify. Active research continues. The limit of 8 active projects is unchanged, and 16 are active now, so nothing is admitted until fewer than 8 are active. |
| Entity definitions given to workers | Added once, at claim, to the instructions of 8 research job types, including jobs queued earlier. |
| Misclassified agent output refused | In an update from anyone but the maintainer, the graph refuses six kinds of record. A capability that is a technology or design already held, or repeats a live capability. An implementation that uses a capability's code, or repeats one under the same capability. A link, dependency or assessment on a retired or rejected record. |
| Misclassified library reconciliation refused | A `matches`, `overlaps` or `extends` claim naming a retired capability, or a technology or design, is not stored; the result lists it as refused. |
| Already in place, unchanged | Prior findings given at claim; "nothing new" is a valid result; a map research task runs only with evidence requirements, decision and stop condition of its own; unit keys stop duplicate jobs; monthly library quota; PlantScope's priority on the shared model server. |

Technical domains only classify pages on the site. No job is generated from them. With need briefs and discovery paused, nothing generates research from a category.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| All capability maps reference canonical capabilities | 22 maps, 200 entries, 194 capabilities; every entry is a live capability and none is retired (export check, QA errors 0) |
| One capability serves several maps without duplication | 6 capabilities sit on 2 maps each, e.g. `mnt-fault-response` (WORKSHOP, MAINTENANCE), `ws-woodworking` |
| Several technologies provide one capability | 20 capabilities have 2 or more technologies; `san-toilet-containment` has 6, `elec-local-generation` 5 |
| Engineering projects trace to functional requirements | 157 of 189 designs with a project are on a capability that is on a map; each project page and entry shows technology → capability → map → need |
| Commercial or contracted solutions without engineering projects | 110 capabilities are met by buying, a service, sharing or hiring and have no engineering project; 88 purchase, 118 service, 22 shared and 7 hire routes |
| Research and evidence reused with provenance | Moved implementations kept their evidence and assessments; retired capabilities keep their decision notes and addresses; merged projects keep their records with `merged_into` |
| Acceptance logic, safety gates and approvals still work | AC suite 346 passed; QA errors 0, warnings 0; safety-critical records still need an independent check to approve |
| Historical identifiers and URLs accessible | 23 retired capability pages stay at their addresses; 1,491 removed page addresses redirect to the new place (in a browser; a crawler sees GitHub's 404) |
| Incorrectly classified agent outputs rejected | Tested (`test_misclassified_agent_records_are_refused`, `test_a_reconciliation_naming_a_retired_capability_or_a_technology_is_refused`) and on a production copy: 6 of 6 misclassified records and 2 of 2 claims refused, nothing else changed |
| Approval does not propagate | Approving a map leaves its capabilities candidates; approving a capability leaves its implementations candidates (`test_approval_does_not_propagate_through_the_hierarchy`); live: 22 maps approved, 200 of 216 capabilities still candidates |

## Approved maps

All 22: CARE, CLOTHING, COMMS, CONTINUITY, ELECTRIC, EXCHANGE, FOOD, GOVERNANCE, INFRA, LIVELIHOOD, MAINTENANCE, MATERIALS, MOBILITY, PRESERVE, SANITATION, SHARED, SKILLS, SOIL, THERMAL, TIMBER, WATER, WORKSHOP. Each decision note lists that map's exceptions.

## Tests

| What | Result |
|---|---|
| Applied-Commons suite | 346 passed |
| Apollo suite | 1,291 passed |
| QA checker, live API and built site | errors 0, warnings 0, gaps 79 |
| Pieces 3, 4 and 5 | rehearsed on production copies before going live; piece 3 rollback tested there |
| Piece 6 site from live data | 587 HTML pages (was 2,045), no broken links, 6,554 fragment links and 1,491 redirects resolve |
| Pieces 7 and 8 on a production copy | planner pass enqueued no paused type; definitions reached claimed jobs; 8 misclassifications refused; graph otherwise unchanged |
| Pieces 7 and 8, live | the deploy runs one planner pass, posts one misclassified agent update (labelled as a deploy check) and runs QA; results in the operations log |

## Records and pages, before and after

| | Before | After |
|---|---|---|
| Capabilities (live) | 238 | 216 (23 retired, 1 created) |
| Technologies with realisations | 0 | 28 (83 technologies in all, 77 realisations) |
| HTML pages | 2,045 | 587 |
| Equipment item pages | 837 | 4 (pack items), plus 33 catalogues |
| Project pages | 534 | 78 |
| Module pages | 202 | 0 (entries of `modules.html`) |

## Outstanding exceptions

- 79 research tasks are held because their evidence requirements are generic or shared (QA TASKEV gaps). Map values they would inform stay unknown or assumed, as each map's decision note says.
- 200 of 216 capabilities are candidates. Approving a map did not approve them.
- The need `household-health-and-home-safety` has no map; 22 capabilities are on no map.
- 11 of the 16 active projects realise no capability on an approved map. Their open research continues, and no new off-map project is admitted.

## Remaining blockers

- Taxonomy migration (directive sections 2 and 3): 18 needs and 6 technical domains replace the 20 categories and 12 enablers. Next round, then the map portfolio report.
- `dfab-parol6` fits no capability. Probable duplicate projects left for the maintainer: 468/231, 148/442, 181/461.
- 308 catalogue projects realise no capability yet and stay in the research catalogue. None was linked speculatively.
- Implementation maturity assessments were not copied where the evidence was the old capability's, not the design's.
- `projects.html` is 1.5 MB.
- Nothing has been built or tested physically.
