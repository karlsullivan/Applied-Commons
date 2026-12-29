---
technology: ws-metal-coating
revision: A
date: 2026-12-29
facts:
  use: {text: "Hot-dip galvanizing protects fabricated iron and steel articles with a zinc coating specified and tested to EN ISO 1461:2009.", cite: "s6, ISO 1461:2009 (specifications and test methods)"}
  capacity: {text: "EN ISO 1461:2009 Table 3 sets minimum coating thickness by steel thickness (local/mean): 70/85 µm above 6 mm, 55/70 µm at 3-6 mm, 45/55 µm at 1.5-3 mm and 35/45 µm below 1.5 mm; centrifuged articles have lower minimums in Table 4.", cite: "s6, Tables 3 and 4"}
  dependencies: {text: "Enclosed cavities must be vented and drained: ISO 1461 clause 4.4 and Annex B prohibit galvanizing unvented enclosed cavities because they can cause explosions.", cite: "s6, clause 4.4 and Annex B"}
  limits: {text: "Renovation under clause 6.3 is limited to uncoated areas totalling no more than 0.5% of the component's surface, each no larger than 10 cm²; larger areas mean regalvanizing, and renovated coating must be at least 100 µm thick.", cite: "s6, clause 6.3"}
  maintenance: {text: "Welding, cutting or grinding galvanised steel vaporises the zinc coating (zinc boils at 907 °C) and creates zinc oxide fume; NIOSH associates this fume with metal fume fever, a self-limited syndrome.", cite: "s5, Metal Fume Fever (CDC/NIOSH)"}
references:
  s1: {title: "OSHA Fact Sheet: Controlling Hexavalent Chromium Exposures during Electroplating", url: "https://www.osha.gov/sites/default/files/publications/OSHA_FS-3648_ELECTROPLATING.pdf", type: web}
  s2: {title: "OSHA: Combustible Dust — An Explosion Hazard (Overview)", url: "https://www.osha.gov/combustible-dust", type: web}
  s3: {title: "OSHA: Isocyanates — Overview", url: "https://www.osha.gov/isocyanates", type: web}
  s4: {title: "Anodizing - Wikipedia", url: "https://en.wikipedia.org/wiki/Anodizing", type: web}
  s5: {title: "Metal Fume Fever (CDC/NIOSH)", url: "https://stacks.cdc.gov/view/cdc/225363", type: web}
  s6: {title: "ISO 1461:2009 Hot dip galvanized coatings on fabricated iron and steel articles - Specifications and test methods (PDF)", url: "https://www.galvanizeit.com/uploads/ISO-1461-yr-2009.pdf", type: standard}
  s10: {title: "Designing Welded Steel Parts for Hot-Dip Galvanizing: vent holes, distortion, ISO 1461 (Nika Steelworks guide)", url: "https://www.nikasteelworks.com/guides/design-for-hot-dip-galvanizing", type: web}
  s11: {title: "Hot-Dip Galvanizing Cost per Kg: EUR 0.45-0.90/kg (2026) - QuoteBuddy", url: "https://quotebuddy.therness.com/en/blog/costo-zincatura-a-caldo", type: web}
  s12: {title: "Hot-dip galvanizing cost per kg and minimums (RFQdecoder)", url: "https://rfqdecoder.com/hot-dip-galvanizing-cost/", type: web}
  s14: {title: "Institut Feuerverzinken: Kosten, Preise, Wirtschaftlichkeit", url: "https://www.feuerverzinken.com/korrosionsschutz/kosten-preise-wirtschaftlichkeit", type: web}
  s15: {title: "Kuumtsinkimine - Galv-Est (Estonian galvaniser, process and customer prep duties)", url: "https://galv-est.ee/kuumtsinkimine/", type: web}
  s16: {title: "Kuumtsinkimine - Kalmetal (bath sizes 6.4 x 1.1 x 1.9 m, max 1000 kg)", url: "https://kalmetal.ee/teenused/kuumtsinkimine/", type: web}
---

Coating and finishing metal parts covers paint, powder coat, anodising, polishing and hot-dip galvanizing, within the [[cap:ws-hand-tools-fastening|assemble, fasten and finish parts]] capability. Hot-dip galvanizing coats fabricated iron and steel articles with zinc to EN ISO 1461:2009, which specifies minimum coating thicknesses and test methods [@s6, ISO 1461:2009]. Anodising has been used on an industrial scale since 1923 and is governed by MIL-PRF-8625, AMS and ASTM/ISO specifications [@s4, Lead and Process sections].

## How it works

In hot-dip galvanizing, fabricated steel is immersed in molten zinc and a zinc coating forms on the surface. EN ISO 1461:2009 Table 3 sets minimum coating thickness on articles that are not centrifuged, by steel thickness: above 6 mm, 70 µm local and 85 µm mean; 3-6 mm, 55/70 µm; 1.5-3 mm, 45/55 µm; below 1.5 mm, 35/45 µm. Thickness is judged per reference area of 10 cm² with at least five magnetic readings, the mean of the area must meet the local value and the all-area mean must meet the mean value [@s6, Table 3]. Centrifuged articles - threaded and small parts spun to remove excess zinc - have lower minimums in Table 4, and centrifuging is an agreement between purchaser and galvaniser that the purchaser must state [@s6, Table 4 and Annex A.2i].

Venting and draining are safety requirements in the standard itself: ISO 1461 clause 4.4 requires venting and draining per Annex B, and Annex B states that unvented enclosed cavities must not be galvanized as they can cause explosions during hot dip galvanizing [@s6, clause 4.4 and Annex B]. Fabricator guidance for jobbing work is to give every closed tube or box section a vent and drain hole at each end, diagonally opposite and as close to the corners as possible, generously sized - at least 10 mm as an orientation, larger for larger sections, with the galvaniser confirming - and to seal-weld trapped overlaps so pickling acid cannot be trapped and bleed rust later [@s10, Designing Welded Steel Parts for Hot-Dip Galvanizing].

## Choosing a coating and a galvaniser

Galvanizing prices are calculated on weight and rise as material thickness falls, because thin steel has more surface per kilo and takes up more zinc: large solid beams can have under 10 m² of surface per tonne while light parts such as gratings reach 100 m²/t or more, and prices typically start at about EUR 250 per tonne for very heavy parts [@s14, Kosten, Preise, Wirtschaftlichkeit]. Indicative European subcontract prices for 2026 are EUR 0.45-0.90/kg overall - heavy fabrication (6 mm and above) EUR 0.45-0.60/kg, medium (3-6 mm) EUR 0.55-0.75/kg, light (below 3 mm) EUR 0.70-0.90/kg and small parts spun in a centrifuge EUR 0.90-1.50/kg - with order minimums nearly universal at EUR 150-300 per delivery and transport EUR 80-250 per round trip [@s11, Hot-Dip Galvanizing Cost per Kg; @s12, Hot-dip galvanizing cost per kg and minimums].

No northern-European jobbing galvaniser publishes a per-kg price list. Estonian galvanisers describe the process and the customer's surface-preparation duties instead: paint, lacquer, welding-spray residues and other acid-insoluble contamination must be mechanically removed before delivery, and one lists a bath up to 6.4 x 1.1 x 1.9 m with parts up to 1000 kg [@s15, Galv-Est process and customer prep duties; @s16, Kalmetal bath sizes].

## Hazards and limits

Chromic-acid anodising (Type I) and electroplating generate hexavalent-chromium mist and vapor, a confirmed human carcinogen that OSHA regulates under 29 CFR 1910.1026 with a permissible exposure limit of 5 µg/m³ as an 8-hour time-weighted average [@s1, Fact sheet body]. Grinding, sanding and polishing aluminium or magnesium produce fine metal dust that is explosible when suspended in air: even metals that do not burn in larger pieces are explosible in finely divided dust form, and the U.S. Chemical Safety Board identified 281 combustible-dust incidents between 1980 and 2005 [@s2, Overview / Highlights]. Polyurethane powder coatings use blocked isocyanate hardeners that release free isocyanate at deblocking and cure temperature of about 180-200 °C; isocyanates cause occupational asthma and sensitization at very low exposure levels and are classified as potential human carcinogens [@s3, Overview / Highlights]. Anodising tanks hold strong sulfuric or chromic acid baths with direct-current electrolysis, and hard anodising runs near the freezing point of water at elevated voltages, presenting chemical-burn and electrical hazards [@s4, Lead and Process sections].

Hot work on galvanised steel is a separate hazard: zinc boils at 907 °C, well below steel's melting point, so it boils off ahead of the weld pool and creates the characteristic dense white fume of zinc oxide. NIOSH describes metal fume fever as a benign, self-limited syndrome from fine metal particulates depositing in the alveoli, primarily associated with zinc-coated steel heated to high temperature [@s5, Metal Fume Fever (CDC/NIOSH)]. The renovation limits of clause 6.3 also bound field repair: uncoated areas for renovation by the galvaniser must not exceed 0.5% of total surface area, each area must not exceed 10 cm², larger areas mean the article shall be regalvanized unless otherwise agreed, and renovated coating must be at least 100 µm thick [@s6, clause 6.3].
