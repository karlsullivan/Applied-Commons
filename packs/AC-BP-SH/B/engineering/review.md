# Review record

**Status: this revision has not been reviewed.** Revision A was reviewed twice (below); this revision answers both reviews. It must not be released as build-ready until a review of this revision is recorded and accepted.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. It should cover:
   - the duty and assumptions (design-basis.md);
   - the calculations and whether they match the drawn geometry, in particular the load paths along and across the beam;
   - the steel-free depth: screw lengths, counterbore depths and positions (SH-003);
   - buildability: the order of assembly, access for every screw, and the angle cuts;
   - tipping and the push limits in the operating guide;
   - any missing or unclear dimension, and the honesty of the cost and status claims.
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

### Pack reviews 4 and 6, of revision A (2026-12-13)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research workers, AI (pack-review jobs 1479 and 1483) |
| Scope | revision A: text files, calc.py, and the drawings' dimensions and notes |
| Revision and manifest sha256 | A; 9a3f9c4ddbcf77d5508d1d480e9b23b2761df9f283f63e2b4ba5e5bc75619f8d (job 1479) and f94afa07319d8bd819d55a2ec990394c0ae2d9dfae887efea62b420457416603 (job 1483) |
| Date | 2026-12-13 |
| Recommendation | approve (both), with minor documentation fixes |

| Finding | Severity | This revision |
|---|---|---|
| SH-003 metadata `steel_free` is 50, the pack states 45 mm | minor (both reviews) | The dimension is `steel_free_asbuilt`, and the note gives the required depth (45 mm) and the depth as built (50 mm). |
| Push limits worded as "tipping force divided by 1.5" for two directions | minor | results.md: each direction's tipping force divided by 1.5. |
| BOM quantities are for the pair, but the file does not say so | minor | README and procurement.md state it. |
| Web screw row spacing implied, not dimensioned | minor | SH-003 note G, instructions step 9 and the WEB-SCREWS check give the spacing. |
| Shear cracking factor cited to EN 1995-1-1 6.1.7 | minor | Cited to 6.1.7(2), eq. (6.13a). |


