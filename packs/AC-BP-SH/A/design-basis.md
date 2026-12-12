# Design basis: AC-BP-SH revision A (draft)

## Need and use

The second workshop item after the workbench (AC-BP-WB). A pair of sawhorses
holds timber and sheet material for marking out and cutting, and holds
assemblies too large for the bench. It unlocks timber preparation:
crosscutting and ripping stock to size with a handsaw or circular saw, and
breaking down 2440 x 1220 sheets. Capabilities: `ws-woodworking`,
`ws-hand-tools-fastening`.

Users are adults doing ordinary workshop tasks. A competent amateur builds
the pair from the workbench's materials with the same tools. Not a step,
trestle scaffold or platform: standing on it is outside the basis.

## Form

A trestle: a replaceable top beam on two end frames.

- **Beam:** 45 x 95 on edge. It is the wearing part: saw kerfs go into it, and
  it is replaced when worn. Its screws enter from below and stop at least
  45 mm below the top, so a blade that cuts into the beam does not reach steel.
- **End frames:** two legs splayed in the end view, a cleat across their
  tops carrying the beam, plywood gussets screwed across legs and cleat, and a
  low spreader that ties the feet against spreading.
- **Web:** an 18 mm plywood panel under the beam, between the end frames,
  carrying sideways and lengthwise working forces down to the spreaders, so
  the legs are not cantilevers.

All parts are straight crosscuts or single-angle cuts: no compound angles,
mortises or bevels along the length.

## Duty (each sawhorse)

| Item | Value | Duration class |
|---|---|---|
| Distributed load along the beam (stacked timber, a workpiece) | 150 kg | medium-term |
| Point load at mid-beam (a person kneeling on stock while sawing) | 100 kg | short-term |
| Horizontal working force at the top, along the beam (sawing) | 200 N | short-term |
| Horizontal working force at the top, across the beam | 150 N | short-term |
| Point load at the end of the beam, empty sawhorse | to be set from the tipping check | must not tip |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength
checks; deflections under unfactored loads. Same screw model, material values
and service class as AC-BP-WB revision B.

## Size and variants

Controlled dimensions (to be fixed in `design/parameters.json`): height to
the top of the beam 700 (limits 600 to 800), beam length 900 (600 to 1200),
leg splay 15° from vertical (10° to 20°), spreader top 200 above the floor.
Mass target: about 12 kg each, carried by one person.

## Environment and materials

As AC-BP-WB revision B, so offcuts and leftovers from the workbench stock are
usable:

- Service class 2 (EN 1995-1-1): sheltered, possibly unheated; brief outdoor
  use in dry weather is acceptable, storage outdoors is not.
- Timber: C24 to EN 338, planed, kiln dried, 45 x 95.
- Plywood: birch, 18 mm, EN 636-2 or EN 636-3.
- Fasteners: zinc-plated countersunk Torx wood screws; the same conservative
  screw model as the workbench calculations.
- Glue: none. The beam must come off for replacement; the frames are screwed.

## Acceptance criteria

1. Calculations: every strength and stiffness check at utilisation 1.0 or
   less.
2. Consistency: `tools/check.py` passes (drawings, cut list, BOM, CAD and
   instructions match the parameters).
3. Physical, after building: no rocking on a level floor; beam deflection
   under the duty loads within the predicted limits with no residual set over
   1 mm; no joint movement; tipping force within 25 % of the calculated value;
   the two sawhorses' beam tops within 2 mm of each other in height.
4. Release: an independent review recorded in `engineering/review.md` with no
   open safety blockers.
