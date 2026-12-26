# Review record

**Status: the calculations stage (draft job 2605) was reviewed by AC's worker (pack review 17: revise); the basis stage is being redrafted on its findings (second rejection: the root cause and another approach).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis, as returned by draft job 2370

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | revise: five findings |

This draft was not published when it returned: its section headings are numbered ("## 3. Requirements") and the pack checker reads them by name, so the export refused it.

Findings that must be settled:

1. **Headings** as the template has them, without numbers.
2. **The vise is described the wrong way round and its holes cannot take the rod.** A Moxon vise has a rear jaw fixed to the bench, two screws held in it, and a front jaw pressed onto the work by a nut or handle on each screw. The draft has a "fixed jaw screw at the front" and a "clamp screw at the rear", rods pressed into the front jaw, 13 mm clearance holes for a 19 mm rod, and "rails/body" boards with no stated job.
3. **The jaw is shorter than the screw spacing**: jaws 300 long, rods 457 apart, work up to 300 wide between them.
4. **Inch-size rod, lag screws, Douglas fir and dollar prices** where the other packs use metric stock sold in Europe.
5. **The clamp-force test cannot be done as written**: a luggage scale reads to about 0.5 kN and cannot be put in line with a clamp force; and 2.4 kN from one screw is given as "1.5 to 2.5 kN total" from two.

What holds and should be kept: the scope; the torque-to-force arithmetic (9 N m / (0.20 x 0.019 m) = 2.4 kN) with its factor marked as an assumption; the rule that the vise is fixed to the bench before any load, with its tests; the assumptions list and the limits of use.

Not checked in this review: design/parameters.json; the source quotations against the sources.

### Basis redraft, as returned by draft job 2441

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | approve to proceed to the model stage, with conditions; the basis text is corrected when the model and the calculations are accepted |

Settled since the first review: the headings are the template's; the vise is described as it is (a rear jaw fixed to the bench with the two screws held in it, a front jaw pressed on by a nut on each screw, holes larger than the screw); one set of dimensions (screws 360 apart, 340 clear, jaws 500 long, opening 100); M20 rod, ISO nuts and washers, C24 or European hardwood; a holding test in place of the luggage scale.

Errors in the basis as it stands, each a condition on a later stage:

1. **The holding test load is five times too small.** "49 N per kilogram" makes 10 kg stand for 490 N; 10 kg is 98 N. The 450 N the vise must resist is about 46 kg. For the calculations stage.
2. **The washer bearing check is wrong three ways.** It puts the force of both screws (4500 N) on one washer, takes the washer's bearing area as 763 mm2 where it is 729, and compares with 12 N/mm2 where C24 compression across the grain is 2.5 N/mm2 (EN 338; the calculation library's value). Done properly, 2250 N on 729 mm2 is 3.1 N/mm2: more than C24 allows, so softwood jaws need a larger washer. For the calculations stage.
3. **Where the vise sits is contradictory.** The coordinates put the jaws above the bench top; the fixing puts the rear carrier against the bench's front edge. For the model stage.
4. **The parts are not one list**: a rear carrier 50 thick and 60 thick; a front carrier and a separate "front jaw". For the model stage.
5. **The screw is 530 long by an unexplained 245 mm margin**, to be made from two rods and a coupler; and the 200 mm overhang limit is reached by the jaws alone at maximum opening, before nuts and screw ends. For the model stage.
6. EN 338 is cited as [S1], which is another source.

The arithmetic in the basis prose is where the errors are: the checks belong in the calculations stage, done with the calculation library.

Not checked in this review: design/parameters.json, sources/sources.md and ATTRIBUTION.md; the source quotations against the sources.

### Model, as returned by draft job 2453

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design/model.json and the files the model tool derives from it |
| Date | 2026-12-25 |
| Recommendation (approve, revise, reject) | approve to proceed to calculations; the overhang limit is restated by this review |

The model settles the four conditions set on it. The vise hangs on the bench's front edge with the jaw tops level with the bench top. The carriers are the jaws; there are no separate jaw faces. Each screw is 250 mm, worked from the stack (50 + 100 + 50 + 3 + 16 + 30), in place of the basis's 530 mm and its coupler. Twelve checks pass.

**Check C10 fails as it should**: the screws are held in the rear jaw, so their tips stand 249 mm past the bench edge at every opening, against the basis's 200 mm limit. The opening and the jaw thickness are fixed by the duty, so the limit changes: **nothing projects more than 250 mm past the bench's front edge, hardware included.** The calculations check the bench against tipping at that limit.

Carried to the calculations: the holding test mass (450 N is about 46 kg, not 10 kg); the washer bearing on C24 across the grain; the clamp force a user can apply with the chosen handle, from published nut factors and hand torques, where the basis takes only the force the work needs; the jaws in bending for a narrow workpiece; the two coach screws into the bench rail.

design-basis.md still contradicts the model where the model's gaps say so (the placement datum, the 60 mm carrier, the separate front jaw, the 530 mm screw, the 200 mm limit, the costed jaw faces). It is corrected when the calculations are accepted.

Not checked in this review: the standard washer and nut sizes the model carries; the bench reference dimensions against AC-BP-WB.

### Calculations stage, as returned by draft job 2605: pack review 17

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 2635): a run of AC's worker that is not the drafting run, on the same model; queued by the pipeline |
| Scope | the calculations stage's files, read against the stages drafted before it |
| Date | 2026-12-26 |
| Recommendation (approve, revise, reject) | revise |

The calculations stage is verified sound, reproducible and honest about its own failures (WASHER-B fail-by-design, coach-screw withdrawal governing at 13.5 N m, holding load corrected to 45.9 kg). Revise the basis stage against the model and calculations: correct the holding-test load and conversion, restate the screw length as 249 mm and drop the coupler scheme, settle the scope of the 200 mm overhang limit (C10 fails on the basis's own dimensions), fix the bearing-check arithmetic and C24 limit, add a >=48 mm bearing plate to the parts list or restrict the jaws to beech, and reconcile parameters.json (then re-run calc.py to rebind the hash).

1. (blocker), design-basis.md Acceptance criteria test 4 (slip/holding test) and test 6; 'the next standard weight above it is 10 kg (49 N per kilogram, so 450 / 49 = 9.2 kg)': The holding-test load is worked as 10 kg from a wrong 49 N/kg conversion; correct gravity is 9.81 N/kg, giving 450/9.81 = 45.9 kg. The pack's own calculations stage contradicts the basis: results.json HOLD-KG = 45.9 kg with the note 'Holding test is 46 kg, not 10 kg (condition 3)'. A builder following the basis would hang 10 kg and pass a test that should demand ~46 kg, invalidating the slip arithmetic the whole holding claim rests on. Suggested: Restate tests 4 and 6 with the correct conversion (450 N = 45.9 kg; use a ~46 kg hanging load or equivalent) and delete the 49 N/kg figure; keep calc.py's HOLD-KG as the governing value.

2. (blocker), design-basis.md Size and variants: 'screw length 530 mm each'; assumption A8 (two 400 mm rods joined by an ISO coupler); carried into design/parameters.json screw_len: The basis makes each screw 530 mm from a 285 mm stack plus an unexplained 245 mm margin and a coupler-joined two-rod scheme. The model works the length from the actual stack: 50 + 100 + 50 + 3 + 16 + 30 = 249 mm (nearest stock cut 250 mm), and parts.csv P06 specifies 'M20 x 249 (cut from 250 mm stock)'. model.json finding C3 and results.json SCREW-L (249 <= 250) both supersede the basis, yet parameters.json still carries 530. Two drafted stages give two different screw lengths for the same part. Suggested: Restate screw length as 249 mm in design-basis.md, drop the coupler scheme and the 245 mm margin, and update parameters.json screw_length to 249; re-run calc.py afterwards.

3. (major), design-basis.md Requirements / Bench fixing: 'protruding at most 200 mm beyond the bench front edge'; test 6 at the 200 mm limit; parameters.json overhang_limit = 200: The 200 mm overhang limit is breached by the basis's own dimensions: model.json check C10 (hardware included) FAILS with the screw tip at 249 mm, while C9 (timber only) passes at exactly 200. The model states the failure as 'stated, not loosened' and its gaps say the LIMIT must change, but the basis, parameters.json and test 6 still read 200 mm hardware-inclusive while calc.py evaluates TIP-M at a hardcoded 250 mm. Three drafted stages give three different answers to the same question. Suggested: Settle the scope of the 200 mm limit (restate it as timber-only, or raise it to cover hardware at >=250 mm) and apply the same wording in design-basis.md, parameters.json, model.json C9/C10 and test 6; make calc.py read the settled limit from parameters instead of hardcoding 250.

4. (blocker), design/parts.csv P05 'Washer M20 ISO 7089' (37 x 3 mm) and P01/P02 material column 'European beech or C24 softwood': WASHER-B fails by design: 3.09 N/mm2 bearing stress on C24 vs limit 1.54 N/mm2 (fc,90,d; EN 338 C24 fc,90,k 2.5, EN 1995-1-1 6.1.5); results.json requires a >=48 mm OD bearing plate on C24 (PLATE-C24 = 48). On beech the standard washer suffices (PLATE-HW 36.9 <= 37). But parts.csv offers C24 as an equally valid jaw material while listing no plate part anywhere, so a builder choosing C24 and following the parts list would build exactly the configuration the calculations reject. Suggested: Add a bearing-plate part (>=48 mm OD, compatible with the C24 option) to parts.csv and the basis BOM, or restrict P01/P02 material to beech where the 37 mm washer passes; mirror the decision in model.json and results.md.

5. (major), design-basis.md Bearing check: '4500 N / (pi/4 x (37^2 - 21^2) mm^2) = 4500 / 763 = 5.9 N/mm^2 < 12 N/mm^2 softwood compression perpendicular to grain (C24...)': Two compounding errors: the annular area is wrong (pi/4 x (37^2 - 21^2) = 728.8 mm^2, not 763 mm^2) and the 12 N/mm2 perpendicular limit contradicts EN 338:2016 C24 fc,90,k = 2.5 N/mm2 (design value 1.54 N/mm2 per the pack's own calculations). results.md flags both errors. The basis passes a check that, done correctly with the standard washer, fails. Suggested: Correct the bearing arithmetic to the calculations-stage values (area ~729 mm^2, limit 1.54 N/mm2 on C24) and cite the EN 338 C24 characteristic values with their source.

6. (major), design/parameters.json screw_length = 530, overhang_limit = 200, bearing_stress_design = 5.9 (source field cites the basis arithmetic): parameters.json carries the superseded basis values that the model and calculations stages explicitly replace (249 mm screw, evaluated overhang 250 mm, bearing limit 1.54 N/mm2). results.json binds to parameters_sha b5ef0149f9f9, so the committed hash currently certifies a parameter set that no longer describes the design; any later stage reading parameters.json gets the wrong numbers, and any edit silently invalidates the hash unless calc.py is re-run. Suggested: Reconcile parameters.json with the model-worked values (or mark superseded entries explicitly), then re-run calc.py and re-commit results.json with the fresh parameters_sha.

7. (minor), engineering/calculations/calc.py overhang = 250.0 # restated limit, hardware included (condition 2); consumed by TIP-M: calc.py hardcodes the restated 250 mm overhang limit instead of reading parameters.json overhang_limit (200), so the calculations stage silently redefines the basis's limit. The re-run is reproducible only because the constant is baked in; if the limit is settled differently (see the overhang finding), calc.py will not follow. Suggested: Read the overhang limit from parameters.json once the scope question is settled, so the basis, model, parameters and calculations cannot drift apart again.

8. (minor), engineering/calculations/calc.py TIP-M: '28.0 * 9.81 * overhang' with comment 'vise+work weight (28 kg) at the 250 mm overhang': The 28 kg vise+work mass in the tipping check is an unsourced constant; design-basis.md states no vise mass. The assumption is conservative for tipping (a lighter vise reduces overturning), but an undeclared constant in a safety check is exactly what the pack's own honesty rules exclude. Suggested: State the 28 kg vise+work assumption in design-basis.md (or compute the vise mass from the BOM) and weigh the assembly at commissioning to confirm.

9. (note), design-basis.md model.json let notes: handle_nut_t, anchor_nut_t (ISO 4032 M20 16/30 mm), screw_model_len, screw_protrusion (30 mm), coach_offset (25 mm inset), bench: The model carries standard sizes and design decisions the basis does not state (nut heights, washer 3 mm, coach-screw inset, bench reference dimensions), honestly disclosed in let-notes with 'design-basis.md and parameters.json should carry these when revised'. This leaves the basis incomplete as a build instruction, but it is disclosed debt rather than an error. Suggested: Fold the let-carried values into design-basis.md and parameters.json during the basis revision so the pack stays self-contained for a builder.

Not checked in this review: EN 1995-1-1 clause text (6.1.5, 8.7.1, 8.7.2) cited by calc.py - clause bodies are image-only in the pack and could not be independently verified; ISO 898-1:2013 Table 3 values confirmed from a published extract (800/640 MPa d<=16, 830/660 d>16), but the official ISO text was not read; ISO 4032 nut heights, ISO 7089 washer dimensions and ISO 4017/4032 M20 sizes quoted as standard could not be independently confirmed (web search backends were unavailable this session); Beech fc,90 density-scaling assumption (fc,90,k for beech derived from density, per results.json notes) - no retrievable source found; the pack discloses it as an assumption; Physical acceptance tests 1-7 - no build or test evidence exists yet; expected at rev A with materials, costs, build and operation stages not drafted; AC-BP-WB workbench pack cross-reference (bench 1200x600x40, rail 145x45, >=50 kg mass) - the referenced companion pack was not available in this job; Practical feasibility of a ~46 kg hanging weight for test 4 once corrected - a build-time question, not checkable from the pack; Cost figures and supplier prices - costs stage not drafted; no quotes exist; Manifest-declared blockers (12) and limitations (23) taken at face value as the submitter's own disclosure; not each re-verified independently.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
