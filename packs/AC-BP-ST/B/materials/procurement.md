# Procurement

Prices and their sources are in `prices.csv`: retail, Estonia, EUR, read on 2026-12-10 for AC-BP-WB and on 2026-12-12 for the anchor brackets, the 4 mm screws and the filament. A price that could not be confirmed is shown as **unknown** in `bom.csv`, never as zero. Prices change, so check them before buying.

The rack uses the workbench's and sawhorses' materials on purpose, so the workshop buys fewer kinds of material.

## Specifications to ask for

- **Timber:** planed (kalibreeritud) spruce or pine, **strength class C24** (EN 338), 45 x 95 mm, kiln dried, 3600 mm lengths. Choose the straightest lengths for the slats and the top rail. Ungraded timber is not equivalent: the calculations assume C24.
- **Plywood:** birch, 18 mm, 1525 x 1525, bonding **class 2 or 3** (EN 314-2) for an unheated building. Three sheets: one for each back panel (with the shelf cheeks in the offcut) and one for the cleats and the Gridfinity shelves.
- **Structural screws (frames, top rail, wall brackets, wall cleats):** Rotho Blaas HBS, CE marked under ETA-11/0030: HBS545 (5 x 45), HBS570 (5 x 70), HBS590 (5 x 90) and HBS6100 (6 x 100). The calculations use the ETA's values (yield moment, withdrawal and head pull-through parameters, tensile strength) and the threaded lengths from the HBS data sheet. Another structural screw with an ETA is an accepted substitution only if its ETA values and threaded length are the same or better; longer screws are not, because the lengths keep the tips inside the posts. Ordinary wood screws and drywall screws are not accepted here. No price was found for HBS screws: ask a timber-construction supplier.
- **Wood screws (Gridfinity shelves only):** countersunk, Torx drive, zinc-plated, 4.0 x 30 and 4.0 x 40.
- **Wall anchors (WALLFIX):** a steel angle bracket at every stud behind the top rail (the wall is timber frame, studs at 600 mm centres): two HBS 5 x 45 screws down into the rail and two HBS 5 x 90 screws through the long leg into the stud, no plugs. ST-003 J shows the studs and brackets. Priced: the Arras reinforced angle 150 x 90 x 65 x 2.5. Its page gives no load values or hole sizes: drill the holes out to 5.5 mm if they are smaller. The screws in the stud and the rail are checked (ANCHOR-STUD, ANCHOR-RAIL); the bracket itself is not.
- **Cleat wall:** one 5 x 90 screw into every stud each cleat crosses (WALL-CLEAT-SCREWS, CLEAT-SPAN).
- **Filament:** PLA 1.75 mm for the Gridfinity baseplates and bins, printed from the OpenSCAD files in `design/cad/gridfinity/` (MIT; ST-005, ATTRIBUTION.md). Four 6 x 3 baseplates take about 360 g; bins are extra and depend on what is stored.

## Make, buy or reuse

Everything is bought except the Gridfinity baseplates and bins, which are printed. Sound reclaimed timber of the same section and grade may be used for posts and rungs if it is straight, free of rot and free of old fasteners. Record any reuse as an as-built change.
