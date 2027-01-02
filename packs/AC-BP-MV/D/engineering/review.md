# Review record

**Revision D has no independent review yet.** Revision C was released on 2026-12-30 after review 3438. D changes its prices, assumptions A8 and A11 and the construction documents under the corrective instruction of 2 January 2027 (CHANGELOG.md). Written by Claude in a maintainer's Claude Code session; reviews come from other reviewers. The physical acceptance tests are not yet recorded. The pack's own checks (the model checks, the calculations, the pack checker) are not a review.

## Required before release

1. **Deterministic checks:** `python3 tools/model.py .` and `python3 engineering/calculations/calc.py .` pass on the exact revision being released, and `packs/check_packs.py` passes for it. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with every file in this folder. It should cover:
   - the duty and the load convention and the assumptions A1 to A11 (A6, A10 and A11 in particular) (design-basis.md);
   - whether the calculations follow the drawn geometry and cover the load paths, the base joint and the fixing in particular (calc.py, results.md, model.json);
   - the bench rule: fixed or 100 kg (design-basis.md, The bench; B1 to B6);
   - buildability: the anchor, the housings, the handwheel recess, hole alignment (instructions.md);
   - revision D's changes: the prices, A8 with S4, A11 with S15, and the twelve steps with their figures (CHANGELOG.md);
   - completeness and the honesty of the cost and status claims.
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

### Revision B: review 3315, 2026-12-28, recommendation revise

By an independent AI reviewer (AC pack-review job 3315). Not checked by the reviewer: EN 338, EN 527-2 and EN 1730, the nut and washer standards, the prices, and the drawings, which were left out of its files for size.

| Finding | Severity | In revision C |
|---|---|---|
| The factor 1.5 on the 750 N force is used in some checks and not in others: with it, the rods reach 1.20 and the ballasted bench 1.35 | major | One convention, stated and used throughout (design-basis.md, Duty). Class 8.8 rods; 100 kg of ballast or fixings of 500 N. |
| The cut list gives a fixed 12 mm handwheel recess; the instructions say nut height less 1 mm | minor | The cut list says the same as the instructions. |
| The plywood values in A6, A9 and A10 have no source | minor | Taken from the Handbook of Finnish Plywood (sources S11). |

### Revision C: review 3438, 2026-12-29, recommendation approve

| Field | Value |
|---|---|
| Reviewer identity and type | independent AI reviewer (AC pack-review job 3438) |
| Scope | the whole pack and the findings of review 3315; drawings, step figures, CAD files and tools/model.py were left out of the request for size |
| Revision and manifest sha256 | C, d10021ba38e7c2a652d8a4f697c5f0846a29ca03d40595280b3fe7cd9a176968 |
| Findings and exceptions | two notes, below |
| Blockers | none |

The reviewer worked out the governing checks again, fetched the plywood handbook and found the same values, and found the findings of review 3315 settled.

| Finding | Severity | Answer |
|---|---|---|
| B2, the bench held by 100 kg alone, passes at 0.99 with nothing in reserve | note | Fixing the bench stays the first choice (0.46), and 100 kg is the least that is allowed (operation/operating-guide.md). |
| The Eurocodes and product standards were not opened by the author or the reviewer | note | Not settled. Listed as a limitation in manifest.json; the maintainer released it knowing this. |

**2026-12-30, released:** the maintainer released revision C as build-ready. What changed after the review is in CHANGELOG.md.
