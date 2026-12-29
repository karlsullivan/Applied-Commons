---
technology: ws-mma-welding
revision: A
date: 2026-12-29
facts:
  use: {text: "Manual metal arc (stick) welding: a flux-coated consumable electrode carries the arc to the work and the flux shields the weld pool, so no shielding gas is needed.", cite: "s5, Lead and Operation sections"}
  capacity: {text: "For comparison with other arc processes, published calculator tables give SMAW electrode consumption of 0.65 kg per metre of 10 mm equal-leg fillet weld (thumb rule kg/m = 0.0065 x leg², about 0.10 kg/m for a 4 mm leg).", cite: "s21, Fillet Weld Consumable Calculation; s22, Weld consumable calculator"}
  energy: {text: "In published calculator comparisons, stick welding has the lowest deposition efficiency of the common arc processes (about 60 percent, against 99 percent for submerged arc), so more electrode is consumed per kilogram of weld metal.", cite: "s21, Fillet Weld Consumable Calculation; s22, Weld consumable calculator"}
  dependencies: {text: "Electrodes are standardised (AWS A5.1/A5.1M:2025 for carbon steel; ISO 2560:2020 internationally) with moisture tests for low-hydrogen coverings, and welders can be qualified by test to ISO 9606-1.", cite: "s4, Title page and Abstract; s7, Standard abstract and life-cycle section; s6, Scope/abstract"}
  maintenance: {text: "Low-hydrogen electrodes need moisture control in storage and use, matching the moisture testing of low-hydrogen coverings in the electrode specification.", cite: "s4, Title page and Abstract"}
  limits: {text: "Welding fumes and UV radiation from welding are IARC Group 1 carcinogens, and OSHA sets a permissible exposure limit of 5 µg/m³ for hexavalent chromium in fume as an 8-hour time-weighted average.", cite: "s2, IARC news release / Monographs Volume 118; s3, MONDO agent summary, Group 1; s1, PEL / Table Z-1"}
references:
  s1:
    title: "OSHA 29 CFR 1910.1026 - Hexavalent chromium"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026"
    type: standard
  s2:
    title: "IARC Monographs Volume 118: Welding, molybdenum trioxide and indium tin oxide"
    url: "https://www.iarc.who.int/news-events/iarc-monographs-volume-118-welding-molybdenum-trioxide-and-indium-tin-oxide/"
    type: web
  s3:
    title: "IARC MONDO agent summary: Ultraviolet radiation from welding (Vol. 118)"
    url: "https://mondo.iarc.who.int/dash/MONDO-agent-summary/MONDO-agent-summary-Ultraviolet_radiation_from_welding_118.pdf"
    type: web
  s4:
    title: "AWS A5.1/A5.1M:2025 Specification for Carbon Steel Electrodes for Shielded Metal Arc Welding"
    url: "https://pubs.aws.org/Download_PDFS/A5.1-A5.1M-2025_PV.pdf"
    type: standard
  s5:
    title: "Shielded metal arc welding - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Shielded_metal_arc_welding"
    type: web
  s6:
    title: "ISO 9606-1:2012 Qualification testing of welders - Fusion welding - Part 1: Steels"
    url: "https://www.iso.org/standard/54936.html"
    type: standard
  s7:
    title: "ISO 2560:2020 Covered electrodes for manual metal arc welding - Classification"
    url: "https://www.iso.org/standard/79320.html"
    type: standard
  s21:
    title: "Fillet Weld Consumable Calculation - WeldFabWorld"
    url: "https://www.weldfabworld.com/fillet-weld-consumable-calculation"
    type: web
  s22:
    title: "Weld consumable calculator - Australian Welding Institute"
    url: "https://welding.org.au/tools/weld-consumable-calculator"
    type: web
  s23:
    title: "Workshop size calculator / home welding shop planning guide - WorkshopCalc"
    url: "https://workshopcalc.com/workshop-size-calculator"
    type: web
---

Manual metal arc (MMA, or stick) welding strikes an arc between a flux-coated consumable electrode and the work; the flux shields the weld pool, so no shielding gas is needed [@s5, Lead and Operation sections]. The process and its consumables are standardised and classified in international and American standards, and have been in continuous standardised industrial use since the earliest extrusion-coated electrodes [@s4, Title page and Abstract; @s7, Standard abstract and life-cycle section]. The work belongs to [[cap:ws-metal-fabrication-welding|joining metal parts permanently]].

## How it works

The consumable flux-coated electrode forms the arc, and its disintegrating flux coating gives off shielding vapours and a slag layer that protect the weld pool from atmospheric contamination [@s5, Lead and Operation sections]. The process dominates maintenance and repair work [@s5, Lead and Operation sections].

## Electrodes and qualification

AWS A5.1/A5.1M:2025 is the current 15th edition, an ANSI-approved American National Standard classifying carbon steel covered electrodes for shielded metal arc welding, and it prescribes mechanical properties, usability tests and moisture tests of low-hydrogen coverings [@s4, Title page and Abstract]. ISO 2560:2020 is the parallel international classification of covered electrodes for manual metal arc welding, its 4th edition confirmed in 2026 [@s7, Standard abstract and life-cycle section]. Welders can be qualified by test to ISO 9606-1, which governs qualification testing for manual and partly mechanised fusion welding of steels [@s6, Scope/abstract]. Low-hydrogen electrodes therefore need moisture control in storage and use, matching the moisture testing in the electrode specification [@s4, Title page and Abstract].

## Consumption and equipment

For comparison with other arc processes, published calculator tables give SMAW electrode consumption of 0.65 kg per metre of 10 mm equal-leg fillet weld — a thumb rule of kg/m = 0.0065 x leg², or roughly 0.10 kg/m for a 4 mm fillet [@s21, Fillet Weld Consumable Calculation; @s22, Weld consumable calculator]. The same comparisons put stick welding at the lowest deposition efficiency of the common processes (about 60 percent, against 99 percent for submerged arc) [@s21, Fillet Weld Consumable Calculation; @s22, Weld consumable calculator]. For comparison, a published home-shop planning guide gives 150-250 sq ft (14-23 m²) for hobbyist light fabrication with a welding table, welder and hand tools, with safe clearances on all sides [@s23, Workshop size calculator / home welding shop planning guide].

## Safety

IARC classified welding fumes as carcinogenic to humans (Group 1) in Monographs Volume 118 (2017), with sufficient evidence of lung cancer and positive associations with kidney cancer [@s2, IARC news release / Monographs Volume 118]. Ultraviolet radiation from welding is also a Group 1 human carcinogen [@s3, MONDO agent summary, Group 1]. When welding stainless steels, coated or alloyed materials, the fume contains hexavalent chromium, for which OSHA sets a permissible exposure limit of 5 µg/m³ as an 8-hour time-weighted average under 29 CFR 1910.1026 (general industry) and 1926.1126 (construction) [@s1, PEL / Table Z-1].

> **Safety.** Stick welding also carries electric-shock risk from the power source and electrode holder, fire and explosion risk from sparks and spatter near flammables, metal fume fever from acute fume exposure, and Parkinson's-like symptoms from prolonged manganese fume exposure.
