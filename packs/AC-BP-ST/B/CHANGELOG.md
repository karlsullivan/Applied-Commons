# Change log

## Revision B (draft, 2026-12-13)

- Structural screws where the frames, top rail, wall anchors and wall cleats carry load: Rotho Blaas HBS 5 x 45, 5 x 70, 5 x 90 and 6 x 100 (ETA-11/0030, issued 2022-01-18). calc.py uses the ETA's yield moments, outer diameter for embedment, f_ax,k 11.7 and f_head,k 10.5 N/mm2 and tensile strengths; RAIL-SCREWS now takes the least of withdrawal, head pull-through and tension, ANCHOR-STUD counts only the 45 mm thread. All checks still pass.
- ST-003 J: top rail seen from the wall side with the studs at 600 mm centres, the frames behind it and the anchor screws on the stud centrelines. ST-005 A: studs and cleat screws drawn behind the cleat wall.
- HBS screws unpriced: no retail price found.
- Frame joints set out to EN 1995-1-1 Table 8.2 (lateral) and Table 8.6 (axial) for the force each screw carries; build.py stops on a short distance and results.md lists every distance. Changed to meet it: rung to post, one column of 2 screws 60 mm (12 d) from the rung's end, 35 and 60 mm below the rung top (was 4 screws 35 mm from the end, the lower one 25 mm from the post's foot); braces, 2 screws at each end 60 mm in from the post's outer face, 30 mm apart one above the other (were 20 mm from the post's inner face and 54 mm from the brace end); top rail, 1 HBS 5 x 90 per rear post 70 mm below the top (were 2 HBS 6 x 100, the upper 30 mm below the post's top end); back panel screws 35 mm from the panel's top and bottom edges (were 30).
- Judged, not met: a 5 mm screw in a 45 mm face cannot have the 7 d loaded edge when its force crosses that face. Slat and sill screws (along-rack force, 31 N a screw), and back panel screws (their along-rack share, 14 N) are checked for splitting instead, EN 1995-1-1 8.1.4 (EDGE-SPLIT).
- New checks RUNG-RACK (a rung joint's shelf reaction with a whole frame's racking force, 0.76) and EDGE-SPLIT. RUNG-SCREWS rises to 0.92 on 2 screws a joint. HBS 6 x 100 no longer used. 5 x 70: 292 to 196; 5 x 90: 27 to 31.
- Wall anchors without brackets: two HBS 5 x 90 through the top rail into every stud clear of the frames and 60 mm from the rail's ends, 30 and 65 mm below the rail top, driven from the front. The build takes every stud position along the wall and stops if fewer than 2 studs are usable; RAIL-BEND uses the longest distance from a frame to a usable stud. ANCHOR-STUD now includes head pull-through in the rail. The angle brackets (WALLFIX), their 5 x 45 screws, ANCHOR-RAIL and the bracket_thickness parameter are gone; every anchor distance meets Table 8.2/8.6.
- Gridfinity files and their MIT notice unchanged.

## Revision A (draft, 2026-12-12)

- First issue. A freestanding storage rack of 45 x 95 C24 and 18 mm birch plywood, screwed, anchored to the wall: two timber levels, three slatted shelves and a sheet slot at the back.
- Every derived file, the nameplate and the Open Know-How manifest are generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- After the lead review: two diagonal braces (P08, P09) in every frame, so the rack resists racking across its depth without the wall; checked under 300 N at the top shelf plus 1/200 of the vertical load (RACK-* checks); the anchors now only stop tipping. Test T5 is done before anchoring.
- Wall anchors priced: steel angle bracket, Estonian retail.
- The workshop wall is timber frame: the anchor brackets (one at every stud behind the top rail) and the cleats are screwed into the studs with 5 x 90 wood screws, no plugs; studs assumed at 600 mm centres, at least 45 x 95, C18. New checks ANCHOR-STUD, ANCHOR-RAIL, RAIL-BEND, CLEAT-SPAN and the screw set-out (SETOUT-STUD, SETOUT-CLEAT); stud_spacing is a parameter; the cleats are 1300 mm, two stud spacings plus 50 mm at each end.
- Added a French cleat wall and a cleat-hung Gridfinity shelf (ST-005, P10-P15), sized in whole 42 mm grid units, with bending, screw and lean-out checks and test T8. The Gridfinity baseplate and bin OpenSCAD files (MIT) are held in design/cad/gridfinity/, copied unchanged from kennetek/gridfinity-rebuilt-openscad at revision 910e22d8607f.
- Open: independent review; physical build and tests; the bracket's own capacity; a declared withdrawal value for the 5 x 90 screws.
