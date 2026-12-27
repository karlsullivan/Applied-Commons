# Sources

Every parameter in `design-basis.md` and `design/parameters.json` traces to a
source listed here. Each source states what it is, where it was read, what was
actually taken from it, and what could NOT be verified. Verification notes are
cross-referenced in `ATTRIBUTION.md`.

## Standards and rules (welfare — verified verbatim against primary text)

- **Commission Implementing Regulation (EU) 2020/464** (rules for organic
  production under Regulation (EU) 2018/848). Official EUR-Lex PDF,
  CELEX:32020R0464, read 2026-12-27 (local copy `evidence/celex-32020R0464.pdf`,
  extracted text `evidence/celex-32020R0464.txt`).
  - Annex I Part IV point 3 (laying hens): maximum **6 birds per m² of usable
    area** of the indoor area; perch **18 cm per bird**; **7 hens per nest** or
    **120 cm² per hen** in a common nest; outdoor area **4 m² per bird**.
  - Art. 15(1)(d): pop-holes on the external boundary with combined length at
    least **4 m per 100 m² of usable area**; Art. 15(1)(e): ramp where pop-holes
    are raised.
  - Used as welfare guidance; the flock is NOT certified organic.
- **Council Directive 1999/74/EC** (minimum standards for the protection of
  laying hens). EUR-Lex text CELEX:31999L0074, read 2026-12-27 (local copy
  `evidence/eurlex-1999-74.md`).
  - Art. 2(d) "usable area": area at least **30 cm wide**, floor slope not
    exceeding **14 %**, headroom at least **45 cm**; **nesting areas are not
    usable areas**. This is the definition the stocking-density basis must use.
  - Art. 4(1)(c): at least **one nest per 7 hens**; group nests ≥ 1 m² per 120
    hens. Art. 4(1)(d): perches ≥ **15 cm per hen**, ≥ **30 cm** between perches,
    ≥ **20 cm** perch-to-wall. Art. 4(3)(b)(i): pop-holes ≥ **35 cm high × 40 cm
    wide**, total opening **2 m per 1000 hens**. Art. 4(4): stocking density must
    not exceed **9 hens per m² usable area**.
  - Art. 1(2): the Directive does not apply to establishments with **fewer than
    350 laying hens** (a small mobile flock is under this threshold).
  - Used as guidance, not as a compliance certificate.
- **EN 1995-1-1:2004 Eurocode 5**, design of timber structures. §9.2.4 Method B
  (racking resistance): openings handled by splitting the wall into separate
  panels (§9.2.4.3.1(3)); each panel sized by Eq. 9.26. Cited for the
  Eurocode-pure alternative to the SDPWS end-wall model (finding 3). Standard is
  cited, not reproduced.
- **EVS-EN 1991-1-3:2006+NA** (Eurocode 1 Part 1-3, snow loads, Estonian
  national annex) and **EVS-EN 1991-1-4:2005+NA** (Eurocode 1 Part 1-4, wind
  loads, Estonian national annex). Both exist and are catalogued by the National
  Library of Estonia DIGAR (items **48323** and **48328**), but the DIGAR copies
  are **access-restricted to authorised workplaces** and the EVS e-shop is not
  reachable from this environment. **Values NOT seen** — the site-specific snow
  load s_k and basic wind velocity v_b,0 are carried as `NA` in
  `design/parameters.json`.
- **Põllumajandusministri määrus nr 59** (Estonian ministerial regulation on the
  keeping of hens and the space/building provided for them), consolidated,
  riigiteataja.ee/akt/125112021012. Implements the welfare duties; §10(7)
  excludes holdings with fewer than 350 laying hens from the unenriched-cage
  chapter. Cited for context; the riigiteataja portal returns a JavaScript shell
  to this client, so the consolidated text was not read here.

## AC records

- Project 176 L'Atelier Paysan mobile poultry house; project 177 Farm Hack
  mobile chicken coop (reference designs, see `ATTRIBUTION.md`).
- Library research tasks design-audit:DES17 and design-audit:DES19.
- AC findings 2052 and 2055 (conf 0.95): the AWC/AF&PA perforated-shear-wall
  method treats a wall with openings as one unified shearwall with one hold-down
  at each end, versus the EN 1995-1-1 §9.2.4 Method B segmented approach with a
  hold-down at each end of every full-height segment. These are the two options
  recorded in `design-basis.md` section 4.

## What could NOT be verified (flagged, not asserted)

- **Estonian snow and wind loads** (finding 2): s_k and v_b,0 are `NA`. The
  governing national annexes are access-restricted. Do not build or stock hens
  on placeholder loads.
- **The 8.34 m² usable-area derivation** (finding 1): lives in engineering-stage
  files not supplied to this basis task. The *definition* of usable area is fixed
  here (Directive 1999/74/EC Art. 2(d)); the *measured area and deduction list*
  must be supplied by the engineering stage.
- **Treated-timber strength grade**: assumed C18; the supplier does not state a
  grade. Flagged so it is not silently assumed.

## Practice and products (reference only)

- Mobilställe am deutschen Markt, NRW organic farming advisory service
  (oekolandbau.nrw.de), September 2023: German mobile-house features.
- NDSU Extension poultry building plans; Washington State College portable range
  shelter (1940): skid-mounted range shelters.
- Retail prices and material data sheets: see the engineering stage files
  (`materials/prices.csv`, product data sheets), not re-quoted at basis stage.
