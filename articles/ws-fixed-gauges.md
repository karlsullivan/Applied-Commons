---
technology: ws-fixed-gauges
revision: A
date: 2026-12-29
facts:
  use: {text: "A fixed limit gauge checks a feature against its limit without reading a scale, returning accept or reject rather than a size.", cite: "s1, article body (definition and uses)"}
  capacity: {text: "Gauge standards allocate about 10% of the work tolerance to the gauge itself, placed inside the work tolerance band, with a further wear allowance of about 5% on the GO end when the work tolerance is generous.", cite: "s7, sizing and 10% rule article"}
  dependencies: {text: "Factory-direct metric thread plug GO/NO-GO sets run about USD 15-45 for M6-M20, while US retail hardened-steel thread sets start around USD 99.", cite: "s9, price guide; s10, product page"}
  maintenance: {text: "The GO member wears fastest because it engages the full thread length of every part; gauges are rejected by measured pitch diameter against the published wear limit.", cite: "s5, wear limits article; s6, replacement guidance"}
  limits: {text: "FDM 3D-printed gauges hold only about ±0.05-0.1 mm and suit coarse 0.1 mm gap checks, not the micron-level pitch-diameter accuracy thread gauging needs.", cite: "s11, tolerance gauge tester; s12, tolerance test roundup"}
references:
  s1: {title: "Go/no-go gauge - Wikipedia", url: "https://en.wikipedia.org/wiki/Go/no-go_gauge", type: web}
  s2: {title: "ASME Y14.43 - Dimensioning and Tolerancing Principles for Gages and Fixtures", url: "https://www.asme.org/codes-standards/find-codes-standards/y14-43-dimensioning-tolerancing-principles-gages-fixtures", type: standard}
  s3: {title: "Gauge block - Wikipedia", url: "https://en.wikipedia.org/wiki/Gauge_block", type: web}
  s4: {title: "Thermal expansion - Wikipedia (piping expansion joints)", url: "https://en.wikipedia.org/wiki/Thermal_expansion", type: web}
  s5: {title: "GO/NO-GO Thread Gauge Wear Limits: When to Reject", url: "https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject/", type: web}
  s6: {title: "Thread Plug Gauge Wear Limits: When Should You Replace a Gauge?", url: "https://gagetools.com/thread-plug-gauge-wear-limits/", type: web}
  s7: {title: "Go/No-Go Gauges: Sizing, 10% Rule & Wear Limits", url: "https://metricmech.com/articles/go-no-go-gauges", type: web}
  s9: {title: "Thread Gauge Price Guide: How Much Do Thread Gauges Cost", url: "https://gagetools.com/thread-gauge-price-guide-how-much-do-thread-gauges-cost-and-what-affects-the-price/", type: web}
  s10: {title: "Thread 'SET' Plug Gages - Hardened Steel (Swanson via Judge Tool & Gage)", url: "https://www.judgetool.com/products/thread-set-plug-gages-hardened-steel-inch/", type: web}
  s11: {title: "Tolerance Gauge/Tester 0.05-0.50mm (Printables/FusedForms)", url: "https://www.printables.com/model/1133168-tolerance-gaugetester-005mm-050mm", type: web}
  s12: {title: "7 Best 3D Print Tolerance Tests (3D Printerly)", url: "https://3dprinterly.com/7-best-3d-print-tolerance-tests/", type: web}
  s28: {title: "IS 3691:1990 = ISO 7007:1983 Woodworking machines — Table bandsawing machines — Nomenclature and acceptance conditions (full text, archive.org djvu.txt)", url: "https://archive.org/details/gov.in.is.3691.1990", type: standard}
---

Fixed limit gauges — thread, gap, radius and go/no-go plug gauges — check a feature against its limit without reading a scale [@s1, article body (definition and uses)]. They return a state, acceptable or rejected, rather than a size, which makes them fast for checking interchangeable parts [@s1, article body (definition and uses)]. They are bought hardened for critical work or cut for non-critical checks, and serve [[cap:ws-metrology|the measurement of dimensions and physical quantities against specifications]].

## How it works

Fixed limit gauging is established engineering, not a concept: ASME Y14.43 is described by ASME as a foundational document for the creation of fixed gages and was adopted by the US Department of Defense in 2003, while Taylor's gauging principle dates to 1905 [@s2, ASME catalog page for Y14.43]. Taylor's principle caps achievable accuracy by design: gauge standards allocate a gauge tolerance of roughly 10% of the work tolerance, placed into the work tolerance band, plus a wear allowance of roughly another 5% on the GO end only when the work tolerance is generous [@s7, sizing and 10% rule article]. For comparison, woodworking-machine acceptance standards likewise require that measuring instruments not permit errors over one third of the tolerance being checked — a useful rule of thumb when selecting a gauge [@s28, acceptance conditions].

## Choosing and performance

Cost spans three tiers: factory-direct standard metric thread plug gauges run about USD 15-45 per GO/NO-GO set for M6-M20 (USD 15-28 for M1-M6), with ISO/IEC 17025 calibration certificates available on request at USD 10-50 per gauge, while US retail hardened-steel thread SET plug gages start at USD 99, with single-size GO plus NO-GO handle sets at USD 245-277 [@s9, price guide; @s10, product page]. 3D-printed gauges verify only coarse features: FDM printers typically hold about ±0.05-0.1 mm and published tolerance tests characterize per-printer achievable clearances from 0.05 to 0.5 mm — adequate for household go/no-go gap and clearance checks at the 0.1 mm scale, but roughly two orders of magnitude coarser than the micron-level pitch-diameter accuracy that thread gauging requires [@s11, tolerance gauge tester; @s12, tolerance test roundup].

## Hazards and limits

A go/no-go gauge returns a state, acceptable or rejected, rather than a size [@s1, article body (definition and uses)]. GO-member wear dominates fixed-gauge failure modes: the GO member engages the full thread length of every conforming part and wears measurably faster, progressively shifting its effective pitch diameter, while the NO-GO member engages only the first one to one-and-a-half turns and is replaced mainly for nicks, burrs or corrosion on the flanks [@s5, wear limits article; @s6, replacement guidance]. Temperature matters as well: gauge blocks are calibrated accurate at 20 °C and should be kept at that temperature when taking measurements, and steel's linear expansion of about 11-13 × 10^-6 /K moves a 10 mm steel gauge by about 1.2 µm per 10 °C — negligible against the ~0.2 mm tolerances typical of household work, but significant for precision gauging [@s3, gauge block article; @s4, thermal expansion article].

> **Safety.** Never force a gauge onto a dirty, damaged or out-of-tolerance part: gauges must enter freely and parts must be clean before gauging. Home-made or printed gauges must not be used for safety-relevant inspection such as firearm headspace gauging, which risks case rupture and injury and requires certified hardened gauges.

## Use and maintenance

Calibrate on a usage-driven schedule rather than the calendar alone: a GO plug checking 2,000 parts per shift needs monthly checking while a drawer gauge can run annually, and quality-control practice flags a gauge for closer monitoring or planned replacement once it has consumed roughly 70-80% of its allotted wear tolerance, with accelerating wear between checks indicating harsh handling, improper storage or use on abrasive or contaminated parts [@s6, replacement guidance; @s5, wear limits article]. See also the [[gauge-acme-thread-set|Acme thread gauge set]] project.
