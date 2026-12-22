# Implementation report: <implementation ID>

One report per built instance of an AC design, from anyone who builds one. Fill in what you have and write "not recorded" for the rest. Do not leave out failures or poor results: they are the most useful part. The per-test results go in the pack's `commissioning/test-record.csv` (columns: test, date, tester, revision, as_built_changes, measured, predicted_or_limit, result, notes; result is pass, fail, not done or blank), one row per test, with this report and its photographs.

| Record | |
| --- | --- |
| Implementation ID | <pack ID>-<revision>-<builder initials>-<number>, for example AC-BP-ST-B-KS-1 |
| Pack and revision | <AC-BP-.. revision ..> exactly as on the nameplate |
| Country | <country only; never a town, address or coordinates> |
| Builder and reporter | <name or pseudonym; how to reach them, if they agree> |
| Built / commissioned / reported | <dates> |
| Disposition | in use / in trial / modified / failed / dismantled; interim or final |

## Configuration as built

<Parameters used (design/parameters.json values that differ from the pack's), materials actually used and their grades, and every deviation from the drawings or instructions, with the reason. A deviation makes the result evidence for the as-built configuration, not for the pack revision.>

## Construction and procurement

<Time taken and by how many people, tools used, problems met in the instructions, where materials came from (supplier type, not address).>

## Costs

<Actual cost per BOM line or in total, currency and date, VAT included or not. Mark estimates as estimates.>

## Acceptance tests

<Each test in the pack's acceptance-tests.md: the procedure as actually done, the instrument, the measured value, the pack's limit, the result. Same values as test-record.csv. A test not done is "not done", never a pass.>

## Performance in use

<Measured, with units, period and method, against the design basis and the capability's acceptance criteria, as applicable: throughput, output quality, material yield, labour, energy, water, consumables, operating cost, reliability, maintenance burden, downtime, safety incidents, seasonal performance.>

## Operation and maintenance history

<Dated log: use, inspections, servicing, adjustments, parts replaced.>

## Failures and corrective actions

<What failed, when, under what load or conditions, the cause if known, what was done, and whether it recurred. Include near misses.>

## Records

<List of photographs, measurement files and receipts, with dates. Photographs must not show anything that locates the site below country level.>

## Conclusion

<What this one implementation shows, and what it cannot show. One build is an observation, not a validation of the design: say which results would need repeating elsewhere.>
