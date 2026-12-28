# Attribution

AC-BP-CH revision C.

Designed by Applied Commons for this pack. No third-party design file is included or adapted.

References studied, nothing copied:

| Reference | Licence | Use here |
|---|---|---|
| L'Atelier Paysan, mobile poultry house (42 m2, 250 hens) | CC BY-NC-SA 3.0 FR, **non-commercial** | reference only: floorless principle, section sizes, scale-down by transposing dimensions (AC findings 834 to 837) |
| Farm Hack mobile chicken coop | no plans published | reference only (AC findings 747, 748) |
| German mobile houses (Weiland, Iris Stallbau, Wördekemper, Brennecke and others), market overview by the NRW organic farming advisory service, 2023 | commercial designs | features only: roll-away nests, outside egg collection, automatic pop holes, steel skids (research/G-01) |
| NDSU poultry range shelter on skids (plan 5400, 1933); Washington State portable range shelter (1940) | not stated | reference only: skid-mounted range shelters |

Standards are cited, not reproduced: EN 1995-1-1, EN 1991-1-3, EN 1991-1-4, EN 338, EN 1993-1-1.

Treated-timber strength class: a purchase gate requires a C18 (or better) strength-class stamp or
certificate at delivery (as AC-BP-DR does); the fallback is re-running the checks at C14. Until that
gate is met the grade is an assumption, not a purchase condition.
Commission Implementing Regulation (EU) 2020/464 and Council Directive 1999/74/EC are cited by article/annex point, not reproduced.

## Verification log (revision C basis stage)

Primary sources were read on 2026-12-27 and the quoted provisions below were
checked verbatim against the retrieved primary text (local copies under
`evidence/`):

| Parameter | Source provision | Verified |
|---|---|---|
| max_hens_per_m2 = 6 | Reg. (EU) 2020/464 Annex I Part IV point 3 | yes — verbatim |
| perch_mm_per_hen = 180 (18 cm) | Reg. (EU) 2020/464 Annex I Part IV point 3 | yes — verbatim |
| hens_per_nest = 7 | Reg. (EU) 2020/464 Annex I Part IV point 3 | yes — verbatim |
| outdoor_m2_per_hen = 4 | Reg. (EU) 2020/464 Annex I Part IV point 3 | yes — verbatim |
| pophole_m_per_100m2 = 4 | Reg. (EU) 2020/464 Art. 15(1)(d) | yes — verbatim |
| pophole_min_height = 350, pophole_min_width = 400 | Directive 1999/74/EC Art. 4(1) point 3(b)(i) | yes — verbatim |
| perch_clear_spacing = 300, perch_wall_clearance = 200 | Directive 1999/74/EC Art. 4(1)(d) | yes — verbatim |
| usable_area_definition (30 cm / 14 % / 45 cm / nesting excluded) | Directive 1999/74/EC Art. 2(d) | yes — verbatim |
| conventional_density_reference = 9 hens/m2 | Directive 1999/74/EC Art. 4(4) | yes — verbatim |
| directive_scope = 350 laying hens | Directive 1999/74/EC Art. 1(2) | yes — verbatim |
| one nest per 7 hens; group nest 1 m2 per 120 hens | Directive 1999/74/EC Art. 4(1)(c) | yes — verbatim |
| snow s_k = 2.0 kN/m2 | EVS-EN 1991-1-3:2006/NA:2016 indicative ground snow 1.25-1.75 kN/m2, as quoted in the Kliimaministeerium LIFE IP BuildEST 2025 guide | reviewer citation; annex not read here — conservative envelope |
| wind v_b,0 = 23 m/s | EVS-EN 1991-1-4:2005+NA:2007 (Ivar Talvik) indicative v_b,0 21 m/s, as quoted in the Kliimaministeerium LIFE IP BuildEST 2025 guide | reviewer citation; annex not read here — conservative envelope |
| EN 1995-1-1 §9.2.4 Method B racking | EN 1995-1-1:2004 | cited for the Eurocode-pure alternative (finding 3); standard not reproduced |

The 8.34 m² usable-area figure of the reviewed draft is not reproduced: its
derivation is not in this stage's files. Revision C recomputes the usable area
from the as-built geometry (house 4300 x 2400 mm outer, 95 mm framing per side,
inner 4110 x 2210 mm = 9.08 m2, less 8 interior nest units 0.84 m2 = 8.24 m2
usable; 48 hens at 5.82 hens/m2, inside the 6 hens/m2 limit). The usable-area
*definition* is fixed above; the engineering stage confirms the measured area
and the deduction list in results.md.

Certification status: the flock is NOT certified organic. Every welfare figure in
this pack is design guidance against a welfare standard, not a compliance
certificate, and is stated as such in the operating guide.
