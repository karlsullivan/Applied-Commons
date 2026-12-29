---
technology: plas-thermoplastic-recycling
revision: A
date: 2026-12-29
facts:
  use: {text: "Mechanical thermoplastic recycling sorts plastic waste, shreds it to flake, then melts and forms it by extrusion, injection moulding or sheet pressing into sheet, filament, profile or parts.", cite: "s1, Abstract"}
  capacity: {text: "Mechanical recycling is the most used method for thermoplastics because of its simplicity and cost-effectiveness.", cite: "s2, Introduction/overview section"}
  energy: {text: "For comparison, community-scale open-source systems: field measurements put shredding at about 3 kWh/h and extrusion at about 1.5 kWh/h, with extruder heat bands around 600 W.", cite: "s21, per-hour machine energy figures"}
  dependencies: {text: "For comparison, community-scale systems: extruding shaped profiles such as beams needs a metal die made by welding and machining; flat-plate sheet pressing needs no product die.", cite: "s5, beam mould materials and tools list; s7, sheetpress workspace"}
references:
  s1: {title: "ISO/DIS 15270-1 Plastics - Guidelines for the recovery and recycling of plastics waste - Part 1: General principles", url: "https://www.iso.org/standard/84585.html", type: standard}
  s2: {title: "Plastic waste recycling: an overview of the mechanical, chemical, and thermal technologies (Journal of Waste Management and Circular Economy, 2025)", url: "https://link.springer.com/article/10.1186/s44147-025-00799-2", type: paper}
  s5: {title: "Precious Plastic Community: Make a mould to extrude beams (materials/tools list for the official beam mould)", url: "https://community.preciousplastic.com/library/make-a-mould-to-extrude-beams", type: web}
  s7: {title: "Precious Plastic Community: Set up a Sheetpress Workspace (sheet output up to 1x1 m, 5-30 mm)", url: "https://community.preciousplastic.com/how-to/set-up-a-sheetpress-workspace", type: web}
  s13: {title: "ASTM D6662-22: Standard Specification for Polyolefin-Based Plastic Lumber Decking Boards", url: "https://www.astm.org/d6662-22.html", type: standard}
  s15: {title: "Precious Plastic Toolbox - Shredder Pro Specifications (official ONEARMY/academy spec + per-material throughput table)", url: "https://drskullster.github.io/academy/en/build/shredderpro", type: web}
  s16: {title: "ONEARMY Academy - Build a Shredder Machine V3 (v2.0) official spec (380V, 5.8A, 1.5 kW min, ~10 kg/h)", url: "https://raw.githubusercontent.com/ONEARMY/academy/master/docs/build/shredder.md", type: web}
  s17: {title: "ONEARMY Academy - Build an Extrusion Machine V3 (v2.0) official spec (380V, 5.8A, 1.5 kW min, ~5 kg/h, 4 h/day max, VFD note)", url: "https://onearmy.github.io/academy/build/extrusion", type: web}
  s18: {title: "Precious Plastic USA - Shredder product page (single-phase 110/220VAC 1.5 HP motor, 30:1 gearbox, USD 1,675)", url: "https://www.preciousplastic-usa.com/product-page/shredder", type: web}
  s20: {title: "Precious Plastic Bazar - Extrusion V2.1 fully built (1 HP single-phase, 70 RPM gearbox, 20 kg/h) [from search snippet of this URL]", url: "https://bazar.preciousplastic.com/machines/extruder/extruder-fully-built/extrusion-fully-built", type: web}
  s21: {title: "PolyMech Forum - Solar Powered Precious Plastic Container (per-hour machine energy, off-grid solar+storage sizing and ~8000 EUR cost)", url: "https://forum.polymech.info/t/solar-powered-precious-plastic-container/7213", type: web}
  s22: {title: "Precious Plastic Community Library - Human powered shredder (hand-crank/pedal off-grid build)", url: "https://community.preciousplastic.com/library/human-powered-shredder", type: web}
  s30: {title: "STRAP: solvent-targeted recovery and precipitation of multilayer films (Science Advances 2020) — ~100% material efficiency, cost comparable to virgin, scale-de…", url: "https://www.science.org/doi/10.1126/sciadv.aba7599", type: paper}
  s31: {title: "Comparative techno-economic analysis of mechanical, solvent-based, and chemical recycling of plastics (2025) — solvent ~1.9x, enzymatic ~3x mechanical; mechani…", url: "https://link.springer.com/article/10.1007/s43615-026-01070-3", type: paper}
---

Thermoplastic recycling by the mechanical route sorts plastic waste, shreds it to flake, then melts and forms it by extrusion, injection moulding or sheet pressing into sheet, filament, profile or parts, following the general recovery principles of ISO 15270 [@s1, Abstract]. Mechanical recycling is the most used method for thermoplastics because of its simplicity and cost-effectiveness [@s2, Introduction/overview section], turning recovered plastic into stock that meets the specification of its intended use and supporting the [[cap:mat-stock-preparation|prepare raw and recovered materials as stock]] capability.

## How it works

The mechanical route has three steps: sorting and shredding prepare a clean flake, melting consolidates the polymer, and forming — by extrusion, injection moulding or sheet pressing — gives it a new shape [@s1, Abstract]. Mechanical recycling is the most used method for thermoplastics because of its simplicity and cost-effectiveness [@s2, Introduction/overview section].

## Comparison: community-scale equipment

For comparison, community-scale open-source systems implement the same route. The V3 shredder specification calls for a 1.5 kW minimum motor at about 10 kg/h [@s16, official build spec], and the V3 extrusion machine about 5 kg/h with a 4 h/day duty limit [@s17, official build spec]. Measured throughput of the flagship double-shaft shredder is material-dependent: 41.8 kg/h on PP bottle caps, 30.9 kg/h on HDPE shampoo bottles and 8.8 kg/h on PS CD cases [@s15, per-material throughput table]. Single-phase machines are sold commercially: a complete shredder with a single-phase 1.5 HP geared motor at USD 1,675 [@s18, product page], and a fully built extruder with a 1 HP single-phase motor rated at 20 kg/h [@s20, product page]. Field measurements of this equipment put shredding at about 3 kWh/h and extrusion at about 1.5 kWh/h, with extruder heat bands around 600 W [@s21, per-hour machine energy figures]; a human-powered hand-crank or pedal shredder is a documented off-grid build that leaves only those heat bands needing electricity [@s22, community library build; @s21, per-hour machine energy figures].

## Comparison: products and alternative routes

Comparable systems show what the forming step can produce. Flat-plate sheet pressing needs no product die and yields recycled sheets up to 1x1 m and 5-30 mm thick [@s7, sheetpress workspace], while extruded beams need a metal die of at least 3 mm wall plus welding and machining tools [@s5, beam mould materials list]. Recycled polyolefin lumber has a performance specification to aim at: ASTM D6662-22 covers flexural properties, dimensional stability, weatherability, fire and slip resistance for decking boards [@s13, ASTM D6662-22]. Among alternative routes, solvent-based separation of multilayer films such as STRAP is cost-competitive only at plant scale above roughly 5,400 tonnes per year [@s30, STRAP techno-economic analysis; @s31, comparative techno-economic analysis].

## Hazards and limits

> **Safety.** Feedstock contamination is a hard constraint on output quality, and repeated reprocessing degrades mechanical properties through chain scission, so virgin polymer may need blending or stabilisation. PVC in the stream releases hydrogen chloride on thermal processing; melt temperatures bring thermal-degradation and fume exposure; and shredders and granulators present entanglement and drawing-in hazards. Keep guards in place and sort carefully.

## Use and maintenance

For comparison, community-scale practice is to run the shredder within its material ratings — hard engineering plastics such as PS shred at a fraction of the rate of polyolefin bottles [@s15, per-material throughput table] — and to keep extrusion within the stated duty cycle of 4 h/day [@s17, official build spec].
