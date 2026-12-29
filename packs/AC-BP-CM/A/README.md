# AC-BP-CM revision A: chainsaw mill for logs to 450 mm

A frame of steel tube that is clamped to the bar of your own chainsaw. It slides along the log and keeps the bar level, so that the saw cuts boards and beams where the tree lies. The first cut follows a straight timber ladder laid on the log; every later cut follows the face made before. It is bolted, not welded.

**Draft. Safety-critical. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Logs | up to 450 mm thick and 4 m long |
| Boards and beams | 20 to 150 mm thick |
| Saw | yours: about 60 cc or more, bar 600 mm, chain for ripping |
| Speed, calculated | 15 minutes for a cut 450 mm wide and 4 m long |
| Mass | mill 11.4 kg; with a saw 19.7 kg |
| People | one saws; two set up a large log |
| Materials | 154.30 EUR, of which timber 46.11. Saw, bar, chain and protective clothing not included |

**Who may use it:** somebody trained and practised in chainsaw work. This pack does not teach that.

Do you need it? Look first at `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/CM-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json` (your saw's sizes go there):

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
