# AC-BP-FD revision A: food dryer

Dries fruit, vegetables, mushrooms and herbs for keeping without power or freezer. One rack with six stainless mesh trays, used in two ways:

- **Stove rack:** the rack hangs over a stove that burns anyway. No electricity.
- **Cabinet:** the same rack stands in an insulated box with a 24 V heater and two fans. Dries in any season.

Build the rack first. The cabinet can follow later; nothing is made twice.

**Draft. Not built, not independently reviewed, not released.**

| | Stove rack | Cabinet |
|---|---|---|
| Food at once | 3 kg, 5 kg at most | 3 kg, 5 kg at most |
| Area | 1.03 m2 on six trays | the same |
| Warmth | the stove's | 45 to 60 C for fruit, 35 to 45 C for herbs |
| Time for 3 kg of apple | not known | about 22 hours, estimated |
| Power | none | 220 W at 24 V; about 5.4 kWh for 3 kg |
| Size | 530 x 518 x 430 mm, 8 kg | 652 x 754 x 772 mm, 50 kg |
| Steps | 1 to 4 | 1 to 3, 5 to 10 |
| Priced materials | 90 EUR | 406 EUR |

The mesh (about 87 EUR), screws and the heater's small parts come on top: `materials/procurement.md`.

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/FD-001-general-arrangement.svg`, `design/drawings/FD-002-rack.svg`, `design/drawings/FD-003-cabinet-section.svg`, `design/drawings/FD-004-wiring.svg`, `design/model.json`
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
