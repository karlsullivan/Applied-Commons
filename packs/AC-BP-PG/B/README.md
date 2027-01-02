# AC-BP-PG revision B: grow light and heated tray

Two modules for the propagation bench AC-BP-PB. The grow light is an open design: six aluminium bars with LED strip on a wooden frame that you raise as the plants grow. The heated tray is a box of sand warmed by plain alarm cable at 24 V. Either can be built alone.

**Draft. Not built, not independently reviewed, not released.**

| | Grow light | Heated tray |
|---|---|---|
| Size | 1790 x 740 mm, six heights 75 mm apart | 1294 x 589 x 122 mm |
| Holds | the whole bench under light | four module trays 530 x 310 or six seed trays 375 x 230 |
| Gives | 236 umol/m2s on the heated tray; 13.6 mol/m2 in 16 h | 24 degrees in air of 10, lids on |
| Power | 204 W at 24 V, two halves; 3.6 kWh a day | 75 W at 24 V, about 1.5 kWh a day |
| Weight | 4.3 kg | 8 kg, with wet sand and plants 64 kg |
| Materials | about 430 EUR | about 160 EUR |

Everything on the bench runs at 24 V. The three adapters, timers and thermostat are bought closed and stand in a dry place beside it.

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/PG-001-general-arrangement.svg`, `design/drawings/PG-002-wiring.svg`, `design/model.json`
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
