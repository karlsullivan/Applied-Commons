# Capability map QA release, 2026-12-13

Corrective QA of the 22 capability maps. State: built, deployed, awaiting the maintainer's approval. Graph revision 2639. Branches: Applied-Commons `apollo/map-qa` (to 8551958 and the commit holding this folder), Apollo `apollo/map-qa-site` (to f12c6d7).

The QA is not independent: the same agent built 19 of the maps, wrote the checker and made the corrections. Safety-critical content and the approval are the maintainer's.

## Scope

- 22 maps, 205 map entries (200 unique capabilities), 66 service-level definitions, 22 rule sets.
- 234 capabilities, 438 routes, 246 implementations, 410 dependencies, 181 research tasks (112 for maps).
- The site profile `sites/proving-ground-estonia.json`.
- The published site: homepage, domain cards, map index, 22 map pages with their JSON and diagrams, the site profile page.
- Out of scope: `household-health-and-home-safety` has no map, and no new maps were made.

## Methods

- One deterministic checker, `ops/qa/mapqa.py`, run by `run_qa.py` against the live API and the published site. It uses the API's own evaluator (`app/acceptance.py`), so the checker and the export cannot disagree about whether a rule is met.
- Baseline before any change: graph revision 2581, `ops/qa/baseline-2026-12-13/`.
- Corrections as graph updates (`ops/graph/2026-12-13-qa/`). The payload was validated inside the API container, posted to a production copy, compared stored-against-sent, then deployed after a database dump.
- Regression fixtures in `tests/test_map_qa.py` (32 tests), each new check mutation-tested: the test fails when the check is broken.
- Browser render in headless Edge through the DevTools protocol at 320, 390, 900, 1100, 1280 and 1440 px.

## Findings

Severity: error = major structural defect, blocks release; warning = minor defect; gap = an unknown that section 17 accepts once identified. The checker found nothing critical: no broken references, no circular `requires` chains, no approved safety-critical implementation without supported evidence (SAFEEV), and no level counts as met. It cannot judge whether safety text is right.

| Check | What it finds | Severity | Baseline | Now |
|---|---|---|---|---|
| LEVELDEF | service level missing outcome, demand, conditions, capacity, criteria, safety, verification, evidence or unknowns | error | 66 | 0 |
| NOLEVEL | level with no rule | error | 10 | 0 |
| OPTMAND | optional capability required unconditionally | error | 21 | 0 |
| COUNT | homepage count differs from records (23 shown, 22 maps) | error | 1 | 0 |
| SITE | proving-ground facts in general map text | warning | 21 | 0 |
| AGENT | agent commentary in canonical text | warning | 11 | 0 |
| UNREACH | capability no rule can reach | warning | 15 | 0 |
| IMPSAME | improved level identical to minimum (thermal) | warning | 1 | 0 |
| TASKEV | research task without evidence requirements | gap | 55 | 0 |
| EVCLAIM | implementation maturity claimed without evidence records | gap | 63 | 63 |

264 non-conformances, 201 closed, 63 open (`ncr.json`). Checks added in this release found nothing at release: RESREF (research reference to no task), PUBMAP, PUBINDEX, PUBMISSING (published map differs from, or is missing against, the records).

Found outside the checker and fixed:

- The API refuses set names that are not slugs; the first production-copy run failed on one. `validate_api.py` now validates the whole payload in the API container before anything is posted.
- At 1280 px the site header pushed the theme button past the page edge, and on mobile it lost its side padding; level sections repeated the threshold as the outcome and acceptance as verification. Fixed in Apollo f12c6d7.

## Map dispositions

Closed findings are per map; every map also had its research tasks given evidence requirements (TASKEV). Unknown values: target values with no cited source, each with a held research task.

| Map | Need | Closed | Unknown values | Disposition |
|---|---|---|---|---|
| CM-CARE | practical-care-support | LEVELDEF 3, OPTMAND 1, SITE 1, UNREACH 3 | 5 of 11 | corrected, candidate |
| CM-CLOTHING | durable-clothing | LEVELDEF 3, NOLEVEL 1, OPTMAND 2, SITE 1, UNREACH 2 | 7 of 9 | corrected, candidate |
| CM-COMMS | rural-communication-and-information | LEVELDEF 3, OPTMAND 2 | 4 of 11 | corrected; reopened from approved, needs re-approval |
| CM-CONTINUITY | essential-service-continuity | LEVELDEF 3, NOLEVEL 1, SITE 1 | 5 of 11 | corrected, candidate |
| CM-ELECTRIC | household-electricity-access | LEVELDEF 3, SITE 1, UNREACH 1 | 9 of 12 | corrected, candidate |
| CM-EXCHANGE | local-exchange | LEVELDEF 3, OPTMAND 3, SITE 1 | 6 of 10 | corrected, candidate |
| CM-FOOD | food-production-year-round | LEVELDEF 3, NOLEVEL 1, SITE 1, UNREACH 5 | 7 of 16 | corrected; reopened from approved, needs re-approval |
| CM-GOVERNANCE | shared-organisation-governance | LEVELDEF 3, OPTMAND 3, SITE 1 | 3 of 10 | corrected, candidate |
| CM-INFRA | site-infrastructure | LEVELDEF 3, NOLEVEL 1, SITE 1 | 6 of 12 | corrected, candidate |
| CM-LIVELIHOOD | sustainable-livelihoods | LEVELDEF 3, SITE 1 | 6 of 11 | corrected, candidate |
| CM-MAINTENANCE | asset-maintenance | LEVELDEF 3, SITE 1 | 6 of 11 | corrected, candidate |
| CM-MATERIALS | useful-materials-recovered | LEVELDEF 3, NOLEVEL 1, SITE 1 | 8 of 11 | corrected, candidate |
| CM-MOBILITY | farm-transport-and-traction | LEVELDEF 3, NOLEVEL 1, OPTMAND 1, SITE 1, UNREACH 1 | 8 of 11 | corrected, candidate |
| CM-PRESERVE | safe-food-storage | LEVELDEF 3, NOLEVEL 1, SITE 1 | 6 of 13 | corrected, candidate |
| CM-SANITATION | safe-excreta-management | LEVELDEF 3, OPTMAND 1, SITE 1 | 6 of 9 | corrected, candidate |
| CM-SHARED | shared-productive-assets | LEVELDEF 3, OPTMAND 5, SITE 1 | 6 of 11 | corrected, candidate |
| CM-SKILLS | practical-skills-transfer | LEVELDEF 3, SITE 1 | 4 of 9 | corrected, candidate |
| CM-SOIL | productive-soils | LEVELDEF 3, NOLEVEL 1, SITE 1, UNREACH 1 | 8 of 12 | corrected, candidate |
| CM-THERMAL | warm-dry-healthy-dwelling | IMPSAME 1, LEVELDEF 3, OPTMAND 2, SITE 1, UNREACH 1 | 7 of 12 | corrected, candidate |
| CM-TIMBER | local-timber-conversion | LEVELDEF 3, NOLEVEL 1, OPTMAND 1, SITE 1, UNREACH 1 | 8 of 10 | corrected, candidate |
| CM-WATER | safe-drinking-water | LEVELDEF 3, NOLEVEL 1, SITE 1 | 9 of 19 | corrected; reopened from approved, needs re-approval |
| CM-WORKSHOP | local-make-and-repair | LEVELDEF 3, SITE 1 | 9 of 10 | corrected, candidate |

Outside the maps: AGENT findings closed on 7 capabilities and the implementation `water-aguaclara-design`; the homepage count fixed.

### Judgement calls for the maintainer

These change what counts as meeting a level. Each is visible on the map page.

- Made mandatory where an optional capability sat in a mandatory rule: WA13, FD12, CO05, CO06 (in the three approved maps), S08, CLO05, CLO09, SHR07, SHR08, SHR09, EXC04, EXC08, GOV08, GOV09, CARE09.
- Made conditional (IF rules, conditions worded by the agent): water treatment when the source test finds a hazard protection does not control; FD11 if small livestock are kept, FD14/FD15 for soil-less winter greens; E07 if peak demand exceeds the confirmed supply; H03, H06, H07 on the heat-loss and overheating assessments; T02, T04, T05 on own logs, local sawing and drying; INF04, INF05, INF07 and utility work on the walkdown and works planned; SOIL08 if amendments are applied; CLO05, CLO06, CLO08 on the repair basket, measured benefit and hazard assessment; MOB07, MOB09 on owned equipment and assisted transfer; CARE08 if someone gives unpaid care.
- GOVERNANCE minimum now requires GOV05 and GOV09.
- PER sets defined by the agent: food-basket, waste-streams, material-streams, journey-classes, essential-services, care-needs.
- New capability `comms-emergency-calling` (CM-COMMS minimum).
- Not resolved: the water improved threshold asks for a supply "built and repaired locally", which conflicts with technology neutrality (section 6). The map's improved outcome leaves those words out.

## Remaining limitations

- 63 implementations claim an evidence maturity with no evidence record (EVCLAIM). Identified, not fixed: fixing them is research, which is held.
- 143 of 251 level values are unknown. Each names a held task; no value was invented.
- 112 map research tasks (`research.json`): 98 held by their own record; 14 earlier map tasks are not, but every research job type is held in the bridge. 33 earlier tasks are tied to a map node rather than to a level value.
- The 55 tasks revised for TASKEV carry generic evidence requirements; the check is met in form only.
- Some earlier task questions describe the proving ground's buildings and appear in the task lists of general map pages. The SITE check covers map text, not tasks.
- One diagram per map (dependencies). Acceptance logic is shown as rules in text; separate acceptance, bootstrap, alternative and cross-map views were not built.
- Status transitions are enforced by the API and not re-checked by the checker; set-name slugs are checked only by the API validation step.
- Only 2 of 438 routes link to an implementation; make-versus-buy values (section 7) are mostly unknown.
- Domain cards count a map in every domain whose capabilities it uses: 36 domain memberships for 22 maps. Generated from records, not a counter.
- Browser checks covered the homepage, map index, site profile and five map pages; the other 17 map pages were checked as HTML (diagram present, no unresolved task references), not rendered.

## Release recommendation

Approve as an architecture release, not as technical validation. Section 17 criteria:

| Criterion | State |
|---|---|
| Map inventory | met: 22 maps |
| Capability inventory | met: reconciled at revision 2639 (`inventory.json`) |
| Service-level definitions | met: 66 of 66 complete |
| Referential integrity | met: no broken references, RESREF 0 |
| Bootstrap dependencies | met: no `requires` cycles; 9 loops typed as feedback |
| Acceptance logic | met as checked; the judgement calls above need the maintainer's review |
| Safety | met as checked: SAFEEV 0, no level counted as met; safety text not independently reviewed |
| Evidence | met with 63 identified gaps |
| Publication | met once f12c6d7 is published: no broken links, site matches records, no overflow at 320 to 1440 px |
| Counts | met: homepage 22 |
| Editorial quality | met: AGENT 0, SITE 0 |
| Research readiness | met: every gap has a task with question, decision, deliverable and dependencies |
| Non-conformances | met: no open errors |
| Regression tests | met: Applied-Commons 285, Apollo 1283, map QA 32 |
| Approval | open |

Re-approving water, food and comms is a separate decision per map.

## Release evidence (D8)

Files in this folder:

- `summary.txt`: the release run, with sha256 of its inputs (the live export and task list, kept on the orchestrator host in `~orchestrator/map-qa/release-d2/`).
- `inventory.json` (D1), `ncr.json` (D3), `consolidation.json` (D6), `research.json` (D7), `findings.json` (open findings).
- `affected.json`: every record the release changed: 22 maps, 1 capability added, 8 revised, 1 implementation, 24 tasks opened, 55 revised, the site profile, the schema migration and the commits.

Each closed non-conformance in `ncr.json` carries its verification: not reported by `run_qa.py` at graph revision 2639, with the export hash.

The ten mandatory regression cases (section 16) and their tests in `tests/test_map_qa.py`:

1. available tool is not the capability: `test_available_tool_is_not_the_capability`
2. insufficient capacity: `test_insufficient_capacity_is_not_satisfied`
3. optional capability: `test_optional_capability_only_applies_under_its_condition`, `test_optional_node_inside_all_is_flagged`
4. one alternative is enough: `test_one_alternative_is_enough`
5. every member covered: `test_per_needs_every_member_covered`
6. feedback loop versus cycle: `test_feedback_loop_is_not_a_cycle_but_a_requires_loop_is`
7. missing safety approval: `test_missing_safety_approval_blocks_satisfaction`
8. unknown value: `test_unknown_value_is_not_a_pass`
9. general evidence: `test_general_evidence_does_not_validate_an_implementation`
10. published counts: `test_published_counts_must_match`

Deployments, each after a database dump and logged in the Apollo operations log: phase B 10:23 UTC (checker errors 97), phase C 11:12 UTC (checker 0 errors, 0 warnings, 63 gaps; 22 maps stored as sent; site 2301 files, no broken links).
