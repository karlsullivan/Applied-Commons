# Editorial, presentation and usability redevelopment: completion report

Instruction: `orchestrator/orchestrator/policies/editorial-redevelopment.md`. Reference pages approved by the maintainer on 2026-12-19, then applied across the site.

Code: Apollo `apollo/editorial` d906658..b22eaa5 and AC `apollo/closeout` 474a256..c962761. Deployed by `~karl/ac-editorial/deploy.sh`; published 2026-12-20 06:24 UTC.

## Implemented

- **Administrative commentary**
  - Record, review, job, update and finding numbers are kept out of reader text.
  - Field-name notes and "(candidate)" marks are removed.
  - The pack release banner no longer carries review numbers.
  - A retired capability page gives where the capability went and why, without the decision chain.
- **Technology articles**
  - AC `articles/` holds four articles with drawn figures and cited references: centrifugal pump, magnetic-drive centrifugal pump, metalworking lathe and manual lathe.
  - An article that fails a citation, code or line check is withheld, and the publish report lists it.
  - A work cited at several places is one reference; the place goes in the marker.
- **Needs and maps**
  - Maps lead with outcomes.
  - "acceptance criteria defined" is replaced by the outcome and its figures.
  - Node ids and status filler are removed.
  - The map QA accepts a defined level shown by its outcome, and still requires every other state to be shown.
- **Capability pages**: technology lists lead; the record and research come last.
- **Systems**
  - Process diagrams.
  - Graph codes and calculation methods read as named links.
  - Aquaponics shows fish as a product.
  - The systems cite publications instead of finding numbers.
  - Retired capability codes are re-pointed.
- **Library**: canonical publication records, each with what uses it.
- **Search**: relevance first; the legacy archive is hidden unless chosen.
- **Legacy and modules**
  - The imported means-of-production library, draft modules and the research catalogue form a source archive.
  - That archive is reached from "Research and source archive" and from the systems page.
  - Archive pages keep their addresses, are not indexed and are not in the sitemap.
  - The homepage shows the developed systems and the article cards with their figures.
  - Homepage pack cards use stage names, so a released, untested pack is not called build-ready.
- **Pack downloads**: one reproducible archive per pack revision, complete against its manifest (6 of 6).

## Representative pages

- Articles: `t-centrifugal-pump.html`, `t-centrifugal-pump-magnetic.html`, `t-ws-lathe.html`, `t-ws-lathe-manual.html`
- Need with embedded map: `need-water.html`
- Map: `capabilities-safe-drinking-water.html`
- Systems: `system-aquaponics.html`, `system-timber-conversion.html`
- Packs: `engineering-ac-bp-wb.html`, `packs/AC-BP-WB/B/AC-BP-WB-B.zip`
- Library: `library.html`
- Source archive: `research.html`
- Homepage: `index.html`

## Automated checks

- Apollo suite: 1359 passed. AC map QA tests: 40 passed. AC system tests: 20 passed. `check_systems --api`: PASS.
- Site audit of the build:
  - none of the following: missing link targets, missing fragments, unbalanced tags, images without alt text, unlabelled controls, pages without a language, canonical or sitemap errors;
  - 6 pack archives complete against their manifests;
  - every legacy library, research record and draft module page is noindex;
  - redirects and search entries pointing at `technologies.html?domain=…` were reported as missing; they are audit false positives, because the page exists.
- Map QA on the build: 0 errors, 0 warnings, 30 research-task gaps (unchanged).
- Accessibility:
  - contrast AA in both themes (lowest ratio 5.0);
  - visible focus and a skip link;
  - pages fit at 390 px, and wide figures scroll.
- Template scan of all indexed pages: no empty sections, null values, raw markdown or candidate marks.

## Remaining limitations

- **Pack content.** It changes only with a new revision.
  - CH B cites "AC finding N" in its design text.
  - Every `pack.html` repeats the id `ac-pack`.
  - Review records name review and job numbers; they are kept as validation provenance.
- **Agent findings.** Two agent findings that cite other finding numbers remain in the record sections of two capability pages and two catalogue project pages.
- **Articles.** Only four technologies have articles; the rest keep the structured page.
- **Research gaps seen while writing:**
  - PLC has interface standards only;
  - the air compressor has an archive record only;
  - there is no biofilter technology;
  - rope pump, hand pump and solar PV pumping are not yet researched;
  - the CAWST library record is duplicated.
- **Unchecked.**
  - Screen-reader passes.
  - Browsers other than headless Edge.
  - Visual review beyond the reference pages and mobile captures.
