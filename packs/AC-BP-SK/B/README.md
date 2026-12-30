# AC-BP-SK revision B: solar kiln for 0.77 m3 of boards

An insulated box with a clear roof to the south. The sun heats it, six fans blow the warm air through the stacked boards. It takes boards that the drying rack AC-BP-DR has brought to 20 per cent moisture down to 8 per cent, dry enough for furniture and indoor joinery. The fans run straight from a solar panel: no mains.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Load | 0.77 m3 of 25 mm boards up to 2400 mm long: about a quarter of a full drying rack |
| Outside | 2650 x 1540 mm, 2107 mm high |
| Time for a load, calculated | 8 to 22 days when started from May to August; 19 to 30 in April; 12 to 38 in September; 36 to 58 in March. Plan with half as many days again |
| Season | March to September. A load started in October is not dry before winter |
| Hottest air, calculated | 54 C with a load; 78 C if the fans stop and the vents are shut |
| Mass | 413 kg empty |
| Materials | 1221.38 EUR priced, of which 150.50 EUR for boards you may have |

Do you need it? For sheds, fences and cladding the rack alone is enough: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/SK-001-general-arrangement.svg`, `design/drawings/SK-002-wiring.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Part numbers: P, C, S, X and G are the cut list's; M01 on in `design/parts.csv` are the model's
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/drying.py
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
