<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: screen for an open propagation bench design to adopt

Made on 2026-12-12 by Claude Code (claude-opus-5-5) for the maintainer, before revision A.

## What AC already holds

AC was searched before the design and again on 2026-12-12 after it, read-only, in the AC database.

**Queries** (case-insensitive regular expressions):

1. `library_records`: name matches `seed|propagat|nursery|greenhouse|seedling|tray|bench|polytunnel`, or payload matches `propagat|seedling|seed tray|potting bench` (91 rows, most of them unrelated benches).
2. `library_findings` on those records, or with a value matching `propagat|seedling|seed tray|bench`: 0 rows.
3. `library_research`: task key on A022, X029, ENT09, COM01, X026, A034, X028 or RES24, or summary matching `propagat|seedling|seed tray|greenhouse|bench`: 1 row (51, `reconcile:CAP32`, workshop materials handling, unrelated).
4. `library_tasks` on the same subjects: 1 row (86, `enterprise-evidence:ENT09`, open).
5. `projects`: name matches the query-1 terms, or summary matches `propagat|seedling|seed tray`.
6. `findings` for those projects, and any finding matching `propagat|seedling|seed tray|bench|humidity|condensation`.
7. `design_archives` for those projects, or with a source URI matching `bench|greenhouse|propagat`: 0 rows.
8. `standards`: all 77 codes read by name.
9. `library_links` from the records used: 0 rows.

**Records used and what each changed**

| AC record | What it holds | Effect on the design |
|---|---|---|
| Library item A022 (seed tray blocker; record 336) | outputs "soil blocks for starts"; CAP09; ENT09 | Sets the load: trays or soil blocks, wet, closely packed. This is the basis of the 100 kg/m2 duty and the tray table. |
| Library item X029 (propagation heating bench; record 533) | process "control root-zone temperature"; ENT09 season-extension candidate (revenue link X029-ENT09) | This pack is X029 without the heat. The duty covers a 50 mm wet sand bed for later heat mats or cable, and the mains rule is referenced, not built. |
| Enterprise ENT09 (seedling nursery; record 972), revenue link A022-ENT09 | unit of sale "tray or plant"; gates "Plant health", "Biosecurity"; cost driver "Plant losses"; minimum requirements X028, A022, A008 | Needs a top that can be cleaned between batches: no ply, no glue, no closed joints on the top; a hygiene-cleaning row in `A/operation/maintenance.md`. Economics: no revenue claimed. |
| Community system COM01 (record 1001) | priority function "propagate plants" | Purpose only. |
| Library items X028 (greenhouse frame system), A050 (vent opener), A051 (thermometer hygrometer) | seed records, no specification | Confirms the bench stands in a greenhouse or polytunnel with no AC climate data, so service class 3 is assumed, not measured. |
| Library items X026 (seedling transplanter), A034 (planting trowel) | downstream of the bench | None. |
| Resource RES24 (food-contact mesh and trays) | needs "material, aperture, cleanability and temperature limit" | Trays are bought, not part of this pack; RES24 applies to them, not the bench. |
| Finding 760 (project 178, Farm Hack root washer) | single-layer elevated drainage on mesh or rack, so water runs off and air circulates, is the cheap fix for humidity rot | Supports the slatted top with 20 mm or wider gaps over a closed top. |
| Finding 755 (project 178) | rot from humidity and lack of airflow (UMass) | Same as 760. |
| Findings 632 and 629 (project 140, WikiHouse) | timber durability claims depend on keeping it dry; no in-situ high-humidity data | Supports treating the bench as wet service: service class 3, treated timber, sealed cut ends, stainless screws, feet on slabs. |
| Library task 86 (`enterprise-evidence:ENT09`, open) | ENT09 market and cost evidence missing | None; noted in `A/economics/productive-economics.md`. |
| Standards `ac-build-pack-docs`, `ac-transport-dimensions` | | Applied: OKH manifest, nameplate, licences; mass over 25 kg stated as a two-person lift. |
| Standards `ac-mains-inlet` | | Referenced for heat mats; the bench has no electrics. |
| Standard `ac-food-water-contact-materials` | | Not applicable: trays, not the bench, hold the growing media, and no food is handled on it. |

**Projects checked that hold nothing:** 160 (ESP32 greenhouse tower), 162 (Arctic Ilua), 163 (Insulated Hydronic Thermos Greenhouse), 167 (OSE aquaponic greenhouse), 169 (Yorklands aquaponics greenhouse), 171 (OASYS aquaponics), 202 (Deep Winter Greenhouse), 284 (Polytunnel / hoop house), 285 (OSSI), 396 (Pulp It moulds). They have no findings and no design archives.

**What AC lacked:** a library item for an unheated propagation bench (the nearest is X029); any library finding or library research on A022, X029, X028 or ENT09; greenhouse humidity and condensation data for a northern site; a tray-format survey; bench loads; a timber-treatment or service-class decision for wet service; archived bench designs. All of these came from outside AC (below and `A/sources/sources.md`) or from engineering judgement.

**Did the AC research change the design?** No. The first check found the library records above; findings 755, 760, 629 and 632 and task 86 were found in the second check, after the design was engineered. They support the slatted top and the wet-service materials and change nothing.

## Screen

Same tests as the sawhorse and workbench screens: to adopt, a design needs a confirmed open licence with no non-commercial clause, enough documentation to build without guessing, and a fit to the envelope (one person, hand power tools, timber the workshop can buy, wet service under cover, standard tray sizes).

### Method

Web searches for propagation, potting and greenhouse bench plans with drawings and a stated licence, and the open-hardware places such a design would be published (OSHWA certification list, Open Source Ecology, Appropedia, GitHub), then public extension guidance for bench size, loads and treated wood.

### Findings

| # | Design | Licence | Documentation | Verdict |
|---|---|---|---|---|
| 1 | Greg Steiert, "Planting Bench" (OSHWA US000646, 2020; github.com/gsteiert/planting-bench) | CC0-1.0 (documentation); OSHWA hardware licence "Other" | One drawing sheet (PNG, PDF, draw.io): a potting bench 48 x 22 in, 33 in high, with a back shelf to 60 in; deck boards on 2x4 pressure-treated framing; #10 deck screws; cutting diagram for US lumber. No calculations, tests or instructions text. | **Reference.** CC0 would allow adoption, but it is a potting bench, not a propagation bench: close-boarded top, 22 in (560 mm) deep, so one standard tray across; US lumber; no screw set-out, loads or checks. Nothing is copied. |
| 2 | Growing for Market, "Simple seedling bench" | not stated | article | Excluded (all rights reserved by default). |
| 3 | HowToSpecialist, "Greenhouse bench plans"; Our Way of Life (NZ), "propagation station" plans | not stated | step-by-step articles, downloadable plans | Excluded. |
| 4 | Gumroad "Propagation Bench Plans" | paid PDF | | Excluded. |
| 5 | Qian and Pearce (2024), open-source indoor grow structures (Preprints.org) | CC BY 4.0 | grow bins for agrotunnels | Not a bench; not used. |

### Conclusion

No design passes all three tests. **Invent**: a slatted bench is a generic form, so Applied Commons engineers its own from one timber section, with tray sizes setting the top, wet-service materials, and every part, screw and check specified. Design 1 is cited in `A/sources/sources.md` as a reference for the form.

### Sources (read 2026-12-12)

- OSHWA certification US000646: https://certification.oshwa.org/us000646.html
- gsteiert/planting-bench: https://github.com/gsteiert/planting-bench (drawing `planting-bench.png` viewed)
- Growing for Market: https://growingformarket.com/articles/simple-seedling-bench (not opened; licence not stated in the listing)
- HowToSpecialist: https://howtospecialist.com/garden/greenhouse/greenhouse-bench-plans/ (not opened)
- Our Way of Life: https://ourwayoflife.co.nz/downloadable-diy-propagation-station-plans/ (not opened)
- Preprints.org 202408.2001: https://www.preprints.org/manuscript/202408.2001 (not opened)
