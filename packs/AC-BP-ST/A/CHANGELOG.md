# Change log

## Revision A (draft, 2026-12-12)

- First issue. A freestanding storage rack of 45 x 95 C24 and 18 mm birch plywood, screwed, anchored to the wall: two timber levels, three slatted shelves and a sheet slot at the back.
- Every derived file, the nameplate and the Open Know-How manifest are generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- After the lead review: two diagonal braces (P08, P09) in every frame, so the rack resists racking across its depth without the wall; checked under 300 N at the top shelf plus 1/200 of the vertical load (RACK-* checks); the anchors now only stop tipping. Test T5 is done before anchoring.
- Wall anchors priced: steel angle bracket and hex concrete screws 6.3 x 80, Estonian retail.
- Added a French cleat wall and a cleat-hung Gridfinity shelf (ST-005, P10-P15), sized in whole 42 mm grid units, with bending, screw and lean-out checks and test T8. The Gridfinity baseplate and bin OpenSCAD files (MIT) are held in design/cad/gridfinity/, copied unchanged from kennetek/gridfinity-rebuilt-openscad at revision 910e22d8607f.
- Open: independent review; physical build and tests; load values for the anchors and concrete screws in the actual wall.
