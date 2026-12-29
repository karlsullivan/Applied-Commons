---
technology: ws-hand-measuring-layout
revision: A
date: 2026-12-29
facts:
  use: {text: "A micrometer's ratchet stop limits measuring force by slipping at a calibrated torque, so the operator's effort does not distort the reading.", cite: "s5, micrometer article"}
  capacity: {text: "Granite surface plates do not rust and are non-magnetic, and a chip does not spoil the accuracy of the overall plane of the working surface.", cite: "s8, surface plate article"}
  maintenance: {text: "Zero error is corrected arithmetically on a vernier instrument and by turning the sleeve with a pin spanner on a micrometer; calibration checks tip flatness, parallelism, the ratchet and scale linearity.", cite: "s2, zero error section; s5, micrometer article"}
  limits: {text: "Dimensional measurement is referenced to 20 °C (ISO 1:2022); steel expands about 12 µm per metre per °C, so a micrometer warmed 10 °C by the hand misreads a 10 cm length by about 1/100 mm.", cite: "s3, Foreword and Clause 4; s4, thermal expansion article; s5, micrometer article"}
references:
  s1: {title: "Wood Handbook — Wood as an Engineering Material, FPL-GTR-282 (2021), USDA Forest Service", url: "https://archive.org/details/wood-handbook-fpl-gtr-282-2021_202612", type: book}
  s2: {title: "Vernier scale - Wikipedia", url: "https://en.wikipedia.org/wiki/Vernier_scale", type: web}
  s3: {title: "ISO 1:2022 Geometrical product specifications (GPS) — Standard reference temperature (4th ed., sample PDF)", url: "https://cdn.standards.iteh.ai/samples/80702/17080fbc3edd438f98fb84b33a40e1da/ISO-1-2022.pdf", type: standard}
  s4: {title: "Thermal expansion - Wikipedia (piping expansion joints)", url: "https://en.wikipedia.org/wiki/Thermal_expansion", type: web}
  s5: {title: "Micrometer (device) - Wikipedia", url: "https://en.wikipedia.org/wiki/Micrometer_(device)", type: web}
  s6: {title: "Doiron, '20 degC - A Short History of the Standard Reference Temperature for Industrial Dimensional Measurements', J. Res. NIST 112 (2007), DOI 10.6028/jres.11…", url: "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4654601/fullTextXML", type: paper}
  s7: {title: "Richards, J. A., Modern Machine-Shop Practice, Vol. 1 (1901), public domain full text", url: "https://archive.org/details/modernmachinesho01roseuoft", type: book}
  s8: {title: "Wikipedia: Surface plate", url: "https://en.wikipedia.org/wiki/Surface_plate", type: web}
---

Hand measuring and marking-out tools — rules, squares, calipers, micrometers, dial indicators, height and bore gauges, levels and a surface plate — are used to mark out work and to measure it. Their accuracy depends on temperature control and on checking zero error, because steel grows about 12 µm per metre per °C and a hand-warmed micrometer misreads [@s4, thermal expansion article; @s5, micrometer article]. Together they serve [[cap:ws-metrology|the measurement of dimensions and physical quantities against specifications]].

## How it works

The vernier principle dates to Pierre Vernier in 1631, handheld micrometer-screw calipers were documented by Jean Laurent Palmer in 1848, and Brown & Sharpe brought them to the mass market in 1867 [@s2, History section]. A micrometer's ratchet stop limits measuring pressure by slipping at a calibrated torque, so user force does not distort readings [@s5, micrometer article]. Work is laid out from a surface plate and squares: granite plates will not rust, are non-magnetic, and a chip does not affect the accuracy of the overall plane, whereas damage to a cast-iron plate often raises surrounding material above the working plane [@s8, surface plate article].

## Temperature and reference conditions

The standard reference temperature for industrial dimensional measurement is 20 °C (68 °F): ISO 1:2022 fixes the single standard reference temperature for length measurement at t90 = 20 °C [@s3, Foreword and Clause 4], and the choice was adopted unanimously by the CIPM on 1931-04-15 before later appearing in ISO 1 and in US ASME/ANSI Y14.5 practice [@s6, history section]. Before that, rival standards coexisted — 62 °F in Great Britain, 0 °C for the metre, 25 °C in electrical work — so any measurement taken at workshop temperatures away from 20 °C must be corrected by expansivity times the temperature difference [@s6, history section; @s4, thermal expansion article].

Holding a micrometer frame warms it: if the frame heats by 10 °C, a 10 cm steel piece lengthens by 1/100 mm, which is the typical accuracy range of the instrument, so bare-hand measurement is systematically biased unless parts are soaked to room temperature [@s5, micrometer article; @s4, thermal expansion article]. Period shop practice was to match work and gauge temperature — a plug gauge measuring an inch in diameter at, say, 60 °F will be more than an inch in diameter at, say, 90 °F — and to immerse work in water at the reference temperature where needed [@s7, temperature effects section].

## Checking instruments

A vernier instrument can register a nonzero value with the jaws closed — zero error, caused by knocks or damage misaligning the zero marks — and it is correctable by arithmetic: actual reading = main scale + vernier scale − zero error, whether the error is positive or negative [@s2, zero error section]. On a micrometer the zero error is cancelled by turning the sleeve with a pin spanner, and periodic calibration checks tip flatness and parallelism with an optical flat, the ratchet, and scale linearity [@s5, micrometer article]. Granite surface plates need routine calibration with lapping or resurfacing when out of grade; US Federal Specification GGG-P-463C and ASME B89.3.7-2013 govern plate grades [@s8, surface plate article].

## Wood moisture and dimensional limits

Wood itself changes size with moisture: below the fibre saturation point (about 30% moisture content) it swells as it gains moisture and shrinks as it loses it, most in the tangential direction, about half as much radially and only slightly along the grain, which can warp, check or split a piece and invalidate any measurement [@s1, Chapter 4: Properties of Wood — Dimensional Stability]. Work should therefore be measured at a known moisture condition; see also [[timber-air-drying|air drying in stickered stacks under a roof]].
