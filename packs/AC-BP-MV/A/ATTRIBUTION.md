# Attribution — AC-BP-MV revision A (Moxon vise)

**AC-BP-MV revision A.**

## Upstream design
The vise in this pack is a **Moxon-pattern twin-screw wood vise**, upstream-designed by **Joseph Moxon** (1627-1697), English printer and mechanick, published in *Mechanick Exercises, or The Doctrine of Handy-Works* (1677; the vise plate and text re-published in the 1701 London edition). Moxon's vise is in the **public domain**; his governing instruction is quoted verbatim in design-basis.md §4.4 [S6].

## Commercial descendants referenced
This pack does not copy any commercial pack, but it was informed by four commercial references, credited here per their licences:
- **Taytools** (taytools.com), 'Improved Moxon Vise' instructions and 'Moxon Twin-Screw Vise Design Considerations' handbook [S1][S2] — © Taytools. Dimensions and hole patterns referenced; no drawing set or text reproduced. Marked **non-commercial reference**: Taytools' instructions are sold retail; this pack cites them for engineering values only.
- **Benchcrafted** (via Classic Hand Tools, classichandtools.com pdf250) [S3] and **Lake Erie Toolworks** (via Classic Hand Tools pdf2235) [S4] — © their respective makers; referenced for practice confirmation only.
- **USDA Forest Products Laboratory**, Wood Handbook ch. 10 [S5] — US Government work, public domain.
- **Fine Woodworking** clamp-force article and **Woodcraft** 'Goof-Proof Clamping' [S7] — © their publishers; figures referenced.
- **Wikipedia** 'Vise' / 'Workbench' [S8] — CC BY-SA 4.0; background only, no text copied.

## What this pack adds or changes
Relative to the upstream Moxon design and the commercial descendants above, this pack:
1. **Re-dimensions the pattern for a small workshop** — 18 in rod spacing (vs. Taytools' 24 in [S1]), 200 mm jaw faces, 76 mm opening — and states the envelope trade-off explicitly (assumption A1).
2. **Adds a clamping-force derivation** (T = K·F·d, K = 0.20 flagged as assumption A2) with a 1.5-2.5 kN design target bounded by the published hand-clamp force band [S7], and a luggage-scale verification test (§7 test 4). No commercial reference in this source set publishes a clamping force.
3. **Adds an explicit bench-fixing rule** operationalising Moxon's 1677 instruction [S6]: two F-clamps or holdfasts on 76 mm rear extensions [S2] as the removable fixing, lag-screws to the apron as the permanent option, with a rocking check (§7 test 5).
4. **Adds a 200 mm overhang limit** (assumption A4) with a load test (§7 test 6) — a safety figure the commercial instructions do not state.
5. **Adds seven acceptance tests** (§7) and a commissioning-log requirement: a test not done is not done.
6. **States the material and tooling envelope** (construction timber or hardwood, 3/4-10 UNC rod, hand tools and a drill) and the limits of use (§6), which the commercial instructions leave implicit.

## Licence of this pack
This pack (the four files above) is released under the same terms Applied Commons applies to its build packs; the upstream Moxon text and the USDA chapter are public domain and remain so. Commercial references [S1][S2][S3][S4][S7] are cited, not incorporated; no licence-conflicting text is copied. Where a commercial source is marked non-commercial in sources/sources.md, this pack's use of it is limited to cited engineering values.
