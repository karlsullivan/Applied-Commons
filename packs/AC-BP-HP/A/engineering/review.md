# Review record

**Status: blocked: the model stage (draft job 3322) was reviewed by Mistral (pack review 45: revise); 1 new finding in files the correction did not touch waits for the final review; the model stage has had 4 substantive rejections (a correction, a root-cause revision and a reassessment did not settle them), so it takes no development place; diagnosis: its reviews kept finding fault in design/model.json (4 reviews), design/parameters.json (2 reviews); its newest draft says: design/model.json let rod_arm (350 mm): the pivot offset the geometry needs is not in the accepted design/parameters.json; it is carried as a model 'let' with a note. The basis/parameters should name it (or the fulcrum offset rule) so the drawing and CAD stay driven from parameters.json..** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

### Model, as returned by draft job 2607

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design/model.json and the model report the tool derives from it |
| Date | 2026-12-26 |
| Recommendation (approve, revise, reject) | revise: the pump above ground is not drawn as the pump is; a redraft is queued (job 2629) |

The nine checks pass and the tool found nothing. Six of the nine compare a number with itself or with a constant, and the tool compares boxes only, where most of these parts are cylinders.

1. **The handle is drawn as a vertical stack on the borehole axis**: fulcrum housing, an arm, the extension pipe and the T-bar one above the other, to about 1.5 m above the platform. The handle is a lever on a fulcrum pin in the pump head. Its two ends of stroke are set equal to the assumed reach limit, so the reach check cannot fail.
2. **Every named point is on the borehole axis.** The spout is drawn centred across the axis and its outlet is the top of the pipe at the centre. The platform's high edge and its drain are one place at two heights, so no fall is drawn.
3. **Parts share space.** A casing 200 mm in diameter stands 380 mm above the platform inside a stand column of 177 mm bore. The rising main starts at the platform surface, not where the stand carries it.
4. **Counts are typed in, not worked.** Six pipes and six rods are literals beside a placeholder depth of 20 m, and the cylinder is drawn as long as a pipe.

What holds: the installation is what is modelled; the steel parts carry their RWSN drawing numbers; the string below ground is in 3 m pipes; placeholders are marked and listed in the gaps.

Raised by the model against the basis, and right: design/parameters.json holds ranges as text where the model needs numbers, and gives no default setting depth; the stand the basis selects (B2055) has no height in the record; there are no platform dimensions. Found in this review: stroke length (0.442 m) and stroke volume (0.442 litres) carry the same number in design/parameters.json, and one is probably a copying error.

Not checked in this review: the sizes quoted from the specification, against the specification; how the published pump arranges the handle and the spout, beyond what is generally known of it. The redraft is asked to take that arrangement from the manual's figures and the specification's drawings.

### Model stage, as returned by draft job 2607: pack review 20

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 2681): a run of AC's worker that is not the drafting run, on the same model; queued by the pipeline |
| Scope | the model stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

Revise. Before the calculations stage builds on the model: (1) correct stroke_length from 0.442 m to the 0.225 m maximum stroke in the pack's cited source, keeping stroke_volume 0.442 L consistent with a 50 mm bore; (2) redraw the cylinder as 50 mm with brass liner and the rising main as 63 mm PVC-U per design-basis.md and the cited source; (3) rebuild the handle as a lever on a fulcrum pin and place handle_end_top / handle_end_bottom at the real handle end; (4) connect the rising main to the pump-head flange (currently a 710 mm gap with no pump-head body part) and remove the casing-riser / stand-column and base-plate collisions; (5) place the cylinder at setting_depth and rewrite check C3 to test that relation; (6) move the spout outlet point to the physical outlet clear of the borehole and separate the spout from the fulcrum; (7) rewrite checks C2, C4, C7, C8 and C9 so each can actually fail and matches its stated description.

1. (blocker), design/parameters.json stroke_length / stroke_volume (attributed to manual section 3, source [1]): stroke_length = 0.442 m contradicts the pack's own cited source (RWSN: Afridev maximum stroke 225 mm) and is internally inconsistent with stroke_volume = 0.442 L in the same file: a 50 mm bore at 225 mm stroke gives 0.442 L, but at 442 mm stroke it gives 0.868 L. Both fields carry the identical number 0.442, indicating 0.442 L was mis-transcribed as metres. Suggested: Set stroke_length to 0.225 m per the cited RWSN source (or re-derive from the manual with units stated explicitly) and keep stroke_volume = 0.442 L consistent with a 50 mm bore; state the units and source for each field.

2. (blocker), design/model.json cylinder and rising-main parts: The model draws the cylinder at 115 mm diameter with no liner and the rising main at 50 mm. design-basis.md and the cited source specify a 50 mm PVC-U cylinder with brass liner and a 63 mm PVC-U rising main. As drawn the model does not realise the Afridev the basis specifies, and no drawn diameter reproduces stroke_volume 0.442 L (115 mm over a 0.442 m stroke is 4.59 L). Suggested: Redraw the cylinder as 50 mm with a brass liner and the rising main as 63 mm PVC-U to match design-basis.md and the cited source, or restate the basis if a different pump is genuinely intended.

3. (blocker), design/model.json handle parts; named points handle_end_top / handle_end_bottom; check C7: The handle is drawn as a vertical stack on the borehole axis (fulcrum z716-825.5, pivot arm z716-916 inside the fulcrum, extension pipe z916-1531, T-bar at about z1547). An Afridev handle is a lever pivoting on a fulcrum pin, not a vertical stack. The named points handle_end_top = 2000 and handle_end_bottom = 1558 do not correspond to the drawn handle (top about 1547), and check C7 is tautological because handle_end_top is defined as handle_reach_max. Suggested: Model the handle as a lever on a fulcrum pin with realistic pivot geometry, and place handle_end_top / handle_end_bottom at the actual handle end; rewrite C7 to test lever travel against the rod stroke rather than restating a definition.

4. (blocker), design/model.json casing riser, stand column and base plate, rising main, pump-head flange: The 200 mm casing riser (z -120..380) collides with the 177 mm stand column bore and pierces the stand base plate; riser_1 (top z = 0) overlaps the casing-riser band; and nothing connects the rising main top (z = 0) to the pump-head flange (z 710..716, bore 78) - a 710 mm gap - with no pump-head body part although the frame says the model includes it. The box-only checker cannot see cylinder-cylinder overlaps. Suggested: Route the rising main through the stand to the pump head, add the pump-head body, and remove the casing-riser / stand-column and base-plate collisions; extend the checker to detect solid-solid overlaps, not just bounding-box overlaps.

5. (major), design/model.json setting_depth vs cylinder placement; check C3: setting_depth = 20000 but the cylinder is drawn at z -21000..-18000, so the cylinder top sits 2 m above the stated setting depth. Check C3 tests riser_reach + cylinder_length >= setting_depth (21000 >= 20000), which tests the cylinder bottom reach rather than the cylinder position against the setting depth, so it passes while the geometry contradicts the parameter. Suggested: Place the cylinder so its position matches setting_depth, and rewrite C3 to test the cylinder position (not the bottom reach) against setting_depth.

6. (major), design/model.json spout outlet named point; check C6: The spout outlet named point is at (0, 0, 869.7) - the pipe centre over the borehole - while the spout spans y -290..+290, so the physical outlet is at y = +/-290. As drawn, water discharges over the open borehole, a contamination path; the spout bottom (821.3) also interpenetrates the fulcrum top (825.5). Check C6 tests height only. Suggested: Move the outlet point to the physical outlet, orient the spout away from the borehole, and separate the spout from the fulcrum; extend C6 to test the outlet position, not just its height.

7. (major), tools/model.py checks C1-C9 (outcomes reported in design/model-report.md): Several deterministic checks cannot fail or prove nothing: C7 is tautological (handle_end_top is defined as handle_reach_max); C9's expression (platform_half - drain_width/2 - stand_base_diameter/2 >= 0) subtracts the drain width, not matching its stated stand-base-margin description; C1 (1800 >= 1500), C5 (20000 <= 30000) and C8 (20 > 0) compare placeholders against unsourced constants; C2 compares stand_seat with stand_height built from the same stack; C4 compares two typed literals; C3 tests the wrong relation. Suggested: Rewrite each check to test a real design requirement against a sourced bound, so that a wrong geometry fails it; remove or re-scope the checks that restate definitions.

8. (minor), design/parameters.json manual section 3 (source [1]): The cited Afridev installation & maintenance manual is image-only in this pack, so the section 3 figure attributed to it (stroke 0.442 / 0.442 L) cannot be re-verified against the manual text; the basis has already retracted the bogus section 5.2 sentences and the rope citation. Suggested: Attach a text or OCR extract of the manual page carrying the stroke figure, or cite the RWSN specification page (source [2]) for the stroke value.

9. (minor), design-basis.md duty / yield claim: The basis duty figure is not reconciled with the head-dependent discharge of the cited source: RWSN gives 1.4 / 1.1 / 0.9 / 0.7 cubic metres per hour at 10 / 15 / 20 / 30 m head at 75 W, while the design demand is 4.5-6.0 cubic metres per day (300 persons at 15-20 lpcd, source [2]). Meeting 6.0 cubic metres per day at 30 m head needs about 8.6 hours per day of pumping. Suggested: State the design lift/head in the basis and reconcile the duty figure against the head-dependent discharge table from the cited source.

10. (minor), design/model.json casing_riser note vs placement: The casing_riser note says '500 mm above the platform' but the part is placed at z = platform_bottom (-120), so it stands only 380 mm above the platform top. Suggested: Correct the note or move the part so the stated height and the placement agree.

11. (minor), design/parts.csv row P08: P08 material is given as 'PVC-U / steel borehole casing' - one part listed with two different materials, which the materials stage cannot resolve. Suggested: Split P08 into the PVC-U riser and the steel borehole casing as separate rows, or specify which material the part actually is.

12. (minor), design/model.json platform fall and drain: The platform 'fall' is not drawn: the platform is a flat slab (platform_high_edge and platform_drain share the same x,y at two heights) and the drain is a groove in a flat slab with no gradient, so surface water has no defined path away from the pump. Suggested: Draw the platform fall and the drain gradient so the drainage intent is geometric, not just noted.

13. (note), ATTRIBUTION.md stage labels: ATTRIBUTION.md and sources/sources.md still describe the pack as a 'basis-stage draft' although the model stage has landed. Suggested: Update the stage labels to reflect the model stage.

14. (note), manifest.json status.blockers list: The manifest blockers list carries a duplicated materials/costs entry. Suggested: De-duplicate the manifest blockers entry.

Not checked in this review: design/cad/model.scad and design/cad/model.stl - listed in the manifest but not shipped in this review input; the CAD geometry could not be independently re-built; drawings SVGs - not shipped in this review input; tools/model.py - the deterministic checker is not shipped; its checks could not be re-run, only the outcomes reported in design/model-report.md read; CHANGELOG.md, LICENSE.md and evidence/README.md - not shipped in this review input; Afridev installation & maintenance manual section 3 (source [1]) - image-only in the pack; the stroke figure attributed to it could not be re-verified against the manual text; ISO fastener designations and standards clauses (ISO 559 / E 235 / ST 320, WHO TN1) - these govern the not-yet-drafted materials and build stages; not verified in this review.

### Model stage, as returned by draft job 2725: pack review 23

| Field | Value |
|---|---|
| Reviewer identity and type | Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web access): a different model from the drafting run, in the daily review window (pack-review job 2930); queued by the pipeline |
| Scope | the model stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Mistral 5 Nano: verdict revise, 7 findings (2 critical, 5 major, 0 minor). Must change: The drawn handle rotation is inconsistent with the named handle-stroke points. In the stated right-handed frame, rotation about +y moves a +x lever end downward as z = pivot_z - handle_arm*sin(theta), whereas handle_end_top and handle_end_bottom are constructed with the opposite sign. At theta_rest about 9.61 degrees, the drawn lever free end is approximately z = 570-620 mm, not between the named… The handle has no physical pump-rod drive or proper pivot bearing. rod_arm=1000 is used only in lever_ratio; there is no rod-side arm, pump-rod part or rod-connection point. The handle root is embedded in the solid pump-head box rather than mounted on a pin bore or clevis, and joints lists handle_lever-pump_head instead of handle_lever-fulcrum_pin. The spout is centred on y=0 and passes through the pump head, leaving a pipe projection at both ends while only the +y end is treated as the outlet.

1. (blocker), design/model.json design/model.json: The drawn handle rotation is inconsistent with the named handle-stroke points. In the stated right-handed frame, rotation about +y moves a +x lever end downward as z = pivot_z - handle_arm*sin(theta), whereas handle_end_top and handle_end_bottom are constructed with the opposite sign. At theta_rest about 9.61 degrees, the drawn lever free end is approximately z = 570-620 mm, not between the named bottom and top positions of 750 and 1280.4 mm. Evidence: handle_lever uses rotate deg=handle_theta_rest about [0,0,820]; the points use x=1200*cos(theta) with z=handle_end_*_z. design/model-report.md gives an overall maximum z of only 874.2 mm, from the spout, so no drawn part reaches the named handle_end_top z=1280.4 mm. Suggested: Use one rotation convention consistently: reverse the lever rotation or the point formulas, then recompute the angles, named points and swept envelope from the actual lever. C7 must measure that geometry rather than the independently constructed points.

2. (blocker), design/model.json design/model.json: The handle has no physical pump-rod drive or proper pivot bearing. rod_arm=1000 is used only in lever_ratio; there is no rod-side arm, pump-rod part or rod-connection point. The handle root is embedded in the solid pump-head box rather than mounted on a pin bore or clevis, and joints lists handle_lever-pump_head instead of handle_lever-fulcrum_pin. Evidence: The parts array contains handle_lever but no pump rod or rod connection. pump_head is the solid box x=[-80,80], y=[-60,60], z=[716,866], containing the lever root around x=0..80 and the pin centre [0,0,820]. rod_arm appears only in lever_ratio=handle_arm/rod_arm, and C4 merely equates rod_count and riser_count. Suggested: Model the rod-side arm and rod connection on the borehole axis, or relocate the pivot and rod as the governing drawing requires. Add the head clevis/pin bore and handle eye, list the handle-to-fulcrum-pin joint, and derive rod stroke from that connection.

3. (major), design/model.json design/model.json: The spout is centred on y=0 and passes through the pump head, leaving a pipe projection at both ends while only the +y end is treated as the outlet. Evidence: The spout has axis y, length 580 and at=[60,-290,850], so it spans y=-290..290. pump_head spans y=-60..60, leaving 230 mm projecting beyond each face; points.spout_outlet is [60,290,850]. Suggested: Place the spout from the actual head port outward in +y, or model the real port and single outlet, and place spout_outlet at that physical end. Ensure the unused end does not project behind the head.

4. (major), design/model.json design/model.json: The claimed borehole and stand routing is not represented geometrically: solid platform, stand and flange parts occupy the same space as the 63 mm rising main. Notes about holes do not remove the overlaps, and the checker skips cylindrical parts. Evidence: platform is a solid box covering x,y=-900..900 and z=-120..0, while riser_1 is a solid 63 mm cylinder running from z=-3000 to 0 through its centre. riser_head runs from z=0 to 716 through the solid stand_column cylinder at z=10..700 and the solid top-plate/flange boxes at z=700..716. The flange bore diameter 78 appears only in stock text. joints contains only platform-drain and handle_lever-pump_head. Suggested: Add explicit void or cut geometry through the platform and bored stand base, column, top plate and flange, using hollow or cut shapes where supported, and list the intended contacts. Otherwise withdraw the claim that the collisions have been removed geometrically.

5. (major), design/model.json design/model.json: The platform has no fall and the drain is a concrete box embedded in the solid slab, not an open drainage channel. The named drain point is not on the rotated drain, and C8 tests only the platform_fall constant. Evidence: platform is an unrotated box with its top at z=0. drain is concrete, initially at z=-40..-20 inside platform z=-120..0. After the 1.273-degree rotation, its top at x=900 is about z=-40, but points.platform_drain=[900,0,-20]. C8 is simply '=platform_fall > 0'. Suggested: Model the sloped platform surface and an open drain void or channel, place platform_drain on the actual low edge, and check high and low z coordinates from the parts. Correct the note saying rotation about x; the part actually rotates about y.

6. (major), design/model.json design/model.json: C3 and C7 are self-referential and cannot detect the setting-depth or handle-travel errors they claim to check. Evidence: The cylinder is placed at cylinder_bottom_z=cylinder_top_z-cylinder_length, so zmax(cylinder)=cylinder_top_z by construction. handle_end_top_z=handle_end_bottom_z+handle_travel and the angles are asin values derived from those same z values, making C7's first clause true by construction; its reach clauses test only named-point z values. Suggested: Tie C3 to an independent numeric site setting-depth parameter. Rebuild C7 from the actual lever and rod-connection geometry and a defined reach envelope, not from points calculated using handle_travel.

7. (major), design/model.json design/model.json: The model labels drawing dimensions as sourced although the basis says the Rev 5-2007 drawings have not been read. The 580 mm spout is also not reconciled with the selected head A short spout of 30 cm. Evidence: design-basis.md Scope/Outstanding work states that the Rev 5-2007 drawings have not been read, and Configuration selected specifies head A as 'short spout (30 cm)'. model.json notes.spout instead says 'Sourced spout diameter 48.4 and length 580 (drawing C2010)'; notes.stand_column likewise calls C2051 sourced. Suggested: Until the governing drawings are transcribed into the basis, mark these dimensions as placeholders and remove the sourced claims; reconcile the spout with selected head A. If the drawing is transcribed, update the basis and model together.

Not checked in this review: sources, standards clauses and prices: this review had no web access; calculations: re-done by hand from the files, not run.

### Model stage, as returned by draft job 3285: pack review 29

| Field | Value |
|---|---|
| Reviewer identity and type | Claude Opus 5.5 (claude-opus-5-5) in the maintainer's Claude Code session, 2026-12-28, at the maintainer's request: a different model from the drafting run; the same brief and files as the Mistral review; no web access (pack-review job 3301); queued by the pipeline |
| Scope | the model stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Claude Opus 5.5: verdict revise, 5 findings (1 critical, 3 major, 1 minor). Must change: rod_connection and the pump rod top are at the pivot (0, 0, pivot_z), on the borehole axis. A rod attached at the fulcrum has no stroke. stroke_length 0.442 m is wrong. A 50 mm bore has an area of 1963.5 mm2, so 0.442 L per stroke needs a 225 mm stroke. Check C13 compares litres with metres and is true by construction. The handle angle theta = asin(442/700) = 39.1 degrees should be asin(225/700) = 18.7 degrees. This repeats review 2681's finding. The cylinder is drawn inside the rising main (both start at riser_bot_z).

1. (blocker), design/model.json design/model.json: rod_connection and the pump rod top are at the pivot (0, 0, pivot_z), on the borehole axis. A rod attached at the fulcrum has no stroke. Evidence: model.json points rod_connection and pivot; parameters rod_arm 350. Suggested: Offset the pivot rod_arm (350 mm) from the borehole axis, with the pump rod hanging from the short arm over the borehole, and check the rod top travels the stroke.

2. (major), design-basis.md design-basis.md: stroke_length 0.442 m is wrong. A 50 mm bore has an area of 1963.5 mm2, so 0.442 L per stroke needs a 225 mm stroke. Check C13 compares litres with metres and is true by construction. The handle angle theta = asin(442/700) = 39.1 degrees should be asin(225/700) = 18.7 degrees. This repeats review 2681's finding. Evidence: design-basis.md stroke arithmetic; parameters stroke_length; model.json C13. Suggested: Correct design-basis.md and parameters.json, and make C13 check volume = area x stroke.

3. (major), design/model.json design/model.json: The cylinder is drawn inside the rising main (both start at riser_bot_z). Evidence: model.json parts cylinder and rising-main at riser_bot_z. Suggested: Place the cylinder below the rising main, joined to it.

4. (major), design/model.json design/model.json: Materials contradict the basis: pump rod galvanised steel 25 mm where the basis chooses FRP (option D); head and spout gunmetal casting where the basis says local galvanised steel; cylinder gunmetal where the basis says PVC with a brass liner. Evidence: model.json part materials against design-basis.md material choices. Suggested: Take materials from the basis.

5. (minor), design/model.json design/model.json: Checks C1, C2, C5, C9, C10, C11, C13, C14 and C15 are true by construction (compare a value with itself or with a constant); the drain parts are 60 mm long placeholders with 10 mm walls below the slab. Evidence: model.json checks and drain parts. Suggested: Rewrite the checks to measure placed geometry; size the drain from the basis.

Not checked in this review: sources, standards clauses and prices: this review had no web access; standard part sizes are quoted from the reviewer's knowledge and are to be confirmed against a supplier listing; calculations: re-done by hand from the files, not run.

### Model stage, as returned by draft job 3322: pack review 45

| Field | Value |
|---|---|
| Reviewer identity and type | Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web access): a different model from the drafting run, in the daily review window (pack-review job 3340); queued by the pipeline |
| Scope | the model stage's files, read against the stages drafted before it |
| Date | 2026-12-29 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Mistral 5 Nano: verdict revise, 7 findings (3 critical, 3 major, 1 minor). Must change: The earlier rod-drive blocker is not settled. The lever starts at the offset pivot and runs only in +x; there is no short arm, clevis or connecting link to rod_connection at the borehole axis. The pump rod is a static cylinder, and C9/C10 evaluate named points and algebraic identities rather than rod movement. The earlier stroke finding remains unsettled. The basis and parameters still pair stroke_length=0.442 m with stroke_volume=0.442 L while the selected cylinder is Ø50, and the model still uses 442 mm in theta. No effective liner bore or independent volume check reconciles the figures. The pump head, fulcrum cheeks and spout are disconnected from their declared supports. The declared cheek/top-plate and head/top-plate joints do not touch, and the spout does not touch the pump head, so the handle assembly floats away from the stand.

1. (blocker), design/model.json design/model.json: The earlier rod-drive blocker is not settled. The lever starts at the offset pivot and runs only in +x; there is no short arm, clevis or connecting link to rod_connection at the borehole axis. The pump rod is a static cylinder, and C9/C10 evaluate named points and algebraic identities rather than rod movement. Evidence: points.pivot=[350,0,1580] but points.rod_connection=[0,0,1580]. handle_lever is only 900 mm long from [350,0,1580] along x; no part connects x=0 to x=350. pump_rod remains at [0,0,-12000] with length 13580. C9 compares values defined from the same lets; C10 compares handle_top/handle_bot, not pump_rod. Suggested: Add a physically viable short-arm/linkage between the handle and pump rod with declared bearing joints. Define consistent rod-top positions at both stroke ends and rewrite C9/C10 to measure the rod or independently calculated rod-top travel.

2. (major), design/parameters.json design-basis.md; design/parameters.json; design/model.json: The earlier stroke finding remains unsettled. The basis and parameters still pair stroke_length=0.442 m with stroke_volume=0.442 L while the selected cylinder is Ø50, and the model still uses 442 mm in theta. No effective liner bore or independent volume check reconciles the figures. Evidence: design/parameters.json has stroke_length.value=0.442 m and stroke_volume.value=0.442 litres; design-basis.md repeats both; design/model.json sets stroke_mm='=stroke_length * 1000' and theta='=asin(stroke_mm / (2 * rod_arm))'. Suggested: Resolve the stroke and effective bore together in the basis, parameters and model. For a 50 mm effective bore, 0.442 L requires approximately 0.225 m stroke; if 442 mm is correct, state the required effective bore of approximately 35.68 mm. Add a volume=area×stroke check and regenerate theta.

3. (blocker), design/model.json design/model.json: The pump head, fulcrum cheeks and spout are disconnected from their declared supports. The declared cheek/top-plate and head/top-plate joints do not touch, and the spout does not touch the pump head, so the handle assembly floats away from the stand. Evidence: stand_top_plate spans x=-100..100; pump_head spans x=290..410, leaving a 190 mm gap; cheeks span x=320..380, leaving a 220 mm gap from the plate. spout spans x=530..830 while pump_head ends at x=410, leaving a 120 mm gap. joints nevertheless lists cheek_l/stand_top_plate, cheek_r/stand_top_plate and pump_head/stand_top_plate. Suggested: Reposition the parts or add the missing support fabrication so the top plate, pump head, cheeks and spout bear continuously. Declare and verify the actual pin-cheek and head-spout joints.

4. (major), design/model.json design/model.json: The stand column does not bear on the sloped platform. The platform rotation lowers its top at the borehole below z=0, while stand_column starts at z=0. The frame description that the origin is on the platform top is therefore inconsistent with the placed slab. Evidence: platform_slab rotates 1 degree about [-900,0,0]. At the borehole x=0, its top is approximately -900*sin(1 degree)=-15.707 mm, whereas stand_column is at [0,0,0] and starts at z=0. Suggested: Make the platform datum and rotation consistent, or lower and seat the stand on the actual slab surface; update dependent heights and checks afterward.

5. (blocker), design/model.json design/model.json: The rising main and pump rod occupy the same space as the modelled solid stand column and pass through solid top-plate/platform material without bores or declared intended joints. Even if the CHS is intended to be hollow, no top-plate or platform opening is represented. Evidence: stand_column is a diameter-114 cylinder at x=y=0 over z=0..1500. riser (diameter 63) and pump_rod (diameter 25) are also at x=y=0 over z=-12000..1580. stand_top_plate occupies z=1500..1520 and platform_slab occupies the borehole area around z=-120..0. joints contains no riser/rod contact with the stand, plate or platform. Suggested: Model the required pipe/rod bores through the stand, top plate and platform, or reroute the parts. Declare only genuine bearing contacts and ensure the installation openings exist in the placed geometry.

6. (major), design/model.json design/model.json: The drain does not form an open channel through the platform edge. The floor and walls start inside the platform, overlap the slab, and extend far beyond it; platform_drain is underneath the solid slab. The passing drain checks do not detect this. Evidence: drain_floor starts at x=900-200=700 and is 1800 long, giving x=700..2500, while the nominal platform ends at x=900. Thus 200 mm of channel overlaps the platform and 1600 mm extends beyond its edge. drain_wall_l/r occupy z=-200..-120 and overlap the rotated slab underside over x=700..900. platform_drain=[800,0,-200] is below the slab. C14 uses the same let expression for the point and floor top; C15 does not use drain_w or drain_depth. Suggested: Move or orient the channel to the actual +x edge, or model a cut through the slab. Place platform_drain at the open outlet and rewrite C13-C15 to test the fall, opening and actual channel width/depth.

7. (minor), design/model.json design/model.json: Several checks are tautological or test the wrong quantity. C2, C4 and C11 derive both sides from the same let values; C5 checks riser length rather than setting depth; C13 does not actually test the platform slope and C15 does not test the stated channel width or depth. Evidence: C5 uses zmax('riser')-zmin('riser'), which is setting_mm+pivot_z=12000+1580=13580, not setting_mm=12000. C11 makes cylinder top and riser bottom equal riser_bot_z by construction. C15 only inspects the 40 mm floor/wall thickness against thresholds. Suggested: Rewrite the checks against independent requirement values and measured part geometry so they can fail. In particular, C5 must use the defined setting depth and C15 must use drain_w and drain_depth.

Not checked in this review: sources, standards clauses and prices: this review had no web access; calculations: re-done by hand from the files, not run.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
