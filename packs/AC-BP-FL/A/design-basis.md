# Design basis: AC-BP-FL revision A

Pack AC-BP-FL, basis stage, revision A. This revision replaces the single-bar stepped design that
the review rejected as a blocker: a NO-GO tongue sitting behind a full-thickness relief can never
enter the gap it must refuse, so the gauge could not perform its NO-GO test. The replacement is the
two-blade design the review directed — two hardened spring-steel blades of the two limit thicknesses
carried at the ends of a handle, accepted on micrometer-measured blade thickness. Material condition
is stated once throughout (hardened spring steel, bought hardened), and every affected number is
recomputed.

## Need and use

A woodshop needs to know, at the bench and without instruments, whether the gap between two mating
faces is inside the acceptance band or not. The gauge answers one attribute question about a
woodshop joint: is the gap between two mating faces inside the 0.30–0.35 mm acceptance band or not?
It serves glue-up fit checks, panel-joint fit checks, and setup checks between two mating wood
faces. It is a shop-floor attribute gauge, not a laboratory instrument and not a measuring instrument
in the trade-legally relevant sense.

Users are adults doing ordinary woodworking. Building and using it needs a competent amateur with
basic hand-tool skills. It is not designed for children's use, for production-line gauging of many
parts, or for use outdoors or in rain.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Woodshop joint-gap checking: face-to-face gaps at glue-ups, panel joints, and setup checks between two mating wood faces; a hand-held attribute gauge that sorts a gap into PASS or FAIL against the 0.30–0.35 mm band. |
| Required performance | Sort every checked gap into PASS or FAIL against the 0.30–0.35 mm band using the two-blade go/no-go rule, with no interpretation by the user; return a state (acceptable / not acceptable), not a size. |
| Capacity and working envelope | Gaps from 0.00 mm (closed) to about 1.0 mm (clearly out); the blade pair only sorts the 0.30–0.35 mm band. Blade reach 15 mm from the handle face; blade width 12 mm; blade spacing 60 mm. |
| Operating environment | Indoor unheated workshop, about −10 °C to +30 °C; not in rain, not next to a heat source. Thermal drift is computed below and is negligible in this range. |
| Duty cycle | Handheld, occasional use: a few checks per setup, not a production line. No ratcheting, no prying, no hammering; light hand pressure only. |
| Accuracy and tolerances | Acceptance band 0.30 mm to 0.35 mm (0.05 mm wide). Each blade is accepted on its micrometer-measured thickness; the acceptance limits are the measured actuals, not the nominal figures. |
| Available materials and components | Hardened spring-steel shim stock in 0.30 mm and 0.35 mm (C75S/C100S class, EN 10132-4 designation), bought hardened; a handle blank (hardwood or metal) to carry the two blades at fixed spacing. |
| Manufacturing constraints | Blades cut to size and deburred; no grinding of the measuring faces after hardening. Handle slotted or drilled to hold the blades parallel, at 60 mm spacing, perpendicular to the insertion direction. Hand tools only. |
| Maintenance requirements | Wipe clean and dry after use; light oil film on the blades; store flat or hanging. Check blade thickness against the recorded acceptance values every 50 checks or 6 months, whichever comes first. |
| Safety requirements | Low hazard. Blade edges deburred; handle the blades by the handle, not the tips. No moving parts, no spring, no stored energy. |
| Cost constraints | Target under 25 EUR per gauge in materials; shim stock and a handle blank are commodity items, cost dominated by labour. Exact prices to be confirmed at the materials stage. |
| Acceptance criteria | The section "Acceptance criteria" below: GO blade 0.30 mm ±0.01 mm on a micrometer, NO-GO blade 0.35 mm ±0.01 mm, blades parallel within 0.05 mm over 60 mm, and a 0.32 mm test gap admits GO and refuses NO-GO. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Insertion force on a blade, hand pressure | light, about 5 N | short-term |
| Lever on the blade during insertion | none (slip fit, no prying) | — |
| Bending load path | none by design; the blade is not loaded as a lever | — |

The blade is a slip fit in a gap of its own nominal thickness. The user applies only enough force to
slide it; the reading is the insertion state, not a computed force or deflection. There is no lever,
no pry, and no load path through the blade that could bend it into a false reading. This is the
correction to the reviewed revision, which computed a tip deflection and called it "below 0.05 mm";
the review showed that for the old stepped tongue, I = 25 × 0.3³/12 = 0.05625 mm⁴, and a 5 N tip
load at 15 mm gives 5 × 15³/(3 × 210000 × 0.05625) = 0.48 mm [unverified] — the tongue would bend far more than
the band is wide. The blade design removes the problem by not deflecting into the gap at all.

## Size and variants

Controlled dimensions (from `design/parameters.json`): GO blade 0.30 mm, NO-GO blade 0.35 mm, both
12 mm wide and 15 mm exposed beyond the handle face, carried at 60 mm centre spacing. The acceptance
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
workpiece "having to pass one test ( go ) and fail the other ( no-go )" [1]. The GO blade (0.30 mm, lower limit) is admitted
by a gap that passes the lower limit; the NO-GO blade (0.35 mm, upper limit) is refused by a gap
that passes the upper limit. PASS = the gap admits the GO blade AND refuses the NO-GO blade.
FAIL = the gap refuses the GO blade (below band) OR admits the NO-GO blade (above band). The
acceptance limits are the MEASURED blade thicknesses recorded at acceptance, not the nominal
0.30/0.35 figures, so the ±0.01 mm measurement uncertainty cannot silently widen the 0.05 mm band.

## Environment and materials

- Environment: indoor unheated workshop, about −10 °C to +30 °C; not outdoors, not in rain.
- Blade material: hardened spring steel, bought hardened. Spring steel covers "a wide range of
  steels" and these steels are "generally low-alloy manganese , medium-carbon steel or high-carbon
  steel with a very high yield strength" [12] — the property a thin gauge blade needs: it must
  resist bending and keep a wear-resistant measuring edge. The review named the C75S/C100S class to
  EN 10132-4 as the spring-steel designation for shim stock; this pack adopts that designation.
  Shim stock is a recognised commercial form — "High quality shim stock such as laminated shims can
  be bought commercially" [14] — in precisely the thickness range needed.
- The previous revision's soft-annealed 1.2067 bar is withdrawn. It was the wrong material for a
  blade: soft steel wears out of tolerance quickly, and the review found the revision cited hardened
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
  Over the stated range the blade thickness drifts by 0.033–0.039 µm per 10 K and 0.132–0.156 µm per
  40 K for the 0.30 mm blade (0.039–0.046 and 0.154–0.182 µm for the 0.35 mm blade) [unverified]. These are
  three orders of magnitude below the 0.05 mm band and below the ±0.01 mm measurement uncertainty,
  so thermal drift is not a limiting factor. The 20 °C reference-temperature practice for length
  standards [4] is noted; the gauge is accepted against a micrometer, not gauge blocks, so no 20 °C
  correction is applied.
- Wear: wear, not breakage, is the governing failure. Thread-gauge practice is adopted by analogy:
  "the GO gauge wears measurably faster than the NO-GO gauge" [5], because the GO member makes full
  contact every cycle while the NO-GO member only touches the boundary. The GO blade (0.30 mm) enters
  the gap and contacts both faces every check; the NO-GO blade (0.35 mm) only contacts at or above
  the band. The GO blade is the member checked at every interval. The review's source gives a
  practical trigger: "flagging a gauge for closer monitoring or planned replacement once it has
  consumed roughly 70–80% of its allotted wear tolerance" [5]. Each blade is given a wear tolerance
  of ±0.01 mm; the gauge is flagged for replacement once the measured GO blade thickness has moved
  by 0.007–0.008 mm from its recorded acceptance value [unverified].
- Metrology: a caliper cannot set or check limits for a 0.05 mm band — an ordinary 150 mm digital
  caliper has "a rated accuracy of ± 0.02 mm" and "± 0.03 mm" for longer spans [11] — so acceptance
  uses a micrometer. The thimble of an ordinary metric micrometer "has 50 graduations, each being
  0.01 millimetre" [11], a least count of 0.01 mm — one fifth of the band, the finest practical
  shop-floor resolution short of a vernier micrometer, which permits "measurements within 0.001
  millimetre" [11]. Blade thickness is measured with the micrometer at the marked depth and
  recorded; the recorded actuals are the acceptance limits.
- Regulatory: the gauge is outside the Measuring Instruments Directive. Directive 2014/32/EU applies
  to the ten instrument categories in its Annexes (MI-001 to MI-010) [9]; a hand-held two-blade gap
  gauge is not one of them. Member-State prescription is optional and none is assumed for shop-floor
  gap checking. A safety-relevant or trade-legally relevant use is outside this pack and requires
  certified gauges.
- The 0.30–0.35 mm band and the C75S/C100S shim-stock route are the pack's chosen class; they have
  not been verified against a survey of real workshop gaps. The band is a design decision, not a
  measured distribution.
- The 60 mm spacing, 15 mm reach, and 12 mm width are chosen for hand use, not derived from a force
  or stiffness calculation.
- The wear tolerance (±0.01 mm) and the 70–80% replacement buffer are adopted from thread-gauge
  practice by analogy; for a flat blade the wear geometry differs from a thread flank, so the buffer
  is a starting point, not a validated interval.
- No supplier price is cited for the shim stock or handle; the cost constraint (under 25 EUR) is a
  target, and the materials stage must confirm availability and price of 0.30/0.35 mm hardened
  spring-steel shim in the EU.
- The gauge is not calibrated against gauge blocks; it is accepted against a micrometer reading. If
  traceability to a length standard is ever required, that is a separate calibration exercise.

## Acceptance criteria

1. GO blade thickness measures 0.30 mm ±0.01 mm on a micrometer, recorded as the lower acceptance
   limit.
2. NO-GO blade thickness measures 0.35 mm ±0.01 mm on a micrometer, recorded as the upper acceptance
   limit.
3. The two blades are parallel within 0.05 mm over the 60 mm spacing, and perpendicular to the
   insertion direction.
4. Functional test: a test piece with a 0.32 mm gap admits the GO blade and refuses the NO-GO blade.
5. Wear check at interval: the measured GO blade thickness has not moved more than 0.008 mm from its
   recorded acceptance value; otherwise the gauge is flagged for replacement.
6. Release: an independent review is recorded, with no open safety blockers.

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
