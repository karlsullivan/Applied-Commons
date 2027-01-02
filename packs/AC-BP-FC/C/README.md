# AC-BP-FC revision C: fruit crusher

Breaks apples and pears into bits for the fruit press AC-BP-FP. A plastic drum with 64 stainless screw heads as teeth drags the fruit past a breaker plate. A solid wooden wheel with a handle turns it. The bits fall into a tub below.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Fruit | Apples and pears, halved; larger than 80 mm quartered |
| Bits | 3 to 6 mm; gap set to 2.8, 4.4 or 6 mm |
| Speed | about 15 minutes for one filling of the press (11 kg), estimated |
| Hopper | 5.5 litres above the teeth |
| Size | 690 x 561 mm, 1000 mm high to the hopper's rim, 1268 mm with the pusher in it; 22 kg |
| Touches the fruit | aspen, PE-HD, stainless steel |
| Materials | 208.97 EUR with a whole sheet of plywood; about 103 EUR beside the press. Plastic, tube and small stainless parts not priced |

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/FC-001-general-arrangement.svg`, `design/drawings/FC-002-parts.svg`, `design/drawings/FC-003-section.svg`, `design/model.json`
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
