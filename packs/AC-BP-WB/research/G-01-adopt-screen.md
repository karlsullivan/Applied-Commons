<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: screen for an open workbench design to adopt

Gap G-01 of revision A (`A/sources/selection.md`) says no systematic screen was
made for an openly licensed, complete workbench design. This is that screen,
made on 2026-12-10 by Claude Code (claude-opus-5-5) for the maintainer. It
feeds revision B; revision A is under independent review and is not changed.

## Method

Web searches for open workbench designs with drawings, a bill of materials and
a stated licence, plus the open-hardware places a design like this would be
published: the Open Hardware Observatory, OSHWA certification, Precious
Plastic, L'Atelier Paysan, Hackaday.io and Make: magazine. The screen needs
three things for "adopt": a confirmed open licence (CC BY, CC BY-SA,
CERN-OHL or similar, with no non-commercial clause), enough documentation to
build without guessing, and a fit to the envelope (one person, hand tools,
common timber, low cost).

## Findings

| # | Design | Licence | Documentation | Verdict |
|---|---|---|---|---|
| 1 | Ron Dennis, "A Woodworking Bench", Practical Action technical brief KnO-100338 (2006), with a wedge-and-mallet carpentry vice | **CC BY** (version not stated). Read by the maintainer on Practical Action's infohub item on 2026-12-10. The brief itself carries no licence line, and the Open Hardware Observatory lists it as CC BY-SA 4.0; the publisher's page governs. | Cutting list, assembly steps and six figures; drawings not fully dimensioned; no strength figures or tests. | **Adapt** (the vice); its frame is not adopted. |
| 2 | OpenWorkbench, Peter van der Walt (Hackaday.io project 180459): two benches from two plywood sheets | **Not stated**, so all rights reserved by default. | DXF cut list, SketchUp model, sheet layouts; no BOM, finished dimensions or calculations. | Excluded (no licence). |
| 3 | CNC Maker Bench, Anna Kaziunas France (Make:) | CC BY-NC-SA 4.0 (reported in search results). | CNC-cut plywood. | Reference only: non-commercial, and it needs a CNC. |
| 4 | L'Atelier Paysan farm-tool plans | Creative Commons with a non-commercial clause (reported by several sources; the OSE wiki flags it as NC). | No workbench found among the plans. | Not applicable. |
| 5 | Precious Plastic workspace kits | CC BY-SA 4.0 per a licence file on a third-party mirror; not confirmed on an official page. | Workbenches appear in workspace layouts; no standalone bench plan was found. | Not a candidate. |
| 6 | Mekanika worktable | Not stated on the page read. | A CNC add-on product page, not a design. | Not a candidate. |

Practical Action design, as read from the brief (all sizes mm, L x W x T):
top 2 x 1500 x 240 x 40 hardwood, sides 2 x 1500 x 140 x 40, centre panel
1 x 1500 x 280 x 20, top rails 2 x 650 x 80 x 40, bottom rails 2 x 780 x 80 x 40,
legs 4 x 710 x 80 x 40, stretcher 1 x 1120 x 80 x 40. Hardwood top, softwood
end frames; dowelled, halving and mortise joints with glue and screws, or bolts
(M10) for a version that comes apart for transport. The vice has a 600 mm jaw,
a jaw guide, two arms and two 300 mm wedges, tightened with a mallet; it uses
three M6 bolts and no vice screw. Worktop height is not stated (about 750 mm
from the parts list).

## Conclusion

No design passes all three adopt tests, so **invent stays the decision** for
the frame. G-01 is closed as screened, with one follow-up:

- **For revision B: add a wedge vice adapted from the Practical Action
  brief.** It is the one feature the Practical Action bench has that ours
  lacks: work holding without bought vice hardware. It would be
  re-engineered to our frame (rail positions, screw patterns) and checked
  like the rest of the pack.
- Licence: CC BY allows adaptation under our licences (CERN-OHL-S for the
  design, CC BY-SA for the documents) with attribution. Revision B's
  `ATTRIBUTION.md` must credit: "Wedge vice adapted from Ron Dennis, 'A
  Woodworking Bench', Practical Action technical brief, 2006,
  http://hdl.handle.net/11283/311822, licensed CC BY; changed by Applied
  Commons." Its `sources/sources.md` cites the brief, and `selection.md`
  records the route as adapt for the vice and invent for the frame.

## Sources (read 2026-12-10)

- Practical Action, "Woodworking bench" (KnO-100338), HTML rendering at
  samplecontents.library.ph, pages 1-5:
  https://samplecontents.library.ph/en-practical_action/Manufacturing,%20handicraft,%20process%20industries/Wood%20and%20bamboo/KnO-100338_Woodworking%20bench/page1.html
- Open Hardware Observatory listing (not reachable on 2026-12-10; licence as
  reported in search results): https://en.oho.wiki/wiki/Woodworking_bench_with_carpentry_vice
- Practical Action infohub item, giving author, date and licence (refused
  automated fetching on 2026-12-10; read by the maintainer in a browser the
  same day): https://infohub.practicalaction.org/items/5bb5591a-336e-428d-a09e-1cd297c3fedb,
  handle http://hdl.handle.net/11283/311822
- OpenWorkbench: https://hackaday.io/project/180459-openworkbench
- CNC Maker Bench: https://makezine.com/projects/cnc-maker-bench
- L'Atelier Paysan on the OSE wiki: https://wiki.opensourceecology.org/wiki/Atelier_Paysan
- Precious Plastic download kit: https://community.preciousplastic.com/library/download-kit
- Mekanika: https://support.mekanika.io/open-source/worktable
