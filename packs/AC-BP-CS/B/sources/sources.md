# Sources: AC-BP-CS revision B

Cited, not copied. The standards S1 to S5 were not opened for this revision: their values are used as published and are to be checked before release.

| ID | Source | Used for |
|---|---|---|
| S1 | EN 1995-1-1 (Eurocode 5) | Timber and bolted joints: bearing under washers 8.5.2, embedment 8.5.1.1, edge distances Table 8.4 |
| S2 | EN 338:2016 | C24 strength and density |
| S3 | EN 1990 | Factor 1.5 on variable loads |
| S4 | EN ISO 898-1 | Class 4.8 rod |
| S5 | DIN 603, 931, 985 and 9021 | Sizes of bolts, nuts and washers |
| S6 | Rotho Blaas HBS data sheet, https://www.rothoblaas.com/attachments/646/HBS-en.pdf | The structural screw named as an example (ETA-11/0030) |
| S7 | AC calculation library, version 3 (`engineering/calculations/accalc/`) | Runner fit, five-cut method, clamp friction, tipping, screw and washer capacity |
| S8 | Retail pages in `materials/prices.csv` | Prices |

The blade's reach follows from the circle: half chord = sqrt(R^2 - (R - e)^2), with e the height of the blade above the level considered.
