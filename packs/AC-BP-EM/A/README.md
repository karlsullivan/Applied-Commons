# AC-BP-EM revision A: climate monitor with alarm

Shows the temperature and humidity of a tunnel, a propagation bench or a root store on your phone, and sounds a horn when they leave the limits you set. One air sensor in a shield of flower pot saucers, up to three probes for soil, water or crates. It makes its own Wi-Fi: no router, no internet, no account.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Measures | Air -30 to 60 C and 0 to 100 %RH; three probes -30 to 100 C |
| Shows | Dew point, vapour deficit, lowest and highest since you reset them |
| Alarm | Horn and lamp after 5 minutes outside a limit, or when a sensor falls silent |
| Range | The horn as far as you hear it, the page about as far as a home router reaches |
| Power | USB adapter 5 V, 1 A; about 8 kWh a year |
| Materials | 89.79 EUR in whole packs; board, sensors, cable and box 35 EUR of it. 15 small lines not priced |

**It only measures.** It switches nothing. When the power fails it is silent.

- What it does and why: `design-basis.md`
- Drawings and model: `design/drawings/EM-001-general-arrangement.svg`, `design/drawings/EM-002-wiring.svg`, `design/model.json`
- Firmware: `firmware/monitor.yml`, `firmware/alarm.h`; readings to a spreadsheet: `tools/log.py`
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
