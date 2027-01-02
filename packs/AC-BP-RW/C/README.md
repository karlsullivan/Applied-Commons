# AC-BP-RW revision C: rainwater tank with gravity drip

A used 1000 l IBC tank on a stand of dry-laid blocks takes roof water from a downpipe and feeds garden beds by gravity. The drip lines are water pipe with 1.0 mm holes, drilled at home and covered with clip-on sleeves. No pump, no electricity, no timer.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet. Not drinking water.**

| | |
|---|---|
| Stand | 1200 x 1000 x 555 mm, 22.5 blocks |
| Full weight | about 1420 kg |
| Water for use | 850 l: four beds of 2.4 m2 for 22 dry days |
| Rain to fill it | 30 mm on a 40 m2 roof |
| Watering one bed | 10 l in 2 to 4 minutes, calculated |
| Materials | 202.90 EUR priced with the drip set for one bed; 8 items, the tank among them, have no price yet |

Do you need it? For one or two beds a 260 l barrel (58.00 EUR) and a watering can do: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/RW-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
