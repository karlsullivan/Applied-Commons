# AC-BP-CS revision C: crosscut sled

A sled for a table saw. It carries the board past the blade square to a fence, holds it down on both sides of the cut, covers the blade from above, and stops before the blade can come out at the back. A length stop repeats lengths from about 195 to 340 mm.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.** Revision A cannot be used: see `CHANGELOG.md`.

| | |
|---|---|
| Boards | up to 210 mm wide, 18 to 45 mm thick |
| Sled | 445 mm along the feed, 900 mm wide, 163 mm high at the fence; 10.2 kg |
| Saw | 250 mm blade, two mitre slots, riving knife. Slot and table sizes are measured before building |
| Materials | 133.35 EUR priced, 60.24 EUR with a plywood offcut; 5 items have no price yet |

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/CS-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`
- Build: `construction/instructions.md`
- Test before use: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
