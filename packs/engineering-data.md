# Engineering pack data v1

A new revision declares `"engineering_data": "ac-engineering-data/1"` alongside its manifest schema. The two versions are independent. The exporter sets the data version. The same rules apply to manually written revisions.

## Authoring

### Workshop planning

When known, include two optional top-level manifest strings for each revision.
Use `build_time` to distinguish measured time from an estimate, state the crew
size and separate active hours from waiting time. Use `assistance` to identify
the steps requiring another person and the task they help with. Keep both
consistent with the instructions and safety assessment. Omit unknown values.
The site also recognises the older “Time: an estimate, not a measured figure”
wording in assembly instructions. Missing assistance information never implies
that a solo build is safe.

### Assembly instructions

New build stages use `ac-assembly/2`. The API supplies the template in place
of a prior design's instructions. The worker and API check each submission.
The draft exporter sets `assembly_format` for newly authored instructions.
Carried stages retain their source format, including `ac-assembly/1`.
The exporter copies the time and assistance statements into the manifest.
State when these are unknown. Do not infer that a solo build is safe.

```md
# Assembly

## Skills needed

Describe the skills needed.

## Before you start

Time: Estimated 20 minutes for one person
Assistance: One person with a clamped workpiece
Preparation: Clamp the stock and wear eye protection.

## Steps

1. **Cut the rail.** Clamp the stock and follow the cutting plan.
   Tools: Saw and square
   Details: P01 | Rail | 500 mm
   Drawing: Highlight the rail on the cutting bench
   Check: Compare the finished length to the drawing tolerance before assembly.
   If outside limits: Replace an undersized rail before assembly.
```

Use one consecutive numbered list with no blank lines between steps.
Write the action and instructions on one line. Indent each of the next
five lines by three spaces. Reference tools from the tooling list.
Separate short details with vertical bars.
Include part codes, dimensions, tolerances and fasteners where applicable.
State the check, acceptance limit and corrective action. Source all values
from this revision. Never invent missing values or mark unperformed tests as passed.

The drawing line describes the view for the illustrator. The site shows a
pending caption when draft artwork is missing. Every supplied step drawing
must contain graphical elements. For release, provide `construction/figures/step-N.svg` for every
step with an SVG title beginning `Step N: `. Use the same viewpoint and
scale where practical, highlight additions in orange and label hidden fixings
in detail views. The reviewer checks geometry, colour, visible numbering and
technical content. Automated checks cover step structure, file presence and
SVG title numbering. Existing revisions keep their original drawings and
instructions. The site adapts their presentation without rewriting pack files.

### Check step coverage

Run `python -m orchestrator.ac_handbook` with `AC_PACKS_DIR` pointing to the
packs directory. The CSV lists every revision and the step numbers missing
a drawing, tool reference, detail summary or check. A commissioning link
counts as the reference for a testing step. Blank gap columns indicate
coverage only when the step count is positive. This checks presentation
only. Physical validation and release readiness require separate review.

### Tables

Use the headers under **Tables** in order. Save UTF-8 CSV with a comma delimiter, decimal points and one record per row. Quote a cell that contains a comma, line break or double quote. Include every column. A nullable cell can be empty. A blank means the fact is unknown or not applicable. Zero means a known zero. Use the notes field for the reason. Never invent a unit, a price, a successful test or an observed measurement.

- In the materials stage, supply the BOM, tools, cut list and stock plan. A design with no cut parts can use a header alone for the last two tables. Each BOM row has a unique item code. A purchase needs the quantity to buy and its unit. Keep those separate from the amount the design consumes. Leave prices empty.
- In the costs stage, keep the same BOM rows and non-price fields. Supply one prices row per item. For an unpriced item, leave the amount empty and explain why in `note`. For a priced item record its unit price in EUR, line total in the BOM, supplier, source URL, date, tax treatment, region and match. Use `specified` for a product meeting the specification, `substitute` for an alternative or `unconfirmed` where the specification is still uncertain. Record dates as YYYY-MM-DD.
- In the build stage, list the acceptance tests and limits. Leave outcomes blank until someone tests the physical build. Pass and fail require date, tester, measurement and supporting evidence. The pack checker checks evidence separately.
- In a partial draft, record missing deliverables and reasons in the manifest and blockers. Where an item genuinely does not apply, declare it with a rationale. A blank file is never a substitute for a missing deliverable.

## Design parameters and size

Each leaf in `design/parameters.json` supplies a scalar value, unit and source. Nested names and dotted keys are supported. Use a numeric value for a dimension used in model calculations. Use `1` as the unit for a dimensionless ratio.

```json
{"bench": {"height": {"value": 900, "unit": "mm", "source": "Design basis, working height"}}}
```

Overall assembled dimensions in the manifest use three positive numbers in millimetres, for example `"variant": {"length": 1200, "width": 600, "height": 900}`. Omit the three fields together when unknown. Component dimensions do not establish the assembled size.

## Compatibility and checks

The definition is in Applied Commons `orchestrator/app/packdata.py`. The worker receives a self-contained checker and fresh CSV templates. The API independently validates submissions. The exporter checks before writing the manifest and before registration. Run `python3 packs/check_packs.py --only=AC-BP-XX/A` in the Applied Commons repository with the actual pack and revision.

The website uses an identical copy of the validator in Apollo `src/orchestrator/ac_pack_data.py`. Keep the files identical when updating the schema. Compare them with `cmp` before deployment. No pack-supplied code runs to read the data.

Existing layouts are recognised by revision and a fingerprint of the original tables, parameters and variant in `packs/legacy-data.json`. Commissioning records are checked independently. The exception cannot be copied to a later revision. When carrying older materials forward, convert them to the current headers, verify quantities and units against the design, and supply any missing information before export. Do not edit an existing release or regenerate the legacy list to bypass a failure.

## Tables


### `materials/bom.csv`

```csv
line,item,parts,description,qty_required,unit_required,purchase_qty,purchase_unit,unit_price_eur,line_total_eur,vat,price_date,supplier,make_buy_reuse,notes
```

- Nullable: parts, purchase_qty, purchase_unit, unit_price_eur, line_total_eur, vat, price_date, supplier, notes
- positive integer: line
- positive decimal: purchase_qty, qty_required
- nonnegative decimal: line_total_eur, unit_price_eur
- make_buy_reuse: make/buy/reuse

### `materials/cut-list.csv`

```csv
part,name,material,qty,length_mm,width_mm,thickness_mm,stock_mm,per_stock_piece,notes
```

- Nullable: length_mm, width_mm, thickness_mm, stock_mm, per_stock_piece, notes
- positive integer: per_stock_piece, qty
- positive decimal: length_mm, stock_mm, thickness_mm, width_mm

### `materials/stock-plan.csv`

```csv
stock,board,stock_length_mm,cuts,used_mm,end_trim_mm,offcut_mm
```

- Nullable: end_trim_mm
- positive decimal: stock_length_mm
- nonnegative decimal: end_trim_mm, offcut_mm, used_mm

### `materials/tools.csv`

```csv
tool,purpose,essential,alternative,note
```

- Nullable: alternative, note
- essential: yes/no

### `materials/prices.csv`

```csv
item,description,purchase_unit,unit_price_eur,vat,price_date,supplier,source,stock_at_check,region,match,note
```

- Nullable: unit_price_eur, vat, price_date, supplier, source, stock_at_check, region, match, note
- nonnegative decimal: unit_price_eur
- match: specified/substitute/unconfirmed

### `commissioning/test-record.csv`

```csv
test,date,tester,revision,as_built_changes,measured,predicted_or_limit,result,notes
```

- Nullable: date, tester, as_built_changes, measured, predicted_or_limit, result, notes
- result: pass/fail/not done
