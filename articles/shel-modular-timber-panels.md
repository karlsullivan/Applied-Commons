---
technology: shel-modular-timber-panels
revision: A
date: 2026-12-29
facts:
  use: {text: "Prefabricated insulated timber wall, floor and roof panels on a module grid, fabricated off-site under in-plant quality control with third-party factory audits and assembled on site.", cite: "s1, Compliance Pathway steps 03-04"}
  capacity: {text: "The Skylark system cuts 18 mm OSB3 or spruce-plywood blocks with blanket insulation for walls up to three storeys, with a wall block of about 39 kg; the specification quotes a U-value of about 0.14 W/m2K for the system and 0.15 W/m2K for the Skylark 250 wall.", cite: "s3, Tech Spec 2025 (system and thermal sections)"}
  energy: {text: "A Maslow-class CNC draws under 1 A for the machine and 7 A for the router at 120-240 V (roughly 0.85-1.7 kW peak), with a 70 mm maximum cut depth in multiple passes.", cite: "s16, FAQ (electrical ratings and cut depth)"}
  dependencies: {text: "Cutting needs a CNC router whose bed fits a 1220x2440 mm (4x8 ft) sheet, using 18 mm structural plywood or OSB; substitute panel products need a structural engineer to specify them.", cite: "s15, Manufacturing Guide; s18, Appropedia notes"}
  maintenance: {text: "The durability claim for the blocks is conditional: a certified life of 60 years applies provided blocks are kept dry and protected from weather, condensation, rodents and insect attack, with an internal vapour barrier and high airtightness backed by mechanical ventilation.", cite: "s3, Tech Spec 2025 (durability section)"}
  limits: {text: "The 2025 technical specification states the Skylark system has not been tested for earthquake resistance, so a structural engineer should conservatively assume zero ductility; large-scale structural testing has been static racking only.", cite: "s3, Tech Spec 2025 (seismic section); s4, BRE P120099-1000"}
references:
  s1:
    title: "ICTT: Modular & Prefabricated Construction Compliance Support for North America"
    url: "https://www.icttglobal.com/featured-programs/modular-building-compliance"
    type: web
  s2:
    title: "APA: ANSI/APA PRS 610.1 Standard for Performance-Rated Structural Insulated Panels in Wall Applications"
    url: "https://www.apawood.org/guides-tools-training/technical-document-library/standards/ansiapa-prs-6101-standard-for-performance-rated-structural-insulated-panels-in-wall-applications"
    type: standard
  s3:
    title: "WikiHouse Skylark Technical Specification 2025 (durability, seismic, airtightness, thermal sections)"
    url: "https://cdn.prod.website-files.com/6118e2d27c92cc41c39747a0/6734731aafda7cecf84adcfe_WikiHouse%20Skylark%20Technical%20Specification%202025.pdf"
    type: manual
  s4:
    title: "BRE WikiHouse Structural Testing Report P120099-1000 (2021-22, static racking, 42 pp)"
    url: "https://cdn.prod.website-files.com/612569c3243035968aaf61f1/63bd2241fcfa44e1789937c6_BRE_WikiHouse%20Structural%20Testing%20Report.pdf"
    type: paper
  s6:
    title: "WikiHouse: Principles of good design (incl. 'Staying cool' hot-climate guidance)"
    url: "https://www.wikihouse.cc/design/principles-of-good-design"
    type: web
  s7:
    title: "Mechanical Performance of Plywood TIE Joints Under Tension and Shear in the WikiHouse Skylark Modular System (Materials 18(20):4738, 2025)"
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC12566597/"
    type: paper
  s8:
    title: "Forum: 2-year Wren-method WikiHouse in-situ damp/mould failure with LoRa cavity sensor data (temperate)"
    url: "https://community.wikihouse.cc/t/wikihouse-build-moisture-problem-in-bio-based-insulation-seeking-advice/1444"
    type: web
  s15:
    title: "WikiHouse - Manufacturing Guide (official project documentation; sheet size, Maslow-vs-gantry tiers, materials, microfactory cost)"
    url: "https://wikihouse.cc/guides/manufacturing"
    type: manual
  s16:
    title: "Maslow CNC - Frequently Asked Questions (official; electrical ratings, cut depth, feed rates)"
    url: "https://www.maslowcnc.com/faq"
    type: web
  s17:
    title: "Maslow 4.1 Kit - official shop (price US$525.00; router excluded; worldwide shipping)"
    url: "https://shop.maslowcnc.com/"
    type: web
  s18:
    title: "WikiHouse - Appropedia (CC0 license, OSB vs plywood notes, shipping-container site deployment, sheet gauge)"
    url: "https://appropedia.org/WikiHouse"
    type: web
  s23:
    title: "Rural Diversification / ReFrame Studio: Is WikiHouse a cost-effective and sustainable way to build holiday lets? (15 Apr 2026; GBP 400-450/m2 chassis figure fr…"
    url: "https://ruraldiversification.co.uk/insight/is-wikihouse-a-cost-effective-and-sustainable-way-to-build-holiday-lets"
    type: web
  s24:
    title: "Het kan in Almere: Eerste 'Wikihouse-wijkje' ter wereld bewoond (26 Sept 2024; targets affordable housing for low/middle incomes; cost from ~EUR 165,000 incl.…"
    url: "https://www.hetkaninalmere.nl/wonen/nieuws/eerste-wikihouse-wijkje-ter-wereld-bewoond"
    type: web
---

Modular timber panel construction uses prefabricated insulated timber wall, floor and roof panels on a module grid, assembled on site. Off-site fabrication with in-plant quality control and third-party factory audits is the defining production route; the compliance framework exists to certify the factory rather than the site [@s1, Compliance Pathway steps 03-04]. It serves the capability [[cap:shel-structure-envelope|Weatherproof structure and wall systems]].

## How it works

Panels are cut from 2440x1220x18 mm structural timber, usually spruce plywood or structural OSB, on any CNC router whose bed fits a 4x8 ft sheet; the manufacturing guide notes that parts can in theory be produced anywhere such a router fits, even in a garage. Files carry a 0.25 mm tolerance offset to absorb sheet thickness variation, and a 900/300 mm profile gauge maximises the use of each standard sheet to minimise offcuts [@s15, Manufacturing Guide; @s18, Appropedia notes]. A low-cost tier uses Maslow-class machines: the Maslow 4.1 kit is US$525 and explicitly excludes the required router, a single remote-house build fits the prototyping tier, and production beyond about 50 sheets needs a gantry-based CNC router [@s17, Maslow 4.1 kit shop; @s15, Manufacturing Guide]. The WikiHouse Skylark system cuts 18 mm OSB3 or spruce-plywood CNC blocks with blanket insulation for walls up to three storeys, with a wall block of about 39 kg; the technical specification quotes a U-value of about 0.14 W/m2K for the system and 0.15 W/m2K for the Skylark 250 wall [@s3, Tech Spec 2025 (system and thermal sections)]. Performance-rated structural insulated panels are covered by the American national standard ANSI/APA PRS 610.1, which sets manufacturing, qualification, quality assurance, design and installation requirements [@s2, ANSI/APA PRS 610.1-2023 standard page].

## Choosing and performance

A 2025 peer-reviewed study of full-scale 18 mm Pinus radiata plywood TIE joints found the weather-resistant variant strongest in tension (7.7 kN) and the fire-resistant variant strongest in shear (8.2 kN); the fire-retardant treatment induced brittle fracture with significantly reduced ductility [@s7, Materials 18(20):4738]. Large-scale structural testing of the Skylark system has been static racking: the BRE P120099-1000 report (2021-22) covered four full-height panels plus one 3D module [@s4, BRE P120099-1000]. A UK certified-designer figure puts the insulated chassis/frame at about GBP 400-450 per m2 of internal floor area, excluding foundations, cladding, windows, services and finishes [@s23, ReFrame Studio cost article]. In Almere, Netherlands, 27 self-build WikiHouses targeting affordable housing for low and middle incomes were delivered from about EUR 165,000 including land, development and construction [@s24, Almere project report].

## Hazards and limits

The 2025 technical specification states the system has not yet been tested for earthquake resistance but can still be used in seismic areas, with the structural engineer conservatively assuming zero ductility [@s3, Tech Spec 2025 (seismic section)]. The durability claim is explicitly conditional on keeping blocks dry and protected: a certified life of 60 years applies provided blocks are kept dry, and the chassis is lined internally with a vapour barrier to prevent condensation, with high airtightness and mechanical ventilation (MVHR) stressed [@s3, Tech Spec 2025 (durability section)]. A documented roughly 2-year-old Wren-method build developed damp insulation and mould inside the walls, with cavity sensors indicating that the flax insulation drew in outdoor moisture [@s8, WikiHouse community moisture thread]. In hotter climates, official guidance calls for shading, ventilation and additional thermal mass to prevent overheating, because the lightweight timber system has low thermal mass [@s3, Tech Spec 2025; @s6, Principles of good design].

## Use and maintenance

Keep panels dry during transport, storage and on-site exposure before the envelope is dried in, and protect the blocks from weather, condensation, rodents and insect attack [@s3, Tech Spec 2025 (durability section)]. Because airtight panelised envelopes need designed mechanical ventilation, the specified MVHR must be provided to avoid moisture accumulation [@s3, Tech Spec 2025 (durability section)].

> **Safety.** Fire-retardant treatments can reduce joint ductility through brittle fracture [@s7, Materials 18(20):4738], and untested seismic performance means connections and load paths need an engineer's check [@s3, Tech Spec 2025 (seismic section); @s4, BRE P120099-1000].

See also [[build-wikihouse|WikiHouse]] and [[build-wikihouse-skylark|WikiHouse Skylark]].
