# AC-BP-CF revision B: cold frames, a pair for one raised bed

Two bottomless boxes with clear, hinged lids. Together they cover the raised bed AC-BP-RB; on their own they stand on any level soil. One sheet of twin-wall polycarbonate makes both lids. No heating, no electricity.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| One box, outside | 1030 x 914 mm, 290 mm high in front, 435 at the back |
| Growing area | 0.84 m2 in each |
| Weight | about 24 kg with its lid; the lid 6 kg |
| Place | in the sun, front to the south: on a raised bed its long side must face south |
| Season | spring planting 2 to 5 weeks earlier, by two US extension services; not measured here |
| Snow | carries the full snow of Estonia's heaviest zone, 1.4 kN/m2 on the lid, by calculation |
| Wind | lid shut and hooked, box screwed or staked down |
| Materials | 165.40 EUR priced for the pair, 83 EUR a box |

Do you need it? An old window on a box of boards, or fleece on hoops, does much of the same for less: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/CF-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Part numbers: P, C, S, X and G are the cut list's; M01 on in `design/parts.csv` are the model's
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
