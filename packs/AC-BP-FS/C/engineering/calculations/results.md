# Calculations: AC-BP-FS revision C

Written by `calc.py` from `design/parameters.json` (sha256 `197be291381e`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the cutter is rated above the router's highest speed | 2.2e+04 rpm | 2.4e+04 rpm | 0.92 | yes |
| S2 | the first crossing takes no more than the router's maker allows | 90 mm2 | 100 mm2 | 0.90 | yes |
| S3 | the sled hardly sags under router and hands | 0.08615 mm | 0.2 mm | 0.43 | yes |
| S4 | the rails hardly sag between and beyond the sawhorses | 0.0978 mm | 0.2 mm | 0.49 | yes |
| S5 | the tray hardly gives under the cutter | 0.01787 mm | 0.2 mm | 0.09 | yes |
| S6 | the finished board is flat | 0.4018 mm | 0.5 mm | 0.80 | yes |
| S7 | a stop strip holds the board against the cutter | 235.9 N | 943.8 N | 0.25 | yes |
| S8 | the sled carries a person leaning on it | 3.833 N/mm2 | 20.77 N/mm2 | 0.18 | yes |
| S9 | leaning on the end does not tip the empty bed | 147.5 N m | 306.8 N m | 0.48 | yes |
| S10 | a sawhorse carries its share | 113.7 kg | 150 kg | 0.76 | yes |
| S11 | a stop bolt holds the sled when it is pushed against it | 750 N | 4616 N | 0.16 | yes |

Governing: S1 at 0.92.

## Basis of each check

- **S1:** even with the dial set wrong; at the dial's 17000 rpm the edge runs at 27 m/s.
- **S2:** full width of the cutter, 3 mm deep; the maker gives 5 mm for a cutter of 20. Later crossings cut 60 mm2.
- **S3:** 160 N in the middle of 645 mm.
- **S4:** 96 N on one rail alone; 0.10 mm in the middle, 0.03 mm at the end; the base's help left out.
- **S5:** 50 N midway between runners 251 mm apart, a strip 200 mm wide.
- **S6:** sags of sled, rail and tray and 0.2 mm for rails that are not quite straight, added.
- **S7:** motor about to stall: 157 N; an end strip has three screws 4 x 30, heads sunk 3 mm.
- **S8:** 500 N in the middle.
- **S9:** 500 N on the rails' end, 295 mm beyond a sawhorse; bed 32 kg, and the far sawhorse, 13 kg, screwed to it.
- **S10:** bed, tray, sled, router, a board of 50 kg and a person leaning, three quarters on one sawhorse.
- **S11:** 500 N on one bolt, bolt stiff in the wood.

## Time, chips, weight

- One pass over a board of 1400 x 500: 72 crossings, about 23 minutes at 3 m/min with a quick way back and 5 seconds for each step, or about 41 minutes with 15 seconds more for stopping and starting the motor. Not measured.
- Each tooth takes 0.09 mm. Slower feed rubs and burns.
- Such a pass, 3 mm deep, makes about 6 litres of loose chips, taken as three times the wood.
- Bed 32 kg, tray 9 kg, sled 3.3 kg without the router.

## Assumptions

- A1: birch plywood bends with 8000 N/mm2 and carries 30 N/mm2, along or across; it weighs 680 kg/m3. Grade IV/IV has patches and knots on both faces.
- A2: the glued sled bottom and sides bend as one. The slot is taken as open over the whole length.
- A3: the router takes 2100 W and all of it goes into the cut: the motor is about to stall. In a normal pass the force is a few per cent of that, with a peak at each tooth that is not calculated.
- A4: the push of the cutter on the board is twice its mean force. Friction under the board is left out.
- A5: the sags are added up although they are not largest at the same place.
