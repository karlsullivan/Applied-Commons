# Sources: AC-BP-FL revision A

Pack AC-BP-FL, basis stage, revision A. Every factual claim in `design-basis.md` carries an inline
citation to the numbered source below; the numbers are assigned by the citation ledger
(`ledger.json`) at retrieval time, so each id maps to exactly one URL. Quotes in the basis are
verbatim from the pages cached during this run and were verified mechanically against the cached
text. Pages whose extraction failed or returned an empty body are not cited.

| Key | Source | Used for | Access | Pinned |
|---|---|---|---|---|
| [1] | Go/no-go gauge (Wikipedia) | the attribute-test rule: the workpiece has to pass one test and fail the other | https://en.wikipedia.org/wiki/Go/no-go_gauge, read 2026-12-28 | page cached in `evidence/go_no_go.txt` |
| [2] | Feeler gauge (Wikipedia) | the feeler architecture this design reduces to two fixed blades | https://en.wikipedia.org/wiki/Feeler_gauge, read 2026-12-28 | page cached in `evidence/feeler.txt` |
| [3] | Thermal expansion (Wikipedia) | steel linear expansion coefficient, 11.0 to 13.0 ×10⁻⁶ /K | https://en.wikipedia.org/wiki/Thermal_expansion, read 2026-12-28 | page cached in `evidence/thermal.txt` |
| [4] | Gauge block (Wikipedia) | the 20 °C reference-temperature practice for length standards | https://en.wikipedia.org/wiki/Gauge_block, read 2026-12-28 | page cached in `evidence/gauge_block.txt` |
| [5] | GO/NO-GO Thread Gauge Wear Limits (inproteq) | wear is the governing failure; GO wears faster; the 70–80% replacement buffer | https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject, read 2026-12-28 | page cached in `evidence/inproteq.txt` |
| [9] | Directive 2014/32/EU (Measuring Instruments Directive, recast), EUR-Lex | the gauge is outside the MID: it is not one of the Annex III–XII instrument categories | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032, read 2026-12-28 | page cached in `evidence/mid.txt` |
| [11] | Micrometer (device) (Wikipedia) | least count 0.01 mm; vernier micrometer 0.001 mm; caliper accuracy ±0.02/±0.03 mm | https://en.wikipedia.org/wiki/Micrometer_(device), read 2026-12-28 | page cached in `evidence/micrometer.txt` |
| [12] | Spring steel (Wikipedia) | spring steel composition and very high yield strength — the blade material property | https://en.wikipedia.org/wiki/Spring_steel, read 2026-12-28 | page cached in `evidence/spring_steel.txt` |
| [14] | Shim (spacer) (Wikipedia) | shim stock as a recognised commercial form, in the needed thickness range | https://en.wikipedia.org/wiki/Shim_(spacer), read 2026-12-28 | page cached in `evidence/shim.txt` |

Notes:

- The ledger ids are stable identities assigned by the citation script at retrieval; they are not
  renumbered, and ids for sources pruned during the run (uncached or superseded supplier pages)
  are not reused.
- The C75S/C100S class to EN 10132-4 is named by the review as the spring-steel designation for
  shim stock; no page for that standard was retrievable in this run, so the designation is carried
  as a review-sourced specification decision, not as a cited claim.
- Caliper rated accuracy (±0.02 mm, ±0.03 mm) is stated on the micrometer page's comparison of
  length-measuring instruments and is cited to [11].
- All arithmetic in the basis (section inertia, tip deflection, thermal drift, wear-buffer trigger)
  is derived from the cited inputs and the review's recompute; it is marked `[unverified]` where it
  is this pack's own computation rather than a copied figure.
