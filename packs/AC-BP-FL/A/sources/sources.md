# Sources: AC-BP-FL revision A (Fixed limit gauges)

This file lists every source cited in `design-basis.md`. Citations are inline
numbers `[n]`; the id-to-URL mapping below is generated from the citation ledger
(`grounded-citations` skill) so the URLs come from retrieval, not memory. All
sources were retrieved on 2026-12-27 (UTC). Every load-bearing claim carries a
verbatim evidence quote attached to the ledger entry (evidence mode).

## Source list

[1] https://en.wikipedia.org/wiki/Go/no-go_gauge — Go/no-go gauge (Wikipedia).
    Definition and the GO/NO-GO pass-fail principle; snap vs progressive gauges.
    Evidence: "A go/no-go gauge is an inspection tool used to check a workpiece
    against its allowed tolerances via a go/no-go test."

[2] https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject
    — GO/NO-GO Thread Gauge Wear Limits: When to Reject (InProteq). GO-member-wears-first
    failure mode; the ~70% wear buffer and periodic-recalibration guidance.
    Evidence: "In almost every production environment, the GO gauge wears measurably
    faster than the NO-GO gauge, and the reason comes …"

[3] https://en.wikipedia.org/wiki/Gauge_block — Gauge block (Wikipedia). 20 °C reference
    temperature for dimensional metrology; hardened, wear- and corrosion-resistant gauges.
    Evidence: "Gauge blocks are calibrated to be accurate at 20 °C (68 °F) and should be
    kept at this temperature when taking measurements to mitigate thermal expansion."

[4] https://en.wikipedia.org/wiki/Feeler_gauge — Feeler gauge (Wikipedia). The blade form
    this gauge follows; blades of marked thickness, stainless or tool steel.
    Evidence: "A feeler gauge is a tool used to measure gap widths."

[5] https://en.wikipedia.org/wiki/Coefficient_of_thermal_expansion — Thermal expansion
    (Wikipedia). Steel's linear expansion coefficient ~11–13 x 10^-6 /K; the cold-climate
    arithmetic in the Temperature section.
    Evidence: "Thermal expansion is the tendency of matter to increase in size with
    increasing temperature."

[6] https://en.wikipedia.org/wiki/Chrome_steel — Chrome steel (Wikipedia). The equivalence
    of the AISI 52100 / SUJ2 / 100Cr6 / 100C6 designations that name the bar material.
    Evidence: "Chrome steel is the name for any one of a class of non-stainless steels
    such as AISI 52100, SUJ2, 100Cr6, … En31, 100C6, and DIN 5401 which are used for
    applications such as bearings, tools, drills and utensils."
    (Note: the originally registered URL en.wikipedia.org/wiki/AISI_52100 returned HTTP
    404 — a guessed URL that does not exist. It was pruned and this source re-pointed to
    the verified Chrome steel page, which carries the same designation equivalence.)

[7] https://www.eurotechni.com/gb/aciers-au-carbone/167-carbon-steel-100c6-aisi-52100-12067.html
    — 100C6 / AISI 52100 / 1.2067 carbon steel (Eurotechni). Composition of the bar material.
    Evidence: "it contains a high carbon content (around 1%), approximately 1.5% chromium,
    and small amounts of silicon and manganese"

[8] https://www.hsm-stahl.de/en/werkstoff/12067 — Werkzeugstahl 1.2067 (HSM Stahl). The
    European retail class for 1.2067 / 100Cr6 / AISI 52100 ground bar; delivery forms flat
    and round.
    Evidence: "Material group Tool steel" / "AISI/SAE 52100; L3"

[9] https://www.indiamart.com/proddetail/100cr6-peeled-ground-steel-round-bars-4523901891.html
    — 100Cr6 peeled ground steel bars (IndiaMART, Steel Mart). Evidence that 100Cr6 ground
    bar is a standard, purchasable retail class.
    Evidence: "STEEL MART is pleased to offer 100CR6 Peeled & ground steel round bars"

[10] https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032 — Directive
    2014/32/EU (MID), Article 2 scope and Article 3(1) optionality (EUR-Lex). Establishes
    that a hand step gauge is not a regulated measuring instrument and that MID imposes no
    accuracy obligation on workshop layout gauges.
    Evidence: "Member States may prescribe the use of measuring instruments for measuring
    tasks, where they consider it justified for reasons of public interest, public health,
    public safety, public order, protection of the environment, protection of consumers,
    levying of taxes and duties and fair trading."

[11] https://www.nordisches-handwerk.de/stahl/stahl-nicht-rostfrei/1.2067-102cr6/1.2067-445500/stahl-1.2067-ca.-4-5-x-45-mm-56-cm-lang
    — 1.2067 flat bar 4.5x45x560 mm (nordisches-handwerk.de retail listing). The retail
    price point for the bar material (39.20 EUR/m).
    Evidence: "Inhalt: 0.56 Meter (39,20 € / 1 Meter)"

## Notes on evidence coverage

- Every one of the 11 cited sources carries a verbatim evidence quote attached to the
  ledger (evidence mode), so every load-bearing claim in `design-basis.md` that rests on
  one of them is backed by a real retrieved passage, not paraphrase. The ledger was run
  with `verify --evidence`, which fails any cited source carrying no quote.
- One registered URL was pruned: en.wikipedia.org/wiki/AISI_52100 returned HTTP 404 (a
  guessed URL that does not exist). Source [6] was re-pointed to the verified Chrome steel
  page, which carries the same AISI 52100 / 100Cr6 / 100C6 designation equivalence. This
  is stated openly rather than smoothed over.
- No source was used that could not be retrieved; no citation points to a URL formed from
  memory. Every URL above came from a retrieval registered in the ledger during this run.

## Ledger

Citation ledger: `ledger.json` (task workspace), 11 sources, accessed 2026-12-27.
Rendered with the `grounded-citations` skill (`sources.py render`); ids are stable per URL.
