# AC-BP-RC revision C: root store for eight crates, sunk in the ground

An insulated box of boards, 580 mm deep in the ground, loaded from above through two lift-off lids. It holds 120 kg of carrots, beet, swede and cabbage between frost and spring without electricity. Nobody goes into it: no cellar roof, no deep pit.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Holds | eight crates of 600 x 400 x 220 mm, 15 kg in each: 120 kg |
| Inside | 1370 x 830 mm |
| In the ground | hole 1650 x 1150 mm, 630 deep; one board stands above the ground |
| Temperature, calculated | 0 to 3 C from November to March in a normal winter at the coldest Estonian station, never below 0.2, under 300 mm of dry leaves |
| Hard winter, calculated | falls to -1.8 C, which freezes the produce; with 10 l of warm water a day whenever it is under 1 C inside, not below 0.7 C |
| Site | dry to 0.85 m all year |
| Materials | 366.08 EUR priced, of which 97.28 EUR for new crates |

Do you need it? A few crates keep in an unheated cellar or a cold shed, and a heap under straw and soil costs nothing: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/RC-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Part numbers: P, C, S, X and G are the cut list's; M01 on in `design/parts.csv` are the model's
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/thermal.py
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
