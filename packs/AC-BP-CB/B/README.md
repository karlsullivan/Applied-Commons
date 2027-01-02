# AC-BP-CB revision B: compost bays

Three bays in a row, one to fill, one to turn into, one to ripen. Untreated sawn boards on battens, with front boards that lift out. Each bay takes a heap just large enough to heat. No bottom: the heap stands on the soil.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.** Composting is a safety-critical record in the AC system because of germs and mould: the maintainer decides on release.

| | |
|---|---|
| Outside | 2980 x 1034 x 990 mm |
| One bay | 0.79 m3 filled 900 mm high: about 560 kg |
| Finished compost | about 0.26 m3 from a full bay, a third of its volume |
| Weight | about 108 kg empty; built in place |
| Materials | 164.00 EUR priced; gravel and a thermometer have no price yet |

Do you need it? Four free pallets or a ring of welded mesh hold the same heap and cost less: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/CB-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Make compost: `operation/operating-guide.md`; care: `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
