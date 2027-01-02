# Attribution: AC-BP-FL revision A

- Design basis, parameters, acceptance logic and all corrections authored for the AC build pack
  AC-BP-FL, basis stage, revision A, on 2026-12-30. This revision settles the four major findings
  of the review of the prior draft while keeping the two-blade go/no-go concept the review directed.
- The four findings, and where each is settled: (1) fixed acceptance band — the implemented limits
  are the band members 0.30 mm and 0.35 mm, not the measured blade actuals (design-basis.md
  "Structure", acceptance criteria 1–2; parameters.json `acceptance`); (2) ambiguous/ incomplete
  blade limits — the bare 0.31/0.36 scalars are replaced with explicit lower/upper acceptance limits
  per blade plus the fixed band members (parameters.json `acceptance`, `limits`); (3) wear trigger
  below instrument resolution — the 0.008 mm trigger is raised to 0.01 mm, equal to the micrometer
  least count (design-basis.md "Assumptions and limits", criterion 6; parameters.json `duty`); (4)
  no permanent identification — a permanent GO/NO-GO mark is added to each blade and matched on the
  handle (design-basis.md "Structure", criterion 4; parameters.json `controlled.identification`,
  `acceptance.identification_check`).
- The reference design is the Applied Commons related design gauge-acme-thread-set ("Acme thread
  gauge set", jeffthompson, discovered project 583, CC-BY-SA 4.0). Only its public go/no-go
  attribute-gauge concept is kept; no geometry, drawing or text is copied. Its licence and the
  related-designs note are recorded in design-basis.md "Reference design" and parameters.json
  `reference`.
- Every factual claim about go/no-go gauging, feeler gauges, thermal expansion, gauge-block
  reference temperature, wear practice, micrometer least count, spring-steel composition, shim
  stock and the Measuring Instruments Directive scope is carried by a cited source [1]–[14] listed
  in sources/sources.md. The C75S/C100S class to EN 10132-4 is a review-sourced specification
  decision; no page for that standard was retrievable, so it is not cited as a claim.
- Numerical values computed in this run (thermal drift 0.000033–0.000156 mm per 10–40 K on the
  blades, the 0.3% drift-to-band ratio, the 0.01 mm wear trigger set at the instrument least count)
  are derived arithmetic from cited inputs, not copied from any source. They are marked `[unverified]`
  in the basis.
- Superseded material: the prior draft's measured-actuals-as-limits acceptance scheme, its bare
  0.31/0.36 mm blade limits, its 0.008 mm wear trigger, its missing blade identification, and its
  soft-annealed 1.2067 bar material route are not reused. The prior draft's stepped-bar geometry and
  its "below 0.05 mm" deflection claim are likewise not reused except where quoted as the correction
  target.
- The gauge is a shop-floor attribute gauge, not a calibrated instrument and not a measuring
  instrument under Directive 2014/32/EU; any trade-legally or safety-relevant use requires certified
  gauges and is outside this pack.
