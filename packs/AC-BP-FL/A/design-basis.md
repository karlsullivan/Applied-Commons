# Design basis: AC-BP-FL revision A

Fixed limit gauges (AC original). Stage: basis. Applied Commons engineering pack, development instruction Rev 2. This file states the need, the design selected, the requirements, the duty, the parameters, the assumptions and the limits of use. It is an original Applied Commons design: no upstream design is copied (see ATTRIBUTION.md).

## Scope

This pack specifies a one-piece, fixed-limit step gauge for checking assembly gaps in a small woodshop: a flat steel bar with two ground steps, a GO step and a NO-GO step, that checks a gap against two limit values without reading a scale. It covers the design basis, the governing parameters, the sources and the attribution. It leaves to other stages (later revision files) the build instructions, the cut list, the commissioning test sheet and the maintenance schedule; this basis stage fixes what those files must honour.

The pack is for household and small-workshop use. It is not a certified gauging instrument: no calibration certificate is claimed, none is possible without a traceable reference standard (see Assumptions).

## Need and use

A woodshop that checks its own work needs to answer pass/fail questions about gaps — the clearance between a drawer front and its carcass, between two door leaves, between a sliding top and its frame — without a scale and without judgement calls. A fixed limit gauge answers the question in one motion: the gap either admits the GO step and refuses the NO-GO step, or it does not.

The capability this pack serves is ws-metrology: dimensional checking in the workshop. The technology it realises is ws-fixed-gauges (AC technology record: gauges that check a feature against its limit without reading a scale). The user is an adult workshop owner or a maker; the gauge is held in one hand and moved into the gap by hand, with no force beyond gentle hand pressure.

Use cases assumed by this basis (from the technology record's scope and the capability's findings): checking assembly gaps, checking clearance after a fit, checking that a repaired joint has not closed, and as a teaching gauge for the concept of limit gauging. The pack does not cover thread gauging, bore gauging, or any safety-critical inspection (see Limits of use).

## Design selected and why

One configuration was chosen: a single flat steel bar, 6 mm thick, about 200 mm long, with one step ground to the GO gap and a second step ground to the NO-GO gap, the two steps about 60 mm apart. The GO step is the thinner step (smaller gap it admits); the NO-GO step is the thicker step (larger gap it refuses). The bar is held like a feeler gauge, the GO step offered first.

Why this configuration:

- It is the simplest fixed-limit form that realises the technology: one part, no pivot, no linkage, no moving surfaces. The maintainer's focus for this pack asks for the simplest configuration whose geometry and loads the basis can fix completely and check by hand, preferring fixed parts to linkages. A one-piece step gauge satisfies that directly.
- It matches the woodshop's actual check: gaps between flat surfaces (doors, drawers, lids, panels), which is exactly the geometry a step of known thickness probes. A feeler gauge measures the same gaps but requires the user to read a scale and judge; a step gauge returns a state (pass/fail) with no interpretation, which is the documented behaviour of go/no-go gauging [1].
- The bar form is the feeler gauge's own form: thin steel blades of marked thickness, common material stainless or tool steel [4]. A two-step version of the same blade is the natural fixed-limit encoding of a pair of feeler blades.
- It can be made from retail ground flat steel bar (1.2067 / 100Cr6 / AISI 52100 class, see materials below), finished by grinding the two steps — a process a competent amateur with a surface grinder or a careful file-and-lap routine can do, and one whose result is verifiable against a gauge block set or a calibrated digital caliper (see acceptance criteria).

Alternatives considered and not chosen: a printable gauge (excluded — FDM dimensional accuracy of about ±0.05–0.1 mm is two orders of magnitude coarser than the 0.05 mm band this gauge occupies; AC technology finding on printed gauges); a bought hardened catalogue set (excluded — the pack's purpose is an open, makeable design; buying is the conventional route but is not this pack); a multi-blade feeler set with a fixed-limit card (excluded — adds parts and reading; the step gauge is the simpler encoding).

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Pass/fail checking of flat-surface gaps in a small woodshop: assembly gaps, clearances, fit checks. Not for thread, bore, or any safety-critical inspection (Limits of use). |
| Required performance | The gauge returns a state (gap within the 0.30–0.35 mm band / not within it) with no scale reading and no user judgement: a gap that admits the GO step and refuses the NO-GO step passes; any other result fails. |
| Capacity and working envelope | The gauge checks one gap band: 0.30–0.35 mm (GO step admits a gap ≥0.30 mm; NO-GO step admits ≤0.35 mm). Governing steps: GO 0.30 mm, NO-GO 0.35 mm (see design/parameters.json). Bar about 200 mm long, 6 mm thick, 25 mm wide at the grip. A second band is a variant for a later revision (see Size and variants). This 0.30–0.35 mm band is the pack's chosen class, chosen because drawer and door gaps in ordinary workshop work are checked against a close-fit limit near the lower end of the feeler range; not yet verified against a survey of real workshop gaps (assumption 1, see Assumptions). |
| Operating environment | Indoor, unheated workshop. Reference temperature 20 °C; the gauge is valid from about −10 °C to +30 °C for the 0.05 mm band only because the steel movement is small (see Temperature below). Not for outdoor or humid use: corrosion is a wear path (Gauge block page: gauges are hardened and wear-resistant, and kept from corrosion [3]). |
| Duty cycle | Handheld, occasional: a few minutes of use per checking session, sessions of any frequency. No force beyond gentle hand pressure; the gauge is not a pry bar, not a drift, not a punch. Wear is the governing failure and is usage-driven (maintenance section). |
| Accuracy and tolerances | GO step thickness 0.30 mm ±0.02 mm; NO-GO step thickness 0.35 mm ±0.02 mm (the ±0.02 mm is the pack's chosen band: half the 0.05 mm gap class; assumption to check — see Assumptions). Step face flatness and parallelism within 0.01 mm over the stepped width. The 0.05 mm band is what the gauge can hold from ground flat bar finished by hand; a bought ground bar is delivered to a tighter bar tolerance than this (sources: ground flat bar availability, see sources/sources.md). |
| Available materials and components | Ground flat steel bar 1.2067 / 100Cr6 / AISI 52100 class, 6 mm thick (retail, Europe; see sources/sources.md and Cost constraints). Rust preventive (light oil) for storage. Nothing else: one piece, no fasteners. |
| Manufacturing constraints | One part. Grinding: a surface grinder, or a file and a lapping plate with a 0.01 mm-class reference (gauge block or calibrated caliper). No heat treatment by the maker: the bar is bought in the condition supplied (annealed or pre-hardened; see Assumptions). Hand-fitting only. |
| Maintenance requirements | Clean and lightly oil after use; store dry. Check the GO step against the reference (gauge block or calibrated caliper) every 50 checks of use or every 6 months, whichever comes first, and when any visible sign of wear appears (see Acceptance criteria). Replace the bar when the GO step is out of band and cannot be re-ground within the band (the bar is cheap; re-grinding is a workshop operation, not a service). |
| Safety requirements | Low hazard (AC hazard rating for this technology: low). The only injury path is a cut edge on the bar: break all edges 0.2 mm or more by hand (file or stone) after grinding. No safety-critical step exists in this design, so no competent person is named; if the gauge is ever used for a safety-relevant inspection (firearm headspace, lifting equipment, pressure equipment), that use is outside this pack and requires certified hardened gauges (AC technology failure mode on safety-critical misapplication). |
| Cost constraints | One bar of 6 mm ground flat steel, 100 mm offcut class: about 4–6 EUR at European retail (1.2067 flat bar retail listed at 39.20 EUR/m for a 560 mm piece [11]; ground flat bar is a standard retail class [9]). Rust preventive: under 2 EUR. Total: about 6 EUR, an assumption to check (prices are retail listings read on the date given in sources/sources.md; a second quote is needed before a fixed price is claimed). |
| Acceptance criteria | The section "Acceptance criteria" below, and the physical checks it names (T1–T4). |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Hand pressure offered into the gap | 10 N (about 1 kgf), gentle | short-term |
| Force on the gauge from a closed gap (resistance) | up to 10 N | short-term |
| Bending moment on the stepped section | about 0.15 N·m (10 N at a 15 mm lever) | short-term |
| Number of checks per session | up to about 50 | short-term |
| Mass of the bar (6 x 25 x 200 mm steel) | about 0.24 kg | — |

The duty is a hand-check duty, not a structural duty: the bar sees at most a few newtons during normal use and is not loaded as a tool. The bending check above is stated so the basis can show the section is far from any yielding. Worst case is a hand push of 10 N at the tip of the stepped end, a lever of about 15 mm to the contact point, giving a bending moment of about 0.15 N·m. The section that resists it is the stepped section, 25 mm wide by 6 mm thick, bent about its weak axis (the load is across the width, the bar bends through its thickness): the section modulus is W = b·h²/6 = 25 x 6²/6 = 150 mm³, so the stress is about 1 MPa, against a yield of several hundred MPa for bearing steel. The gauge is therefore not strength-governed; it is wear- and accuracy-governed. This is the correct reading of the technology record: fixed limit gauges fail by wear of the GO member first [2], not by breakage.

## Size and variants

Controlled dimensions (from `design/parameters.json`): bar length 200 mm, thickness 6 mm, width 25 mm, GO step 0.30 mm, NO-GO step 0.35 mm, step spacing 60 mm, edge break 0.2 mm. The thickness 6 mm is the bar stock class this basis specifies; the width 25 mm is the grip and step width. The GO/NO-GO pair is the pack's chosen gap class; a second class (e.g. 1.00/1.10 mm) is a variant for a later revision, not covered here, and would need its own basis check.

The governing parameter set is in `design/parameters.json`. Every derived file in later stages is regenerated from it; the acceptance checks below are the ones that must pass.

## Structure

One piece of ground flat steel bar. The grip end (about 80 mm) is left full thickness and full width, with the edges broken. The stepped end carries two ground steps: the first step (GO) at 60 mm from the tip, the second step (NO-GO) at a further 60 mm. Each step is a flat face ground perpendicular to the bar's long axis, with the step height equal to the gap it represents (GO 0.30 mm, NO-GO 0.35 mm above the bar's back face). The bar's back face is the datum: it rests on the surface being gauged.

The geometry is fully fixed by the parameters file: two thicknesses, one spacing, one datum face. There are no moving parts, no pivots, no linkages, and nothing to assemble.

## Environment and materials

- Service environment: indoor, unheated workshop; service class 2 equivalent (a sheltered building that may be unheated). Not outdoors.
- Bar material: ground flat steel, 1.2067 / 100Cr6 / AISI 52100 class (high-carbon chromium bearing steel, about 1% C, about 1.5% Cr [7][8]). This is the common bearing-steel class and the common retail name for ground flat bar in Europe [6][8].
- Condition as bought: annealed or pre-hardened. The basis assumes the bar is bought in a ground, stress-relieved condition; hardness is not specified because the gauge's accuracy is set by the ground dimensions, not by the hardness, and a hardened bar is harder to finish by hand. If a pre-hardened bar is bought (typically about 58–62 HRC after heat treatment; see sources), the finishing method changes (grinding only, no filing).
- Rust preventive: light oil (machine oil or camellia oil), for storage only.

## Temperature

Dimensional metrology is referenced to 20 °C: gauge blocks are calibrated accurate at 20 °C and are kept at that temperature when measured [3]. Steel's linear expansion coefficient is about 11–13 x 10^-6 /K [5]; take 12 x 10^-6 /K. A 6 mm steel step changes by 0.72 µm per 10 °C and about 2.9 µm across a 40 °C swing from an unheated winter workshop to a summer shop — about 5.8% of the 0.05 mm band this gauge occupies. That is small but not nothing against the chosen tolerance band: the consequence is the cold-climate rule below. Do not gauge a hot workpiece with a cold gauge; let both equalise to room temperature for precision checks. The 20 °C reference is stated for consistency with gauge-block practice [3], and the gauge's own ±0.02 mm band is loose enough to absorb the movement in ordinary use.

## Assumptions and limits

Assumptions to check (each is a number this basis chose or a claim not yet verified against a primary document):

1. The 0.30–0.35 mm gap band and the 0.30/0.35 mm step pair are the pack's chosen class. Basis for the choice: the capability record's acceptance-tolerance bands for woodworking machines cluster in the 0.10–0.50 mm range, and ordinary drawer/door fit checks are made against a close limit near the low end of the feeler-gauge range. Not yet verified against a survey of real workshop gaps: check by measuring gaps in the target shop before fixing the class.
2. The ±0.02 mm thickness band is half the 0.05 mm gap class. This is the pack's chosen tolerance split; the ISO/ASME gauge-tolerance doctrine (gauge tolerance about 10% of work tolerance, into the band) is for thread gauging and is not directly applicable to a hand step gauge. Check by measuring a finished bar against a reference.
3. The bar is bought in a ground, stress-relieved condition; a hardened bar changes the finishing method. Check when ordering: ask the supplier for the condition and the bar tolerance.
4. The 10 N hand pressure is the pack's duty assumption (gentle hand pressure, not force). Check by using the gauge: if users push harder, the duty changes and the wear check must tighten.
5. The price (about 6 EUR total) is from retail listings read on the date in sources/sources.md; a second quote is needed before a fixed price is claimed.
6. The wear check interval (every 50 checks or 6 months) is the pack's chosen interval, scaled from the 70–80% wear-buffer practice for thread gauges [2]; it is not a validated interval. Check by measuring the GO step at each interval and tightening if drift is seen.

Limits of use (stated, and enforced by the acceptance checks):

- Not for thread gauging, bore gauging, or any gauging of a hole or a cylinder: this is a flat-gap gauge only.
- Not for safety-critical inspection (firearm headspace, lifting equipment, pressure equipment, personal protective equipment): such use requires certified hardened gauges and is outside this pack (AC technology failure mode on safety-critical misapplication).
- Not a certified instrument: no calibration certificate, no traceability claim. The gauge is checked against a reference (gauge block or calibrated caliper) by the user; the reference's own traceability is the user's responsibility.
- Not for use on abrasive or contaminated surfaces without cleaning: a worn or dirty gauge gives false results (AC technology failure modes: forcing a gauge onto a dirty or out-of-tolerance part causes false rejection or damage).
- Not a measuring instrument in the MID sense: the Measuring Instruments Directive 2014/32/EU applies to the instrument categories listed in Article 2, which are the measuring instruments defined in its Annexes III to XII [10]; a hand step gauge is not among those categories. MID Article 3(1) (optionality) further provides that Member States may prescribe the use of measuring instruments only for tasks justified by public interest, health, safety, fair trading and similar reasons, so MID imposes no accuracy obligation on workshop gauges used for a woodworker's own layout work (AC capability finding 2109). This is a statement of scope, not a legal opinion.

## Acceptance criteria

1. Design: the governing parameters in `design/parameters.json` are the only numbers this design uses; every dimension in later stages is derived from them and matches them.
2. Sources: every number in this basis has a source in `sources/sources.md`, a calculation in this basis, or an explicit "assumption to check" marker. No number is unsourced and unmarked.
3. Physical, after making (checks T1–T4, to be written in the build stage):
   - T1: GO step thickness within 0.30 ±0.02 mm, measured against a gauge block set or a calibrated digital caliper (resolution 0.01 mm or better).
   - T2: NO-GO step thickness within 0.35 ±0.02 mm, same reference.
   - T3: step faces flat and perpendicular to the bar axis within 0.01 mm (light-gap check against a flat plate, or feeler check at the step root).
   - T4: the gauge passes its own go/no-go function: a 0.30 mm shim enters the GO step and does not enter the NO-GO step; a 0.35 mm shim does not enter the GO step and enters the NO-GO step (or the reference equivalent).
4. Safety: all edges broken 0.2 mm or more; no sharp edge on the grip or the steps.
5. Maintenance: the check interval and the oiling step are written into the maintenance file (later stage) and match this basis.

## Sources

[1] https://en.wikipedia.org/wiki/Go/no-go_gauge — Go/no-go gauge - Wikipedia
[2] https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject — GO/NO-GO Thread Gauge Wear Limits: When to Reject
[3] https://en.wikipedia.org/wiki/Gauge_block — Gauge block - Wikipedia
[4] https://en.wikipedia.org/wiki/Feeler_gauge — Feeler gauge - Wikipedia
[5] https://en.wikipedia.org/wiki/Coefficient_of_thermal_expansion — Thermal expansion - Wikipedia
[6] https://en.wikipedia.org/wiki/Chrome_steel — Chrome steel - Wikipedia
[7] https://www.eurotechni.com/gb/aciers-au-carbone/167-carbon-steel-100c6-aisi-52100-12067.html — 100C6 / AISI 52100 / 1.2067 carbon steel - Eurotechni
[8] https://www.hsm-stahl.de/en/werkstoff/12067 — Werkzeugstahl 1.2067 - HSM Stahl
[9] https://www.indiamart.com/proddetail/100cr6-peeled-ground-steel-round-bars-4523901891.html — 100Cr6 peeled ground steel bars - IndiaMART (Steel Mart, Mumbai)
[10] https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032 — Directive 2014/32/EU (MID) Article 2 scope
[11] https://www.nordisches-handwerk.de/stahl/stahl-nicht-rostfrei/1.2067-102cr6/1.2067-445500/stahl-1.2067-ca.-4-5-x-45-mm-56-cm-lang — 1.2067 flat bar 4.5x45x560 mm - nordisches-handwerk.de retail listing
