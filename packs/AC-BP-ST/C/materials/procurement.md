# Procurement

Prices and their sources are in `prices.csv`: retail, in Estonia and Finland, EUR, read on the date shown. Each row names its entry in AC's shared materials catalogue, and its `match` column says whether the product is the one specified, an accepted substitute or not yet confirmed against the specification. The 5 x 45 screws are an evidenced estimate: the 5 x 70 box of the same range and shop, an upper bound. A price that could not be confirmed is shown as **unknown** in `bom.csv`, never as zero. Prices change, so check them before buying.

The rack uses the workbench's and sawhorses' materials on purpose, so the workshop buys fewer kinds of material.

## Specifications to ask for

- **Timber:** planed (kalibreeritud) spruce or pine, **strength class C24** (EN 338), 45 x 95 mm, kiln dried, 3600 mm lengths. Choose the straightest lengths for the slats and the top rail. Ungraded timber is not equivalent: the calculations assume C24.
- **Plywood:** birch, 18 mm, 1525 x 1525, bonding **class 2 or 3** (EN 314-2) for an unheated building. Three sheets: one for each back panel (with the shelf cheeks in the offcut) and one for the cleats and the Gridfinity shelves.
- **Structural screws (frames, top rail, wall anchors, wall cleats):** Rotho Blaas HBS, CE marked under ETA-11/0030: HBS545 (5 x 45), HBS570 (5 x 70) and HBS590 (5 x 90). The calculations use the ETA's values (yield moment, withdrawal and head pull-through parameters, tensile strength) and the threaded lengths from the HBS data sheet. fischer PowerFast II CTP 5.0 x 45, 5.0 x 70 and 5.0 x 90 with partial thread (ETA-19/0175 of 2025-09-22) are accepted in the 3 mm pilot holes: yield moment M_y,Rk 6405 Nmm against 5400, withdrawal f_ax,k 13.8 N/mm2 against 11.7, head pull-through f_head,k 13.4 N/mm2 in solid softwood against 10.5, tensile f_tens,k 8.9 kN against 7.9 (ETA-19/0175 Tables C1.1, D11.1, D16.1); its threads are longer (30, 42 and 54 mm against 24, 35 and 45) and its head 9.8 mm against 10, which fits the 10 mm counterbores. Without pilot holes its ETA needs members at least 60 mm wide: always predrill. Its partial thread crosses some joints, so clamp the parts tight before driving. HBS was not found for sale in Estonia or Finland; FPF II is sold by K-Rauta (Finland). Another structural screw with an ETA is an accepted substitution only if its ETA values and threaded length are the same or better; longer screws are not, because the lengths keep the tips inside the posts. Ordinary wood screws and drywall screws are not accepted here. No price was found for HBS screws: ask a timber-construction supplier.
- **Wood screws (Gridfinity shelves only):** countersunk, Torx drive, zinc-plated, 4.0 x 30 and 4.0 x 40.
- **Wall anchors:** no bracket: two 5 x 90 structural screws through the top rail into every stud clear of the frames (a timber-frame wall, studs at 600 mm centres, or a log wall: design-basis.md, Assumptions and limits), no plugs. ST-003 J shows the studs and screws. Checked: ANCHOR-STUD (thread in the stud, head pull-through in the rail, tension) and RAIL-BEND.
- **Cleat wall:** one 5 x 90 screw into every stud each cleat crosses (WALL-CLEAT-SCREWS, CLEAT-SPAN).
- **Filament:** PLA 1.75 mm for the Gridfinity baseplates and bins, printed from the OpenSCAD files in `design/cad/gridfinity/` (MIT; ST-005, ATTRIBUTION.md). Four 6 x 3 baseplates take about 360 g; bins are extra and depend on what is stored.

## Make, buy or reuse

Everything is bought except the Gridfinity baseplates and bins, which are printed. Sound reclaimed timber of the same section and grade may be used for posts and rungs if it is straight, free of rot and free of old fasteners. Record any reuse as an as-built change.
