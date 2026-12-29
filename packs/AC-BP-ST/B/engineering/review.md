# Review record

**Status: this draft was independently reviewed: pack-review job 1731 recommends approve.** The maintainer released the revision as build-ready on 2026-12-29; the physical acceptance tests are not yet recorded.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. It should cover:
   - the duty and assumptions (design-basis.md), in particular the loads chosen for storage;
   - the calculations and whether they match the drawn geometry: rungs, slats, posts with the lapped rungs' eccentricity, sills;
   - stability: the tipping checks, the braced racking checks across the depth, and the Gridfinity shelf lean-out on the cleat;
   - racking along the rack: the back panels and their screws;
   - buildability: the order of assembly, access for every screw, standing the frames safely;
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

### Pack review: AC pack-review job 1731 (2026-12-15)

| Field | Value |
|---|---|
| Reviewer identity and type | apollo-hermes worker (pack-review job 1731), AI; not the generating run |
| Scope | 12 checks run. Not checked: tools/check.py and tools/test_pack.py not re-run: the tools/ folder is not shipped in this delivery (expected per the job); the generator's check_report (25/25 pass) is taken as a supplied input, not independently reproduced; Physical test evidence: absent (the pack's own blocker); no commissioning test performed; Gridfinity bin fill masses: estimates from the stated densities (steel screws at about 4 g/cm3), not measured; Plywood bond class (EN 314-2 class 2 or 3): not stated on the seller page; procurement.md flags it to confirm before buying; C18 values for the wall studs taken from the pack's assumption table; not independently re-sourced from a second standard this run; Provenance of the upstream revision beyond the supplied manifest and commit id |
| Revision and manifest sha256 | B, as drafted at commit 4bb6752; 3ee8393f6f9fa732331e31418aad7129cc75c9fcb178c8032856798231923349 |
| Date | 2026-12-15 |
| Findings and exceptions | 3 findings, below |
| Blockers | none |
| Recommendation (approve, revise, reject) | approve |

Summary: The design is safe within its stated limits and a suitably skilled builder can build, commission and use it from the delivered files. All 33 calculations were re-derived independently and agree with the shipped values within reconstruction tolerance; the governing screw, tipping, racking and Gridfinity checks all reproduce. The only findings are one minor inconsistency in the stud stop-criterion wording (build documents say at least 3 studs, the calculation model and manifest say fewer than two), a judgement-based half-capacity rule for 4 mm screws into plywood edges (stated honestly), and the three honestly-unknown HBS screw prices. The pack's own DRAFT/NOT-BUILD-READY status, unknown-cost disclosure and open blockers are accurate. No maturity is granted by this review.

Quoted from the job's output; "checked" stands for the reviewer's stronger word, which this pack does not use.

| Area | Severity | Finding | Since |
|---|---|---|---|
| design-basis | minor | The stud stop-criterion is inconsistent across files: design-basis.md and instructions step 10 require at least 3 studs where the rack falls, while calc.py, results.md and the manifest safety_constraints say the build stops only if fewer than two usable studs can be used. The stricter text governs the build, but a builder following the calc/manifest wording could anchor into only 2 studs where the design basis demands 3. | Open: the next revision states one criterion. The build's stricter rule (at least 3 studs) governs. |
| calculations | minor | The 4 mm Gridfinity screws are given half the plywood face capacity 'as judgement' (no EN 1995-1-1 rule for screws into plywood edges), and the withdrawal estimate uses EN 1995-1-1 eq. 8.38 (given for d >= 6 mm) with the value halved because the 4 x 30 screws reach only 12 mm, below 6d. The assumptions are stated honestly, but the capacity basis for the 9 kg shelf duty rests on judgement rather than a standard rule. | Stated as judgement; unchanged. |
| materials | note | Prices unknown for the three Rotho Blaas HBS lines (no Estonian or EU retail price found on 2026-12-13), so the BOM total stays '578.61 EUR plus 3 unpriced lines'. This is disclosed honestly in README, bom.csv and the manifest blockers. | Open: still unpriced. |

## Changes after review

**2026-12-28, after the independent audit of that date:** `tools/check.py` accepts a build-ready claim only when the latest review recorded above recommends approve, and `tools/test_pack.py` tests that. No design, calculation, drawing, material, instruction or acceptance test changed. The review above covered manifest sha256 3ee8393f6f9fa732331e31418aad7129cc75c9fcb178c8032856798231923349; the files that differ from it are the ones named here, this section and the manifest.

**2026-12-28, the review recorded:** pack-review job 1731's record above was not written into this file when the review was made (2026-12-15); it is now, from the job's output. `manifest.json` no longer lists a missing review among its blockers, and the README says what the review recommends. No design, calculation, drawing, material, instruction or acceptance test changed. Release as build-ready is the maintainer's decision.

**2026-12-28, release corrections:** the stud criterion review 1731 found inconsistent is stated once, as stud spacing (CHANGELOG.md). Text only: every check value is unchanged and `tools/check.py` passes. These corrections are not independently reviewed, and the manifest hash differs from the one reviewed above.

**2026-12-29, released:** the maintainer released revision B as build-ready, knowing that the corrections of 2026-12-28 (text and checking tools) came after the review. The status lines, this record, the manifest and pack.pdf changed; no design, calculation, material or test did.
