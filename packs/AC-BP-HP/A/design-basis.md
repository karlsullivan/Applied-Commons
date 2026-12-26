# Design basis: AC-BP-HP revision A (Afridev hand pump)

AC-BP-HP revision A — basis-stage draft, 2026-12-22. Draft; not a released pack.

## Scope

This pack covers the selection, installation, commissioning and maintenance of an Afridev handpump on a completed borehole (or, in the manual's dug-well provisions [1], a dug well), in the scope the design record gives: **galvanised steel parts made in a local workshop; plastic down-hole components and the PVC-U rising main bought from specialist makers; installation, operation and maintenance at village level.**

In scope:

- Site screening and siting rules, platform and drainage construction, disinfection at installation (Afridev Installation & Maintenance Manual, Rev 2-2007 [1]).
- Pump selection from the manual's option table (pump head, stand, rising-main arrangement, cylinder arrangement, pump-rod arrangement), with the depth- and pH-based selection rule stated below ("Design selected and why") ([1], [2]).
- Installation steps the manual gives, jointing preparation and commissioning acceptance checks ([1]).
- Preventive maintenance schedule, diagnosis and spare-parts approach ([1]).

Out of scope (left to suppliers or other documents):

- Borehole drilling, casing and development: a drilling contractor's scope [unverified]; this pack takes the completed borehole (casing, static and dynamic water level, yield) as survey data.
- Manufacture of the PVC-U down-hole components (cylinder, plunger, foot valve) and the PVC-U rising main: bought from specialist makers (design record); the manual's Injection Moulding Manual Rev 1-1999 governs their moulding and is not reproduced here [1].
- Water-quality laboratory analysis: the pack fixes the installation disinfection dose and gates rod selection on pH ([1], [2]); full water-quality compliance is a laboratory/public-health function.

Outstanding work in this pack (not done in this revision):

- **Fabrication of the head, handle and stand from the RWSN Afridev specification drawings.** The design record puts the galvanised-steel parts in local-workshop scope; the specification that governs their fabrication is the RWSN Afridev Handpump Specification, Revision 5-2007, which is an image-only PDF [1]. It must be read from the page images (rendered-page OCR or manual transcription) before cutting/welding instructions can be written; this revision does not reproduce the drawings and does not release a fabrication instruction.

## Design selected and why

The Afridev, the public-domain pump defined by RWSN specifications [2]. Selected because:

- It is fully corrosion resistant and designed for heavy-duty use serving communities of up to 300 persons, maximum recommended lift 45 m [2].
- All steel parts have a potential for local manufacturing, and companies that manufacture PVC-U pipe can produce the down-hole components; it has "excellent potential for community-based maintenance" and is reliable and easy to repair by a village caretaker [2] — which matches the design record's village-level installation and maintenance scope.
- Its configuration includes an open-top cylinder: the piston can be removed without dismantling the rising main, and the foot valve is retractable with a fishing tool [2]. That is what makes the maintenance model in this pack workable at village level.
- Decades in use, distributed throughout Africa in many tens of thousands, with named derivatives (Indus, Kabul, Pamir) [2].

The India Mark II is the comparison point and is not selected here: it serves the same ~300-person, 50 m duty but "is not corrosion resistant" [3]. The Afridev's corrosion-resistant rod options (stainless steel or FRP) and its public-domain specification are the reason this pack designs around the Afridev.

### Configuration selected (default)

The manual's option table (p6) offers five rows of options [1]. The default selection for this pack is the manual's own example composition (p6, "Possible composition of a selected Afridev Handpump") [1], with the rod choice gated on water pH:

| Row | Selected | Drawing No. | Reason from the sources |
|---|---|---|---|
| Pump head | A — short spout (30 cm) | B2003 | The manual's example composition picks head A (the printed table's drawing number for the long-spout option is not legible in the text extraction and was not needed for the selection). |
| Pump stand | B — bottom flange | B2055 | The manual's example composition picks stand B. |
| Rising main | A — PVC-U with bell ends | A2099 | The manual's example composition picks rising-main arrangement A. |
| Cylinder | A — brass plunger, plastic footvalve | A2070 | The manual's example composition picks cylinder A. |
| Pump rod | D — FRP, brass connectors | A5889 | The manual's example composition picks rod D; FRP weighs about one third of steel rods and is flexible, so it is easy to connect outside the borehole and lower as a completed assembly (§6.2.10). |

### Selection rule (depth and water pH)

- **Rod option C (SS hook & eye, drawing A2110) is excluded at every depth**: the option-table legend marks it "not any longer recommended" (p6 [1]).
- **Rod option A (MS threaded, drawing A2206) is excluded when water pH is below 6.5**: the legend marks it "not recommended when PH value is < 6.5" (p6 [1]; the "<" glyph and footnote markers were read from the rendered page image — the text extraction lost them). Option B (SS threaded, A2209) is the default alternative on acidic water; the rod choice is made after the pH measurement listed in Acceptance criteria.
- **Depth**: the working envelope is 10–45 m [2]. At depths of 30–45 m the pumprod assembly is heavy, so the manual advises the Resting tool B2415 and Connecting tool B2420 (threaded rods only, §8.2.1) and the commissioning discharge check is unchanged; no discharge figure is quoted by the sources beyond 30 m head (see Limits of use).
- Between 30 m and 45 m the geometry (riser length, rod count) changes with the measured setting depth per §5.1 [1]; the configuration above does not change with depth, only the counts.

## Demand and capacity check

The design population and consumption are the RWSN figures [2]: ~300 persons at 15–20 litres per capita per day, i.e. **4.5 to 6 m³/day** (derivation: 300 × 15 ÷ 1000 = 4.5; 300 × 20 ÷ 1000 = 6.0).

The quoted discharge is at 75 W input [2]: 1.4 m³/h at 10 m head, 1.1 at 15 m, 0.9 at 20 m, 0.7 at 30 m. The pumping hours this demand takes at each head (derivation in this pack, arithmetic only):

| Head | Discharge | Hours/day for 4.5 m³ | Hours/day for 6.0 m³ |
|---|---|---|---|
| 10 m | 1.4 m³/h | 3.2 | 4.3 |
| 15 m | 1.1 m³/h | 4.1 | 5.5 |
| 20 m | 0.9 m³/h | 5.0 | 6.7 |
| 30 m | 0.7 m³/h | 6.4 | 8.6 |

Within a stated **6 pumping hours per day** (a community assumption, not a source figure — to check) [unverified]: the pump serves the full ~300-person demand at 10 m (4.3 h), 15 m (5.5 h) and 20 m (6.7 h, marginally over); at **30 m it serves 0.7 × 6 = 4.2 m³/day, i.e. about 210 to 280 persons** at 15–20 lpcd (derivation from [2]: 4200 ÷ 20 = 210; 4200 ÷ 15 = 280). At 45 m (the top of the working envelope) **no discharge figure is quoted** — the RWSN table stops at 30 m [2] — so anything beyond 30 m head is not covered by the quoted figures and the served population must be re-derived from a measured discharge test (§7.1.4 [1]) before the pump is presented as serving 300 persons.

**Minimum borehole yield — acceptance criterion.** The manual's test-pumping procedure sets the test pump at 1000 litres per hour (maximum) to find the dynamic water level, and notes that on marginal holes the rate might be reduced to 800 litres/hour (§5.1.2). A borehole whose test pumping cannot hold 800–1000 L/h with a stable dynamic water level is not accepted for installation; the acceptance floor of 800 L/h rests on that §5.1.2 note, and the pump's own lift of up to 1.4 m³/h at 10 m head [2] is the demand side of the same check. The test-pump duration is blank in the printed manual (§5.1.2, "approximately ___ hours", seen blank on the rendered page), so the duration of the test pump is an operator decision recorded on the installation card.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | A borehole (or dug well) village handpump serving a community of up to ~300 persons (30-50 households) at 15-20 litres per capita per day, heavy-duty lever-action pumping [2]. |
| Required performance | Discharge at 75 W input: 1.4 m³/h at 10 m head, 1.1 at 15 m, 0.9 at 20 m, 0.7 at 30 m [2]. Commissioning discharge check: water discharge at approx. 40 strokes per minute above 16 litres [1] (§6.2.29). Demand check: 4.5–6 m³/day must be deliverable within the pumping hours stated in "Demand and capacity check" above, or the served population must be reduced. |
| Capacity and working envelope | Pumping lift 10-45 m; depths to be used 10-45 m; maximum stroke length 0.442 m (stroke volume 0.442 litres) [1] (§3); pump speed 40 strokes per minute [1] (§6.2.29). The 6 pumping hours/day figure used in the demand check is a community assumption to check [unverified]. |
| Operating environment | Outdoor village installation; water pH ≥ 6.5 for the default steel rod (option A excluded below pH 6.5, option B or D used instead) [1] (p6); the pump is fully corrosion resistant [2]. No temperature or wind rating is stated in the sources. |
| Duty cycle | Intermittent community pumping at 40 strokes per minute [1] (§6.2.29); the demand check above sizes the served population to the pumping hours available. No continuous-duty rating is stated in the sources. |
| Accuracy and tolerances | Cylinder setting depth per §5.1.3–5.1.5 [1] (see Installation); joint setting time 5 minutes after the joint is completed [1] (§5.4.5(a)); plunger/cylinder fit per the moulded components' specification (supplier scope). The manual's test-pump rate of 1000 L/h (800 L/h on marginal holes) is a survey procedure figure (§5.1.2 [1]), not a tolerance. |
| Available materials and components | Galvanised steel head, handle and stand: local workshop fabrication from the RWSN Rev 5-2007 specification drawings [1] (drawings not yet read — see Scope, outstanding work). PVC-U rising main (Ø63 [2]) and down-hole components (cylinder Ø50 with brass liner [2], plunger, foot valve): bought from specialist makers (design record); brass plunger and plastic footvalve cylinder = option A/A2070 [1]. Pump rods: FRP with brass connectors (option D/A5889, default) or stainless steel threaded (option B/A2209) [1] (p6). Rope for the pump: the manual's only printed rope reference is the 10 mm hole in the pump rod for the rope (§5.3.12 [1]); no rope diameter or material is printed anywhere in the manual, so the rope specification is an assumption to check (see Assumptions). |
| Manufacturing constraints | Steel parts: local workshop, welded and galvanised, to the Rev 5-2007 drawings [1] (outstanding work above). PVC-U parts: injection moulding per the manual's Injection Moulding Manual Rev 1-1999 [1], supplier scope. Solvent cement jointing of the rising main: joints left to set 5 minutes before the pump is lowered [1] (§5.4.5(a)); surplus solvent cement wiped off (§6.1.7 [1]). |
| Maintenance requirements | Preventive maintenance schedule and diagnosis per the manual's chapters 6 and 7 [1]: leakage check (5 strokes), discharge check (16 L at approx. 40 strokes/min, §6.2.29), bucket check (15 litres, §7.1), routine greasing and bolt checks per the manual. Village caretaker level [2]; pump mechanic for rectification (§1 [1]). |
| Safety requirements | The manual names no competent person for safety-critical steps; this pack names the **well-trained handpump installation crew** as the competent person for lowering the pumprod assembly and for the disinfection step, with rectification by the pump mechanic the manual names [1]. Working at the borehole mouth and over deep water: no source states a fall-prevention or PPE requirement; none is invented. Disinfection: chlorine dosing per WHO/SEARO TN1 [4] (see Installation). |
| Cost constraints | Not applicable: the design record gives no prices, and no source in this pack states prices; a cost model is a later stage. |
| Acceptance criteria | (1) Borehole test pumping holds 800–1000 L/h with a stable dynamic water level (§5.1.2 [1]) — see "Demand and capacity check". (2) Water pH measured at installation; pH < 6.5 excludes rod option A [1] (p6). (3) Cylinder set per §5.1.3–5.1.5 [1]. (4) Discharge test at commissioning above 16 litres at approx. 40 strokes/min [1] (§6.2.29). (5) Disinfection: chlorine contact time ≥ 30 min, residual chlorine < 0.5 mg/l in the delivered water [4]. (6) Joint set 5 minutes before lowering [1] (§5.4.5(a)). |

## Design parameters (units and sources)

The governing parameters with units and sources are in `design/parameters.json`. The headline figures: working envelope 10–45 m [2]; design population ~300 persons at 15–20 lpcd [2]; demand 4.5–6 m³/day (derivation); discharge at 75 W: 1.4/1.1/0.9/0.7 m³/h at 10/15/20/30 m [2]; stroke length 0.442 m, stroke volume 0.442 L [1] (§3); pump speed 40 strokes/min [1] (§6.2.29); test-pump rate 1000 L/h, 800 L/h marginal [1] (§5.1.2); joint set time 5 min [1] (§5.4.5(a)); commissioning discharge ≥ 16 L at 40 strokes/min [1] (§6.2.29); disinfection: 0.2% chlorine solution, 1 L per 100 L water, contact ≥ 30 min, residual < 0.5 mg/l [4].

## Assumptions

- **6 pumping hours per day** is a community assumption used in the demand check; not a source figure — to check [unverified].
- **Pump rope**: the manual prints only the 10 mm rod hole for the rope (§5.3.12 [1]); diameter, material and length are not printed anywhere in the manual, so the rope specification carried in the earlier draft ("§6.1.7 ___ mm, Nylon rope") was not found in the manual text and is withdrawn; the rope is an assumption to check against the site's lift and the caretaker's practice [unverified].
- **Test-pump duration** is blank in the printed manual (§5.1.2 [1]); the operator records the duration on the installation card.
- **Fabrication tolerances** for the steel parts come from the Rev 5-2007 drawings, which have not been read; no tolerance is invented here [1] (outstanding work).
- The **borehole** (casing, static/dynamic water level, yield) is survey data supplied to the installation crew; this pack does not design the borehole.

## Limits of use

- The quoted discharge figures stop at **30 m head** [2]; the working envelope runs to 45 m [2]. Between 30 and 45 m the pump is not covered by the quoted discharge figures; the served population must be re-derived from a measured discharge test (§7.1.4 [1]).
- The demand check assumes **15–20 lpcd** [2]; a higher per-capita consumption reduces the served population proportionally (derivation in "Demand and capacity check").
- Rod option A is excluded below **pH 6.5** [1] (p6); acidic sites must use option B or D.
- The steel fabrication instruction is **not released** in this revision (Rev 5-2007 drawings not yet read — Scope, outstanding work).
- Water-quality compliance beyond the installation disinfection dose and the pH gate is a laboratory function (Scope, out of scope).

## Installation (summary of the manual's rules this pack applies)

The full installation procedure is the manual's chapters 5–6 [1]; the rules this pack binds to:

- **Cylinder setting** (§5.1.3–5.1.5 [1]): the intake is set above the screen and above fissures; where the difference between the dynamic water level and the screen is large, the cylinder is set about 1 m above the screen; where the dry-season depth is critical, one additional riser and rod are fitted; in dug wells the cylinder is set 0.5 m above the well ground. (The earlier draft's two "section 5.2" placement sentences were not found in the manual text and are removed.)
- **Jointing** (§5.4.5(a) [1]): solvent-cement joints are left to set 5 minutes; surplus solvent cement is wiped off (§6.1.7 [1]).
- **Priming** (§6.2 [1]): six strokes per metre of lift is the manual's correction; for a 30 m lift this is 180 strokes (derivation: 6 × 30 = 180), applied at the height the manual states.
- **Lowering the pumprod** (§6.2.10 [1]): the FRP rod assembly (option D) is connected outside the borehole and lowered as a completed unit; at 30–45 m the Resting tool B2415 and Connecting tool B2420 are used (§8.2.1 [1]).
- **Disinfection** [4]: 0.2% chlorine solution, 1 litre per 100 litres of water, contact time ≥ 30 minutes, residual chlorine < 0.5 mg/l in the delivered water.

## Commissioning and maintenance (summary)

- **Commissioning discharge check** (§6.2.29 [1]): water discharge above 16 litres at approx. 40 strokes per minute. Time base (derivation in this pack): 40 strokes × 0.442 L stroke volume = 17.7 L/min, so a 16 L check at 40 strokes/min is consistent with the printed stroke volume; the 15 L/minute figure used in the maintenance check (§7.1 [1]) is the manual's own maintenance figure and is kept beside it, not merged.
- **Preventive maintenance** (chapters 6–7 [1]): leakage check over 5 strokes, discharge and bucket checks, greasing, bolt checks; village caretaker level [2], pump mechanic for rectification [1].

## Sources

[1] RWSN Afridev Handpump Installation & Maintenance Manual, Rev 2-2007 (local evidence copy; see sources/sources.md).
[2] RWSN Afridev technology page (see sources/sources.md).
[3] RWSN India Mark II technology page (see sources/sources.md).
[4] WHO/SEARO, Cleaning and disinfection of wells (TN1) (see sources/sources.md).
