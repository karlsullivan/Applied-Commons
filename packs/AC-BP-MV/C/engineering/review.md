# Review record

**Status: revision C has no independent review yet.** Revision B was reviewed (review 3315, below); C settles its findings. Written by Claude in a maintainer's Claude Code session. The pack's own checks (the model checks, the calculations, the pack checker) are not a review.

## Required before release

1. **Deterministic checks:** `python3 tools/model.py .` and `python3 engineering/calculations/calc.py .` pass on the exact revision being released, and `packs/check_packs.py` passes for it. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with every file in this folder. It should cover:
   - the duty and the load convention and the assumptions A1 to A11 (A6, A10 and A11 in particular) (design-basis.md);
   - whether the calculations follow the drawn geometry and cover the load paths, the base joint and the fixing in particular (calc.py, results.md, model.json);
   - the bench rule: fixed or 100 kg (design-basis.md, The bench; B1 to B6);
   - buildability: the anchor, the housings, the handwheel recess, hole alignment (instructions.md);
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

### Revision C

None yet.
