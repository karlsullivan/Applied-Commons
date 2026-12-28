# Attribution: AC-BP-FL revision A

- Design basis, parameters, acceptance logic and all corrections authored for the AC build pack
  AC-BP-FL, basis stage, revision A, on 2026-12-28. This revision responds to the review of the
  superseded reviewed draft, which was rejected on a blocker: its one-piece stepped bar could not
  perform the NO-GO test.
- Every factual claim about go/no-go gauging, feeler gauges, thermal expansion, gauge-block
  reference temperature, wear practice, micrometer least count, spring-steel composition, shim
  stock and the Measuring Instruments Directive scope is carried by a cited source [1]–[14] listed
  in sources/sources.md; quotes are verbatim from pages cached during this run and were verified
  mechanically against the cached text.
- Numerical values computed in this run (section inertia 0.05625 mm⁴ and tip deflection 0.48 mm on
  the old stepped tongue; thermal drift 0.033–0.182 µm per 10–40 K on the blades; the 0.007–0.008 mm
  wear trigger derived from the 70–80% buffer) are derived arithmetic from cited inputs and the
  review's recompute, not copied from any source. They are marked `[unverified]` in the basis.
- The review's suggested fix is implemented as specified: two hardened spring-steel blades of the
  two limit thicknesses (0.30 mm and 0.35 mm), one at each end of a handle, accepted on
  micrometer-measured blade thickness. The C75S/C100S class to EN 10132-4 is carried as a
  review-sourced specification decision; no page for that standard was retrievable in this run, so
  it is not cited as a claim.
- Supplier pages registered earlier in the run were pruned from the ledger: their URLs could not be
  re-verified as live in this run, and an uncached URL cannot be cited. The ledger ids are stable;
  pruned ids are not reused.
- Superseded material: the superseded reviewed draft's stepped-bar geometry, soft-annealed material
  route, and its "below 0.05 mm" deflection claim are not reused except where explicitly quoted as
  the correction target. That draft named no revision of its own in this pack's files.
- The gauge is a shop-floor attribute gauge, not a calibrated instrument and not a measuring
  instrument under Directive 2014/32/EU; any trade-legally or safety-relevant use requires certified
  gauges and is outside this pack.
