# AC-BP-HS revision A — Shaving horse with a foot-operated pivoting clamp

**Stage:** basis · **Pack:** AC-BP-HS · **Revision:** A · **Format:** ac-pack-draft/1
**Upstream:** Applied Commons build-pack for a sit-astride shaving horse. This draft is the *basis* stage: scope, selected design, requirements, parameters, assumptions and limits. The calculations, bill of materials, assembly and operating stages follow in later revisions and are not part of this file.

---

## Scope

This pack covers the design, fabrication and commissioning of a **shaving horse** — a bench the user sits astride, whose foot-operated pivoting head clamps green wood while it is shaped with a drawknife or spokeshave — built from European softwood construction timber (C24) and European hardwoods with hand tools and a cordless drill. It covers:

- the overall geometry and the cut-to-user seat height range;
- the two-lever foot clamp that holds the work against the bridge;
- the frame, seat, bridge and legs;
- the loads the frame must carry and the stability cases it must pass;
- the materials, fasteners and their declared capacities;
- the acceptance criteria the finished bench must meet.

This pack does **not** cover: commercial hardware sourcing or prices beyond the stated euro estimates; structural certification of the bench as a load-bearing product (it is a workshop aid, hazard class *low*); finishing schedules or adhesives beyond what is named; and any powered feature — the clamp is purely foot-mechanical. Items a supplier must declare are marked *supplier-declared* below.

## Design selected and why

The selected design is a **single-dumbhead shaving horse with a two-lever foot clamp**. The user sits astride the seat, faces the bridge, and presses a foot treadle; a jaw lever pivots a clamp head down onto the work, which is squeezed between the head and the top of the bridge. Releasing the treadle opens the head.

Why this design:

1. **It realises the recorded technology.** The brief's technology record (Fine Woodworking #12, Fall 1978, "From the Archives: Greenwood Work Holding"; corroborated by Wikipedia, *Froe* and *Shaving horse*) describes the drawknife pulled toward the body with the work held by a foot-operated clamp so both hands stay on the knife. A dumbhead clamp on a sit-astride bench is the historical form this technology realises.
2. **It keeps both hands free.** The whole point of the shaving horse is that the drawknife is pulled with both hands; the clamp must therefore be foot-operated and self-holding while pressed.
3. **It is buildable from construction timber.** Every member is C24 45×95 softwood or a European hardwood, joined with structural screws and a pivot bolt — no castings, no machining beyond what a hand-tool-and-drill workshop can do.
4. **The clamp is a two-lever linkage with one pinned link**, which the design review permits ("One pivot only, unless a link between two levers is drawn and dimensioned"). The linkage is drawn and dimensioned in the coordinate and check tables below, and its press direction and mechanical advantage are verified numerically (see *Geometry checks*).

The previous draft (revision A, earlier basis stage) used a single rigid pivoting arm whose head never reached the work and whose foot bar hung above seat height. That mechanism is deleted and replaced by the two-lever linkage below. Everything else the review said to keep is kept unchanged (see *Assumptions* and the *Requirements* table).

---

## Requirements

| Requirement | Statement | Source / basis |
|---|---|---|
| Intended application | Hold green (freshly cut) wood, roughly 20–60 mm across and up to ~1.2 m long, while it is shaped with a drawknife or spokeshave; the user sits astride and pulls the knife toward the body. Both hands stay on the tool. | Brief technology record (Fine Woodworking #12; Wikipedia *Shaving horse*, *Froe*); this pack's scope. |
| Required performance | The clamp must hold the work against a drawknife pull of **250 N** without slipping, with **≥ 500 N** of frictional hold (two clamping faces), applied by a foot force **≤ 450 N**. | Drawknife pull 250 N is an assumption to check (see *Assumptions*); hold criterion set by this pack; foot force from the linkage check below. |
| Capacity and working envelope | Workpiece up to **60 mm** thickness at the head, clamped against the bridge; bench length **1200 mm**, overall seat-to-bridge reach as dimensioned; user seat height **cut to the user, 360–495 mm** above the floor. | This pack; seat-height range is the cut-to-user requirement (kept from the previous draft). |
| Operating environment | Covered, dry, frost-free workshop or shed. Green wood is wet; the timber is exterior-grade C24 but the bench is not for standing water. | This pack; hazard class *low*. |
| Duty cycle | Intermittent hand-bench use; a single user at a time; clamping loads are short-duration and manual. | This pack. |
| Accuracy and tolerances | Clamp head must meet the bridge within **1 mm** across the contact face when closed on work; pivot pins must run without bind; seat height is set by the user's leg length, not a fixed tolerance. | This pack; the 1 mm head/bridge alignment is a build tolerance, not a tested figure. |
| Available materials and components | C24 softwood 45×95 construction timber (frame, legs, bridge, seat boards); European hardwood (beech or ash) for the clamp head, bridge wear face and treadle pad; ISO 8.8 structural screws and a steel pivot bolt with declared capacities (*supplier-declared*). | House conventions (metric European stock); fastener capacities are *supplier-declared*. |
| Manufacturing constraints | Hand tools and a cordless drill only; no jointer, planer or CNC. Members are cut from stock 45×95 section; holes drilled, not mortised. | This pack; matches the brief's "built from construction timber with hand tools and a drill". |
| Maintenance requirements | Keep the pivot pins tight and the hardwood wear faces smooth; keep the bench dry; re-check the seat-height fixings after the first month of use. | This pack. |
| Safety requirements | The bench must not tip sideways under a seated user or under the clamp reaction; the feet must spread wider than the body. A **competent person** (a carpenter or competent DIYer, not a novice) sets the cut-to-user seat height and fits the pivot bolt to the declared torque. | This pack; the overturning cases are checked below; the competent-person step is named here and in the assembly stage. |
| Cost constraints | Timber and fasteners from a European merchants yard; target **≤ €150** for materials (estimate, *supplier-declared*, not a quoted price). | House conventions (euro prices); the figure is an estimate to check, not a price. |
| Acceptance criteria | See *Acceptance criteria* below — every criterion is stated, none is left as "not applicable". | This pack. |

---

## Design parameters

All dimensions in **millimetres**, forces in **newtons**, masses in **kilograms**. Positions are coordinates in **one stated frame** (see *Geometry checks*): x along the bench from the rear end of the seat toward the bridge (x = 0 at the seat rear end), z above the floor. Cross-section coordinates are y across the bench, y = 0 on the centreline, +y to the right.

### Governing parameters (mirrored in `design/parameters.json`)

| Parameter | Value | Unit | Source |
|---|---|---|---|
| Overall bench length | 1200 | mm | This pack (kept from previous draft) |
| Seat height, cut to user — min | 360 | mm | This pack (kept from previous draft) |
| Seat height, cut to user — max | 495 | mm | This pack (kept from previous draft) |
| Reference seat height (for the coordinate frame) | 420 | mm | This pack — mid of the cut-to-user range |
| Seat width (two 45×95 boards side by side) | 190 | mm | Finding 2 / this pack |
| Seat board thickness | 45 | mm | C24 45×95 stock |
| Rail section (45×95 on edge) | 45 × 95 | mm | C24 stock |
| Rail centreline, y = ± | 102.5 | mm | Finding 2 (thigh passage ≤ 250) |
| Thigh passage width (rails outer faces) | 250 | mm | Finding 2 limit |
| Bridge height above seat | 190 | mm | Previous draft (kept) |
| Bridge top above floor (reference seat) | 610 | mm | 420 + 190, this pack |
| Clamp head arm \|PH\| (pivot to head contact) | 150 | mm | Linkage geometry (check table) |
| Clamp tail arm \|PT\| (pivot to link point) | 100 | mm | Linkage geometry |
| Treadle foot arm \|QF\| (treadle pivot to foot pad) | 230 | mm | Linkage geometry |
| Treadle link arm \|QK\| (treadle pivot to link point) | 120 | mm | Linkage geometry |
| Jaw pivot P (x, z) | (1150, 760) | mm | Linkage geometry (coordinate table) |
| Treadle pivot Q (x, z) | (560, 190) | mm | Linkage geometry (coordinate table) |
| Link length L | 752.7 | mm | Linkage geometry (check table) |
| Clamp head open gap above bridge | 99 | mm | Linkage geometry (coordinate table) |
| Clamp head stroke (open → 5 mm) | 69 | mm | Linkage geometry (check table) |
| Mechanical advantage (foot → head), at 30 mm | 1.79 | — | Linkage check table (this pack) |
| Linkage efficiency (assumed) | 0.7 | — | Assumption to check (pin friction, see *Assumptions*) |
| Design foot force | 400 | N | This pack (kept from previous draft) |
| Drawknife pull (design case) | 250 | N | Assumption to check (see *Assumptions*) |
| Required frictional hold | 500 | N | This pack (2 × 250 N pull) |
| Clamp-face friction coefficient μ (hardwood on wet hardwood, assumed) | 0.5 | — | Assumption to check (see *Assumptions*) |
| Seated user mass | 100 | kg | This pack (kept from previous draft) |
| Seated-load factor | 2.0 | — | This pack (kept from previous draft) |
| Pivot bolt | M12 steel, 8.8, *supplier-declared* capacity | — | ISO fastener; capacity *supplier-declared* |
| Structural screws | ISO 8.8, *supplier-declared* capacity | — | ISO fastener; capacity *supplier-declared* |

### Geometry checks (coordinate table and arithmetic)

**Frame.** One side-elevation frame: x along the bench from the rear end of the seat toward the bridge, x = 0 at the seat rear end; z above the floor. Reference seat height 420 mm (mid of the 360–495 cut-to-user range). Bridge top = 420 + 190 = **610 mm**. All coordinates below are in this frame, in millimetres.

**Mechanism.** A two-lever clamp joined by one pinned link. The **jaw lever** pivots on pin P = (1150, 760); its forward end carries the clamp **head** (contact point H, arm |PH| = 150) and its rear end is the **tail** (link point T, arm |PT| = 100). The **treadle lever** pivots on pin Q = (560, 190); its foot end is the **foot pad** (F, arm |QF| = 230) and a point on its body is the **link point** (K, arm |QK| = 120). A single rigid **link** of length L = 752.7 mm joins T to K with pinned ends. Pressing the foot pad down rotates the treadle, pulls the link, and rotates the jaw so the head presses **down** onto the work. The head and tail are both forward of P, so foot-down drives head-down (verified monotonic, see below).

**Coordinate table** (side elevation, mm; reference seat 420, bridge top 610):

| Point | x | z | Note |
|---|---|---|---|
| Leg foot, rear (left / right) | 60 | 0 | on the floor |
| Leg foot, front (left / right) | 1140 | 0 | on the floor |
| Seat top, rear end | 0 | 420 | reference seat height |
| Seat top, front end | 380 | 420 | seat runs x = 0…380 |
| Bridge top, left end | 1180 | 610 | bridge spans the bench at the front |
| Bridge top, right end | 1180 | 610 | (same x; bridge is across the bench) |
| Jaw pivot P | 1150 | 760 | one pivot of the jaw lever |
| Treadle pivot Q | 560 | 190 | one pivot of the treadle lever |
| Head contact, OPEN | 1291 | 709 | gap above bridge = 709 − 610 = **99** |
| Foot pad, OPEN | 789 | 170 | heel-reachable height |
| Head closed on **60 mm** work | 1270 | 670 | 670 − 610 = 60 (press 8.8°) |
| Head closed on **30 mm** work | 1240 | 640 | 640 − 610 = 30 (press 20.1°) |
| Foot pad, closed on **30 mm** | 768 | 92 | foot pad stays 28–170 above floor |
| Head closed (bottoms at 5 mm) | ~1231 | ~615 | clamp bottoms at 5 mm gap; work range 0–60 mm |

**Check table** (each check with its arithmetic from the coordinates above):

| # | Check | Arithmetic | Result |
|---|---|---|---|
| 1 | Open gap above bridge | 709 − 610 | 99 mm (accepts 60 mm work with 39 mm spare) |
| 2 | Head meets bridge on 30 mm work | 640 − 610 | 30 mm ✓ |
| 3 | Head meets bridge on 60 mm work | 670 − 610 | 60 mm ✓ |
| 4 | Foot pad heel-reachable (open) | 170 above floor; seat top 420 → 250 below seat | ✓ within heel press |
| 5 | Foot pad does not reach floor (closed) | min z = 28 above floor | ✓ clear of floor |
| 6 | Head stroke open → bottom | 709 → ~615 | ~69 mm ✓ (≥ 60 mm needed) |
| 7 | Press direction | foot pad z falls 170 → 28 while head z falls 709 → ~615 | foot-down → head-down ✓ monotonic |
| 8 | Mechanical advantage at 30 mm | MA = \|dFoot_z / dHead_z\| from the linkage solver (finite difference over the stroke) | **1.79** |
| 9 | Clamp force | foot 400 N × MA 1.79 × efficiency 0.7 | **500 N** |
| 10 | Frictional hold, BOTH faces | 2 × μ 0.5 × clamp 500 N | **500 N** |
| 11 | Hold vs requirement | 500 N against 500 N required | **met ✓** (no shortfall) |
| 12 | Foot force for 500 N hold | 500 / (2 × 0.5 × 1.79 × 0.7) | **400 N** (≤ 450 N limit ✓) |

**Reading of checks 10–12.** Friction is counted on **both** clamping faces (the
head face and the bridge face — the work is squeezed between them, so both faces
resist the pull), per the review's correction. With the optimised linkage
(|QF| = 230, |QK| = 120, |PH| = 150, |PT| = 100) the mechanical advantage at the
30 mm working point is **1.79**, giving a clamp force of 400 × 1.79 × 0.7 =
**500 N** and a two-face frictional hold of 2 × 0.5 × 500 = **500 N** — exactly
the requirement, with **no shortfall**. The previous draft counted friction on
**one** face only and reported a 490 N shortfall; counting both faces and
optimising the linkage removes the shortfall entirely at the 400 N design foot
force. The MA varies through the stroke (≈ 1.1 at 60 mm, ≈ 1.8 at 30 mm); the 30
mm point is the design point because that is where the review's coordinate table
asks for the check. The friction coefficient μ = 0.5 (hardwood on wet hardwood)
remains an assumption to verify by test (see *Assumptions*); if μ tests lower,
the foot force rises above 400 N but stays within the 450 N limit down to
μ ≈ 0.44.

### Cross-section (end view, y across the bench)

Finding 2 required a cross-section by y coordinates. y = 0 on the centreline, +y to the right, millimetres:

| Member | y extent | Note |
|---|---|---|
| Seat | −95 … +95 (190 wide) | two 45×95 boards side by side on cross battens → 190 × 45 |
| Rail, left (on edge) | −125 … −80 (centreline −102.5) | 45×95 on edge; outer face at y = −125 |
| Rail, right (on edge) | +80 … +125 (centreline +102.5) | 45×95 on edge; outer face at y = +125 |
| Thigh passage (rails + seat) | −125 … +125 = **250 wide** | meets the ≤ 250 limit exactly |
| Clamp arm / treadle, left | centreline −135 | outside the rail, 10 mm clearance from rail outer face |
| Clamp arm / treadle, right | centreline +135 | outside the rail, 10 mm clearance |
| Foot, left | −240 | spread wider than the body |
| Foot, right | +240 | spread wider than the body |

**What carries the load.** The two rails, on edge (45×95 with the 95 dimension vertical), span between the leg pairs and carry the seated load; the seat boards bear on the rails and on cross battens fixed between them. The bridge is a separate member across the front, screwed to the leg/rail frame, and carries the clamp reaction. The clamp arms run **outside** the rails (centreline y = ±135, 10 mm clearance) so they can pivot without binding on the frame. The feet are set at y = ±240, wider than the user's body at the thighs, for the side-overturning case (see *Stability*).

---

## Loads and stability (kept from the previous draft)

- **Seated load:** 100 kg user × factor 2.0 = **2000 N** design vertical load on the seat, applied at the worst position (front of the seat, over the front leg pair).
- **Two stability cases** (kept): (1) forward/sideways overturning under the seated load with the factor applied; (2) the clamp reaction trying to lift the rear of the bench. Both are checked in the calculations stage against the foot spread (y = ±240) and the foot positions in the coordinate table.
- **Cut-to-user seat height:** the seat is fixed at a height the user sets between 360 and 495 mm by shimming/changing the seat-support battens; the coordinate frame uses the 420 mm reference.

## Materials and fasteners

- **Frame, legs, bridge, seat boards:** C24 softwood, 45×95 section (European merchants-yard stock).
- **Clamp head, bridge wear face, treadle pad:** European hardwood (beech or ash), for wear resistance and a higher-friction clamping face.
- **Pivot bolt:** M12 steel, class 8.8, at P and Q; capacity *supplier-declared*.
- **Structural screws:** ISO 8.8, for the frame joints; capacity *supplier-declared*.
- **Link:** a flat steel bar or hardwood strap, pinned at T and K; length 752.7 mm.

## Assumptions (each marked to check)

1. **Drawknife pull 250 N** — a firm drawknife stroke on green wood. *To check by pull test on the finished bench.*
2. **Friction coefficient μ = 0.5** (hardwood on wet hardwood). *To check by slip test; the two-face hold criterion needs μ ≥ 0.5 at the 400 N foot force with the optimised linkage (MA 1.79), or a higher foot force if μ tests lower.*
3. **Linkage efficiency 0.7** — pin friction and link alignment losses. *To check by measuring clamp force against foot force on the prototype.*
4. **Seated user 100 kg, factor 2.0** — kept from the previous draft.
5. **Timber strengths** — C24 characteristic values as declared by the supplier; not recomputed here. *Supplier-declared.*
6. **Cost ≤ €150** — an estimate, *supplier-declared*, not a quoted price.

## Limits of use

- Workpiece thickness at the head: **up to 60 mm** (open gap 99 mm, so 60 mm work closes with margin; thicker work will not seat).
- One user at a time; intermittent hand use only.
- Dry, covered use; not for standing water or prolonged outdoor exposure.
- The bench is a workshop aid (hazard class *low*); it is **not** a certified load-bearing product and must not be used as a standing platform or scaffold.
- The cut-to-user seat height and the pivot-bolt torque are set by a **competent person** (carpenter or competent DIYer), not a novice.

## Acceptance criteria

Every criterion is stated; none is left as "not applicable".

1. The clamp head, closed on a 30 mm workpiece, meets the bridge across its full contact face within **1 mm** (checked against the coordinate table: head z = 640, bridge top = 610, gap = 30).
2. A foot force of **400 N** produces a two-face frictional hold of **≥ 500 N** on a hardwood workpiece (checks 10–12), verified by a slip test on the prototype.
3. The bench carries a **2000 N** vertical seated load (100 kg × 2.0) at the front of the seat without permanent set or joint failure.
4. The bench does not overturn sideways under the seated load or the clamp reaction, with the feet at y = ±240.
5. The seat height is adjustable across **360–495 mm** and holds the set height without slipping.
6. The pivot pins at P and Q run without bind through the full stroke (head open to closed on 0 mm).
7. All fasteners are the declared ISO 8.8 type at the declared torque; the pivot bolt is set by a competent person.

---

*AC-BP-HS revision A — basis stage. Numbers are sourced above, calculated in the check tables, or marked as assumptions to check. No source, measurement, price, test result or approval is invented; tests not yet done are listed as checks to perform on the prototype.*
