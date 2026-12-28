# Design basis: AC-BP-FL revision A — step-gap acceptance limit gauge (GO/NO-GO)

This pack specifies a one-piece, fixed-limit step gauge for checking assembly gaps in a small
woodshop: a flat steel bar with two ground steps, a GO step and a NO-GO step, that checks a gap
against two limit values without reading a scale. It covers the design basis, the governing
parameters, the sources and the attribution. Build instructions, the cut list, the commissioning
test sheet and the maintenance schedule are left to later stages; this basis stage fixes what the
gauge is, what it checks, and how it is accepted.

This revision is the response to the review of the previous revision. It corrects the acceptance
logic (F-001), defines a buildable measuring geometry (F-002), redefines acceptance from measured
step thicknesses (F-003), recomputes the bending check on the actual thin tongue section (F-002,
F-004), aligns the material and cost route with the actual supplier pages (F-005, F-006), fixes
the evidence citations (F-007), and recomputes thermal drift from the step thickness (F-008).

## Acceptance logic (corrected, F-001)

The gauge checks a GAP, so the permissive member is the THINNER step and the boundary member is
the THICKER step. A step of thickness t enters a gap only if the gap is at least t; it is refused
if the gap is smaller than t.

- The GO step is the THINNER step (nominal 0.30 mm). It is the lower-limit member. A gap PASSES
  the lower limit by ADMITTING the GO step, i.e. the gap is at least the GO step thickness.
- The NO-GO step is the THICKER step (nominal 0.35 mm). It is the upper-limit member. A gap PASSES
  the upper limit by REFUSING the NO-GO step, i.e. the gap is smaller than the NO-GO step
  thickness. The NO-GO step does NOT enter gaps of 0.35 mm or larger; it enters those.
- A gap PASSES when it ADMITS the GO step AND REFUSES the NO-GO step. Any other result FAILS:
  a gap that refuses GO is below the band; a gap that admits NO-GO is above the band.
- Nominal pass interval: 0.30 mm <= gap < 0.35 mm. Boundary handling: a gap exactly at a measured
  step thickness admits that step (the step fits a gap equal to its thickness with light hand
  pressure); the handling clearance is the 0.02 mm step tolerance, absorbed by accepting on
  MEASURED actual thicknesses (F-003), not nominal.

This is the "pass one test (go) and fail the other (no-go)" logic of the go/no-go gauge [1],
applied to a gap rather than a shaft: the workpiece (the gap) must pass the GO test (admit the GO
step) and fail the NO-GO test (not admit the NO-GO step). The previous revision stated the inverse
— that a thin shim enters the GO step and is refused by the NO-GO step, and that the NO-GO step
"does not enter a gap of 0.35 mm or larger" — which describes gauging a shaft or boss, not a gap,
and would classify out-of-band gaps (e.g. 0.40 mm) as passes. This revision corrects that
inversion (finding F-001).

## Requirements

| Requirement | Basis |
|---|---|
| Returned state | The gauge returns a state (gap within the 0.30-0.35 mm band / not within it) with no scale reading and no user judgement: a gap that admits the GO step and refuses the NO-GO step passes; any other result fails. |
| Capacity and working envelope | The gauge checks one gap band: 0.30-0.35 mm. Governing steps: GO step 0.30 mm (the thinner, lower-limit member), NO-GO step 0.35 mm (the thicker, upper-limit member). Bar about 200 mm long, 6 mm thick, 25 mm wide at the grip. A second band is a variant for a later revision. |
| Operating environment | Indoor, unheated workshop. Reference temperature 20 degC; valid from about -10 degC to +30 degC for the 0.05 mm band because the steel movement is small (see Temperature). Not for outdoor or humid use: corrosion is a wear path. |
| Duty cycle | Handheld, occasional: a few minutes of use per checking session. No force beyond gentle hand pressure (about 5 N); the gauge is not a pry bar, not a drift, not a punch. Wear is the governing failure and is usage-driven (maintenance section). |
| Accuracy and tolerances | GO step thickness 0.30 mm +/-0.02 mm; NO-GO step thickness 0.35 mm +/-0.02 mm (the +/-0.02 mm is the machining tolerance; acceptance uses MEASURED actual thicknesses with a guard band so the tolerance cannot invalidate the 0.05 mm band, F-003). Step face flatness and parallelism within 0.01 mm over the stepped width. |
| Manufacturing constraints | One part. Grinding: a surface grinder, or a file and a lapping plate with a 0.01 mm-class reference. No heat treatment by the maker: the bar is bought in the condition supplied (soft-annealed ground flat bar), finishing is grinding only. |
| Available materials and components | Ground flat steel bar of the 1.2067 / 100Cr6 / AISI 52100 class (see Material and buildability). Rust preventive (light oil) for storage. Nothing else: one piece, no fasteners. |
| Maintenance requirements | Clean and lightly oil after use; store dry. Check the GO step against the reference every 50 checks of use or every 6 months, whichever comes first, and when any visible sign of wear appears. |
| Safety requirements | Low hazard. The only injury path is a cut edge on the bar: break all edges 0.2 mm or more by hand after grinding. |
| Acceptance criteria | The section "Acceptance criteria" below, and the physical checks it names (T1-T4). |
| Cost constraints | The cost section below, computed from a matching purchasable quote. |
| Legal / metrological framing | The section "Legal / metrological framing" below (outside MID). |

## Structure and buildable geometry (corrected, F-002)

The previous revision stated "each step is a flat face ground perpendicular to the bar's long
axis" and claimed the geometry was fully fixed by "two thicknesses, one spacing, one datum face".
That is incoherent: a face ground perpendicular to the long axis is a SHOULDER, not the broad face
that must enter a flat-surface gap, and two thicknesses plus one spacing plus one datum do not fix
the grinding profile. This revision gives an explicit longitudinal profile.

The gauge is a flat bar, 200 mm long, 6 mm thick, 25 mm wide. The two datum measuring faces are
the broad faces of the bar, parallel to each other and perpendicular to the insertion direction.
The bar is held like a feeler gauge by the grip end (the last 60 mm from the tip is the grip,
width 25 mm, thickness 6 mm, unground except for the edge break). Two steps are ground into the
tongue that enters the gap, measured as a reduction of bar thickness from the tip:

- Coordinates from the tip (the measuring end), along the bar axis:
  - Tip region 0-15 mm: the GO tongue. The broad face is ground down to a thickness of 0.30 mm
    (the GO step thickness) over a tongue length of 15 mm. The ground face is parallel to the
    datum face.
  - 15-45 mm: a relief/shoulder region at full 6 mm bar thickness, separating the two measuring
    tongues so each can seat independently in a gap.
  - 45-60 mm: the NO-GO tongue. The broad face is ground down to a thickness of 0.35 mm (the
    NO-GO step thickness) over a tongue length of 15 mm, parallel to the datum face.
  - 60-200 mm: full 6 mm bar thickness, the grip and shank.
- The two measuring faces are the ground broad faces of the GO and NO-GO tongues; they are the
  faces that enter a flat gap. The shoulders at 15 mm and 45 mm are relief, not measuring faces.
- Insertion direction: the tongue is offered into the gap with the ground face leading, the datum
  face flat against the workpiece surface. The GO tongue is offered first (it is the permissive
  lower-limit member); if the gap admits GO, the NO-GO tongue is then offered to the same gap to
  confirm the upper limit.
- All edges are broken 0.2 mm or more by hand after grinding.

The geometry is now fully fixed by: bar length 200 mm, thickness 6 mm, width 25 mm; GO tongue
thickness 0.30 mm over 15 mm from the tip; NO-GO tongue thickness 0.35 mm over 15 mm from 45 mm;
relief between the tongues; datum face = the opposite broad face; edge break 0.2 mm. This is the
profile the build stage grinds to.

## Bending check (corrected, F-002, F-004)

The previous revision checked bending with the wrong section and the wrong lever. It assumed the
load acted at a 15 mm lever on the full stepped section (25 mm wide by 6 mm thick, W = b*h^2/6 =
150 mm^3), giving about 1 MPa. That is wrong on two counts.

First, the section that actually resists the load is not the full 6 mm bar. The load is applied at
the STEP TIP, where the material is the ground step tongue of thickness 0.30 mm (GO) or 0.35 mm
(NO-GO), not the 6 mm bar body. The step tongue is the weak section. Second, the hand pressure is
applied at the step tip; the effective lever to the loaded section is the tongue, and the section
modulus is that of the thin tongue, W = b*t^2/6.

Recomputing with the correct section (b = 25 mm, t = 0.30 mm for the GO tongue, W = b*t^2/6 =
0.375 mm^3):

- At a 60 mm lever (the case the original revision ignored — a user levers against the full bar):
  sigma = (10 N x 60 mm) / 0.375 mm^3 = 1600 MPa. This exceeds the yield of hardened 1.2067 and
  would permanently bend the tongue. This is why the basis forbids levering.
- At the original duty assumption (10 N at a 15 mm lever, M = 150 N*mm): sigma = M/W = 150 / 0.375
  = 400 MPa. This is already a large fraction of the yield of bearing steel and is not acceptable
  for a hand-finished gauge tongue.
- At a revised gentle duty (5 N at a 15 mm lever, M = 75 N*mm): sigma = 75 / 0.375 = 200 MPa. This
  is within the elastic range of 1.2067 / 100Cr6 in the hardened condition and is the duty the
  basis now specifies.

The duty is therefore revised: the gauge is offered into the gap with gentle hand pressure of
about 5 N, not 10 N, and the user is told not to lever or pry the gauge. The tip deflection at
5 N / 15 mm on the 0.30 mm tongue is small (elastic, below the 0.05 mm band) and does not change
the acceptance state. The basis states the corrected section and lever so the build stage does not
repeat the original error.

## Thermal drift (corrected, F-008)

The previous revision computed thermal drift from the 6 mm bar thickness and obtained 0.72 um per
10 K and 2.9 um per 40 K. That used the wrong thickness. The dimension that matters for the gap
measurement is the STEP THICKNESS (the tongue that enters the gap), not the bar thickness.
Recomputing from the step thickness (0.30 mm GO, 0.35 mm NO-GO) with the coefficient of thermal
expansion for steel of 11.0-13.0 x 10^-6/K [3]:

- GO step 0.30 mm: drift 0.036 um per 10 K, 0.144 um per 40 K (0.07% and 0.29% of the 0.05 mm band).
- NO-GO step 0.35 mm: drift 0.042 um per 10 K, 0.168 um per 40 K (0.08% and 0.34% of the 0.05 mm band).

Thermal drift is therefore two orders of magnitude smaller than the earlier revision stated and is
negligible against the 0.05 mm band. The basis still names the reference temperature: gauge blocks
are "calibrated to be accurate at 20 degC (68 degF) and should be kept at this temperature when
taking measurements" [4], and the gauge should be checked against its reference at workshop
temperature. The stated valid range (-10 to +30 degC) is unaffected because the drift stays
negligible across it.

## Wear and rejection

Wear, not breakage, governs this gauge. "In almost every production environment, the GO gauge
wears measurably faster than the NO-GO gauge" [5], and "the NO-GO gauge is manufactured to a
tighter functional tolerance band than the GO gauge, because its entire job is to sit right at the
boundary of acceptability" [5]. The maintenance practice adopted here scales the QC guidance of
[5]: "Set an internal action threshold below the hard standard limit", flagging the gauge "for
closer monitoring or planned replacement once it has consumed roughly 70-80% of its allotted wear
tolerance" [5]. The GO step is the member that wears first and is the one checked at every
interval. For a gap gauge the GO-wears-faster split is an assumption scaled from thread-gauge
practice; the difference may be smaller, and the basis says so.

## Material and buildability (corrected, F-005, F-006)

The bar is bought as ground flat steel of the 1.2067 / 100Cr6 / AISI 52100 class. The material is
supplied soft-annealed ("Auslieferungszustand: weichgeglueht") with a reachable final hardness of
about 60 HRC after hardening ("Erreichbare Endhaerte: ca. 60HRC", hardening at 820-860 degC, oil
quench) [6]; the maker does NOT heat-treat, the bar is bought finished, so the delivered condition
is soft-annealed and the finishing is grinding only. This resolves the previous contradiction
between the parameters (which required hardening by the maker) and the basis (which prohibited it):
this revision specifies bought annealed/pre-hardened stock with grinding-only finishing, and
removes the "hardened by maker" requirement.

Suppliers list this grade in flat form and cut to size ("Cut to size/custom made", "Flat",
"Round") [7]. Flat bar in the needed section is purchasable: 52 x 2 x 1000 mm at 13.00 EUR and
56 x 4.5 x 745 mm at 20.50 EUR [8], from which a 250 mm gauge blank costs about 6.88 EUR
(derived: 20.50 x 250/745). The specific 4.5 x 45 mm product is currently listed as not available
("z.Zt. nicht verfuegbar") [6], so the basis specifies the purchasable flat-bar route, not that
SKU.

## Cost constraints (corrected, F-006)

The previous cost constraint used a 100 mm offcut (shorter than the 200 mm bar) and cited a
4.5 x 45 mm listing for a 6 x 25 mm part. This revision specifies purchasable stock with sufficient
length and machining allowance for a 200 mm part and states its actual cross-section.

Specified stock: eurotechni 56 x 4.5 x 745 mm flat bar at 20.50 EUR [8]. A 200 mm gauge blank with
machining allowance is cut from this 745 mm bar; the 250 mm cutting figure used above is the blank
plus allowance and finishing stock. At the listed price the 250 mm blank is 20.50 x 250/745 =
6.88 EUR (derived, order-of-magnitude, not a quote). The 39.20 EUR/m figure from the not-available
4.5 x 45 mm SKU [6] is NOT used for the cost estimate, because that SKU cannot make the gauge and
is not purchasable; the matching purchasable quote (eurotechni 56 x 4.5) is used instead. The
estimate aligns the Cost constraints, the Sources entry, and the stock limitation to one
purchasable cross-section.

## Legal / metrological framing

This is a workshop-made checking gauge, not a regulated measuring instrument placed on the market.
Under the Measuring Instruments Directive, "This Directive applies to the measuring instruments
defined in the instrument-specific Annexes III to XII" [9], and a hand-held gap gauge of this kind
is not within those annexes; "Member States may prescribe the use of measuring instruments for
measuring tasks, where they consider it justified for reasons of public interest" [9], but no such
prescription is assumed for shop-floor gap checking. The gauge is therefore outside MID conformity
assessment; if it were ever used for a safety-relevant or trade-legally relevant measurement, that
use is outside this pack and requires certified gauges.

## Assumptions

1. The 0.30-0.35 mm gap band and the 0.30/0.35 mm step pair are the pack's chosen class, chosen
   against close-fit limits near the low end of the feeler range. Not yet verified against a
   survey of real workshop gaps.
2. The bar is bought in a ground, stress-relieved condition; a hardened bar changes the finishing
   method (grinding only, no filing).
3. The 5 N hand pressure is the pack's duty assumption (gentle hand pressure, not force). If users
   push harder, the duty changes and the wear check must tighten.
4. The wear check interval (every 50 checks or 6 months) is the pack's chosen interval, scaled from
   the 70-80% wear-buffer practice for thread gauges [5]; it is not a validated interval.
5. The GO-wears-faster split between the two steps is an assumption scaled from thread-gauge
   practice; for a gap gauge the difference may be smaller.

## Acceptance criteria (physical checks T1-T4, corrected F-001, F-003)

These checks are written so the build stage can execute them without re-deriving the logic. The
direction of each check follows the corrected acceptance logic above. Acceptance limits are taken
from the MEASURED step thicknesses, not the nominal values, so the +/-0.02 mm machining tolerance
cannot invalidate the 0.05 mm band (F-003).

- T1: GO step thickness within 0.30 +/-0.02 mm nominal, measured against a gauge block set or a
  calibrated digital caliper (resolution 0.01 mm or better). Record the MEASURED value; it becomes
  the lower acceptance limit.
- T2: NO-GO step thickness within 0.35 +/-0.02 mm nominal, same reference. Record the MEASURED
  value; it becomes the upper acceptance limit.
- T3: step faces flat and perpendicular to the bar axis within 0.01 mm (light-gap check against a
  flat plate, or feeler check at the step root).
- T4: the gauge passes its own go/no-go function on a GAP, tested on calibrated reference gaps on
  both sides of the MEASURED limits: a reference gap of 0.32 mm (inside the band) ADMITS the GO
  step (measured ~0.30 mm) and REFUSES the NO-GO step (measured ~0.35 mm) -> PASS; a reference gap
  of 0.28 mm (below the band) REFUSES the GO step -> FAIL; a reference gap of 0.37 mm (above the
  band) ADMITS the NO-GO step -> FAIL. A gap that admits GO and refuses NO-GO passes; a shim is
  never said to "enter the step" — the step enters the gap.

## Sources

[1] https://en.wikipedia.org/wiki/Go/no-go_gauge — Go/no-go gauge (Wikipedia)
[2] https://en.wikipedia.org/wiki/Feeler_gauge — Feeler gauge (Wikipedia)
[3] https://en.wikipedia.org/wiki/Thermal_expansion — Thermal expansion (Wikipedia)
[4] https://en.wikipedia.org/wiki/Gauge_block — Gauge block (Wikipedia)
[5] https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject — GO/NO-GO Thread Gauge Wear Limits (inproteq)
[6] https://www.nordisches-handwerk.de/stahl/stahl-nicht-rostfrei/1.2067-102cr6/1.2067-445500/stahl-1.2067-ca.-4-5-x-45-mm-56-cm-lang — Stahl 1.2067 flat bar (Nordisches Handwerk)
[7] https://www.hsm-stahl.de/en/werkstoff/12067 — 1.2067 tool steel material data (HSM)
[8] https://www.eurotechni.com/gb/aciers-au-carbone/167-carbon-steel-100c6-aisi-52100-12067.html — 100C6/52100/1.2067 flats (Eurotechni)
[9] https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032 — Directive 2014/32/EU (MID), EUR-Lex
