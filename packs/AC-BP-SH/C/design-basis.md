# Design basis: AC-BP-SH revision C

AC-BP-SH revision C, basis stage — "Sawhorse pair, screwed trestle with a replaceable beam". Drafted 2026-12-27 for independent review. This basis keeps everything pack review 15 of revision B did not question, settles the findings that fall at the basis stage, and records the rest in the job's gaps.

## Scope

This pack covers the basis for a pair of sawhorses that holds timber and sheet material for marking out, crosscutting, ripping and breaking down sheets, and holds assemblies too large for the bench. It settles the need and use, the requirements, the selected form, the duty, the governing parameters with units and sources, the assumptions, and the limits of use.

It leaves to suppliers and to other documents and stages: retail material sourcing and prices (`materials/procurement.md`, `materials/prices.csv`), the detailed drawings (SH-001 to SH-005), the structural calculations (`engineering/calculations`), the acceptance tests (`commissioning/acceptance-tests.md`), and the operating and maintenance guides (`operation/`). The loads are engineering judgement for a workshop sawhorse; no product standard for sawhorses was found, so none is cited.

## Design selected

A trestle: a replaceable beam on two end frames (SH-001). It is selected because it meets the manufacturing constraints (hand-held tools only, one 15-degree angle, no compound cuts), makes the beam a replaceable wearing part because it is cut into in use, and routes the along-beam working force down the plywood web to the spreaders so the legs act as short cantilevers rather than long ones. It is built from the same materials and tools as the workbench (AC-BP-WB revision B) and is used as a pair.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Holding timber and sheet material for marking out, crosscutting, ripping and breaking down 2440 x 1220 sheets; holding assemblies too large for the bench. Used as a pair. |
| Required performance | Carries the duty below with every strength and stiffness check at a utilisation of 1.0 or less; does not rock, rack or tip in normal use; a saw cut into the beam reaches no steel. |
| Capacity and working envelope | 150 kg along the beam and 100 kg at mid-beam, each sawhorse; beam 900 mm long, its top 700 mm above the floor; feet 497 mm apart. |
| Operating environment | Service class 2 (EN 1995-1-1): sheltered, possibly unheated; brief outdoor use in dry weather; not stored outdoors. |
| Duty cycle | Daily sawing and marking out. The beam is cut into in use and replaced when worn. |
| Accuracy and tolerances | Parts within 1 mm of length; the two end frames match; the two beam tops level within 2 mm; counterbores within 2 mm of their depth. |
| Available materials and components | Planed C24 45 x 95, 18 mm birch plywood, HBS structural screws 5 x 70 and 5 x 90 with an ETA, and 5 x 45 wood screws, all from retail (materials/procurement.md). |
| Manufacturing constraints | Hand-held tools only: saw, drill/driver, clamps, a counterbore bit. One angle (15 degrees), no compound cuts. Built on the workbench by one person. |
| Maintenance requirements | Re-tighten loose screws; replace the beam when worn (operation/maintenance.md). |
| Safety requirements | No steel within 45 mm of the beam top; 25 kg on the end of the beam does not tip the empty sawhorse, with a factor of 1.5; push limits in the operating guide; not a step or platform. |
| Cost constraints | Lowest-cost retail materials that meet these requirements: Total unknown: 112.05 EUR for the priced lines, plus 2 line(s) without a price (S5x70, S5x90). Estonia, retail, prices checked 2026-12-10. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T6 in commissioning/acceptance-tests.md. |

## Form

A trestle: a replaceable beam on two end frames (SH-001).

- **Beam:** 45 x 95 on edge, 900 mm long, 100 mm beyond each end frame. It is the wearing part. Its screws enter from below and from the side, and no steel comes within 45 mm of its top (the nearest is 50 mm down), so a blade that cuts into the beam does not reach a screw.
- **End frames:** two legs splayed 15 degrees from vertical in the end view, meeting under the beam; a cleat laid flat across their tops carries the beam; an 18 mm plywood gusset on the outer face ties legs and cleat; a spreader 200 mm above the floor ties the legs against spreading.
- **Stretcher and web:** a stretcher on edge rests on the two spreaders, and an 18 mm plywood web is screwed to the side of the beam and the stretcher. Along the beam, the working force goes down the web to the spreaders, so the legs are short cantilevers rather than long ones.

All cuts are square or at one angle (15 degrees); there are no compound angles, mortises or bevels along a length.

## Duty (each sawhorse)

| Item | Value | Duration class |
|---|---|---|
| Distributed load along the beam (stacked timber, a workpiece) | 150 kg | medium-term |
| Point load at mid-beam (a person kneeling on stock while sawing) | 100 kg | short-term |
| Horizontal working force at the top, along the beam (sawing) | 200 N | short-term |
| Horizontal working force at the top, across the beam | 150 N | short-term |
| Point load on the end of the beam, empty sawhorse | 25 kg, must not tip with a factor of 1.5 | short-term |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks; deflections are computed under unfactored loads. The material values and service class are those of AC-BP-WB revision B. The structural screws are Rotho Blaas HBS with the values of their ETA (ETA-11/0030, 2022 issue as cited in `sources/sources.md`; a later issue is listed by EOTA and the edition check is recorded there), as in AC-BP-WB revision B and AC-BP-ST revision B. The loads are engineering judgement for a workshop sawhorse, not values from a standard: no product standard for sawhorses was found.

## Design parameters

The machine-readable copy is `design/parameters.json`, where each governing parameter is given as `{"value", "unit", "source"}` per the `ac-pack-draft/1` format. The values are carried unchanged from revision B where review 15 raised no objection. Units are millimetres, newtons and kilograms (house conventions).

Controlled dimensions:

| Parameter | Value | Unit | Source |
|---|---|---|---|
| height | 700 | mm | revision B parameters; unchanged |
| beam_length | 900 | mm | revision B parameters; unchanged |
| beam_overhang | 100 | mm | revision B parameters; unchanged |
| splay_deg | 15 | degrees | revision B parameters; unchanged |
| spreader_top | 200 | mm | revision B parameters; unchanged |
| gusset_height | 200 | mm | revision B parameters; unchanged |
| timber_thickness | 45 | mm | revision B; planed C24 45 x 95 |
| timber_depth | 95 | mm | revision B; planed C24 45 x 95 |
| ply_thickness | 18 | mm | revision B; 18 mm birch plywood |

Variant limits (each controlled dimension may change within these; every derived file is regenerated, including the calculations, which must still pass):

| Parameter | Limits | Unit | Source |
|---|---|---|---|
| height | 600 to 800 | mm | revision B limits |
| beam_length | 600 to 1200 | mm | revision B limits |
| beam_overhang | 60 to 200 | mm | revision B limits |
| splay_deg | 10 to 20 | degrees | revision B limits |
| spreader_top | 150 to 300 | mm | revision B limits |
| gusset_height | 150 to 300 | mm | revision B limits |

Stock, fixing and duty parameters are listed with units and sources in `design/parameters.json`. The timber section and plywood thickness are fixed in this revision because the screw positions are set out for them.

## Environment and materials

- Service class 2 (EN 1995-1-1): sheltered, possibly unheated. Brief outdoor use in dry weather is acceptable; outdoor storage is not.
- Timber: C24 to EN 338, planed, kiln dried, 45 x 95.
- Plywood: birch, 18 mm, EN 636-2 or EN 636-3.
- Fasteners: structural screws HBS 5 x 70 and 5 x 90 with an ETA (ETA-11/0030, 2022 issue as cited in `sources/sources.md`) at the cleats, spreaders and stretcher; zinc-plated countersunk Torx wood screws 5 x 45 for the plywood.
- No glue: the beam must come off for replacement, and the frames are screwed.

## Assumptions and limits

- The sawhorses stand on a level, firm floor.
- Loads sit between the end frames. The beam's overhang carries no more than 25 kg.
- Stability is checked on the empty sawhorse for an end load, and with the distributed duty load in place for the across-beam working force. Pushing an empty sawhorse is a limit of use.
- The 100 kg point load at mid-beam is checked in the calculations against the web's panel-screw pattern — no screw under the point load — rather than excluded by assumption; the screw positions are set out in the drawing stage (review 15, finding 11).

Limits of use: not a step, platform or scaffold trestle; standing on it is outside the basis. Brief outdoor use in dry weather only; not stored outdoors. The overhang carries no more than 25 kg. Pushing an empty sawhorse is a limit of use.

## Safety-critical steps and the competent person

The two safety-critical checks are (a) confirming that no steel comes within 45 mm of the beam top before first use, and (b) the 25 kg end-load tip check on the empty sawhorse. The competent person for both is the builder, a competent amateur as this basis defines, who performs the checks at build; they are verified at acceptance by the independent reviewer named in acceptance criterion 4. No step of this pack requires a licensed engineer: the design is a workshop tool checked to Eurocode 5 by this pack's calculations.

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 0.82).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): no rocking, and the two beam tops level within 2 mm; deflection under the point load within the predicted limit, with no residual set over 1 mm; no joint movement; the end load does not tip it; no steel within 45 mm of the beam top.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers.

## Changes in revision C

- Settled review 15 finding 7: performed the ETA-11/0030 edition check that revision B's sources file left open, on 2026-12-27; recorded in `sources/sources.md`. EOTA lists a later issue (version 7, issued 2025-08-20); this pack cites the verified 2022-issue values, and a table-by-table comparison against the later issue is outstanding.
- Made explicit that the point-load check is against the web's panel-screw pattern, not excluded by assumption (review 15, finding 11).
- Restated the governing parameters in `design/parameters.json` as `{"value", "unit", "source"}` per the `ac-pack-draft/1` format, keeping revision B's values unchanged.
- Added the scope, design-selected, design-parameters and limits-of-use statements and the competent-person naming required by the basis-stage format.
- Carried unchanged from revision B: need and use, requirements, form, duty, size and variants, environment and materials, and acceptance criteria — none of which review 15 questioned.
- Findings that quote values these files do not hold, or that target later-stage files, are recorded in the job's gaps.
