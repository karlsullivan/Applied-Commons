# Review record

**Status: the basis stage (draft job 3320) was reviewed by Mistral (pack review 32: revise); the basis stage is being redrafted on its findings (third rejection: the requirements and assumptions are reassessed).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis stage, as returned by draft job 2790: pack review 21

| Field | Value |
|---|---|
| Reviewer identity and type | Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web access): a different model from the drafting run, in the daily review window (pack-review job 2931); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Mistral 5 Nano: verdict revise, 8 findings (1 critical, 6 major, 1 minor). Must change: The NO-GO acceptance rule is physically reversed and would classify out-of-band gaps as passes. A 0.35 mm step must refuse gaps smaller than its thickness and enter larger gaps; it must not refuse every gap of 0.35 mm or larger. The Structure section does not define a buildable measuring geometry. Faces ground perpendicular to the bar's long axis are shoulders, not the broad faces that must enter a flat-surface gap, and the stated dimensions do not say which regions are ground or how the two steps are offered. The ±0.02 mm step tolerances invalidate the claimed 0.30–0.35 mm acceptance band. The extreme permitted steps can produce false passes and false failures inside the stated band.

1. (blocker), design/parameters.json design/parameters.json: The NO-GO acceptance rule is physically reversed and would classify out-of-band gaps as passes. A 0.35 mm step must refuse gaps smaller than its thickness and enter larger gaps; it must not refuse every gap of 0.35 mm or larger. Evidence: parameters.json acceptance says NO-GO_step 'does not enter a gap of 0.35 mm or larger'; design-basis.md Requirements says 'NO-GO step admits ≤0.35 mm'. Under the stated rule, a 0.40 mm gap admitted by GO but refused by NO-GO would pass despite being outside the 0.30–0.35 mm band. Suggested: Rewrite the acceptance block so that GO entering and NO-GO refusing defines the nominal pass interval, with explicit boundary and handling-clearance rules. Make the matching correction to the Requirements and T4 text in design-basis.md, including replacing the incoherent statement that a shim 'enters the step'.

2. (major), design-basis.md design-basis.md: The Structure section does not define a buildable measuring geometry. Faces ground perpendicular to the bar's long axis are shoulders, not the broad faces that must enter a flat-surface gap, and the stated dimensions do not say which regions are ground or how the two steps are offered. Evidence: Structure states 'Each step is a flat face ground perpendicular to the bar's long axis' and later 'The geometry is fully fixed ... two thicknesses, one spacing, one datum face.' No grinding profile or broad measuring-face orientation is specified. Suggested: Give an explicit longitudinal profile: coordinates from the tip, the regions ground to 0.30 and 0.35 mm, tongue lengths, broad measuring faces parallel to the datum, shoulder locations, and insertion direction. Alternatively change the configuration; do not claim that two thicknesses, one spacing and one datum face fully fix the geometry.

3. (major), design-basis.md design-basis.md: The ±0.02 mm step tolerances invalidate the claimed 0.30–0.35 mm acceptance band. The extreme permitted steps can produce false passes and false failures inside the stated band. Evidence: GO may be 0.28–0.32 mm and NO-GO 0.33–0.37 mm. A GO step of 0.28 mm with NO-GO above 0.29 mm passes a 0.29 mm gap, below the band; a GO step of 0.32 mm and NO-GO of 0.37 mm pass a 0.36 mm gap, above the band. Conversely, a 0.32 mm GO step refuses a 0.31 mm gap that should pass. Suggested: Redefine the acceptance limits from the measured actual step thicknesses with a guard band, or choose nominal limits and tolerances whose extreme values still enforce the required band. Rewrite T4 to test calibrated gaps on both sides of those actual limits.

4. (major), design-basis.md design-basis.md: The bending check uses the full 25 x 6 mm bar section although the inserted measuring tongue is only 0.30 or 0.35 mm thick. It therefore does not check the part that actually bears the hand load. Evidence: Duty uses W = 25 x 6²/6 = 150 mm³ and obtains 1 MPa. For the 0.30 mm GO tongue, W = 25 x 0.30²/6 = 0.375 mm³; even at the same 0.15 N·m moment (150 N·mm), stress is 400 MPa, not 1 MPa. A 60 mm lever at 10 N would give 1600 MPa. Suggested: Define the contact point and lever from the corrected geometry, then calculate tongue bending, tip deflection and step-root stress using the actual thin sections. Revise the 10 N duty or the geometry if those checks fail.

5. (major), design/parameters.json design/parameters.json: The bar condition and hardness contradict the manufacturing basis. The parameters require hardening by the maker, while design-basis.md expressly prohibits maker heat treatment and assumes bought annealed or pre-hardened stock. Evidence: parameters.json bar.condition = 'ground, stress-relieved; hardened by maker'. design-basis.md Manufacturing constraints says 'No heat treatment by the maker', and Environment and materials says the basis assumes ground, stress-relieved bought condition. Suggested: Choose one manufacturing route and align both files: either specify bought pre-hardened bar and grinding-only finishing, or specify annealed bar plus a controlled heat-treatment and finishing route. Remove or reconcile surface_hardness_HRC = '58-62' with the statement that hardness is not specified.

6. (major), design-basis.md design-basis.md: The cost constraint uses a stock length and cross-section that cannot make the gauge and does not follow from the cited price. The 100 mm offcut is shorter than the 200 mm bar, and the cited listing is 4.5 x 45 mm rather than 6 x 25 mm. Evidence: Cost constraints specifies a 100 mm offcut; manifest limitations instead describes scaling to a ~200 mm offcut. At 39.20 EUR/m, 200 mm costs 7.84 EUR before oil, while 100 mm costs 3.92 EUR but is too short. Source [11] is titled 1.2067 flat bar 4.5x45x560 mm, not 6x25 mm. Suggested: Specify purchasable stock with sufficient length and machining allowance for a 200 mm part, state its actual cross-section, and recalculate the estimate from a matching quote. Align the Cost constraints, Sources [11], and the manifest limitation.

7. (major), sources/sources.md sources/sources.md: Several quoted evidence passages do not support the claims for which they are cited, contradicting the evidence-mode claim in ATTRIBUTION.md. Evidence: [5] quotes only the generic definition of thermal expansion, not steel's 11–13 x 10^-6/K coefficient; [2] quotes only that GO wears faster, not the 70–80% wear-buffer practice; [4] quotes only 'A feeler gauge is a tool used to measure gap widths', not marked-thickness stainless/tool-steel blades; [9] concerns 100Cr6 round bars, while design-basis.md uses it for ground flat-bar availability. Suggested: Attach passages that actually contain each claimed value or material property, replace the citations with suitable sources, or downgrade unsupported claims to explicit assumptions. Do not use the round-bar listing as evidence for flat-bar availability.

8. (minor), design-basis.md design-basis.md: The thermal-drift arithmetic uses the 6 mm bar thickness instead of the 0.30/0.35 mm step thickness that determines the measured gap. Evidence: Temperature calculates 6 mm x 12 x 10^-6 x 10 K = 0.72 µm and 6 mm x 12 x 10^-6 x 40 K = 2.88 µm. The governing step dimensions are 0.30 and 0.35 mm in Structure and parameters.json. Suggested: Recalculate drift from the actual step thickness and reassess the stated temperature range. For alpha = 12 x 10^-6/K, the drift is 0.036–0.042 µm per 10 K and 0.144–0.168 µm over 40 K, not 0.72 and 2.9 µm.

Not checked in this review: sources, standards clauses and prices: this review had no web access; calculations: re-done by hand from the files, not run.

### Basis stage, as returned by draft job 3282: pack review 28

| Field | Value |
|---|---|
| Reviewer identity and type | Claude Opus 5.5 (claude-opus-5-5) in the maintainer's Claude Code session, 2026-12-28, at the maintainer's request: a different model from the drafting run; the same brief and files as the Mistral review; no web access (pack-review job 3303); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | reject |

Stage review by Claude Opus 5.5: verdict reject, 6 findings (1 critical, 4 major, 1 minor). Must change: The NO-GO tongue (45-60 mm) sits behind the full-thickness 6 mm relief at 15-45 mm, so it can never enter a 0.30-0.35 mm gap: the gauge cannot perform its NO-GO test. The specified stock (56 x 4.5 and 52 x 2) is thinner than the 6 mm part it is cut from. The tip deflection 'below 0.05 mm' is wrong: I = 25 x 0.3^3 / 12 = 0.05625 mm4, so a 5 N tip load at 15 mm gives 5 x 15^3 / (3 x 210000 x 0.05625) = 0.48 mm.

1. (blocker), design-basis.md design-basis.md: The NO-GO tongue (45-60 mm) sits behind the full-thickness 6 mm relief at 15-45 mm, so it can never enter a 0.30-0.35 mm gap: the gauge cannot perform its NO-GO test. Evidence: design-basis.md geometry: relief 15-45 mm at 6 mm; tongue 45-60 mm. Suggested: Replace the single-bar stepped design with two hardened spring-steel blades of the two limit thicknesses (shim stock to EN 10132-4, C75S or C100S, 0.30 and 0.35 mm, or two blades from a feeler set), one at each end of a handle; accept on micrometer-measured blade thickness.

2. (major), design/parameters.json design/parameters.json: The specified stock (56 x 4.5 and 52 x 2) is thinner than the 6 mm part it is cut from. Evidence: parameters stock entries against the 6 mm part thickness. Suggested: Follows from the replacement design: specify the blade stock and the handle stock separately.

3. (major), design-basis.md design-basis.md: The tip deflection 'below 0.05 mm' is wrong: I = 25 x 0.3^3 / 12 = 0.05625 mm4, so a 5 N tip load at 15 mm gives 5 x 15^3 / (3 x 210000 x 0.05625) = 0.48 mm. Evidence: design-basis.md deflection check. Suggested: Recompute; with a blade gauge the deflection does not change the gap reading, so state the use load instead.

4. (major), design-basis.md design-basis.md: A caliper (+/-0.02-0.03 mm) cannot set or check limits for a 0.05 mm band; the material stays soft-annealed while the bending check cites the hardened condition, Assumption 2 calls it stress-relieved, and soft steel wears out of tolerance quickly. Evidence: design-basis.md Acceptance, Assumptions 2, materials. Suggested: Specify a micrometer for acceptance, hardened spring steel as bought, and one material condition throughout.

5. (major), design-basis.md design-basis.md: Pack check FAIL contract.requirements: the 'Intended application' and 'Required performance' rows are missing. Evidence: PACK CHECK line in the request. Suggested: Add both rows, naming the woodshop use the 0.30-0.35 mm band serves.

6. (minor), design-basis.md design-basis.md: Test T3 checks step faces 'perpendicular to the bar axis', contradicting the corrected geometry. Evidence: design-basis.md Acceptance T3. Suggested: Drop it with the stepped bar.

Not checked in this review: sources, standards clauses and prices: this review had no web access; standard part sizes are quoted from the reviewer's knowledge and are to be confirmed against a supplier listing; calculations: re-done by hand from the files, not run.

### Basis stage, as returned by draft job 3320: pack review 32

| Field | Value |
|---|---|
| Reviewer identity and type | Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web access): a different model from the drafting run, in the daily review window (pack-review job 3331); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Mistral 5 Nano: verdict revise, 4 findings (0 critical, 4 major, 0 minor). Must change: The acceptance scheme does not enforce the required fixed 0.30–0.35 mm band. It permits each blade to vary by ±0.01 mm and then makes the measured actual thicknesses the acceptance limits, so the implemented band can shift or narrow. acceptance.go_blade_limit and acceptance.nogo_blade_limit are ambiguous and incomplete: they provide only 0.31 and 0.36 mm, without lower bounds or a clear meaning, and therefore disagree with the basis acceptance ranges. The wear acceptance check requires detecting a 0.008 mm thickness movement with the stated micrometer whose least count is 0.01 mm, so the stated check cannot reliably detect the replacement trigger.

1. (major), design-basis.md design-basis.md: The acceptance scheme does not enforce the required fixed 0.30–0.35 mm band. It permits each blade to vary by ±0.01 mm and then makes the measured actual thicknesses the acceptance limits, so the implemented band can shift or narrow. Evidence: The Requirements row requires sorting against 0.30–0.35 mm, but Acceptance criteria 1–2 permit GO thickness 0.29–0.31 mm and NO-GO thickness 0.34–0.36 mm. For example, GO=0.31 mm and NO-GO=0.34 mm pass criteria 1–2 and the 0.32 mm functional test, yet a 0.305 mm gap refuses GO and a 0.345 mm gap admits NO-GO; both gaps are inside the required band. The permitted actual band ranges from 0.03 mm to 0.07 mm wide rather than the required 0.05 mm. Suggested: Replace actuals-as-limits with an acceptance scheme that enforces the stated band, using tightened or guard-banded limit members and functional tests at both band edges. Alternatively, explicitly revise the requirement to an actual-thickness band with an ambiguity zone. Align design/parameters.json with the chosen scheme.

2. (major), design/parameters.json design/parameters.json: acceptance.go_blade_limit and acceptance.nogo_blade_limit are ambiguous and incomplete: they provide only 0.31 and 0.36 mm, without lower bounds or a clear meaning, and therefore disagree with the basis acceptance ranges. Evidence: The basis Acceptance criteria 1–2 imply GO range [0.29, 0.31] mm and NO-GO range [0.34, 0.36] mm, whereas the JSON supplies only go_blade_limit=0.31 and nogo_blade_limit=0.36. If those JSON values are used as actual limits, they define a 0.31–0.36 mm band, not 0.30–0.35 mm. Suggested: Replace these scalars with explicit lower and upper acceptance ranges for each blade, plus recorded-actual fields if that is the intended method. Make them consistent with the corrected fixed-band acceptance scheme.

3. (major), design-basis.md design-basis.md: The wear acceptance check requires detecting a 0.008 mm thickness movement with the stated micrometer whose least count is 0.01 mm, so the stated check cannot reliably detect the replacement trigger. Evidence: The Metrology section states a least count of 0.01 mm. Acceptance criterion 5 and parameters.duty.wear_replacement_trigger_mm use 0.008 mm, which is below that resolution; quantized readings can therefore show no movement for an actual change at the trigger. Suggested: Specify a 0.001 mm-resolution instrument for acceptance and wear checks, as the basis already notes for vernier micrometers, or set and justify a replacement trigger at or above the instrument resolution. Align design/parameters.json.

4. (major), design-basis.md design-basis.md: No permanent GO/NO-GO identification is specified for the blades or handle ends. The blades differ by only 0.05 mm, and the stated use is without instruments, so the user cannot reliably select the correct blade contrary to the no-interpretation requirement. Evidence: The Structure section specifies only that the blades are fixed in the handle. Acceptance criteria 1–6 contain no identification check, and design/parameters.json contains no blade-identification parameter; the 0.30/0.35 mm difference is not distinguishable without measurement. Suggested: Add permanent GO/NO-GO marking or asymmetric handle-end identification to the configuration, include it in the acceptance criteria, and align the controlled parameters and subsequent handle geometry.

Not checked in this review: sources, standards clauses and prices: this review had no web access; calculations: re-done by hand from the files, not run.

## Required before release

1. A stage review of each drafted stage by a run that is not the drafting run (queued by the pipeline when the stage returns).
2. Deterministic checks pass on the exact revision being released.
3. Independent review of the whole pack by a reviewer that is not the generating run.
4. The maintainer accepts or rejects that review and grants package maturity.
