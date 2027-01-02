# Calculations: AC-BP-RB revision C

Written by `calc.py` from `design/parameters.json` (sha256 `862c317358bf`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the lower end board does not break under wet soil | 8.065 N/mm2 | 10.4 N/mm2 | 0.78 | yes |
| S2 | the upper end board does not break when leaned on | 9.831 N/mm2 | 11.2 N/mm2 | 0.88 | yes |
| S3 | the lower end board does not bulge too far in the long run | 9.477 mm | 15 mm | 0.63 | yes |
| S4 | the rod's washer does not sink into the board | 1541 N | 2019 N | 0.76 | yes |
| S5 | the middle post does not break when the push acts above or below the rod | 0.7996 N/mm2 | 8 N/mm2 | 0.10 | yes |
| S6 | the rusted rod still holds after 25 years | 1541 N | 1.907e+04 N | 0.08 | yes |
| S7 | the lower end boards stay on the corner posts | 214.9 N | 320 N | 0.67 | yes |
| S8 | the upper side boards stay on the middle posts | 153.2 N | 320 N | 0.48 | yes |
| S9 | an upper side board leaned on at its middle post stays on | 249.9 N | 344.6 N | 0.73 | yes |
| S10 | an upper end board leaned on at its corner stays on | 261.9 N | 344.6 N | 0.76 | yes |
| S11 | the lower end board carries the soil alone for years | 5.399 N/mm2 | 8 N/mm2 | 0.67 | yes |
| S12 | the washer carries the soil alone for years | 900.1 N | 1553 N | 0.58 | yes |
| S13 | the lower end boards stay on the corner posts for years | 143.8 N | 246.2 N | 0.58 | yes |
| S14 | test T1 loads a board as hard as S1, S2 and S11 count on | 18.26 N/mm2 | 18.77 N/mm2 | 0.97 | yes |

Governing: S14 at 0.97.

## Basis of each check

- **S1:** 0.82 N/mm over a single span of 1045 mm; net thickness 24 mm; the side boards run on over the middle post and bend no more than this.
- **S2:** 375 N (1.5 times 250 N) outward at the middle of the top board, with the soil behind it; the lower board's help is not counted.
- **S3:** drained soil alone, 0.27 N/mm; 3.2 mm at once, times 3 for creep in wet timber.
- **S4:** the full push at the middle of a long side, 1.17 N/mm x 1.25 x 1052 mm; M10 large washer at 3 f_c,90,k on its contact area, EN 1995-1-1 8.5.2(2).
- **S5:** the full push acts 105 mm above the gravel, the rod is at 105 mm; soil alone acts at 87 mm and a surcharge alone at 130 mm, so 25 mm off the rod is checked with the whole force.
- **S6:** 29.8 mm2 left of the thread's core (A3).
- **S7:** two screws at each end; head 640 N, thread 1692 N (characteristic).
- **S8:** three screws; head 640 N, thread 1692 N (characteristic).
- **S9:** the whole 375 N on one post, with the soil's push; head 640 N, thread 1692 N (characteristic).
- **S10:** the whole 375 N on one corner, with the soil's push; head 640 N, thread 1692 N (characteristic).
- **S11:** 0.55 N/mm, permanent load, k_mod 0.50.
- **S12:** permanent load, k_mod 0.50.
- **S13:** permanent load; head 640 N, thread 1692 N (characteristic).
- **S14:** 1000 N on the middle of a span of 1045 mm; the boards are not strength graded, so each is tried.

## Results used elsewhere

- Growing area 2.42 m2. Fill 0.62 m3, or 0.72 m3 with 15 % for settling: 12 bags of 60 l.
- Wet fill about 1270 kg. Timber 31 kg.
- Topsoil from a path 500 mm wide around the bed, taken 100 mm deep: 0.44 m3.
- Gravel strip 0.040 m3. Membrane 7.0 m long, round the middle posts, with 150 mm overlap.

## Assumptions

- A1: soil 20 kN/m3 saturated, pressing sideways with half its weight (at rest). For strength the bed is also taken as waterlogged to the surface: buoyant soil plus full water pressure.
- A2: the deck boards are as strong as C16 and lose 4 mm of thickness to their grooves. They are not strength graded: test T1 refuses large knots and loads every board once.
- A3: the rod loses 1.0 mm a side in 25 years, our own assumption, taken high: 2 mm off a rod of 10, for wet garden soil with compost in it. No standard was read for it. Zinc is not counted.
- A4: a deck screw 4.5 x 75 has a head 8 mm across, f_head,k 10 N/mm2 and f_ax,k 8 N/mm2 in wet softwood. These are low values, not the maker's.
- A5: frost pressure is not calculated. The bed is open below, drains, and its walls can give; test T7 measures them after a winter.
