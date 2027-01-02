# AC-BP-VT revision B: vibrating table

A table that shakes concrete solid in its mould. A plywood top on a grid of ribs stands on four rubber mounts; a bought vibration motor hangs under its middle. It takes one mould of AC-BP-PM: two slabs of 400 x 400 x 50 mm and a test bar.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Top | 1000 x 620 mm, 750 mm above the floor. The stand's panels make it 1036 x 638 mm overall |
| Weight | 58 kg, of which the table with its motor 32 kg |
| Load | a mould of 54 kg |
| Shaking | 3335 N, 50 turns a second; 3.9 g in the middle, 6.1 g at the ends of a full mould |
| Power | 230 V, 1.5 A, through a ready-made lead with a 30 mA protection switch. Nothing is wired by hand |
| Materials | 773.89 EUR without paint, silicone and cable clips |

**Worth it?** Not for one path. It saves tamping and some cement and makes denser slabs, but the four hand-tamped moulds of AC-BP-PM cost a quarter as much. See `economics/productive-economics.md`.

**Never:** a hand on the running table or mould; running it with an empty mould or without clamps; running it without hearing protection.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/VT-001-general-arrangement.svg`, `design/model.json`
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
