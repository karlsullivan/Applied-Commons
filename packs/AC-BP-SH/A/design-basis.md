# Design basis: AC-BP-SH revision A

## Need and use

The second workshop item after the workbench (AC-BP-WB). A pair of sawhorses holds timber and sheet material for marking out and cutting, and holds assemblies too large for the bench. It unlocks timber preparation: crosscutting and ripping stock to size with a handsaw or a circular saw, and breaking down 2440 x 1220 sheets. Capabilities: `ws-woodworking`, `ws-hand-tools-fastening`.

Users are adults doing ordinary workshop tasks. A competent amateur builds the pair from the workbench's materials with the same tools, plus a drill bit for counterbores. It is not a step, platform or scaffold trestle: standing on it is outside the basis.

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

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks; deflections are computed under unfactored loads. The material values, screw model and service class are those of AC-BP-WB revision B. The loads are engineering judgement for a workshop sawhorse, not values from a standard: no product standard for sawhorses was found.

## Size and variants

Controlled dimensions (from `design/parameters.json`): height 700, beam length 900, overhang 100, splay 15 degrees, spreader top 200, gusset height 200. Each can be changed within the limits in the parameters file; every derived file is regenerated, including the calculations, which must still pass. The timber section and plywood thickness are fixed in this revision because the screw positions are set out for them.

## Environment and materials

- Service class 2 (EN 1995-1-1): sheltered, possibly unheated. Brief outdoor use in dry weather is acceptable; outdoor storage is not.
- Timber: C24 to EN 338, planed, kiln dried, 45 x 95.
- Plywood: birch, 18 mm, EN 636-2 or EN 636-3.
- Fasteners: zinc-plated countersunk Torx wood screws, 5 x 45, 5 x 70 and 6 x 100.
- No glue: the beam must come off for replacement, and the frames are screwed.

## Assumptions and limits

- The sawhorses stand on a level, firm floor.
- Loads sit between the end frames. The beam's overhang carries no more than 25 kg.
- Stability is checked on the empty sawhorse for an end load, and with the distributed duty load in place for the across-beam working force. Pushing an empty sawhorse is a limit of use.

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 0.82).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): no rocking, and the two beam tops level within 2 mm; deflection under the point load within the predicted limit, with no residual set over 1 mm; no joint movement; the end load does not tip it; no steel within 45 mm of the beam top.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers.
