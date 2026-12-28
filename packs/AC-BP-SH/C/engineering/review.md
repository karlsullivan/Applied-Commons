# Review record

**Status: the basis stage (draft job 2787) was reviewed by AC's worker (pack review 26: approve); the model stage is being drafted.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis stage, as returned by draft job 2787: pack review 26

| Field | Value |
|---|---|
| Reviewer identity and type | Claude Opus 5.5 (claude-opus-5-5) in the maintainer's Claude Code session, 2026-12-28, at the maintainer's request: a different model from the drafting run; the same brief and files as the Mistral review; no web access (pack-review job 3295); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | approve |

Stage review by Claude Opus 5.5: verdict pass, 3 findings (0 critical, 0 major, 3 minor).

1. (minor), design/parameters.json design/parameters.json: The pack check fails (revision.statements): six source strings name 'AC-BP-SH revision B' (kerf, counterbore_cleat, counterbore_spreader, counterbore_stretcher, steel_free_depth and others). No later stage writes this file, so the failure would reach release. Evidence: PACK CHECK line in the request: FAIL revision.statements design/parameters.json names AC-BP-SH revision B. Suggested: Restate each provenance without naming the old revision, e.g. 'carried from the previous revision's parameters (fixing.counterbore_cleat); assumption to check', and re-run the pack check.

2. (minor), design/parameters.json design/parameters.json: 'No steel within 45 mm of the beam top (the nearest is 50 mm down)' holds for one screw length only, and the parameters do not say which screw goes in which joint. Beam 45 x 95 on edge, top at 700, bottom at 605; with the 45 mm cleat counterbored 20 mm, an HBS 5 x 70 has 25 mm in the cleat and ends 45 mm into the beam at 650, 50 mm below the top. A 5 x 90 in the same hole ends at 670, 30 mm below the top, inside the 45 mm zone. Both lengths are in the fastener list. Evidence: parameters counterbore_cleat [12, 20], steel_free_depth 45; design-basis.md Beam and Fasteners lines. Suggested: Name the screw for each joint in parameters.json (cleat-to-beam: HBS 5 x 70 only) and state the steel-free check in design-basis.md as one line of arithmetic per joint: counterbore + screw length against beam depth - 45.

3. (minor), sources/sources.md sources/sources.md: 'EOTA pages are Crown-copyright reference data' is wrong: EOTA is an association under Belgian law, based in Brussels; Crown copyright is the UK government's. Evidence: sources.md, EOTA entry 21435 line. Suggested: State the EOTA entry as (c) EOTA, cited as reference, not copied.

Not checked in this review: sources, standards clauses and prices: this review had no web access; standard part sizes are quoted from the reviewer's knowledge and are to be confirmed against a supplier listing; calculations: re-done by hand from the files, not run.

## Required before release

1. A stage review of each drafted stage by a run that is not the drafting run (queued by the pipeline when the stage returns).
2. Deterministic checks pass on the exact revision being released.
3. Independent review of the whole pack by a reviewer that is not the generating run.
4. The maintainer accepts or rejects that review and grants package maturity.
