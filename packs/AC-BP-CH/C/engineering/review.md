# Review record

**Status: the basis stage (draft job 3286) was reviewed by AC's worker (pack review 27: revise); the basis stage is being redrafted on its findings.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis stage, as returned by draft job 3286: pack review 27

| Field | Value |
|---|---|
| Reviewer identity and type | Claude Opus 5.5 (claude-opus-5-5) in the maintainer's Claude Code session, 2026-12-28, at the maintainer's request: a different model from the drafting run; the same brief and files as the Mistral review; no web access (pack-review job 3299); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Claude Opus 5.5: verdict revise, 6 findings (0 critical, 1 major, 5 minor). Must change: duty.snow_sk_kN_m2 and duty.wind_vb0_m_s are null, while design-basis.md (Loads) carries 2.0 kN/m2 and 23 m/s and revision B's parameters held both values. The calculations stage cannot run on null loads.

1. (major), design/parameters.json design/parameters.json: duty.snow_sk_kN_m2 and duty.wind_vb0_m_s are null, while design-basis.md (Loads) carries 2.0 kN/m2 and 23 m/s and revision B's parameters held both values. The calculations stage cannot run on null loads. Evidence: parameters duty and duty_provenance ('NA - unverified'); design-basis.md Loads; AC-BP-CH revision B design/parameters.json duty.snow_sk_kN_m2 2.0, duty.wind_vb0_m_s 23. Suggested: Set snow_sk_kN_m2 = 2.0 and wind_vb0_m_s = 23 with the provenance AC-BP-DR revision B uses: Estonian national annex characteristic ground snow 1.25-1.75 kN/m2 (EVS-EN 1991-1-3:2006/NA:2016, as quoted in the Kliimaministeerium LIFE IP BuildEST 2025 guide) and vb,0 21 m/s (EVS-EN 1991-1-4/NA:2007), so 2.0 and 23 are conservative envelopes. Remove the

2. (minor), design-basis.md design-basis.md: End-wall racking: 'a competent person (qualified structural engineer, Eurocode-experienced) signs off the substituted method before any build'. Method B is EN 1995-1-1's own simplified method (9.2.4.3); nothing in it calls for a sign-off. The UK National Annex (NA.2.10) does not apply to a build in Estonia. Evidence: design-basis.md End-wall racking method (revision C), last two bullets; findings line 55 of the brief. Suggested: Drop the sign-off requirement and the UK NA reference; the independent pack review covers the method.

3. (minor), design/parameters.json design/parameters.json: Ventilation is 15 % of the floor area in design-basis.md (Flock rules) but vent_fraction_min is 0.10 in parameters.json. Evidence: design-basis.md Ventilation row; parameters vent_fraction_min 0.10. Suggested: Use one value in both files; the calculations and the build stage read the parameter.

4. (minor), design-basis.md design-basis.md: The stocking derivation takes 4300 x 2400 as inner-to-inner (10.32 m2), while Requirements gives 4300 x 2400 as the house size. With about 95 mm of framing on each side the inside is about 4110 x 2210 = 9.08 m2, less 0.84 m2 of nests = 8.24 m2: 6.07 hens/m2, over the 6 hens/m2 limit. Evidence: design-basis.md stocking derivation and Capacity row. Suggested: State which dimension is outside and which inside, derive the usable area from the inner dimensions, and reduce the flock or enlarge the house if it exceeds 6 hens/m2.

5. (minor), design/parameters.json design/parameters.json: The pop-hole citation is 'Directive 1999/74/EC Art. 4(3)(b)(i)' in parameters.json and the welfare table, but 'Art. 4(1) point 3(b)(i)' in the Flock rules. Evidence: parameters pophole_min_height and pophole_min_width sources; design-basis.md Flock rules. Suggested: Use Art. 4(1) point 3(b)(i) throughout.

6. (minor), design-basis.md design-basis.md: The treated timber is designed as C18 while the supplier states no grade; this is carried as an assumption, not as a purchase condition. Evidence: design-basis.md Open: 'Treated-timber strength grade: assumed C18'. Suggested: Make a graded C18 (or better) stamp or certificate a purchase gate, as AC-BP-DR does, with the fallback of re-running the checks at C14.

Not checked in this review: sources, standards clauses and prices: this review had no web access; standard part sizes are quoted from the reviewer's knowledge and are to be confirmed against a supplier listing; calculations: re-done by hand from the files, not run.

## Required before release

1. A stage review of each drafted stage by a run that is not the drafting run (queued by the pipeline when the stage returns).
2. Deterministic checks pass on the exact revision being released.
3. Independent review of the whole pack by a reviewer that is not the generating run.
4. The maintainer accepts or rejects that review and grants package maturity.
