# AC-BP-TC revision A — risk assessment

Scope: building, using and maintaining a wall-hung tool cabinet on a French
cleat. Hazard level: **medium**. The cabinet stores tools at waist height on
a wall; its hazards come from the tools used to build it, from the wall
fixings pulling out, and from the cabinet being used as something it is not.
Likelihood (L) and severity (S) are rated 1 (low) to 3 (high) before and
after controls. The ratings are a drafting judgement that the independent
review should check.

Pack: **AC-BP-TC revision A** ("Wall-hung tool cabinet on a French cleat").
Calculations and governing capacities are in
`engineering/calculations/results.md`; this assessment covers the build,
use and maintenance phases only.

## Hazard table

| # | Hazard | Phase | L x S before | Controls in this pack | L x S after |
|---|---|---|---|---|---|
| 1 | Saw cuts and kickback when cutting the cleats and panels | build | 2 x 3 | clamp the work, blade guard, keep hands behind the line, eye and hearing protection (assembly instructions, "Before you start") | 1 x 3 |
| 2 | Drill or driver slipping, bit snapping when fixing the cleats | build | 2 x 2 | pilot holes of the specified size, correct bit, clamp the parts; the HBS 8 x 160 is driven, not screwed by hand | 1 x 2 |
| 3 | Dust from sanding and cutting plywood and MDF | build | 2 x 2 | dust mask (FFP2), ventilation, vacuum instead of sweeping | 1 x 2 |
| 4 | Lifting the cabinet up to the cleat (manual handling) | build | 2 x 2 | one person hangs the cabinet; it weighs about 12.5 kg empty plus contents, but the hang is a lift to shoulder height — two people recommended above 15 kg loaded | 1 x 2 |
| 5 | Wall fixings pull out; cabinet falls onto a person or a foot | use | 2 x 3 | tension path modelled as the cleat/spacer couple (about 310 mm arm, about 247 N outward, at most 160 N per timber fixing); fixings are ETA-declared (HBS 8 x 160, ETA-11/0030) with gamma_M = 1.3; governing tension utilisation 0.12; proof load 1.5 x service (about 485 N) held 60 s before loading; installer confirms stud positions before fixing | 1 x 3 |
| 6 | Overload: contents exceed the stated 20 kg, or the cabinet is loaded beyond the dynamic assumption | use | 2 x 3 | duty limit stated in the operating guide (20 kg contents, doors open); the 2.0 dynamic factor covers door-slam and tool-drop; calculations with partial factors; proof-load test in the assembly instructions; the cabinet is not a platform, seat or grab point | 1 x 3 |
| 7 | Cabinet knocked or pulled off the wall by a trolley or a person leaning | use | 1 x 3 | the cleat/spacer couple resists rotation; the spacer strip bears against the wall; the operating guide prohibits hanging anything off the cabinet or pulling on it | 1 x 3 |
| 8 | Used as a step, seat or grab point; falls | misuse | 2 x 3 | operating guide prohibits it explicitly (parameters: not_a_platform = true); the 20 kg duty limit and the proof load are stated so a misuse is visible before it is loaded | 1 x 3 |
| 9 | Fixings loosen over time; sudden release | use | 1 x 2 | maintenance checks: screws tight, cleat bearing clean, no splits at the fixings; the ETA declared capacities include the installation rules (hef, edge distances, pre-drill) | 1 x 1 |
| 10 | Substrate not as assumed: hollow block, perforated brick or aerated concrete | build/use | 2 x 3 | the pack covers solid masonry, concrete and timber framing only; hollow block and similar are excluded (tension SWL 378 N is under half the concrete value, no verifiable tension model); grouted-cell construction, structural-element fixing or load reduction with competent-person assessment is required there | 1 x 3 |
| 11 | Splinters and sharp edges on the cut 45 deg cleat faces and panel edges | use | 2 x 1 | break the sharp 45 deg edges with a plane or sanding block (assembly instructions); round over accessible panel edges | 1 x 1 |
| 12 | Tools stored overhead fall out when doors are opened or the cabinet is bumped | use | 2 x 2 | doors are full-height and close flush; the operating guide states the cabinet is for hand tools, not for stacking heavy items on the doors or top | 1 x 2 |

## The risks that matter most

Item 5 (fixings pulling out) is the one that governs the design. It is the
only hazard where a calculation — not a procedure — is the control: the
tension path is the cleat/spacer couple at about 310 mm, the outward force
is about 247 N (upper bound 638 N with the bevel), and the worst-case fixing
force is about 160 N against a head pull-through design capacity of 1364 N
(utilisation 0.12; withdrawal design capacity 3636 N, utilisation 0.04). The proof load of 1.5 x service (about 485 N,
held 60 s) is the on-site verification that the installation matches the
model.

Item 10 (substrate) is the one that changes the answer entirely. The pack
covers concrete, solid masonry and timber framing. Hollow block, perforated
brick and aerated concrete are **not** covered and must not be fixed into
without a competent-person assessment.

Item 6 and item 8 (overload and misuse) share one control: the operating
guide states the duty limit and the proof load, and prohibits the cabinet
being used as a step, seat or grab point. A user who ignores the guide can
still overload it; the 2.0 dynamic factor and the 1.5 proof load give margin
for normal misuse, not for deliberate abuse.

## Residual risk

The residual risk is acceptable for a wall-hung cabinet in a workshop or
garage. Items 5, 6, 7, 8 and 10 stay at L x S after controls because the
consequence of a fall from the wall is head or foot injury regardless of how
well the fixings are specified; the controls reduce the likelihood, not the
severity. That is the honest position: a wall-hung loaded cabinet cannot be
made safe by calculation alone, only by installation quality and by the
operating limits stated in the guide.

## Regulatory position

There is nothing to certify under product regulations for a cabinet built
for one's own use. A cabinet made for sale would need the seller to consider
EU general product safety duties (GPSR), and the wall fixings would fall
under the relevant national rules for post-installed anchors in masonry or
concrete — outside this pack.

## What this assessment does not cover

- The wall itself. The assessment assumes the substrate is sound, the studs
  are sound timber, and the masonry or concrete is of at least the assumed
  class. A crumbling wall or a cracked stud is a different hazard and needs
  a different assessment.
- Seismic or blast loading. Not considered; the pack is for indoor domestic
  or workshop use.
- The tools stored inside. Their hazards (sharp, heavy, powered) are the
  user's, not the cabinet's.
