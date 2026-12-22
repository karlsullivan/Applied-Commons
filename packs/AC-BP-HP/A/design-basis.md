# Design basis: AC-BP-HP revision A (Afridev hand pump)

AC-BP-HP revision A — basis-stage draft, 2026-12-22. Draft; not a released pack.

## Scope

This pack covers the design, installation, commissioning and maintenance of an Afridev handpump on a borehole (or, in the manual's dug-well provisions, a dug well), in the scope the design record gives: **galvanised steel parts made in a local workshop; plastic down-hole components and the PVC-U rising main bought from specialist makers; installation, operation and maintenance at village level.**

In scope:

- Site screening and siting rules, platform and drainage construction, disinfection at installation (Afridev Installation & Maintenance Manual, Rev 2-2007 [1]).
- Pump selection from the manual's option table (pump head, stand, rising-main arrangement, cylinder arrangement, pump-rod arrangement) and the governing hydraulic and geometric parameters ([1], [2]).
- Installation steps the manual gives, jointing preparation and commissioning acceptance checks ([1]).
- Preventive maintenance schedule, diagnosis and spare-parts approach ([1]).

Out of scope (left to suppliers or other documents):

- Borehole drilling, casing and development: a drilling contractor's scope; this pack takes the completed borehole (casing, static and dynamic water level, yield) as survey data.
- Manufacture of the PVC-U down-hole components (cylinder, plunger, foot valve) and the PVC-U rising main: bought from specialist makers (design record); the manual's Injection Moulding Manual Rev 1-1999 governs their moulding and is not reproduced here.
- The galvanised-steel workshop fabrication of the head, handle and stand as a separate fabrication pack; this basis fixes the components, their galvanising and the manual's part drawings, and leaves cutting/welding instructions to that pack.
- Water-quality laboratory analysis: the pack fixes the installation disinfection dose and flags pH for rod selection ([1], [2]); full water-quality compliance is a laboratory/public-health function.

## Design selected and why

The Afridev, the public-domain pump defined by RWSN specifications [2]. Selected because:

- It is fully corrosion resistant and designed for heavy-duty use serving communities of up to 300 persons, maximum recommended lift 45 m [2].
- All steel parts have a potential for local manufacturing, and companies that manufacture PVC-U pipe can produce the down-hole components; it has "excellent potential for community-based maintenance" and is reliable and easy to repair by a village caretaker [2] — which matches the design record's village-level installation and maintenance scope.
- Its configuration includes an open-top cylinder: the piston can be removed without dismantling the rising main, and the foot valve is retractable with a fishing tool [2]. That is what makes the maintenance model in this pack workable at village level.
- Decades in use, distributed throughout Africa in many tens of thousands, with named derivatives (Indus, Kabul, Pamir) [2].

The India Mark II is the comparison point and is not selected here: it serves the same ~300-person, 50 m duty but "is not corrosion resistant" [4]. The Afridev's corrosion-resistant rod options (stainless steel or FRP) and its public-domain specification are the reason this pack designs around the Afridev.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | A borehole (or dug well) village handpump serving a community of up to ~300 persons (30-50 households) at 15-20 litres per capita per day, heavy-duty lever-action pumping [2]. |
| Required performance | Discharge at 75 W input: 1.4 m³/h at 10 m head, 1.1 at 15 m, 0.9 at 20 m, 0.7 at 30 m [2]. Commissioning discharge check: water discharge at approx. 40 strokes per minute above 16 litres [1] (§6.2.29). |
| Capacity and working envelope | Pumping lift 10-45 m; depths to be used 10-45 m; maximum stroke 225 mm; cylinder Ø 50.0 mm [2]. |
| Operating environment | Outdoor, village level; borehole or dug well [2]; the wellhead in an elevated place, at least 40 m from a latrine and uphill, at least 30 m from a cattle kraal and uphill, away from depressions used for rubbish or brick-making [1] (§4.1.2). |
| Duty cycle | Community abstraction, daily; preventive weekly, monthly and annual checks [1] (§7). About six full strokes are required to lift the water by 1 m [1] (§6.2.28); initial priming draws roughly installation-depth ÷ max-stroke full strokes [1] (§6.2.27). |
| Accuracy and tolerances | Cylinder Ø 50.0 mm and maximum stroke 225 mm are the controlled geometry [2]. Jointing: mark each pipe end at 115 mm for bell-end seating; cut square; chamfer 5 x 15° inside and outside; roughen jointing surfaces with 60-80 grit sandpaper [1] (§5.3). Test-pump setting 1000 litres/hour (maximum) to find the dynamic water level [1] (§5.1.2). |
| Available materials and components | Pump head, handle and stand: galvanised steel (made in a local workshop). Pump rods: stainless steel or FRP. Rising main: PVC-U Ø 63 mm. Cylinder: PVC-U Ø 50 mm with brass liner. Plunger and foot valve: brass or plastic [2]. Down-hole plastic parts and the rising main bought from specialist makers (design record). Platform materials: washed sand 2 m³, gravel ~Ø20 mm 4 m³, cement 8 x 50 kg, burned bricks 100, wire netting 50 x 50 x Ø3 mm 1.7 x 1.7 m [1] (§4.3.2). |
| Manufacturing constraints | Steel parts made in a local workshop; the pump "does not need any lifting equipment" to install, though a well-trained crew is recommended [2]. Rod option table flags: option C (SS hook & eye, drawing A2110) "not any longer recommended"; option A (MS threaded, drawing A2206) "not recommended when PH value is < 6.5" [1] (option table, p6; the "<" and footnote markers were read from the rendered page because text extraction lost the glyphs). |
| Maintenance requirements | Preventive maintenance, not breakdown-based [1] (§8.0). Weekly: flange bolts/nuts, fulcrum and hanger pins tight; check for leakage — more than 5 strokes before water comes from the spout means the pump is leaking [1] (§7.1). Monthly and annual checks per §7. Diagnosis via the Trouble-Shooting Chart (Annex I). Basic tools: spanner for M16 bolts (B2160), fishing tool for the footvalve (B2150); for 30-45 m installations the Resting tool B2415 and Connecting tool B2420 [1] (§8.2.1). |
| Safety requirements | Qualified-person installation by a well-trained crew [2]. Hand protection during pump assembly to avoid pinching fingers at the rod hanger [1] (§6.2.20). Disinfection with bleaching powder before first use: 300 g in 15 L water poured into the borehole; dug wells 150-200 g per m³ [1] (§4.9); flush approx. 30 minutes before the water is used (§6.2.32). The manual's printed text leaves the rope diameter blank ("___ mm, Nylon rope", §6.1.7) and the joint-set time blank (§6.1.8); the safety review's "6 mm nylon rope" and "5-minute set" are assumptions to check, not manual figures (see Assumptions). |
| Cost constraints | Not applicable at basis stage: no prices are cited in this revision. The design record's cost posture is local manufacture of steel parts and bought-in down-hole components; a cost model is a later stage. |
| Acceptance criteria | The section "Acceptance criteria" below. |

## Design parameters

Governing parameters, each with its source, are in `design/parameters.json`. The controlling values:

| Parameter | Value | Source |
|---|---|---|
| Cylinder diameter | 50.0 mm | RWSN Afridev page [2] |
| Maximum stroke | 225 mm | RWSN Afridev page [2] |
| Maximum recommended lift | 45 m | RWSN Afridev page [2] |
| Rising main | PVC-U Ø 63 mm | RWSN Afridev page [2] |
| Cylinder construction | PVC-U with brass liner | RWSN Afridev page [2] |
| Bell-end insertion mark | 115 mm | Manual §5.3.6 [1] |
| Chamfer on pipe ends | 5 x 15° inside and outside | Manual §5.3.8 [1] |
| Jointing surface roughness | 60-80 grit sandpaper | Manual §5.3 tooling [1] |
| Platform concrete layer | 12 cm, tamped | Manual §4.5.3 [1] |
| Platform wire netting | 1.7 x 1.7 m (50 x 50 x Ø3 mm) | Manual §4.3.2 [1] |
| Drainage channel gradient | 2 % | Manual §4.5.4 [1] |
| Discharge test | > 16 L at ~40 strokes/min | Manual §6.2.29 [1] |
| Test-pump rate | 1000 L/h (maximum) | Manual §5.1.2 [1] |
| Borehole disinfection | 300 g bleaching powder in 15 L water | Manual §4.9 [1] |
| Siting distance | ≥ 40 m latrine, ≥ 30 m cattle kraal | Manual §4.1.2 [1] |

## Assumptions

These are assumptions to check, not sourced figures:

- **Joint-set time.** The manual's §6.1.8 reads "Allow the joint to set at least for ___ minutes" — the number is blank in the printed manual. The safety review's "5-minute set per joint" is an assumption carried for the installation instruction; it is not a manual figure.
- **Lowering rope.** The manual's §6.1.7 reads "___ mm, Nylon rope" — the diameter is blank. The safety review's "6 mm nylon rope" is an assumption; the manual does not state it.
- **Rope strength rating.** No rope breaking-load figure is given in the manual text; any strength figure is an assumption to check.
- **pH gating.** Water pH is unmeasured at this stage; the rod option table flags option A (MS threaded) "not recommended when PH value is < 6.5" [1], so pH must be measured before rod selection on acidic water.
- **Demand.** ~300 persons / 30-50 households at 15-20 lpcd [2] is the design population; the actual served population and per-capita demand are site inputs.
- **Derived values.** Cylinder area (π/4 · 50.0² ≈ 1963.5 mm²) and stroke volume (area · 225 mm ≈ 0.442 L) are arithmetic derivations from [2], marked as such in `design/parameters.json`.

## Limits of use

- Not for lifts beyond the 45 m maximum recommended, or strokes beyond 225 mm [2].
- Not on a borehole that has not been sited, surveyed and disinfected per [1]; the siting distances and disinfection are conditions of use, not options.
- Rod option C (SS hook & eye) is "not any longer recommended" [1]; option A (MS threaded) is not recommended on water with pH < 6.5 [1].
- Installation requires a well-trained crew and, per the safety review, a qualified person; it is not a do-it-yourself step. The manual states no lifting equipment is needed [2], but the qualified-person requirement governs.
- The galvanised-steel fabrication, the PVC-U component manufacture and the cost model are outside this basis (see Scope); this document does not release them.

## Acceptance criteria

1. Site: wellhead ≥ 40 m from any latrine and uphill; ≥ 30 m from a cattle kraal and uphill; away from depressions [1].
2. Platform: concrete layer 12 cm compacted by tamping; drainage channel at 2 % gradient; all cement work cured at least one week and watered regularly during curing [1] (§4.6).
3. Disinfection: 300 g bleaching powder in 15 L water poured into the borehole (dug wells 150-200 g/m³); flushed approx. 30 minutes before first use [1].
4. Commissioning discharge: at approx. 40 strokes per minute, discharge above 16 litres [1] (§6.2.29); first water may be turbid and smell of chlorine and should clear after 15-30 minutes of operation [1] (§6.2.28).
5. Handle balance: a correctly balanced handle remains horizontal when left free, once the rising main is full of water [1] (§6.2.26).
6. Leakage: at the weekly check, no more than 5 strokes are required before water comes from the spout; more than 5 means the pump is leaking [1] (§7.1).
7. Identification mark of the support agency present (painted or stamped) [1] (§6.2.29).
8. Release: an independent review recorded in the pack, with no open safety blockers.

## Sources

[1] Afridev Handpump, Installation and Maintenance Manual, Revision 2-2007, SKAT - RWSN (evidence/afridev_manual.txt).
[2] RWSN public-domain handpump page — Afridev (evidence/afridev_page.txt).
[3] RWSN public-domain handpump page — India Mark II (comparison; evidence/markii_page.txt).
[4] India Mark II Installation & Maintenance Manual, ed. 2008, RWSN (retrieved, not used for a figure).

Full source list, licences and what each supports: `sources/sources.md`.
