# Sources

AC-BP-RA revision A source register. Every figure in this pack traces to one of
these sources or is labelled an AC adaptation assumption.

| Key | Source | Used for | Access | Pinned |
|---|---|---|---|---|
| S1 | Louis A. Helfrich and George Libey, "Fish Farming in Recirculating Aquaculture Systems (RAS)", Department of Fisheries and Wildlife Sciences, Virginia Tech | reference design geometry (nine units, tank/sump/biofilter sizes), U-tube well depth and pipe sizes, loop flow and exchange rate, makeup water and effluent, photoperiod, production capacity, water-quality limits (ammonia, nitrite, pH and temperature for nitrification), oxygen consumption of nitrification, maintenance frequencies, alarm-response urgency | https://web.archive.org/web/20160304133156/http://fisheries.tamu.edu/files/2013/09/Fish-Farming-in-Recirculating-Aquaculture-Systems-RAS.pdf | sha256 3460358df03177882cb167fa251c25d692d6c6395bc334aa1b79ff38a08bed58; retrieved and hash-verified 2026-12-30; re-fetched and hash-verified again 2027-01-01 |
| S2 | Thomas M. Losordo, Michael P. Masser and James Rakocy, "Recirculating Aquaculture Tank Production Systems: An Overview of Critical Considerations", SRAC Publication No. 451, September 1998 (revised) | stocking-density worked example (0.5 lb fish/gal, 1.5 percent body weight/day), ammonia production fraction (~3 percent of feed), water-quality limits (un-ionized ammonia 0.05 mg/L, nitrite below 1 mg/L, carbon dioxide below 20 mg/L), dissolved-oxygen guidance (close to saturation, > 7 mg/l), pure-oxygen saturation benefit, aeration and degassing guidance | https://www.srac.msstate.edu/pdfs/Fact%20Sheets/451%20Recirculating%20Aquaculture%20Tank%20Production%20Systems-%20An%20Overview%20of%20Critical%20Considerations.pdf | sha256 cd58067d0f9ee493d3b998dc1750ea1ac4f068d9e28c7875d3a2b64312793a6c; retrieved and hash-verified 2026-12-30; re-fetched and hash-verified again 2027-01-01 |
| S3 | Dalsgaard, J., Pedersen, P.B., Badiola, V., 2013. "Farming different species in RAS in Nordic countries: Current status and future perspectives." Aquacultural Engineering 53:2-13 (brief-corpus research finding id 4836, confidence 0.85) | species-specific dissolved-oxygen operating guidance for warmwater RAS (Nile tilapia grow-out): DO kept above 5 mg/L, feeding stopped below 3 mg/L - used to set the controlling DO minimum in revision A (section 9) | https://backend.orbit.dtu.dk/ws/portalfiles/portal/51114212/Aquacult_eng.pdf | secondary citable source, not one of the two pinned basis documents; re-fetch and confirm before relying on the figure at the model stage |

Notes on use:

- S1 is a US public-domain extension publication. Its published dimensions and
  operating figures are used as facts; no drawings or text are reproduced beyond
  short quoted sentences attributed inline.
- No local evidence copies of the two PDFs are shipped in this package. The
  authoritative retrievable location for each source is the pinned URL above;
  the sha256 pin lets any reader re-fetch and confirm the exact bytes. (An
  earlier draft claimed local copies under evidence/ that are not in the
  package manifest; those claims are removed.)
- The stocking density in this pack (60 kg/m3) is the S2 worked example
  converted (0.5 lb/gal = 59.9 kg/m3, rounded) and is an adaptation assumption
  for the AC reference unit, not a measurement of this unit.
- S1 and S2 disagree on the nitrite ceiling: S2 says nitrite-nitrogen should
  remain below 1 mg/l in most cases (and not exceed 10 mg/l for long periods);
  S1 says nitrite should be kept below 0.5 mg/L. The stricter S1 limit is
  adopted and recorded in `design/parameters.json` with both readings noted.
- S1 and S2 disagree on the free carbon dioxide ceiling: S1 says less than
  30 mg/l, S2 says less than 20 mg/l for most species. The stricter S2 value
  (20 mg/l) is adopted and the disagreement recorded.
- Dissolved oxygen: S2 states the ambient tank dissolved oxygen is maintained
  "close to atmospheric saturation (> 7 mg/l)" and that atmospheric saturation
  "rarely exceeds 8.75 mg/l in warm water applications". The "> 7 mg/l" figure is
  an aeration-transfer condition, not a species tolerance. Revision A sets the
  controlling DO minimum at 5 mg/L (feeding stopped below 3 mg/L) from operating
  warmwater RAS guidance (S3, Dalsgaard et al. 2013), and retains 7 mg/L as the
  aeration design target. See design-basis.md section 9.
- Nitrification temperature: S1 states the optimum is 85 F (29.4 C) in one
  passage and "about 27-28 C" in another. The pack adopts 27-28 C for kinetics
  and records both; see design-basis.md section 9.
- Conversion constants used (no hand arithmetic): 1 US gal = 3.785411784 L,
  1 lb = 0.45359237 kg, 1 ft = 304.8 mm, 1 hp = 0.7457 kW.
