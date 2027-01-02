# Sources: AC-BP-FL revision A

Pack AC-BP-FL, basis stage, revision A. Every factual claim in `design-basis.md` carries an inline
citation to the numbered source below. The numbers are assigned by the citation ledger for this
revision; the mapping is generated mechanically and not retyped.

The four review findings were settled as follows. Finding 1 (fixed band): the prior draft made the
measured blade actuals the acceptance limits, so the implemented band could shift or narrow; this
revision fixes the implemented limits at the band members 0.30 mm and 0.35 mm, and reduces blade
measurement to a manufacture check against a 0.01 mm window that keeps each blade inside the band.
Finding 2 (ambiguous parameters.json limits): the bare `go_blade_limit` 0.31 / `nogo_blade_limit` 0.36
scalars are replaced with explicit lower and upper acceptance limits for each blade plus the fixed
band members, all consistent with the corrected scheme. Finding 3 (wear trigger below instrument
resolution): the 0.008 mm trigger is raised to 0.01 mm, equal to the ordinary micrometer's least
count, so the movement is detectable on the stated instrument; a finer trigger requires a vernier
micrometer, which the source names. Finding 4 (no identification): a permanent GO/NO-GO mark is added
to each blade and matched on the handle, and added to the acceptance criteria.

## Carried from revision A (the two-blade concept, unchanged)

The two-blade go/no-go architecture, the two limit thicknesses 0.30 mm and 0.35 mm, the
blade-blade separation, the handle as a passive carrier, the blade-as-shim-stock material route, the
20 °C length-standard practice, and the thermal drift numbers are the design decisions and derived
arithmetic the prior revision A carried. They are not re-cited here beyond the cited sources that
actually support each claim.

## Cited sources

[1] Go/no-go gauge — Wikipedia. https://en.wikipedia.org/wiki/Go/no-go_gauge
    Verbatim: "A go/no-go gauge, go-and-not-go gauge or go no-go gauge is a type of gauge used for...
    The check involves the workpiece having to pass one test ( go ) and fail the other ( no-go )."
    Supports: the go/no-go attribute-test principle; the PASS/FAIL rule in "Need and use",
    "Structure", and acceptance criterion 5; the regulatory scope note in "Assumptions and limits".

[2] Feeler gauge — Wikipedia. https://en.wikipedia.org/wiki/Feeler_gauge
    Verbatim: "A feeler gauge is a tool used for measuring gap sizes. It consists of a number of
    small lengths of steel of different thicknesses with measurements marked on each piece."
    Supports: the feeler-set description in "Structure" and "Environment and materials", and the
    "why not a feeler gauge" reading-step argument.

[3] Thermal expansion — Wikipedia. https://en.wikipedia.org/wiki/Thermal_expansion
    Verbatim: "The coefficient of linear thermal expansion for steel is 11.0 to 13.0 ×10⁻⁶ /K."
    Supports: the steel expansion coefficient in "Environment and materials" and "Assumptions and
    limits". The drift figures derived from it are arithmetic [unverified], not a quoted result.

[4] Gauge block — Wikipedia. https://en.wikipedia.org/wiki/Gauge_block
    Verbatim: "Gauge blocks are used as length standards ... The reference temperature is 20 °C."
    Supports: the 20 °C reference-temperature practice noted in "Assumptions and limits".

[5] InProTeq — Go & No-Go Thread Gauge Wear Limits: When to Reject.
    https://www.inproteq.com/insights/go-no-go-thread-gauge-wear-limits-when-to-reject
    Verbatim: "the GO gauge wears measurably faster than the NO-GO gauge"; "flagging a gauge for
    closer monitoring or planned replacement once it has consumed roughly 70–80% of its allotted
    wear tolerance".
    Supports: the wear-failure mode, the GO/NO-GO wear asymmetry, and the wear-buffer analogy in
    "Assumptions and limits". The wear trigger itself is this pack's choice, set at the instrument
    least count (see Finding 3), not a figure quoted from this source.

[9] Directive 2014/32/EU (Measuring Instruments Directive, recast) — EUR-Lex.
    https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014L0032
    Verbatim: the Directive applies to measuring instruments falling within the ten categories listed
    in its Annexes (MI-001 to MI-010).
    Supports: the regulatory scope note in "Assumptions and limits" — a hand-held two-blade gap gauge
    is not one of the listed categories.

[11] Micrometer (device) — Wikipedia. https://en.wikipedia.org/wiki/Micrometer_(device)
    Verbatim: "The thimble has 50 graduations, each being 0.01 millimetre"; a vernier micrometer
    "permits measurements within 0.001 millimetre"; a 150 mm digital caliper has "a rated accuracy of
    ± 0.02 mm" and "± 0.03 mm".
    Supports: the least-count figure (0.01 mm), the vernier-micrometer alternative, and the caliper
    rejection in "Assumptions and limits" and acceptance criterion 6. This source carries both the
    Finding 3 resolution and the metrology least-count statement.

[12] Spring steel — Wikipedia. https://en.wikipedia.org/wiki/Spring_steel
    Verbatim: "Spring steel covers a wide range of steels ... generally low-alloy manganese,
    medium-carbon steel or high-carbon steel with a very high yield strength."
    Supports: the blade material property in "Environment and materials".

[14] Shim (spacer) — Wikipedia. https://en.wikipedia.org/wiki/Shim_(spacer)
    Verbatim: "High quality shim stock such as laminated shims can be bought commercially."
    Supports: the commercial shim-stock form in "Environment and materials".

[15] Acme Thread Gage, by jeffthompson, 3D-printable and laser-cuttable Acme thread gage set for
go/no-go checking of Acme threads (related design, CC-BY-SA 4.0).
https://www.thingiverse.com/thing:4533630
    Verbatim: "These gauge are 1/16\" (1.6 mm) thick and are 2\" long. I used 1/16\" (1.5 mm) acrylic
    for the laser cut version."
    Supports: the Reference design section — the reference's own published dimensions and the
    licence-discrepancy note.

[16] Acme Thread Gage by jeffthompson, Thingiverse product page (thing:4533630). The page's own
published dimensions are copied into `design/parameters.json` under `reference`: gage thickness
1.6 mm (1/16 inch), gage length 2 inch (50.8 mm), laser-cut stock 1.5 mm (1/16 inch) acrylic,
connected with #6-32 bolt and nut. A 3dstl.io mirror of the same set lists the licence as
CC-BY-NC-SA (non-commercial); the Applied Commons record's CC-BY-SA 4.0 is taken as authoritative
and the discrepancy is recorded in `gaps`.
https://www.thingiverse.com/thing:4533630

## Sources NOT cited (intentional)

The prior revision A registered several supplier/standard pages that are not used as claims here:
- EN 10132-4 (spring-steel delivery condition): no retrievable page in this run; the C75S/C100S
  designation is carried as a review-sourced specification decision, not cited as a claim.
- Supplier pages for 0.30/0.35 mm shim stock: URLs could not be re-verified live; an uncached URL
  cannot be cited.
- Feeler-gauge tolerance tables and thread-gauge ISO 1502 fit codes: not used as claims.

Any citation id that names no source is an error in this file or in `design-basis.md`. The ledger
mapping is generated mechanically by the citation tooling for this revision and is not retyped.
