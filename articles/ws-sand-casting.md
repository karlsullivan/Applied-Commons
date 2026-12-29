---
technology: ws-sand-casting
revision: A
date: 2026-12-29
facts:
  use: {text: "Sand casting pours molten metal into moulds of bonded sand formed around a pattern, the route that produced the majority of metal castings.", cite: "s2, lead paragraph and 'History' section"}
  capacity: {text: "Industrial sand-casting yield is 50-65% of poured metal, with aluminium melt loss 2-3% in gas-fired crucibles and shop returns/scrap 4-5%.", cite: "s22, Foundry and Forging KPI benchmarks"}
  energy: {text: "Induction melting takes about 550-650 kWh per tonne; Estonian day-ahead electricity averaged 18.84 s/kWh (0.188 EUR/kWh) in December 2026.", cite: "s22, KPI benchmarks; s9, Vooluhind.ee Dec 2026 day-ahead prices"}
  dependencies: {text: "The process needs a pattern, moulding sand, a furnace or crucible and a fuel or power supply; green-sand moulding relies on combustible additives and mold venting.", cite: "s2, 'Molding box and materials' and 'Green sand' sections; s21, American Foundry Practice (1892)"}
  maintenance: {text: "Green-sand compactability should hold at 38-45% and moisture at 3.0-3.5% with low variance; hot return sand throws both out of band and spikes blow and scab defects.", cite: "s16, Ammen 1979 handbook; s17, Solex Thermal Science sand cooling article"}
  limits: {text: "OSHA's permissible exposure limit for respirable crystalline silica is 50 ug/m3 as an 8-hour TWA, and wet moulds, tooling or charge can cause a steam explosion that ejects molten metal.", cite: "s1, paragraph (c) Permissible exposure limit; s2, 'Molding box and materials' section"}
references:
  s1:
    title: "1910.1053 Respirable crystalline silica - OSHA"
    url: "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1053"
    type: standard
  s2:
    title: "Sand casting - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Sand_casting"
    type: web
  s3:
    title: "Foundry - Wikipedia"
    url: "https://en.wikipedia.org/wiki/Foundry"
    type: web
  s4:
    title: "Metall24 e-shop (Tallinn): aluminium sheet product listing with EUR prices"
    url: "https://metall24.ee/tooted/alumiinium"
    type: web
  s5:
    title: "GDS Butiken (Sweden): Degel A5 Morgan graphite-clay crucible product page"
    url: "https://gdsbutiken.se/produkt/degel-a5"
    type: web
  s6:
    title: "ECB euro reference exchange rate, SEK, 24 Dec 2026"
    url: "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-sek.en.html"
    type: web
  s9:
    title: "Vooluhind.ee: Estonian day-ahead electricity prices, Dec 2026"
    url: "https://vooluhind.ee/et/elektrihind/2026-12"
    type: web
  s10:
    title: "RFQdecoder: European manufacturing hourly rates by country, 2026 (Eurostat labour cost survey)"
    url: "https://rfqdecoder.com/machine-hourly-rates-europe-2026"
    type: web
  s12:
    title: "BLRT Valukoda: Estonia's only surviving foundry (quote-based service bureau)"
    url: "https://blrtvalukoda.ee/en"
    type: web
  s13:
    title: "Reftele Gjuteri: what aluminium casting costs - 10 price factors (no figures)"
    url: "https://www.reftelegjuteri.se/2026/09/04/vad-kostar-aluminiumgjutning-10-faktorer-som-paverkar-priset"
    type: web
  s16:
    title: "The Complete Handbook of Sand Casting (C. W. Ammen, TAB Books 1979)"
    url: "https://archive.org/details/TheCompleteHandbookOfSandCasting"
    type: book
  s17:
    title: "Preventing casting defects with precise foundry sand cooling (Solex Thermal Science)"
    url: "https://www.solexthermal.com/media/blog/preventing-defects-in-casting"
    type: web
  s19:
    title: "Frozen sand mold casting technology for complex thin-walled castings (J Mater Process Technol)"
    url: "https://www.sciencedirect.com/science/article/pii/S2352492824028885"
    type: paper
  s20:
    title: "Fluidity testing of frozen sand mold casting (Int J Metalcasting, 2025)"
    url: "https://link.springer.com/article/10.1007/s40962-025-01862-7"
    type: paper
  s21:
    title: "American Foundry Practice (Thomas D. West, 1892)"
    url: "https://archive.org/details/americanfoundryp00westuoft"
    type: book
  s22:
    title: "Foundry and Forging KPIs: Benchmarks for Yield, Melt Loss, Scrap, Sand, Die Life and Energy (MFG Calcs, DOE-cited)"
    url: "https://www.mfgcalcs.com/news/foundry-casting-forging-benchmarks-kpis"
    type: web
  s23:
    title: "Aluminium Casting Cost Calculator (Calculator Academy)"
    url: "https://calculator.academy/aluminium-casting-cost-calculator"
    type: web
---

Sand casting pours molten metal into moulds of bonded sand formed around a pattern, the route that produced the majority of metal castings [@s2, lead paragraph and 'History' section]. It serves [[cap:ws-casting|casting metal parts]] in shapes that are hard to machine or fabricate.

## How it works

Moulding sand is rammed around a pattern in a flask, and the cavity is then filled with molten metal. Quartz grains expand at the alpha-to-beta transition (about 680 C), which can deform the mould, so combustible additives or non-silica sands are used to mitigate it [@s2, 'Green sand' section]. Moulds must vent so that air and steam can escape: as West put it in 1892, were it not to provide for the escape of these gases, air, and steam, moulds could be rammed as hard as iron and have no blowing or scabs [@s21, American Foundry Practice, mould venting passage].

## Performance and choosing

Cold metal or slow pours cause cold shuts and misruns; period handbooks catalogue Cold Shot ('too cold a metal poured too slowly') and Misrun among the common defects [@s16, Ammen 1979 handbook defect catalog]. Sand temperature is a measured defect driver: overheated sand can lead to gas porosity and scabbing, while underheated sand can cause cold shuts and misruns [@s17, Solex Thermal Science sand-temperature article]. Dry winter air is a moisture risk: synthetic sand lost 50% of its moisture with a 2% drop in humidity, versus 33% for natural sand [@s16, Ammen 1979 handbook]. Frozen-sand (water-bond, no resin) moulding is a documented cold-climate technique: at -5 to -10 C with 4.0-5.0 wt% water it gives mould strengths comparable to conventional casting, with machining error about +/-0.25 mm and direct sand recovery above 98% [@s19, frozen-sand mould casting paper]. The fluidity of frozen-sand moulds is governed by freezing temperature and water content [@s20, fluidity testing study].

At small scale, pattern and tooling cost can dominate the per-part price: casting cost models include raw metal, melting and casting energy, labour, scrap and yield loss, and tooling amortised over the number of parts [@s23, Calculator Academy cost model]. Retail feedstock in Estonia: AW-5754/6082 aluminium sheet for melting ran 6.75-11.25 EUR/kg excluding VAT in December 2026 [@s4, Metall24 Tallinn listing]. A Morgan Degel A5 graphite-clay crucible (6.8 kg brass capacity, rated to 1590 C) retailed at GDS Butiken for 1563.00 SEK, which is 139.08 EUR at the ECB euro reference rate of 24 Dec 2026 (EUR 1 = SEK 11.238) [@s5, GDS Butiken product page; @s6, ECB euro reference rate]. Manufacturing labour cost in Estonia was about 13-16 EUR/hour in the 2026 Eurostat-based survey, against about 47.20 EUR/hour in Sweden [@s10, RFQdecoder labour cost survey]. Cast-by-service pricing is not transparent: BLRT Valukoda, the country's only surviving foundry, works quote-based with no published price list, and a Swedish foundry publishes ten cost drivers without figures [@s12, BLRT Valukoda service page; @s13, Reftele Gjuteri cost article].

## Hazards and limits

> **Safety.** Respirable crystalline silica from silica moulding sand causes silicosis, silicotuberculosis and lung cancer; OSHA's permissible exposure limit is 50 ug/m3 as an 8-hour TWA (29 CFR 1910.1053) [@s1, paragraph (c) Permissible exposure limit]. A mould, tooling or charge that is wet or not sufficiently dried can cause a steam explosion that throws molten metal about [@s2, 'Molding box and materials' section]. Other failure modes: 'floating the mold', where the pressure of heavy metal lifts the cavity out of shape in an unweighted flask [@s2, 'Pouring' section]; sand inclusions and gas pockets including hydrogen porosity, some revealed only after machining [@s2, 'Design requirements' section]; and burns from hot metal and quench oil together with organic-vapour and carbon-monoxide offgassing from sea-coal additives [@s2, 'Green sand' section; @s3, 'Heat treating' section].

## Use and maintenance

Keep green-sand properties in band: compactability 38-45% and moisture 3.0-3.5%, because hot return sand throws both out of band and spikes blow and scab defects; a small-shop practice is to sprinkle the sand heap and cover it overnight with thin plastic so condensation percolates back through [@s16, Ammen 1979 handbook; @s17, Solex Thermal Science sand cooling article]. Treat industrial KPIs as ceilings rather than household expectations: yield 50-65%, aluminium melt loss 2-3% in the gas-fired crucibles that small shops use, and shop returns/scrap 4-5% [@s22, Foundry and Forging KPI benchmarks].

See also [[cast-gingery-charcoal-foundry|Gingery charcoal foundry and green-sand casting]].
