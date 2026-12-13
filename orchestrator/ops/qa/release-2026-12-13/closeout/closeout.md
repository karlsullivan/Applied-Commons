# Capability map QA release: closeout, 2026-12-13

The maintainer accepted the release at graph revision 2639, subject to nine bounded corrective actions. This report covers those actions. The maintainer deployed them at 12:46 UTC (`~karl/map-qa-closeout/deploy.sh`), and the graph is now at revision 2663. No new research was done, and no map was approved or reopened.

| | Before | Now |
|---|---|---|
| Applied Commons | `4a6cf15` | `6801e78` (branch `apollo/map-qa`) |
| Apollo | `f12c6d7` | `6ab0b01` (branch `apollo/map-qa-site`) |
| Site | Pages tree `9364895` | Pages tree `acbc8e6` |

The same agent built the maps, wrote the checker, made these corrections and wrote the test cases. Nothing in this report is an independent review.

Evidence in this folder:

- `affected.json`: every record changed.
- `findings.json` and `ncr.json`: what the checker found on the live API and site.
- `consolidation.json`: the handover register.
- `research.json` and `inventory.json`.

## 1. Evidence maturity (EVCLAIM, 63 findings)

**Change.** Each implementation's evidence maturity now has a state:

- **supported**: 145 implementations.
- **unverified**: 63, where nothing supports the claim. Four of these claim E0.
- **claim exceeds support**: 38, where the upper end of the claimed range is above what the evidence supports.

Claimed ranges and their provenance are kept. The site shows "claimed E3, unverified" on the 38 pages that list such designs.

**Effect.** Only supported levels count. The acceptance evaluator never reads maturity. Need readiness uses the supported level, or E0 when nothing is supported, so an unverified claim adds nothing.

**Check.** EVCLAIM now fires only when a recorded state is wrong, and it reports 0. The 63 unverified implementations are listed in `affected.json` and in the handover register.

## 2. Semantic acceptance review

I checked every optional-to-mandatory change, every IF condition and every PER set against its level's outcome. Eight maps changed:

- **WATER.** Water lifting is required only where the source does not deliver water by gravity, at all three levels.
- **SANITATION.**
  - Licensed removal is now a route for animal manure and clean organic waste. Before, baseline could only be met by recovering nutrients, which is the improved level's outcome.
  - Improved no longer forces on-site treatment of faeces.
- **FOOD.**
  - Seed saving is required at improved only.
  - At baseline, protected cultivation is needed only where stored food does not cover winter fruit and vegetables.
  - The improved threshold now states outcomes, not a list of methods.
- **GOVERNANCE.** Baseline keeps succession and closure (the exit terms), which minimum already requires.
- **PRESERVE.** Minimum needs a safe route for each selected food, not one route overall.
- **WORKSHOP.** Machining at improved is required only for parts with turned, milled or ground features.
- **SOIL.** The amendments condition is now what the soil assessment finds, not whether amendments happen to be applied.
- **COMMS.** See action 3.

**Criteria that apply only in some situations.** These now carry a condition, as rules already did:

- chlorine only in a chlorinated supply, and coliforms (unchlorinated) only in an unchlorinated one;
- treatment capacity only where the source test finds a hazard that source protection does not control;
- chilled, frozen and canning criteria only where those methods are used;
- treatment performance only where faeces or sludge are treated on site.

The independent cases (action 6) found this gap.

**Kept after review:** WA13, FD12, CO05, SHR07–09, EXC04, EXC08, GOV08, GOV09, CARE09, CLO05 and CLO09, plus the IF rules in CARE, CLOTHING, MOBILITY, THERMAL, TIMBER and INFRA. In every PER set, each member has a capability that covers it.

**Not changed (questions for the maintainer):**

- The FOOD minimum is a production need with a consumption threshold (Sphere 2,100 kcal).
- The TIMBER baseline requires woodworking, which the outcome does not require.

## 3. Technology neutrality

- **WATER.** The improved threshold no longer requires the system to be "built and repaired locally". It now says failures are restored within a stated time, which matches its existing reliability values.
- **COMMS.**
  - The improved level no longer requires LoRaWAN. Sensor telemetry is required only where readings from elsewhere on the property must reach the household, by any route.
  - "Mesh" is replaced by messaging that works without public networks.
  - Site text ("house, barns and workshop") and national names (Estonia's emergency number and public warning system) are gone from the universal thresholds, the geography and the notes. They remain in the site profile.
- **Other maps.** I scanned the mandatory nodes and threshold text of every map. No other technology-specific mandatory requirement was found:
  - The WATER minimum chlorine criteria are Sphere's alternatives, now conditional.
  - The PRESERVE refrigeration criterion applies only to chilled storage.
  - Welding is one of several joining methods.

## 4. Generation dependencies

- The new candidate capability `elec-engine-generation` is safety-critical. Its failure modes are carbon monoxide, backfeed, fuel fire and running out of fuel. Its routes are portable, fixed standby with a transfer switch, or hired.
- It joins the "generation" alternatives of `elec-local-generation`, alongside PV, wind, micro-hydro and biomass. The routes of `elec-local-generation` now name one generation capability each.
- `elec-battery-storage` requires it on the "permitted generator" route.
- Battery storage's two supply dependencies now apply only on the "battery and inverter" route.

## 5. Research admission

- A capability-gap task now goes to research only if it has evidence requirements of its own (`library.research_due`). Text marked generic, or shared with another task, does not count.
- A task cannot be opened without evidence requirements.
- The 79 open map tasks whose evidence requirements are the release's generic text are marked generic. They stay held: 0 of 79 are admissible.
- The research hold in Apollo's bridge configuration is unchanged.

## 6. Independent verification

The 17 cases in `tests/test_acceptance_independent.py` run on the real corrected rules and levels (`tests/acceptance_cases.json`, which matches the live maps). Each case's expected state was written from the level's outcome before the case was run.

| Run against | Failing cases |
|---|---|
| The old evaluator | 9 |
| The old rules | 8 |
| Both corrected | 0 |

The evaluator had three faults, now fixed:

- Criteria could not be conditional, so a safe unchlorinated supply failed on chlorine.
- A measured miss was reported as "partially satisfied". It is now "not satisfied", for example E. coli detected, no warnings received, or 12 l of 15 l.
- Reliability values were ignored.

"Partially satisfied" now means only that a PER set is covered for some members and nothing measured fails.

Mutation checks: six deliberately broken versions of the new code were each caught by the tests.

- Research admission ignoring the generic flag.
- No level-order check.
- No published-page check.
- Value conditions ignored.
- Reliability ignored.
- A failure reported as partial.

Test suites: Applied Commons 310 passed, Apollo 1284 passed.

## 7. Publication integrity

- `run_qa.py --site` on the live API and the published site at revision 2663 checks every map page against its record. It compares the HTML and JSON, the candidate notice, the three acceptance states and the required/optional counts, plus the homepage and index counts. Result: errors 0, warnings 0, gaps 79 (the generic tasks).
- The site build has 2302 files and no broken links.
- I rendered all 22 map pages in headless Edge at 1280 px and at 390 px (mobile). On every page:
  - the page does not overflow;
  - the diagram renders, and on mobile it scrolls inside its own container;
  - all three level sections and acceptance states are shown;
  - no "(not yet a task)" text appears.

## 8. Consolidation handover

`consolidation.json` carries the following into Stage 1:

- **Route-to-implementation integration.** 443 routes, of which 2 point to a design. 76 capabilities have designs that no route points to.
- **Duplicate knowledge.**
  - 5 capabilities appear in more than one map (soil monitoring, rotation and water management in FOOD and SOIL; harvest cleaning in FOOD and PRESERVE; woodworking in TIMBER and WORKSHOP).
  - 12 groups of similar capabilities across maps.
  - No two designs share a name.
  - Not in the file: the review found that CLO09 overlaps the MATERIALS textiles capabilities. Stage 1 should add it.
- **Research gaps.**
  - 112 open map tasks, of which 98 are held and 79 have generic evidence requirements.
  - 33 field-work tasks.
  - 143 unknown level values.
  - 63 unverified maturity claims.
- **Site-specific research.** 13 map tasks name the site or national rules. These are carried for the site profile, not the universal maps.

## 9. Scope control

`household-health-and-home-safety` is recorded as a deferred capability-map scope gap, both in the checker (`DEFERRED_SCOPE`) and in the handover register. No map was made. The checker reports any other need without a map.

## Remaining limitations

- **No level is met.** All 66 levels are at "acceptance criteria defined" because nothing has been observed. This closeout claims no physical validation or operational readiness.
- **Generic research tasks.** The 79 generic tasks need evidence requirements of their own before they can run. Stage 1 work, or the maintainer, writes them.
- **LoRaWAN name.** The approved capability `comms-sensor-network` is still named "Long-range sensor network (LoRaWAN)". Renaming it means reopening an approved record, which is the maintainer's decision.
- **Missing generator dependency.** The API refuses to make `elec-engine-generation` depend on protection, isolation and transfer. It would close a cycle, because site distribution requires a supply. The ELECTRIC map still requires protection, isolation and transfer at every level. Splitting establishment dependencies from operating ones would resolve this.
- **Paired water conditions.** The water minimum's chlorination conditions are two separate statements (chlorinated, not chlorinated). An observer has to set both.
- **New acceptance meanings.** "Not satisfied" for a measured miss, and "partially satisfied" for PER coverage only, are the agent's proposal for the maintainer to confirm.
- **Unmerged branches.** Neither branch is merged to main. The research hold in `config/ac-bridge.yaml` is uncommitted.
