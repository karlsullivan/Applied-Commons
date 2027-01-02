# Procurement

Prices and their sources are in `prices.csv`: retail, in Estonia, Finland and Ireland, EUR, read on the date shown. Each row names its entry in AC's shared materials catalogue, and its `match` column says whether the product is the one specified, an accepted substitute or not yet confirmed against the specification. A price that could not be confirmed is left empty and is shown as **unknown** in `bom.csv`, never as zero. Prices change, so check them before buying.

- **Levelling feet:** priced from RS Components Ireland's search listing (Nu-Tech Engineering, M10 steel stud 75 mm, pad 50 mm, 500 kg static, bag of 4, 24.76 EUR excluding 23 % VAT). It is an evidenced estimate: the product page was not read. Confirm the stock number, price and rating when ordering. Six feet need two bags.
- **T-nuts:** Espak's M10 x 13 drive-in nuts, pack of 10. The listing gives no flange size: check it is 25 mm or more before buying.
- **Plywood:** Bregvald's listing does not state the bond class: confirm class 2 or 3 before buying, or use a heated workshop.

## Specifications to ask for

- **Timber:** planed (kalibreeritud) spruce or pine, **strength class C24** (EN 338), 45 x 95 mm, kiln dried. Choose straight lengths without large knots on the edges, particularly for the legs. Ungraded timber is not equivalent: the calculations assume C24.
- **Plywood:** two sheets, birch, 18 mm, all-birch lay-up: the calculations use values for 18 mm all-birch plywood, so keep the sheet's datasheet with the as-built record. For an unheated building, ask for bonding **class 2 or 3** (EN 314-2; "niiskuskindel" or exterior, EXT/WBP). Interior (class 1) plywood is acceptable only in a heated, dry workshop. Grade BB/BB or B/BB gives a smoother top, on which work slides better; C/C (or CP/C) is cheaper and fine for the shelf. A cheaper sheet that meets the bonding class is an accepted substitution. Bregvald's page for the priced sheet also offers thinner sheets: choose 18 mm, and check its stock, which was out on 2026-12-10.
- **Structural screws:** Rotho Blaas HBS 5 x 90 (ETA-11/0030), or fischer PowerFast II CTP 5.0 x 90 with partial thread (ETA-19/0175 of 2025-09-22), always in 3 mm pilot holes. FPF II's declared values equal or exceed HBS's in solid timber: yield moment M_y,Rk 6405 Nmm against 5400, withdrawal f_ax,k 13.8 N/mm2 against 11.7, head pull-through f_head,k 13.4 N/mm2 against 10.5, tensile f_tens,k 8.9 kN against 7.9 (ETA-19/0175 Tables C1.1, D11.1 and D16.1). Without pilot holes its ETA needs members at least 60 mm wide, which the 45 mm laminae and rails are not: always predrill. HBS was not found for sale in Estonia or Finland; FPF II 5 x 90 is sold by K-Rauta (Finland). Another 5 x 90 countersunk screw with an ETA is acceptable if its values are at least HBS's. These hold the rail joints and the braces; an ordinary screw has no declared capacity and is not a substitute.
- **Other screws:** countersunk wood screws with Torx drive, zinc-plated: 5.0 x 70 and 5.0 x 45. Other brands of the same size are accepted substitutions. Do not use drywall screws: they are brittle.
- **Glue:** PVA wood glue, EN 204 class D3.
- **Levelling feet:** six M10 levelling feet with a steel stud at least 40 mm long, a swivel pad at least 40 mm across, and a stated static rating of at least 300 kg per foot (FOOT-LOAD in results.md); machine or furniture feet, not plastic glides. Keep the maker's rating with the as-built record. A pad with a rubber face resists sliding better.
- **T-nuts:** six M10 drive-in T-nuts for wood (four prongs), unless the feet come with T-nuts or threaded inserts of at least the same length. The flange must be at least 25 mm across and the hole no more than 13 mm (FOOT-TNUT in results.md). Drill to the size on the T-nut's packet.

## Alternatives seen on 2026-12-10

| Item | Seller | Listing | Status |
|---|---|---|---|
| C24 45 x 95 | Tuuliku Puit | 2.63 EUR/m incl. VAT (2.50 EUR/m on purchases over 500 EUR); length not stated | read |
| Plywood 18 mm, 1525 x 1525, C/C | Helia Puit | listing exists; the 18 mm price could not be read | lead |

## Make, buy or reuse

Everything is bought. Reclaimed sound timber of the same section and grade may be reused, provided that it is straight, free of rot and old fasteners, and the same size. Record any reuse as an as-built change.
