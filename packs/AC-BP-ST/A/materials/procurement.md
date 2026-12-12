# Procurement

Prices and their sources are in `prices.csv`: retail, Estonia, EUR, read on 2026-12-10 for AC-BP-WB and on 2026-12-12 for the anchors, concrete screws, 4 mm screws and filament. A price that could not be confirmed is shown as **unknown** in `bom.csv`, never as zero. Prices change, so check them before buying.

The rack uses the workbench's and sawhorses' materials on purpose, so the workshop buys fewer kinds of material.

## Specifications to ask for

- **Timber:** planed (kalibreeritud) spruce or pine, **strength class C24** (EN 338), 45 x 95 mm, kiln dried, 3600 mm lengths. Choose the straightest lengths for the slats and the top rail. Ungraded timber is not equivalent: the calculations assume C24.
- **Plywood:** birch, 18 mm, 1525 x 1525, bonding **class 2 or 3** (EN 314-2) for an unheated building. Three sheets: one for each back panel (with the shelf cheeks in the offcut) and one for the cleats and the Gridfinity shelves.
- **Wood screws:** countersunk, Torx drive, zinc-plated: 4.0 x 30, 4.0 x 40, 5.0 x 45, 5.0 x 70, 6.0 x 100. Other brands of the same size are accepted substitutions; longer screws are not, because the lengths keep the tips inside the posts. Do not use drywall screws.
- **Wall anchors (WALLFIX + CS63):** one per frame: a steel angle bracket with two 5 x 45 wood screws into the top rail and two concrete screws into the wall. Priced: the Arras reinforced angle 150 x 90 x 65 x 2.5 and Ruspert hex concrete screws 6.3 x 80. Neither seller's page gives load values, so before buying: check that the bracket's holes take the 5 mm and 6.3 mm screws (drill the steel if not), and ask the seller for the concrete screw's ETA and its characteristic tension resistance in the wall's material. Each anchor, with its fixings in the actual wall, must have a design capacity of at least **1000 N** in tension away from the wall. The wall must be concrete or solid masonry; for hollow block use anchors rated for it; for a timber stud wall use 6 mm wood screws at least 60 mm into the studs instead of concrete screws. Plasterboard alone is not a fixing.
- **Cleat wall (CS75):** countersunk concrete screws 7.5 x 72, 4 per cleat, into concrete or solid masonry. No load values are published for the priced screw; the check (WALL-CLEAT-SCREWS) is governed by the plywood, but the screw's pull-out in the actual wall is unchecked.
- **Filament:** PLA 1.75 mm for the Gridfinity baseplates and bins, printed from the OpenSCAD files in `design/cad/gridfinity/` (MIT; ST-005, ATTRIBUTION.md). Four 6 x 3 baseplates take about 360 g; bins are extra and depend on what is stored.

## Make, buy or reuse

Everything is bought except the Gridfinity baseplates and bins, which are printed. Sound reclaimed timber of the same section and grade may be used for posts and rungs if it is straight, free of rot and free of old fasteners. Record any reuse as an as-built change.
