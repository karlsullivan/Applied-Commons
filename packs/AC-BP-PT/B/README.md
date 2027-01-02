# AC-BP-PT revision B: modular polytunnel with a timber frame

A tunnel 3 m wide on seven straight timber frames, one every metre, under one sheet of film. The roof stands at 45 degrees so that snow slides off. Built with a saw and a driver: no bent pipes, no welding, no concrete. It grows by modules of 3 m.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Two modules, outside | 6.0 x 3.0 m, 2.5 m high |
| Ground covered | 18.1 m2: two raised beds AC-BP-RB on each side, or open soil, and a path |
| Snow | the heaviest zone of Estonia, 1.75 kN/m2 on the ground, also if it sticks to the film; **no drifts: sweep at 150 mm** |
| Wind | 21 m/s basic wind, open country, doors and sides shut |
| Frame and fittings | 652.20 EUR priced |
| Film | 90 m2; about 109 EUR as a quarter of a 437.26 EUR roll |
| People | two to raise a frame of about 25 kg |

Do you need it? One bed is covered by a cold frame or a low tunnel for a fraction of this: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/PT-001-general-arrangement.svg`, `design/model.json`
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
