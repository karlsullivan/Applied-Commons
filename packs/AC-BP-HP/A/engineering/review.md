# Review record

**Status: the basis was sent back on 2026-12-22; its redraft was reviewed on 2026-12-25 and passed to the model stage with conditions (job 2607).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis, as returned by draft job 2369

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md, design/parameters.json, sources/sources.md, ATTRIBUTION.md |
| Date | 2026-12-22 |
| Recommendation (approve, revise, reject) | revise: five findings to settle before the calculations stage |
| Checked against | The Afridev Installation and Maintenance Manual, Rev 2-2007, sections 4.9, 5.1, 5.3, 6.1, 6.2.26 to 6.2.29 and the weekly checks, read from a plain text extraction that loses some numerals; the arithmetic. Not checked: the RWSN web page figures, the siting distances, the platform quantities, the 15-litre figure of section 7.1.4. |

Findings that must be settled:

1. **Where the cylinder is set is missing.** The basis takes the water levels as survey data but never says how they fix the setting depth, so the number of pipes and rods cannot be worked out. The manual gives the rule in section 5.1 (not 5.2): the intake above the well screen or the water-bearing fissures, about 1 m above the screen where the depth allows; in a dug well the suction pipe at least 0.5 m above the bottom; one more pipe and rod where the dry-season level is critical. The two sentences sources.md quotes for cylinder placement were not found in the manual text, and the second ("the bottom of the cylinder should not be placed below the dynamic water level") says the opposite of what a pump cylinder needs.
2. **"Blank in the printed manual" is not established.** The basis, the parameters, the sources, the attribution and the manifest all say the manual prints the joint setting time and the rope diameter as blanks. The text extraction drops numerals elsewhere too (section 5.1.2: "continued for approximately … hours"), and the draft itself found the "<" of the pH note only on the rendered page. These are most likely figures the extraction lost. The section numbers also need checking: in the manual text 6.1.7 is about wiping off surplus solvent cement and the rope is described in 5.3.5 and 5.3.12.
3. **The pump is never checked against the demand it cites.** 300 people at 15 to 20 litres each is 4.5 to 6 m³ a day. At the quoted discharge that is 3.2 to 4.3 hours of steady pumping at 10 m and 6.4 to 8.6 hours at 30 m; the envelope runs to 45 m with no discharge figure beyond 30 m. There is no minimum borehole yield either, though the pump can lift 1.4 m³/h at 10 m and the manual's test pumping stops at 1.0 m³/h.
4. **Nothing is selected.** The basis lists the manual's option table and what is ruled out, but chooses no pump head, stand, rising main, cylinder or rod arrangement and gives no rule by depth and pH. A basis is where that choice is made.
5. **The scope points to a pack that does not exist.** The design record puts "galvanised steel parts made in a local workshop" in this design's scope; the basis moves their fabrication to "a separate fabrication pack". As drafted this is a selection, installation and maintenance pack for a pump bought complete, and it should say so, with fabrication from the RWSN specification drawings listed as outstanding work in this pack.

Smaller points: the commissioning discharge of "above 16 litres at about 40 strokes a minute" has no time base (40 strokes of 0.442 litres are 17.7 litres, so it is per minute); the two priming figures disagree (depth divided by stroke gives 133 strokes for 30 m, six strokes a metre gives 180) and the manual gives the second as the correction of the first; disinfection has a dose but no contact time, no chlorine strength and no second source, and the gap sources.md says the basis flags is not in the basis; the India Mark II statement cites [4], which the list says is not used, where [3] is meant; the test pumping rate sits under "Accuracy and tolerances"; "a qualified person" is required for installation without saying who that is at village level.

What holds and should be kept: every figure is traced to a section of its source; the arithmetic is right; nothing was invented where the text gave no figure; the pH condition on mild steel rods was read from the page and not guessed.

### Basis redraft, as returned by draft job 2419

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md, design/parameters.json |
| Date | 2026-12-25 |
| Recommendation (approve, revise, reject) | approve to proceed to the model stage, with conditions |

Settled since the first review: the cylinder setting rule is stated from manual sections 5.1.3 to 5.1.5 and the two quotations that were not in the manual are removed; the joint setting time is sourced to section 5.4.5 and the two blanks are confirmed on the page images; the pump is checked against the demand (300 people at 15 to 20 litres is 4.5 to 6 m3 a day; 210 to 280 people at 30 m within six hours of pumping) with a minimum borehole yield; a default configuration is selected by drawing number with a rule by depth and pH; fabrication of the steel parts is outstanding work in this pack and no longer a pack that does not exist.

Conditions on the later stages:

1. **The model is of the installation**: platform, drain, stand, head, spout and handle above ground, and the cylinder, rising main and rods at the selected depth below. The pump's inner parts are not modelled.
2. **The steel parts are made by the steel fabrication workshop system; this pack keeps their drawings.** The basis says the specification's drawings have not been read. The literature has since read part numbers, sizes, steels, welds and galvanising from them (findings 3157 to 3165), and the model takes its sizes from those.
3. **Discharge is stated per cylinder size and pumping rate.** The 0.7 m3/h at 30 m (RWSN, 75 W) and the 1.24 m3/h at 30 m (IFRC catalogue, 50 strokes a minute) are both in the record; the calculations say which applies to the selected cylinder.

Not checked in this review: the manual quotations and section numbers the redraft cites, against the manual; the page-image readings of the two blanks.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
