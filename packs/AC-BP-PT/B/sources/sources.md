# Sources: AC-BP-PT revision B

Cited, not copied. The standards S4 were not opened for this revision: their values are used as published and are to be checked before release. S2 and S3 were read on 2026-12-29.

| ID | Source | Used for |
|---|---|---|
| S1 | Snow 1.25 to 1.75 kN/m2 and basic wind 21 m/s for Estonia, as recorded in AC-BP-DR (`packs/AC-BP-DR/D/sources/sources.md`): Ministry of Climate, *Hooned ja kliimariskid* (2025), and a design report quoting the national annexes EVS-EN 1991-1-3 and 1991-1-4 | Loads. The annexes themselves were not read |
| S2 | Cornell University, High Tunnels: Structures, https://blogs.cornell.edu/hightunnels/structures | Peaked roofs shed snow better than round ones; they need braces as well as purlins; posts 2 to 3 feet in the ground; sides and ends shut in high winds |
| S3 | University of Nebraska-Lincoln Extension, EC308, https://extensionpubs.unl.edu/publication/ec308/2015/html/view | Hoops 4 to 6 feet apart, closer sheds snow better; three to five purlins; braces at each corner; UV-stabilised greenhouse film of 6 mil (150 micron), not building film |
| S4 | EN 1990, EN 1991-1-3 (5.3.3), EN 1991-1-4 (7.2), EN 1995-1-1 (chapter 8), EN 338 | Factors, snow shape, wind pressure, timber and screws |
| S5 | B. B. Broms' formula for short stiff piles in sand, as given in textbooks; not opened | Sideways hold of a stub |
| S6 | AC calculation library, version 3 (`engineering/calculations/accalc/`) | Wind pressure, screw capacity |
| S7 | Retail pages in `materials/prices.csv` | Prices, sizes |

S2 and S3 describe steel tunnels. The timber frame, its joints and its feet are AC's own and rest on the calculations. Sweeping at 150 mm, 25 C for opening and the distances to trees and buildings are choices of this pack.
