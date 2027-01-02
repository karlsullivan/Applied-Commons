# AC-BP-FP revision A: fruit press

Presses juice from apples, pears and berries. The fruit lies in four cloths between wooden racks. A bottle jack pushes the stack down from the head of a timber frame, threaded rods hold the frame together. The juice runs over a stainless tray into a bucket.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Filling | about 11 kg of fruit |
| Juice | 6 to 7 kg from it, expected |
| Pressure | 3.1 bar at 2 t |
| Size | 700 x 742 mm, 1305 mm high, 44 kg |
| Fruit must be | crushed, or frozen whole and thawed; berries as they are |
| Materials | 287.20 EUR with a whole sheet of plywood. Flat steel, stainless screws and the mat not priced |

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/FP-001-general-arrangement.svg`, `design/drawings/FP-002-parts.svg`, `design/drawings/FP-003-section.svg`, `design/model.json`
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
