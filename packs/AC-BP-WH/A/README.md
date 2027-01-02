# AC-BP-WH revision A: wheel hoe

A hoe on a wheel. You walk upright behind it and push a swinging blade just under the soil between rows of plants. Plywood wheel and frame, one wooden pole, one bent steel bar. No welding.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Cuts | 163 mm wide, 10 to 50 mm deep |
| Rows | 250 mm apart or more |
| Grip | 865, 968 or 1058 mm above the ground |
| Weight | 10.5 kg |
| Push | about 85 N at 15 mm depth, 155 N at 30 mm, in crumbly soil |
| Materials | 119.81 EUR with a whole sheet of plywood, flat bar not priced |

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/WH-001-general-arrangement.svg`, `design/drawings/WH-002-parts.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Use: `operation/operating-guide.md`
- Test: `commissioning/acceptance-tests.md`
- Care: `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
