# Procurement

Prices and their sources are in `prices.csv`: retail, EUR, read on the dates given. Lines with an Estonian price come from Estonian shops; where none was found the price is from a Finnish shop, named in the supplier column. A price that could not be found is left blank in `bom.csv`, never entered as zero. Prices change, so check them before buying.

## Specifications to ask for

- **Foundation beams (TT95):** pressure-treated 95 x 95, **C18 graded** or better (EN 338, CE marked to EN 14081-1), treated for **use class 3** (EN 335) or Nordic class **AB** (NTR), with the certificate. The listed product gives neither grade nor class: ask, or buy treated pine of the same size, which takes treatment better than spruce. Ungraded timber is not equivalent: the beam checks assume C18. Treat every cut end on site.
- **Purlins, blocks and stickers (T45x95):** planed spruce or pine, 45 x 95, kiln dried; **C18 graded** or better for the purlins and blocks. Stickers need no grade, only to be dry and of one thickness: green stickers stain the boards under them.
- **Roof sheets (SHEET):** trapezoidal steel sheet, about 20 mm profile, 0.5 mm or thicker, zinc or coated, cut to the length in `bom.csv`. **Gate: before buying, get the maker's load table for the sheet offered.** It must cover, at the design snow of 1.6 kN/m2 (2.4 kN/m2 with its factor), two spans of about 650 mm with a 300 mm cantilever at the low and high edges, and wind uplift of 1.2 kN/m2 (1.8 kN/m2 with its factor) at the edges with a screw in every second valley. A comparable sheet's table and its limits are in design-basis.md and sources.md. If the table falls short, or there is none, buy a deeper profile (35 to 45 mm) with one.
- **Roofing screws (SROOF):** self-drilling roofing screws for steel to timber, 4.8 x 38, with EPDM washers of 14 mm or more, coated or stainless, driven in the valleys. Ask for the maker's declared withdrawal value in softwood: the design needs a characteristic value of 740 N or more on 26 mm of thread in C18, and the pack's own figure for 4.8 mm is an estimate. If the maker declares less, use 6.5 mm screws.
- **Straps (STRAP):** ratchet straps 25 mm wide, lashing capacity LC **400 daN or more**, marked to EN 12195-2, about 4 to 5 m long, one per bearer end.
- **Anchor flags (FLAG):** concrete paving flags 500 x 500 x 50, any make, uncracked; about 27 kg each. Slabs of another size need the calculation run again.
- **Anchor rods (ROD), nuts (NUT) and eye nuts (EYENUT):** threaded rod M12, property class 8.8, **hot-dip galvanised** because it is buried (plain zinc plating is not enough), in 1 m lengths. Galvanised rods and nuts come in two systems that do not fit each other: ISO-FIT (rod made undersize, standard-thread nut) and oversize-tapped nuts for standard rods. Buy the rod, the nuts and the eye nut for one system; the priced rod is ISO-FIT, so its nuts and the standard-thread eye nut fit it. Eye nuts to DIN 582 with a stated working load of 340 kg or more.
- **Washers (WASHER):** square washers to DIN 436 for M12, hot-dip galvanised.
- **Blocks (BLK):** hollow concrete blocks 190 x 190 x 390, about 17 kg each. Solid blocks of the same size are acceptable.
- **Screws (S6x100):** 6 x 100 wood screws, coated for corrosion class C4 or better, or stainless. Plain zinc is not acceptable outdoors.
- **Wide-head screws (W6x120, W6x160, W6x220):** ESSVE W (WAF) 6 mm, CorrSeal, to ETA-23/0747, four of each length. They hold the roof down through their heads. Another make needs a European Technical Assessment with a head of at least 15 mm, a head pull-through value of 16.3 N/mm2 or more, a withdrawal value of 10.9 N/mm2 or more at 350 kg/m3, 75 mm of thread and corrosion class C4. An ordinary countersunk screw is not a substitute.
- **Gravel (GRAVEL):** free-draining crushed stone, 16-32 mm without fines, for the pier pads on the clay; about one tonne for the pads in `bom.csv`, more where the topsoil is deeper than the pad. Site gravel is fine if it drains freely and compacts.

## Make, buy or reuse

Stickers are made from bought 45 x 95; offcuts from the stack's own boards may be used once dry and ripped to one thickness. Used roof sheets and sound reclaimed timber may be used for the roof, if free of rot and old fasteners. Record any reuse as an as-built change.
