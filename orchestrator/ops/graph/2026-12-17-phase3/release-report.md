# Architecture lock: release report

Controlling instruction 2026-12-15, phase 3 (sections 23 and 24). Written by Claude Code on 2026-12-17; not an independent review. Live figures are from graph revision 5908.

## Decision for the maintainer

Approve the lock by deploying:

- AC `apollo/lock` (lock code 6b28f04, on main 67cc5a8): no migration; 362 tests pass.
- Apollo `apollo/phase3-site` (3a5bef8, on deployed 1b0cdee): 1307 tests pass.

The lock takes effect when ac-api is rebuilt at 6b28f04.

## What changes

**Graph updates** (`app/graph.py`)
- From anyone but the maintainer, an update may still add implementations, sources and assessments.
- Its needs, maps, capabilities, links and dependencies are checked, then held in quarantine.
  - They stay in the update's stored payload and are listed in its result and counts.
  - Nothing is applied until the maintainer posts them.
- From any origin, these capability names are refused:
  - a name that starts with obtain, buy, purchase, procure or acquire;
  - a name with a capital letter after the first character (a product, brand or place);
  - a name that repeats a live capability's name.
- An agent's new hardware or software design must name its technology.
- A source on Applied Commons' own site or repository never counts as independent evidence, whatever family it is filed under.

**Maturity** (section 7)
- Evidence maturity now names its subject: technology or design.
- Graph-review jobs are told which subject they have. For a design, missing evidence says nothing about the technology.
- The site shows "Technology maturity" (or "Not yet assessed") on technologies and "Evidence for this design" on designs. It also says that neither is an engineering approval.

**Research jobs** (sections 8 and 19). Every research job's common instructions now say:
- start from the existing knowledge given in the input;
- "nothing new" or "existing knowledge suffices" is a complete result;
- conventional, historical, commercial and public-domain technology counts;
- developer claims, Applied Commons pages and AI-written text are not evidence.

**Claim-first priority dropped.** The priority flag was cleared on projects 140 (WikiHouse), 156 (PAROL6), 157 (Maslow), 158 and 159 (vertical farming), 172 (aquaponics) and 395 (FarmBot). The earlier values are in `~orchestrator/semcon/phase3/priority-pre.jsonl`.

## Section 23 results

| # | Criterion | Result |
|---|---|---|
| 1 | 18 needs, 25 maps, 6 domains | Holds: 18 need categories, 6 domains, 25 maps (22 approved, 3 candidate). |
| 2 | Capabilities functionally distinct | Holds by name: no duplicate names among 212 live capabilities. One name breaks the purchase rule (see open issues). |
| 3 | Every technology has a primary capability | Holds: none of 136 technologies lacks a capability or sits under a retired one. |
| 4 | Secondary relationships justified | Not checked automatically. 14 capabilities sit in more than one map. |
| 5 | Designs resolve to technologies | Holds: all 188 designs name a live technology. New agent designs must name one. |
| 6 | Parallel catalogues consolidated or generated | Holds for the means-of-production pages, which are generated from library records. 127 of 837 items link to a technology; the links are not yet reviewed. |
| 7 | Map references and acceptance logic valid | Holds: QA found 0 errors, 0 warnings and 30 gaps; export problems: none. |
| 8 | Technology maturity and design evidence separate | Holds once deployed. 44 of 136 technologies and 137 of 188 designs have independent evidence. |
| 9 | Research cannot alter the architecture | Holds once deployed (tests below). Open: agents' network reach, see open issues. |
| 10 | Duplicate research bounded | Holds: each question gets one literature job (unit key); 223 questions have 1, and q851 has 2. Its second job, 1728, started from the known findings and added 5 that closed gap 1526. Duplicate assessments and sources are not stored. |
| 11 | Evidence and files preserved | Holds: 40 capabilities and 4 technologies were retired, not deleted; there is a nightly encrypted backup; dumps were taken before each phase. |
| 12 | Deliverables refer to consistent revisions | Partly. A graph approval needs a review of the current revision (tested). Build-pack revision checks are phase 5. |
| 13 | Safety-critical release controls effective | Holds: no approved safety-critical record lacks an independent check (tested). |
| 14 | Superseded URLs and identifiers handled | Holds: the 1518 redirects and 6912 fragment links all resolve (site deploy, 2026-12-16). |
| 15 | Parked research available | Holds: 18 projects are parked and can be steered back. Releasing them is phase 4. |
| 16 | Unresolved issues recorded | Listed below and in the operations log. |

**Tests** (AC `tests/test_api.py`). Each tries to bring in a wrong change and checks that it is refused or held:
- research cannot change the locked architecture, and the maintainer can make the same change;
- capabilities named for buying, a brand, or a duplicate;
- technologies without a capability, and agent designs without a technology;
- invalid maps and hard-dependency cycles;
- unsupported verification claims, including one citing an Applied Commons page;
- an approval resting on the review of an earlier revision.

## Migration inventory, 2026-12-15 to 2026-12-17

- Schema:
  - 030: a design names its technology;
  - 031: taxonomy;
  - 032: project form;
  - 033: library links to technologies.
- Graph updates:
  - 312: review fixes, 27 capabilities;
  - 313: tick-borne purpose;
  - 330: section 4 batch;
  - 375: 51 generic technologies, 7 renames, 2 routes;
  - 376: 110 designs linked.
- Data:
  - project forms set: 485 have a form, 35 have none (31 merged, 4 unclassified);
  - 127 library links;
  - 7 priority flags cleared.

## Dispositions

- **Retired (rejected, kept, pages redirect):** 40 capabilities, including the 11 in update 330, and 4 technologies, including dfab-parol6 and san-modelica-wastewater.
- **Merged:** shr-checkout-return and shr-ownership-custody into shr-asset-inventory; 31 duplicate catalogue projects.
- **Reclassified:**
  - 7 technologies renamed generically;
  - 2 designs moved to env-soil-weather-monitoring;
  - 2 routes repointed to technologies;
  - 4 capabilities rewritten as candidates (seed, farm tools, soil amendments, chemical water treatment).

## Open issues

- **health-medicines-access** is still named "Obtain and keep essential medicines safely". The lock refuses that name on any update. Proposed: "Keep essential medicines safe and in date", decided in the CM-HEALTH criteria work.
- **Agents' reach.** The lock sits in the API's update path, and an update's origin is self-declared. Agents reach AC only through job results, and their terminals run in the container backend. Whether that container can reach the host's port 8100 is unchecked.
- **Not yet assessed:** 92 technologies have no independent evidence (phase 4).
- **Library:** 710 items are unassessed, and the 127 links are unreviewed.
- **309 catalogue projects** have no graph record.
- **Afridev design row** reads Buy, B4–B5 and MIT, which is wrong (phase 4).
- **10 projects still carry the priority flag:** design audits AUD01–AUD07 (101, 175–180), the farm-tool evidence project 385, and workshop discovery picks 398 and 409. Your decision did not name them.
- **Build packs:**
  - WB rev B joints fail under racking;
  - the PB shear check uses another edition, and the national annex is unread;
  - DR loads still need the national-annex values;
  - CH should cite Directive 1999/74/EC.
- **Candidate maps:** AIR, HEALTH and HOMESAFETY await criteria research (December quota spent).
- **Returned reviews not yet processed:** graph reviews 1681–1698, 1732–1739 and 1743–1750; pack reviews 1729–1731.

## Publication

The site was published on 2026-12-16 at 09:35 UTC from Apollo 1b0cdee:
- 952 files, no broken links;
- every fragment link and redirect resolves;
- QA: 0 errors, 0 warnings.

The section 7 labels publish with the Apollo deploy.
