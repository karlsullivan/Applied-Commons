<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: screen for an open sawhorse design to adopt

Made on 2026-12-12 by Claude Code (claude-opus-5-5) for the maintainer,
before revision A. Same tests as the workbench screen
(`AC-BP-WB/research/G-01-adopt-screen.md`): to adopt, a design needs a confirmed
open licence with no non-commercial clause, enough documentation to build
without guessing, and a fit to the envelope (one person, hand tools, the
workbench's timber and plywood).

## What AC already holds

Checked on 2026-12-12, after revision A was drawn (the check came late; it
changes nothing):

- `library_records` matching `saw ?horse|trestle|sawbuck|saw bench`: none.
  The nearest item is H003 Workbench (AC-BP-WB), whose timber, plywood,
  screws and price list this pack reuses.
- `projects` and `findings` on sawhorses or trestles: none.
- `standards`: `ac-build-pack-docs` applies; revision A carries its STEP
  model, Open Know-How manifest and nameplate (the printable PDF is for a
  release).

AC lacked any sawhorse research, so the screen below is from the open web.

## Method

Web searches for sawhorse and trestle plans with drawings and a stated
licence, and the open-hardware places such a design would be published
(Open Source Ecology, the Open Hardware Observatory, OSHWA, Instructables,
Make:).

## Findings

| # | Design | Licence | Documentation | Verdict |
|---|---|---|---|---|
| 1 | David M. MacMillan, "Sawhorses" (Circuitous Root, 2020): A-frame, legs splayed 15° in the end view, plywood end gussets, optional stretchers and cross braces, construction screws | Page footer: CC BY-SA 4.0 for "all portions of this document not noted otherwise". The drawings and model are linked as "open source hardware" with no hardware licence named. | Five DXF/PDF drawings (general arrangement, top, legs, stretchers and gussets, cross braces), an Onshape model and STEP export. No cut list, calculations or tests. US lumber (2x6). | **Reference.** The nearest fit, but adapting its files would put our design under CC BY-SA 4.0 rather than CERN-OHL-S (CC BY-SA 4.0 lists no compatible hardware licence), and its form is generic. |
| 2 | Open Source Ecology, "3D Printed Sawhorse" | Its files are stated "Not open source". | Printed brackets for 2x4 lumber. | Excluded. |
| 3 | Fine Woodworking, Woodsmith, Bob Vila, Fine Homebuilding, Make: "24 free sawhorse plans" | No reuse licence stated; several are paid plans. | Varies. | Excluded (all rights reserved). |
| 4 | woodworkersworkshop.com drawing collections | Not stated. | Drawings without instructions. | Excluded. |

## Conclusion

No design passes all three adopt tests. **Invent**: a sawhorse is a generic
form, so Applied Commons engineers its own from the workbench's materials and
screw model, with every part, screw and check specified. No files or drawings
from design 1 are used; it is cited in `sources/sources.md` as a reference for
the form.

## Sources (read 2026-12-12)

- Circuitous Root, "Sawhorses": https://circuitousroot.com/dmm/posts-2020/post-2020-05-18-sawhorses/index.html
- Open Source Ecology wiki, "3D Printed Sawhorse": https://wiki.opensourceecology.org/wiki/3D_Printed_Sawhorse
- Make:, "24 free sawhorse plans": https://makezine.com/article/home/furniture/24-free-sawhorse-plans/
- Fine Woodworking, "Build a classic sawhorse": https://www.finewoodworking.com/2007/01/09/build-a-classic-sawhorse
- woodworkersworkshop.com sawhorse plans: https://woodworkersworkshop.com/ResourcesCategory/463
