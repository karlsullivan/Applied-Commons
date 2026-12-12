<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: workshop storage: what to build, and an open design to adopt

Made on 2026-12-12 by Claude Code (claude-opus-5-5) for the maintainer,
before revision A. Same adopt tests as the workbench and sawhorse screens: a
confirmed open licence with no non-commercial clause, enough documentation to
build without guessing, and a fit to the envelope (one or two people, hand
tools, the workbench's timber, plywood and screws).

## What AC already holds

Queries run against AC's database (read only), 2026-12-12:

1. `library_records` (latest import) whose payload matches `storage|shelv|rack`, and items matching `workbench|sawhorse|workshop|woodwork|timber`.
2. `library_records` for capabilities in the workshop and production domains.
3. `projects` whose name or summary matches `storage|rack|shelv|workshop|organis|sawhorse|workbench`.
4. `findings` matching `shelv|lumber rack|timber rack|storage rack|sheet goods|plywood storage|tip-over|anchor ... wall|racking`.
5. `design_archives` whose source URI matches `rack|shelf|shelv|storage|lumber`.
6. `library_tasks`, `library_research` and `library_findings` for X142, CAP32 and the workshop items.
7. `standards`: the full list, then the specs of `ac-build-pack-docs`, `ac-transport-dimensions` and `ac-recovered-material-lot`.

| AC record | What it says | What it changed |
|---|---|---|
| library item **X142** "Reusable storage rack system" (UNVERIFIED_SEED, REQUIRES_DESIGN_SELECTION; output "accessible inventory"; process "organise stock"; capability CAP32; systems COM06, COM08) | A seed asking for a storage rack, with no design, source or claim of safe local manufacture. | Scope: one rack whose purpose is accessible stock, not bulk storage. The pack implements X142 (`manifest.json` `graph.library_items`). |
| capability **CAP32** "Move and store materials within workshops" (coverage EQUIPMENT_SEEDS_ONLY, 0 located designs; acceptance dimensions: load ratings, stability, ergonomics and inspection) | AC has no design for this capability. | Its four acceptance dimensions became requirements: rated loads on the nameplate and in the operating guide; tipping and anchor checks; heavy stock on the low levels and sheets loaded from the end; inspection intervals in maintenance.md and tests T5 and T6. |
| library task **reconcile:CAP32** (done), research **51**, findings **298 to 301** | CAP32 overlaps `ws-mechanical-maintenance` (298); "Workshop handling and storage" is a proposed new capability with no graph home (299); it matches category "Fabrication and tools" (300). Remaining gap: workshop storage has no AC capability. | The manifest links the rack to the same graph capabilities as the workbench and sawhorses (`ws-woodworking`, `ws-hand-tools-fastening`) and notes that finding 299 is still undecided. No design change. |
| packs **AC-BP-WB** and **AC-BP-SH** revision A (repository) | Workshop stock: 45 x 95 C24 in 3600 mm lengths, 18 mm birch plywood 1525 x 1525, screws 5 x 45, 5 x 70, 6 x 100; dated Estonian prices; screw model; WB's site-specific wall fixing (WALLFIX). | Every material, the price file and the screw model are reused; the rack is sized to hold 3600 mm lengths and 1525 mm sheets, and to be cut from 3600 mm stock. The anchor follows WB's WALLFIX pattern, with a stated capacity. |
| standard **ac-build-pack-docs** (approved) | Pack contents, OKH manifest, nameplate. | `okh.yml`, `design/drawings/nameplate.svg`, `manifest.json` `standards`. STEP, QR and PDF are left to the lead session, as instructed. |
| standard **ac-transport-dimensions** (approved) | Anything one person carries weighs at most 25 kg; packed modules fit a 1200 x 800 pallet. | Checked: the heaviest part (a back panel) and an assembled frame are each under 25 kg. The rack does not pack onto a pallet: it is built in place from 3600 mm stock lengths, which travel as timber. |
| standard **ac-recovered-material-lot** (proposed) | Lot passport for recovered material, including `wood-timber`. | Not used: revision A specifies new C24. Reclaimed timber is allowed as an as-built change (procurement.md). |
| projects, findings, design_archives | No project, finding or archived design on storage racks, shelving, lumber or sheet storage. The only `rack` hits are server racks and unrelated patents. | Nothing to use. |

**What AC lacked:** any storage design, any load or stability data for racks
or shelving, any guidance on storing timber or plywood, and a graph
capability for workshop storage. Everything below that is not listed above
came from the web.

## Which unit gives most value

The workshop's stock is of three kinds, and each wants something different:

- **Timber (3600 mm lengths):** level supports at short spacings, low down.
  Kiln-dried lumber in a closed shed is solid piled; stickers only above 20 %
  moisture content (USDA FPL Dry Kiln Operator's Manual ch. 10; USDA
  Agriculture Handbook 531). Heavy handling is safest between knee and
  shoulder height (HSE manual handling risk filters).
- **Plywood sheets (1525 x 1525):** stored flat, plywood "has a tendency to
  sag between supports" and needs a platform with cross supports no more than
  2 feet apart (Agriculture Handbook 531, ch. 4); a flat stack also needs a
  1.6 x 1.6 m footprint and buries the bottom sheet. On edge in a slot it
  needs 200 mm of depth and each sheet comes out on its own.
- **Tools and parts:** shelves between knee and head height.

Options considered:

| Option | For | Against | Verdict |
|---|---|---|---|
| Wall-hung cantilever timber arms | cheap, common | needs a wall that takes cantilever moments; arms are moment joints, weak in screwed timber; no sheet or parts storage | rejected |
| Flat sheet platform | best for sheet flatness | 1.6 x 1.6 m of floor; bottom sheet buried; no timber or parts | rejected |
| Separate timber rack, sheet bin and shelving | each simple | three designs, three footprints, three sets of anchors | rejected for revision A |
| **One freestanding rack: timber low, shelves above, sheet slot behind, anchored** | one footprint against one wall; the slot uses the depth behind the shelves; that depth gives a base wide enough that the empty rack does not tip under the duty force; every stored load sits behind the tipping line | 33 timber lengths; needs a wall for the anchors; sheets go in from the end, so one end needs 1.6 m clear | **selected** |

Fine Woodworking's "smarter lumber rack" (below) uses the same idea of a
sheet bay on the back side, which supports the arrangement; nothing of it is
copied.

## Open designs screened

Method: web searches for lumber racks, sheet-goods racks and workshop
shelving with drawings and a stated licence, and the Open Source Ecology wiki.

| # | Design | Licence | Documentation | Verdict |
|---|---|---|---|---|
| 1 | Roger and Judy Sanwald, "Smarter lumber rack", Fine Woodworking, 2013: cubbies for short stock, vertical bins for long boards, a separate bay on the back side for sheets up to 4 x 8 | all rights reserved (page copyright notice) | photos and description; no dimensions | **Reference** for the back sheet bay only. |
| 2 | Woodcraft Magazine "Lumber & sheet goods storage rack"; Wood Magazine lumber storage rack | paid plans | not read | Excluded. |
| 3 | Rockler, Woodcraft "freestanding lumber rack", I Like To Make Stuff, Instructables "Free-standing lumber rack" | no licence found on the pages read | varies | Excluded (all rights reserved by default). |
| 4 | Open Source Ecology wiki, search "lumber rack shelving" | | no rack, sheet storage or shelving design found | Not a candidate. |
| 5 | Gridfinity (Zachary Freedman, Voidstar Lab): 42 mm grid of baseplates and printed bins; generator kennetek/gridfinity-rebuilt-openscad, revision 910e22d8607f | MIT (repository LICENSE: copyright 2023 Kenneth Hodson, based on Gridfinity, MIT, copyright 2023 Zachary Freedman and Voidstar Lab LLC) | parametric OpenSCAD baseplates and bins | **Adopt** for small parts: the shelf is sized to the grid; the baseplate and bin files are copied unchanged into the pack (design/cad/gridfinity/) with the MIT notice. |
| 6 | French cleat wall | generic technique, no licence needed | | **Adopt** as a technique: cleat wall and cleat-hung shelf designed here (ST-005). |

No rack design passes the adopt tests. **Invent** the rack: ladder frames of the
workshop's timber, every part, screw and check specified. For small parts,
adopt Gridfinity (files held in the pack) on a cleat-hung shelf designed here.

## Sources (read 2026-12-12)

- USDA Forest Service Agriculture Handbook 531, "Storage of Lumber" (Rietz, 1978): https://www.govinfo.gov/content/pkg/GOVPUB-A-PURL-gpo29896/pdf/GOVPUB-A-PURL-gpo29896.pdf
- USDA FPL Dry Kiln Operator's Manual, ch. 10 "Log and lumber storage": https://www.woodweb.com/knowledge_base/fpl_pdfs/chapter10.pdf
- HSE, "Simple manual handling risk filters": https://www.hse.gov.uk/msd/manual-handling-risk-filters.htm
- Fine Woodworking, "Smarter lumber rack": https://www.finewoodworking.com/2013/10/03/smarter-lumber-rack
- Woodcraft, "Lumber & sheet goods rack": https://www.woodcraft.com/blogs/wood/lumber-sheet-goods-rack
- Instructables, "Free-standing lumber rack": https://www.instructables.com/Free-Standing-Lumber-Rack/
- Open Source Ecology wiki search: https://wiki.opensourceecology.org/index.php?search=lumber+rack+shelving&fulltext=1
- Gridfinity rebuilt in OpenSCAD (MIT): https://github.com/kennetek/gridfinity-rebuilt-openscad
