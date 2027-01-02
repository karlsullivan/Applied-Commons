# AC-BP-FS revision B: router sled for flattening boards

A flat bed with a rail on each side. A hand router slides across in a sled that rides on the rails, so its cutter always moves in one plane. Whatever stands above that plane is cut away: a bent, twisted or uneven board becomes flat on one face, then on the other. It does what a planer does, for boards too wide for the planer you have.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Boards | up to 1400 x 500 mm; finished 16 to 74 mm thick |
| Flatness aimed at | 0.5 mm over 1 m; ridges are sanded or planed off |
| Speed, calculated | 41 minutes for one 3 mm pass over 1400 x 500 mm; a rough board takes about four passes |
| Bed | 1790 x 690 mm, 158 mm high, on two sawhorses AC-BP-SH |
| Mass | 44 kg: bed 32, tray 9, sled 3.3 |
| Router | yours: 12 mm collet, 1400 W or more, not faster than 24000 rpm |
| Materials | 218.70 EUR, of which the cutter 54.11. The router is not included |

Do you need it? Boards under about 250 mm wide are done faster in a bought planer: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/FS-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Part numbers: P, C, S, X and G are the cut list's; M01 on in `design/parts.csv` are the model's
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json` (your router's base and reach go there):

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
