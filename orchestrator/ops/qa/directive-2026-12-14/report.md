# Architecture, taxonomy and consolidation directive, 2026-12-14

Release report for the directive's section 10. Sections 4, 6, 7 and 8 were delivered within the semantic consolidation release (`ops/qa/release-2026-12-14/report.md`), which has their detail. This report covers the taxonomy migration, the map portfolio and acceptance of the whole directive.

Deployed 2026-12-14 12:25 UTC: Applied-Commons 16df54d, Apollo 8c51e09, graph revision 3602. The same agent did the work, wrote the checks and wrote this report, so none of it is an independent review. Safety-critical content and every approval are the maintainer's.

## 1. Taxonomy migration

Migration 031 renames categories in place, so ids, briefs, evidence and relationships are kept, and retires the others with a successor where one exists.

| Before | After |
|---|---|
| Reproductive and early-life needs | retired into Physical and mental health |
| Mobility and independent living | Mobility and independence |
| Continuity of essential services | retired, no successor: a cross-cutting requirement; CM-CONTINUITY is a shared map under Personal safety and protection |
| Environmental stability and resource security | Healthy living environment |
| Communication and relationships | Relationships and communication |
| Learning, competence and achievement | Learning and competence |
| Autonomy and productive capability | Autonomy and self-determination |
| Energy; Transport and logistics | technical domains, names kept |
| Fabrication and tools | Manufacturing and fabrication |
| Materials and circularity | Materials and resource processing |
| Communications and information | Information, computing and communications |
| Computing and open data | retired into Information, computing and communications |
| Instrumentation and control | Measurement, instrumentation and control |
| Mapping and geospatial | retired; 18 records reclassified one by one (information, measurement, transport) |
| Cold chain and storage | retired; 31 records reclassified one by one (mostly Food and nutrition; vaccine refrigeration to Physical and mental health) |
| Environment and climate | retired into Healthy living environment |
| Skills and know-how | retired into Learning and competence |
| Finance and payments | retired into Economic and livelihood security |

- Every map is under a need: 12 moved from enabler or retired categories.
- Capability links, project listings and library links on retired categories moved to the successor; duplicates were rejected and kept. A project's earlier category stays as a listing with that reason.
- 80 links keep each capability's technical domain where its map moved to a need.
- 12 queued discovery jobs for non-need categories were stopped.
- Old names given by an agent map to their successor; a retired category is refused. Seed migrations no longer re-create the old categories.
- Site: a page per technical domain; capabilities listed by need; the 18 needs in the pyramid with the domains beneath; 29 old addresses redirect.

Outstanding exceptions:

- Old names remain where they are history: jobs, graph updates, findings and library payloads. "Enabler" appears in research text as an ordinary word.
- A domain holds only what the records classify under it. Energy has 9 capabilities: heating and cooking capabilities sit on need maps with no Energy link.
- Six needs in layers 3 to 5 have no brief; they are outside discovery's focus layers.
- Retired categories keep their briefs and audit gaps as history; none generates work.
- `notion_sync.py` knows only the old enabler track. No Notion sync runs.

## 2. Capability map portfolio

`portfolio.md` in this folder, for maintainer approval. All 22 maps are approved. It proposes three text corrections that need no re-approval and seven map extensions that reuse 15 existing capabilities and reopen their maps. Of the 12 candidate maps it recommends three: safe breathable air, household health and home safety, and access to essential health care. It also lists five placements for the maintainer to confirm.

## 3. Records and pages, before and after

| | Before | After |
|---|---|---|
| Categories | 20 needs, 12 enablers | 18 needs, 6 technical domains (8 retired, kept) |
| Capabilities (live) | 238 | 216 (23 retired, 1 created) |
| Technologies | not distinguished | 83, 28 of them with realisations |
| Projects | 520 | 491 live, 29 merged into them |
| HTML pages | 2,045 | 570 |
| Project pages | 534 | 78 |
| Equipment item pages | 837 | 4 pack items and 33 catalogues |
| Module pages | 202 | 0 (entries of `modules.html`) |
| Need and enabler pages | 32 | 18 need pages and 6 domain pages |
| Presentation domain pages | 9 | 0 (replaced by the 6 domain pages) |

No table lost rows in the migration (production copy at 12:07 against live after the deploy): findings 1,579, implementations 276, capabilities 239, projects 520, library records 2,321 and graph sources 479 unchanged. Capability links rose from 317 to 397 and project listings from 68 to 244.

## 4. Agent admission and publication controls

As in the semantic release: broad catalogue expansion paused; admission only for candidates realising a capability on an approved map; entity definitions given at claim; misclassified graph records and library claims refused; "nothing new" a valid result. The taxonomy adds:

- Needs set the capabilities, through their maps, and those capabilities direct research. Technical domains only classify: the planner creates brief, discovery, progress and module jobs only for needs in the focus layers, so no domain gets one.
- The graph refuses records on a retired category and maps old names to their successors.
- Publication: the site is built from AC's records; preliminary projects are catalogue entries; old addresses redirect.

## 5. Regression tests

| What | Result |
|---|---|
| Applied-Commons suite | 350 passed |
| Apollo suite | 1,292 passed |
| Migration on a production copy | applied twice, second run changed nothing; drop-and-restore rollback returned the copy to its earlier state |
| Dry run on a production copy | API, one planner pass, QA and site build: no broken links, 29 old addresses redirect |
| Live deploy | QA errors 0, warnings 0, gaps 79; 5,934 fragment links and 1,520 redirects resolve; published |

## Acceptance criteria (section 9), on the deployed system

| Criterion | Evidence |
|---|---|
| Exactly 18 human need categories active | Database and `/categories`: 18 needs |
| 12-enabler taxonomy retired for six technical domains | Tracks: need 18, domain 6, retired 8, enabler 0 |
| Technical domains cannot independently drive research | No domain has a discovery focus; since the deploy no job was created for a non-need category, and none is queued or running; `test_technical_domains_generate_no_research` |
| Maps reference canonical, reusable capabilities | 200 map entries: none on a missing, retired or rejected capability, none naming an implementation; 6 capabilities shared by two maps |
| Technologies and engineering projects correctly classified | 276 implementations: 83 technologies, 189 designs with a project, none on a rejected capability. Misclassified agent records refused: the live check after pieces 7 and 8 refused 6 of 6 (graph update 197) |
| Duplicate research and redundant entity creation prevented | Unit keys on jobs; 29 projects merged; no two live capabilities share a name. 7 source addresses are shared by two projects: parent sites, or a paper cited by distinct projects. One pair may be a duplicate (IRC WASH hub and IRC RIVA library) |
| Preliminary records do not generate pages | 441 preliminary projects; 427 have no page. The 14 with a page hold findings, a design or a safety review |
| Consolidation keeps knowledge, evidence and traceability | No table lost rows (section 3); 8 retired categories kept, 5 with a successor; 23 retired capabilities keep their decision notes and addresses; merged projects keep their records and redirect |
| Acceptance logic and safety gates effective | 22 of 22 maps approved with their acceptance states; 63 safety-critical capabilities and 56 implementations flagged; QA errors 0 and warnings 0 on the live API and built site |
| Agents can complete work without new content | The API accepts a research result with no findings (`test_nothing_new_is_a_valid_research_result`), and the claim instructions say so. Not yet seen live: no literature or library research job has completed since the change |

## 6. Remaining blockers and priorities

Blockers:

- The portfolio's decisions are the maintainer's.
- Applied-Commons main and Apollo main are not yet pushed.
- 79 map research tasks are held because their evidence requirements are generic or shared.
- 200 of 216 capabilities are candidates.
- 16 projects are active against a limit of 8, and 11 of them realise no capability on an approved map, so nothing new is admitted.
- Nothing has been built or tested physically. The first builds are planned from May 2027, starting with the workshop.
- `dfab-parol6` fits no capability. Probable duplicates are left for the maintainer: 468/231, 148/442, 181/461 and the IRC WASH pair.

Research and engineering priorities:

1. Give the 79 held research tasks evidence requirements of their own. Until then, the map values they would inform stay unknown or assumed.
2. Compare technologies quantitatively where an approved physiological map has several for one capability: toilet containment (6), local generation (5), water treatment (WA07 to WA09), chilled storage (10 implementations), protected cultivation (26).
3. Select routes and prepare validation plans for the workshop builds: CM-WORKSHOP capabilities and the six engineering packs referenced by maps. Prefer bought, restored, shared or contracted routes where they meet the threshold.
4. Portfolio changes 4 to 6 (25 implementations onto maps, one duplicate retired), then the safe breathable air map.
