# Licences

This pack revision follows the Applied Commons licensing policy (repository root: `Licence-Hardware.md`, `Licence-Docs.md`, `Licence.md`).

| Files | Licence |
|---|---|
| Design files: `design/`, `materials/` (parameters, drawings, nameplate, CAD, BOM, cut list, stock plan, prices, tools) | CERN-OHL-S-2.0 |
| Documents: all `.md` files, `okh.yml` and `pack.html` | CC-BY-SA-4.0 |
| Software: `tools/*.py`, `engineering/calculations/calc.py` | GPL-3.0-or-later |
| Third-party: `design/cad/gridfinity/` (Gridfinity OpenSCAD files, copied unchanged from https://github.com/kennetek/gridfinity-rebuilt-openscad, revision 910e22d8607fd7f5f51ad5e5cbc5287a76810bfd) | MIT, notice in `design/cad/gridfinity/LICENSE`; `src/external/threads-scad/threads.scad` in it is CC0-1.0 (its header) |

Each file's licence is also recorded in `manifest.json`. The only third-party design files are the Gridfinity files above, kept with their licence; they are not relicensed. No rack design was found to adopt (`../research/G-01-adopt-screen.md`). The cited standards, handbooks and datasheets are referenced, not redistributed (see `sources/sources.md`).
