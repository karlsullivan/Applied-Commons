# Sources

| Key | Source | Used for | Access | Pinned |
|---|---|---|---|---|
| S1 | EN 338:2016 Structural timber: strength classes, Table 1 (C24) | timber strength and stiffness values cited in the basis | standard, purchase required; values are widely reproduced | edition 2016 |
| S2 | EN 1995-1-1:2004+A2:2014 Eurocode 5: design of timber structures, general | service class 2 definition; method the calculations stage follows | standard, purchase required | edition cited |
| S3 | EN 1990:2002 Basis of structural design | partial factor 1.5 on variable actions | standard | edition cited |
| S4 | Applied Commons knowledge base, technology `ws-timber-workbenches` (id 558), failure modes and findings, incl. support spacing about 1.2 to 1.8 m (4 to 6 ft) for long stock and the 2x4 bending-estimate finding (id 3275) | need and use; duty assumptions; the absence of a certified timber capacity scheme | job brief `ac-input-3323.json`, read 2026-12-28 | technology revision 9318 |
| S5 | Applied Commons pack AC-BP-WB revision A (the worked example bench) | duty figures the roller stand's duty is scaled from; material specifications reused | `packs/AC-BP-WB/A/` in the Applied Commons repository, read 2026-12-28 | repository state at the pinned SHA |
| S6 | Applied Commons licence texts: `Licence.md`, `Licence-Docs.md`, `Licence-Hardware.md` | licence classes named in the basis and ATTRIBUTION | Applied Commons repository, read 2026-12-28 | repository state at the pinned SHA |
| S7 | BORA Tool, "Sawhorse Safety 101" (vendor safety guide), https://boratool.com/blog/sawhorse-safety-101-tips-and-tricks-for-working-safely-with-sawhorses ; TrueSquare Workshop, "Sawhorse height and load rating (capacity classes, derating)", https://truesquareworkshop.com/blog/sawhorse-height-and-load-rating/ | commercial rated-capacity practice for steel stands vs timber; the no-consumer-standard finding; failure-mode vocabulary | named in the job brief's knowledge findings (ids 3275, 3280); both URLs retrieved live 2026-12-28 (page titles matched) | URLs as recorded in the knowledge base |
| S8 | K-Rauta EE retail listings, K-Rauta EE website (product detail pages for Okko 103207 and Yato YT-79925; exact product URLs not recorded in the knowledge base, only the retailer and the reading date) | cost context only: retail sawhorses exist at 33 to 64 EUR; no price is asserted in this basis | recorded in the job brief's knowledge finding (id 4086) as read from K-Rauta EE live pages on 2026-12-25; cited through the knowledge base only, not re-fetched for this pack | date of reading as recorded |
| S9 | WORKPRO folding roller stand (ASIN B0CJM1YGDK) product manual, manuals.plus, https://manuals.plus/asin/B0CJM1YGDK | reference design: name, published dimensions (roller length, base width, height range, load capacity) recorded in design/parameters.json under `reference`; the arrangement the design adapts | page retrieved live 2026-12-30; proprietary commercial manual, dimensions cited as facts only, no design content copied | edition as published |

Notes:

- S4, S5 and S8 are read through the job brief `ac-input-3323.json` (attachment to this pack draft's task), which quotes them; the brief is the retrieval record of 2026-12-28.
- S7 and S8: the underlying vendor and retail pages are not part of the job brief; only the knowledge base's record of them is. The claims taken from them are the qualitative and price-band ones the knowledge base already recorded (no certified capacity scheme for timber stands; commercial ratings exist for steel; retail sawhorses at 33 to 64 EUR). No figure is taken from S7 or S8 that is not already in S4. The two S7 URLs were retrieved live on 2026-12-28 and their page titles matched the records; the S8 retail product pages were not re-fetched.
- The standards are cited, not reproduced; only the values used are given, in the basis and, at the calculations stage, in `engineering/calculations/calc.py`.
- No price is asserted anywhere in this basis; procurement prices belong to the costs stage (`materials/prices.csv`).

Pack AC-BP-RS revision A, basis stage.
