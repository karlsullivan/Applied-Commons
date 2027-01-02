# AC-BP-SD revision A: seed drill for the wheel hoe

Opens a furrow, drops seeds at even distances, presses and covers it in one walk. It hangs on the wheel hoe AC-BP-WH in place of the stirrup. Two plywood press discs turn a plastic roller with pockets on the same axle: no belt, no gear. Change the roller for another crop.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Crops | Radish, beet, pea, bush bean one by one; carrot a few at a time |
| Distance in the row | 26, 52 or 105 mm |
| Depth | 10 to 35 mm |
| Rows | 300 mm apart or more; the drill is 227 mm wide |
| Hopper | 0.67 litres |
| Weight | 7.3 kg, with the hoe 16.6 kg |
| Push | about 53 N at 10 mm depth, 81 N at 22.5 mm, in raked soil |
| Materials | 121.67 EUR with a whole sheet of plywood; about 37 EUR from what the hoe leaves over. Plastic, flat bar, small screws and brush not priced |

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/SD-001-general-arrangement.svg`, `design/drawings/SD-002-parts.svg`, `design/drawings/SD-003-section.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Use, with the table of crops: `operation/operating-guide.md`
- Test: `commissioning/acceptance-tests.md`
- Care: `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
