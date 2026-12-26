# Attribution — AC-BP-MV revision A (Moxon vise)

**AC-BP-MV revision A.**

## Upstream design
The vise in this pack is a **Moxon-pattern twin-screw wood vise**, upstream-designed by **Joseph Moxon** (1627-1697), English printer and mechanick, published in *Mechanick Exercises, or The Doctrine of Handy-Works* (1677; the vise plate and text re-published in the 1701 London edition). Moxon's vise is in the **public domain**; his governing instruction is quoted verbatim in design-basis.md, Bench fixing [S6].

## Commercial descendants referenced
This pack does not copy any commercial pack, but it was informed by four commercial references, credited here per their licences:
- **Taytools** (taytools.com), 'Improved Moxon Vise' instructions and 'Moxon Twin-Screw Vise Design Considerations' handbook [S1][S2] — © Taytools. Dimensions and hole patterns referenced; no drawing set or text reproduced. Marked **non-commercial reference**: Taytools' instructions are sold retail; this pack cites them for engineering values only.
- **Benchcrafted** (via Classic Hand Tools, classichandtools.com pdf250) [S3] and **Lake Erie Toolworks** (via Classic Hand Tools pdf2235) [S4] — © their respective makers; referenced for practice confirmation only.
- **USDA Forest Products Laboratory**, Wood Handbook ch. 10 [S5] — US Government work, public domain.
- **Fine Woodworking** clamp-force article and **Woodcraft** 'Goof-Proof Clamping' [S7] — © their publishers; figures referenced.
- **Wikipedia** 'Vise' / 'Workbench' [S8] — CC BY-SA 4.0; background only, no text copied.

## What this pack adds or changes
Relative to the upstream Moxon design and the commercial descendants above, this pack:
1. **Re-dimensions the pattern for a small workshop in metric stock** — screw centres 360 mm (vs. the commercial 610 mm / 24 in [S1]), jaw length 500 mm, opening 100 mm, M20 class 8.8 rod (vs. 3/4-10 UNC [S1]), carriers 500 x 150 x 50 mm — and shows the arithmetic for every dimension in a geometry-check table (Size and variants). The trade-off against the commercial envelope is stated as assumption A5.
2. **Corrects the screw arrangement to the Moxon pattern as published**: screws anchored in the REAR carrier, nuts outside the FRONT carrier, front-carrier holes elongated sideways so the front jaw can skew a few degrees; the previous revision of this draft had the arrangement backwards and holes sized for a different rod — fixed in revision A per review findings.
3. **Adds a clamping-force derivation** (T = K·F·d with K = 0.20 flagged as assumption A1, hand torque 9 N·m flagged as A2) giving 2250 N per screw and 4500 N total, bounded by the published hand-clamp force band 370-1350 lbf [S7]. No commercial reference in this source set publishes a clamping force.
4. **Adds an explicit bench-fixing rule** operationalising Moxon's 1677 instruction [S6]: two 10 x 100 mm coach screws into the bench front edge or apron with stated pilot sizes (Bench fixing), with rocking and tipping checks (Acceptance criteria tests 5 and 6). The previous revision's F-clamp/holdfast removable fixing is rejected as the permanent fixing: the screws are the safety-critical step.
5. **Adds a 200 mm overhang limit** (assumption A5) derived from the carrier geometry and checked by a load test (test 6) — a safety figure the commercial instructions do not state.
6. **Replaces the previous revision's impossible verification test** (a luggage scale cannot read clamp force) with a computed slip/holding test: a 10 kg (490 N) hanging load against a 450 N design load with the friction arithmetic shown (test 4), plus an optional torque-wrench check of the derivation input (test 7).
7. **Adds eight acceptance tests** and a commissioning-log requirement: a test not done is not done.
8. **States the material and tooling envelope** (C24 or European hardwood, M20 ISO fasteners, hand tools and a drill/driver), the coordinate frame, and the limits of use (Assumptions and limits), which the commercial instructions leave implicit.

## Licence of this pack
This pack (the four files above) is released under the same terms Applied Commons applies to its build packs (share-alike, per the design record's licence class); the upstream Moxon text and the USDA chapter are public domain and remain so. Commercial references [S1][S2][S3][S4][S7] are cited, not incorporated; no licence-conflicting text is copied. Where a commercial source is marked non-commercial in sources/sources.md, this pack's use of it is limited to cited engineering values.
