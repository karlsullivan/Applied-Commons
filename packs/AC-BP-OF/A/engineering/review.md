# Review record

**Status: released 2026-12-29 by the maintainer.** Reviewed twice: review 3328 recommended revise and its findings are settled; review 3439, of the corrected pack, recommended approve. Written by Claude; the reviews came from other reviewers. The physical acceptance tests are not yet recorded.

## Required before release (Rev 2, section 8)

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** carried out by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. The review should cover:
   - adequacy of the duty and the assumptions (design-basis.md), the height drop and the take-off reach;
   - correctness of the calculations and that they relate to the drawn geometry (calc.py, results), above all the point load beside a gap, the middle rail and the split-top racking (RACK-SPLIT, RACK-TOP-SCREWS);
   - the feet: rating, stud bending and the T-nut in the legs' end grain;
   - buildability: steps, tolerances, tools and the joint patterns (instructions, OF-003), setting the height and aligning the gaps at the saw;
   - the stability check against EN 527-2:2016 and the push limits in the operating guide;
   - completeness against Rev 2, sections 6 and 10, and any missing or unclear dimension;
   - the honesty of the cost and status claims.
3. **Human decision:** the maintainer accepts or rejects the review and grants package maturity. The generating run may not grant it.

## Record format

| Field | Value |
|---|---|
| Reviewer identity and type | |
| Scope | |
| Revision and manifest sha256 | |
| Date | |
| Findings and exceptions | |
| Blockers | |
| Recommendation (approve, revise, reject) | |

## Reviews

| Field | Value |
|---|---|
| Reviewer identity and type | independent AI reviewer (AC pack-review job 3328) |
| Scope | the whole pack, from 29 of its files; the drawings and the build and check scripts were not sent |
| Revision and manifest sha256 | A, 5f8da3b7c5b6… |
| Date | 2026-12-28 |
| Findings and exceptions | below |
| Blockers | none named; two major findings |
| Recommendation (approve, revise, reject) | revise |

| Finding | Severity | Settled by |
|---|---|---|
| No check of the T-nut in the legs' end grain | major | FOOT-TNUT added. It is a pressing-in check, not withdrawal: nothing in use pulls the T-nut out. |
| 33 declared files missing, one undeclared, a stray calc_out.txt | major | A fault of the request, not the pack: every declared file is in the pack. The request left out scripts and drawings to fit its size limit without saying so, and added the drawings' dimensions as a file. calc_out.txt is not in the pack. The request now names what it leaves out. |
| The acceptance criteria say tests T1 to T7 | minor | T1 to T8. |
| 77.7 kg against 78.93 kg from the parts table | minor | The parts table gives the shelf as a rectangle. Its six notches (0.1008 m2) weigh 1.23 kg, the whole difference. results.md now says so. |
| Bregvald's page offers other thicknesses; the sheet was out of stock | minor | Said in procurement.md. |

### Review 3439

| Field | Value |
|---|---|
| Reviewer identity and type | independent AI reviewer (AC pack-review job 3439) |
| Scope | the corrected pack and the five findings of review 3328; figures, CAD files, build and check scripts were left out of the request for size |
| Revision and manifest sha256 | A, 2b697b5c3c8b6a0b6f36b1517226ad2647a49724b15fce2001285050408b5bf7 |
| Date | 2026-12-29 |
| Findings and exceptions | three notes, below |
| Blockers | none |
| Recommendation (approve, revise, reject) | approve |

The reviewer worked out all 24 checks again with its own code and found the same results, and found the five earlier findings settled.

| Finding | Severity | Answer |
|---|---|---|
| The rail spans used in the checks are not stated in the text files | note | Open for the next revision. |
| Figures, CAD files and scripts were not in the request | note | A limit of the review. They are in the pack and pass its own check. |
| The standards and the screws' ETA were not opened by the reviewer | note | A limit of the review. The pack says that they are cited. |

**2026-12-29, released:** the maintainer released revision A as build-ready. After the review the status lines, this record, the change log, the manifest, one line in sources/selection.md and pack.pdf changed; no design, calculation, material or test did.
