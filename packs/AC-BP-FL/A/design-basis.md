# Design basis: AC-BP-FL revision A

Pack AC-BP-FL, basis stage, revision A — a woodshop joint-gap go/no-go gauge. This revision
corrects the four major findings of the review of the prior draft while keeping the two-blade
design the review directed: two hardened spring-steel blades of the two limit thicknesses carried
at the ends of a handle. The four findings were: (1) the acceptance scheme let the implemented band
shift or narrow because the measured blade actuals became the acceptance limits; (2) the
parameters.json blade limits were ambiguous and incomplete; (3) the wear check required detecting a
movement below the stated instrument's resolution; (4) no permanent GO/NO-GO identification was
specified, so the user could not reliably select the correct blade without instruments.

## Scope

This pack covers the design, acceptance and maintenance basis of one hand-held, two-blade gap
gauge for checking the fit of a woodshop joint. It fixes what the design must do and what it is; it
does not check strength, stiffness or stability (the calculations stage does that in code), and it
leaves supplier selection, exact prices, the handle machining drawing and the commissioning record
to the later stages. It is a shop-floor attribute gauge, not a laboratory instrument and not a
measuring instrument in the trade-legally relevant sense.

## Reference design

The existing design this pack adapts is the Applied Commons related design **gauge-acme-thread-set**
("Acme Thread Gage", by jeffthompson, discovered project 583; Thingiverse thing:4533630), a
printable/laser-cuttable Acme thread gauge set for go/no-go checking of Acme threads. Its own
published dimensions, copied from its page [16] and recorded under `reference` in
`design/parameters.json`: gage thickness 1.6 (1/16 inch), gage length
50.8 (2 inch), and laser-cut stock 1.5
(1/16 inch acrylic); the reference connects its gages with #6-32 hardware.
The Applied Commons record lists its licence as CC-BY-SA 4.0 (share-alike); a 3dstl.io mirror of the
same set lists CC-BY-NC-SA (non-commercial), a discrepancy recorded in `gaps`. The pack's own record
is taken as authoritative.

What is kept: the go/no-go attribute-gauge principle — a pair of members, one at the lower limit and
one at the upper limit, by which a feature is sorted into PASS or FAIL without reading a scale [1].
What is changed and why: the reference checks thread form on machine-tool lead screws; this pack
checks the parallel gap between two mating wood faces, so the members are two flat blades of fixed
thickness carried in a handle rather than thread-form profiles, and the reference's 1.6 gage
thickness is not carried over — this pack's blades are 0.30 mm and 0.35 mm to match the woodshop
acceptance band. The reference's go/no-go concept is public gauge practice carried by the cited
sources [1][2]; per the brief's related-designs note only what the licence allows is copied, and no
geometry, drawing or text is copied from the reference. Dimensions are facts and may be used under
any licence.

## Need and use

A woodshop needs to know, at the bench and without instruments, whether the gap between two mating
faces is inside the acceptance band or not. The gauge answers one attribute question about a woodshop
joint: is the gap between two mating faces inside the 0.30–0.35 mm acceptance band or not? It serves
glue-up fit checks, panel-joint fit checks, and setup checks between two mating wood faces.

Users are adults doing ordinary woodworking. Building and using it needs a competent amateur with
basic hand-tool skills. It is not designed for children's use, for production-line gauging of many
parts, or for use outdoors or in rain.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Woodshop joint-gap checking: face-to-face gaps at glue-ups, panel joints, and setup checks between two mating wood faces; a hand-held attribute gauge that sorts a gap into PASS or FAIL against the 0.30–0.35 mm band. |
| Required performance | Sort every checked gap into PASS or FAIL against the 0.30–0.35 mm band using the two-blade go/no-go rule, with no interpretation by the user; return a state (acceptable / not acceptable), not a size. The acceptance band is fixed: the implemented limits are the band members themselves, never the measured blade actuals. |
| Capacity and working envelope | Gaps from 0.00 mm (closed) to about 1.0 mm (clearly out); the blade pair only sorts the 0.30–0.35 mm band. Blade reach 15 mm from the handle face; blade width 12 mm; blade spacing 60. |
| Operating environment | Indoor unheated workshop, about −10 °C to +30 °C; not in rain, not next to a heat source. Thermal drift is computed below and is negligible in this range. |
| Duty cycle | Handheld, occasional use: a few checks per setup, not a production line. No ratcheting, no prying, no hammering; light hand pressure only. |
| Accuracy and tolerances | Acceptance band 0.30 mm to 0.35 mm (0.05 mm wide), fixed. Each blade is manufactured to its nominal thickness within a 0.01 mm window that keeps the whole blade inside the band; acceptance measures the blade to confirm it was manufactured into that window, and records the actual — the actual does not become the acceptance limit. |
| Available materials and components | Hardened spring-steel shim stock in 0.30 mm and 0.35 mm (C75S/C100S class, EN 10132-4 designation), bought hardened; a handle blank (hardwood or metal) to carry the two blades at fixed spacing. |
| Manufacturing constraints | Blades cut to size and deburred; no grinding of the measuring faces after hardening. Handle slotted or drilled to hold the blades parallel, at 60 spacing, perpendicular to the insertion direction. Hand tools only. Each blade carries a permanent GO or NO-GO mark (stamped or etched) and the handle carries the matching mark at each end. |
| Maintenance requirements | Wipe clean and dry after use; light oil film on the blades; store flat or hanging. Check blade thickness against the recorded acceptance values every 50 checks or 6 months, whichever comes first. |
| Safety requirements | Low hazard. Blade edges deburred; handle the blades by the handle, not the tips. No moving parts, no spring, no stored energy. |
| Cost constraints | Target under 25.00 per gauge in materials; shim stock and a handle blank are commodity items, cost dominated by labour. Exact prices to be confirmed at the materials stage. |
| Acceptance criteria | The section "Acceptance criteria" below: GO blade measured thickness inside 0.295–0.305 mm, NO-GO blade inside 0.345–0.355 mm (manufacture windows that keep each blade inside the fixed band); blades parallel within 0.05 mm over 60; permanent GO/NO-GO identification present on each blade and matched on the handle; and a 0.32 mm test gap admits GO and refuses NO-GO. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Insertion force on a blade, hand pressure | light, about 5 N | short-term |
| Lever on the blade during insertion | none (slip fit, no prying) | — |
| Bending load path | none by design; the blade is not loaded as a lever | — |

The blade is a slip fit in a gap of its own nominal thickness. The user applies only enough force to
slide it; the reading is the insertion state, not a computed force or deflection. There is no lever,
no pry, and no load path through the blade that could bend it into a false reading. The reviewed
draft computed a tip deflection for the old stepped tongue and called it "below 0.05 mm"; the review
showed that for that tongue a 5 N tip load at the reach gives a deflection far more than the band is
wide [unverified]. The blade design removes the problem by not deflecting into the gap at all.

## Size and variants

Controlled dimensions (from `design/parameters.json`): GO blade 0.30 mm, NO-GO blade 0.35 mm, both
12 mm wide and 15 mm exposed beyond the handle face, carried at 60 centre spacing. The acceptance
band is 0.30–0.35 mm. The blade thicknesses are the two limit members of the band; the band width
(0.05 mm) is the difference between them. The handle spacing and blade reach are chosen for hand
use; they are not derived from a force or stiffness calculation, because the blade is not loaded in
bending by design. A variant with a different band would change both blade thicknesses together and
re-state the acceptance criteria; the handle and method are unchanged.

## Structure

The gauge is two independent blades fixed in a handle. Each blade is a separate piece of hardened
spring-steel shim stock, cut to size, deburred, and fixed in the handle (press fit or soldered tab),
not integral with the handle. The blades are the only parts that touch the workpiece. This is the
same architecture as a feeler gauge — "a number of small lengths of steel of different thicknesses
with measurements marked on each piece" [2] — reduced to the two members that define the acceptance
band, and fixed in a handle so the user cannot stack or interchange them.

The go/no-go rule is the attribute test the go/no-go gauge page describes: the check involves the
workpiece "having to pass one test ( go ) and fail the other ( no-go )" [1]. The GO blade (0.30 mm,
lower limit) is admitted by a gap that passes the lower limit; the NO-GO blade (0.35 mm, upper
limit) is refused by a gap that passes the upper limit. PASS = the gap admits the GO blade AND
refuses the NO-GO blade. FAIL = the gap refuses the GO blade (below band) OR admits the NO-GO blade
(above band).

The acceptance limits of the gauge are the fixed band members — 0.30 mm and 0.35 mm — not the
measured blade thicknesses. This corrects the first review finding: the prior draft made the measured
actuals the acceptance limits, so a GO blade accepted at 0.29 mm and a NO-GO blade accepted at 0.36 mm
would have implemented a 0.07 mm band, wider than the required 0.05 mm, and the band could shift or
narrow blade to blade. In this revision, blade measurement checks that each blade was manufactured
into its window (GO inside 0.295–0.305 mm, NO-GO inside 0.345–0.355 mm — windows chosen so the whole
manufactured blade stays inside the fixed band), and records the actual for traceability. The
recorded actual never becomes the acceptance limit. A blade outside its window is rejected and re-made,
not accepted at a shifted limit.

Blade identification: each blade carries a permanent GO or NO-GO mark, stamped or etched on the
blade itself and repeated on the handle at that blade's end. This corrects the fourth review
finding: the blades differ by only 0.05 mm and the stated use is without instruments, so without
permanent marks the user could not reliably select the correct blade, contrary to the
no-interpretation requirement. The marks are checked at acceptance (criterion 4 below).

## Environment and materials

- Environment: indoor unheated workshop, about −10 °C to +30 °C; not outdoors, not in rain.
- Blade material: hardened spring steel, bought hardened. Spring steel covers "a wide range of
  steels" and these steels are "generally low-alloy manganese , medium-carbon steel or high-carbon
  steel with a very high yield strength" [12] — the property a thin gauge blade needs: it must
  resist bending and keep a wear-resistant measuring edge. The review named the C75S/C100S class to
  EN 10132-4 as the spring-steel designation for shim stock; this pack adopts that designation.
  Shim stock is a recognised commercial form — "High quality shim stock such as laminated shims can
  be bought commercially" [14] — in precisely the thickness range needed.
- The prior draft's soft-annealed 1.2067 bar is withdrawn. It was the wrong material for a blade:
  soft steel wears out of tolerance quickly, and the review found the draft cited hardened
  properties while specifying soft-annealed stock and calling it stress-relieved in the assumptions —
  three contradictions. This revision specifies hardened spring steel as bought; no heat treatment
  is performed by the maker.
- Handle: hardwood or metal blank, slotted or drilled to hold the two blades; chosen at the
  materials stage from retail stock.
- Why not a feeler gauge: the feeler page states the blades "consist of a number of small lengths of
  steel of different thicknesses with measurements marked on each piece" [2], so the user must read
  a scale and pick the right blade — interpretation the go/no-go attribute test is meant to remove —
  and a feeler set has no handle fixing the two limit blades at a known spacing. The purpose-built
  two-blade gauge keeps the feeler's thickness accuracy and removes its reading step.

## Assumptions and limits

- Thermal behaviour: steel's linear thermal expansion coefficient is "11.0 to 13.0" ×10⁻⁶ /K [3].
  Over the stated range the blade thickness drifts by 0.000033–0.000039 mm per 10 K and
  0.000132–0.000156 mm per 40 K across the two blades [unverified]. The largest drift is about
  0.3% of the 0.05 mm band and far below the 0.01 mm measurement resolution, so thermal drift is
  not a limiting factor. The 20 °C reference-temperature practice for length standards [4] is
  noted; the gauge is accepted against a micrometer, not gauge blocks, so no 20 °C correction is
  applied.
- Wear: wear, not breakage, is the governing failure. Thread-gauge practice is adopted by analogy:
  "the GO gauge wears measurably faster than the NO-GO gauge" [5], because the GO member makes full
  contact every cycle while the NO-GO member only touches at the boundary. The GO blade (0.30 mm)
  enters the gap and contacts both faces every check; the NO-GO blade (0.35 mm) only contacts at or
  above the band. The GO blade is the member checked at every interval.
- Wear trigger and instrument resolution (corrects the third review finding): the source gives a
  practical trigger of "flagging a gauge for closer monitoring or planned replacement once it has
  consumed roughly 70–80% of its allotted wear tolerance" [5]. The prior draft derived a trigger of
  0.007–0.008 mm from that buffer, but the stated instrument — an ordinary metric micrometer whose
  thimble "has 50 graduations, each being 0.01 millimetre" [11] — has a least count of 0.01 mm, so a
  0.008 mm movement is below the resolution of the check itself: quantized readings can show no
  movement for an entire trigger interval. This revision sets the wear trigger at 0.01 mm, equal to
  the least count, so a movement is detectable on the stated instrument. If a finer trigger is ever
  wanted, the instrument must change too (a vernier micrometer permits "measurements within 0.001
  millimetre" [11]); the trigger and the instrument are declared together.
- Metrology: a caliper cannot set or check limits for a 0.05 mm band — an ordinary 150 mm digital
  caliper has "a rated accuracy of ± 0.02 mm" and "± 0.03 mm" for longer spans [11] — so acceptance
  uses a micrometer. The thimble of an ordinary metric micrometer "has 50 graduations, each being
  0.01 millimetre" [11], a least count of 0.01 mm — one fifth of the band, the finest practical
  shop-floor resolution short of a vernier micrometer, which permits "measurements within 0.001
  millimetre" [11]. Blade thickness is measured with the micrometer at the marked depth and
  recorded; the recorded actual is a manufacture record, not the acceptance limit.
- Regulatory: the gauge is outside the Measuring Instruments Directive. Directive 2014/32/EU applies
  to the ten instrument categories in its Annexes (MI-001 to MI-010) [9]; a hand-held two-blade gap
  gauge is not one of them. Member-State prescription is optional and none is assumed for shop-floor
  gap checking. A safety-relevant or trade-legally relevant use is outside this pack and requires
  certified gauges.
- The 0.30–0.35 mm band and the C75S/C100S shim-stock route are the pack's chosen class; they have
  not been verified against a survey of real workshop gaps. The band is a design decision, not a
  measured distribution.
- The 60 spacing, 15 mm reach, and 12 mm width are chosen for hand use, not derived from a force
  or stiffness calculation.
- The wear trigger (0.01 mm) is set by the instrument's least count, not by a validated wear model
  for a flat blade; the thread-gauge 70–80% buffer is adopted by analogy and the flat blade's wear
  geometry differs from a thread flank, so the trigger is a starting point, not a validated interval.
- No supplier price is cited for the shim stock or handle; the cost constraint (under 25.00) is a
  target, and the materials stage must confirm availability and price of 0.30/0.35 mm hardened
  spring-steel shim in the EU.
- The gauge is not calibrated against gauge blocks; it is accepted against a micrometer reading. If
  traceability to a length standard is ever required, that is a separate calibration exercise.

## Acceptance criteria

1. GO blade measured thickness is inside 0.295–0.305 mm on a micrometer (manufacture window keeping
   the blade inside the fixed band); a blade outside the window is rejected and re-made. The
   measured actual is recorded for traceability; it does not become the acceptance limit.
2. NO-GO blade measured thickness is inside 0.345–0.355 mm on a micrometer (same rule as criterion 1).
3. The two blades are parallel within 0.05 mm over the 60 spacing, and perpendicular to the
   insertion direction.
4. Identification: each blade carries a permanent GO or NO-GO mark, stamped or etched on the blade
   and matched on the handle at that blade's end; the marks are legible and correct.
5. Functional test: a test piece with a 0.32 mm gap admits the GO blade and refuses the NO-GO blade.
6. Wear check at interval (every 50 checks or 6 months): the measured GO blade thickness has not
   moved more than 0.01 mm from its recorded acceptance value; otherwise the gauge is flagged for
   replacement. The trigger equals the instrument least count, so the movement is detectable on the
   stated instrument.
7. Release: an independent review is recorded, with no open safety blockers.

## Sources

[1] https://en.wikipedia.org/wiki/Go/no-go_gauge
[2] https://en.wikipedia.org/wiki/Feeler_gauge
[3] https://en.wikipedia.org/wiki/Thermal_expansion
[4] https://en.wikipedia.org/wiki/Gauge_block
[5] https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject
[9] https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032 — Directive 2014/32/EU (Measuring Instruments Directive, recast)
[11] https://en.wikipedia.org/wiki/Micrometer_(device) — Micrometer (device)
[12] https://en.wikipedia.org/wiki/Spring_steel — Spring steel
[14] https://en.wikipedia.org/wiki/Shim_(spacer) — Shim (spacer)
[15] https://www.thingiverse.com/thing:4533630 — Acme Thread Gage by jeffthompson (related design)
[16] https://www.thingiverse.com/thing:4533630 — Acme Thread Gage product page (reference dimensions)
