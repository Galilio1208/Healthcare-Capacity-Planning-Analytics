# Scottish MRI capacity in Power BI

The report separates two decisions for **400 extra slots** on 31 October 2026. First, limit offers to waits of at least 92 days. Then compare activity and long-wait weights on that eligible population. All three plans use a ceiling of 5% of each provider’s recent median monthly activity.

## Open and check

1. Download the complete `powerbi` folder and keep its structure intact. Open [MRI.pbip](MRI.pbip) in a current [Power BI Desktop for Windows](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) release with Power BI Projects, PBIR and TMDL support.
2. Choose **Home → Refresh**. Power Query imports the 15 public, aggregated provider rows embedded in [Allocation.tmdl](MRI.SemanticModel/definition/tables/Allocation.tmdl). No credentials or local data paths are needed.
3. Check the five cards with all providers selected. Select the Greater Glasgow and Clyde bar, compare with the second row below, then click outside the bars to clear the selection.

| Filter | Long waits | Activity matches | Screened matches | Priority matches | Incoming slots |
|---|---:|---:|---:|---:|---:|
| Scotland | 945 | 284 | 400 | 400 | 73 |
| Greater Glasgow and Clyde | 569 | 107 | 154 | 225 | 71 |

**Why do 73 appointments move if both screened plans match 400 waits?** Weighting by the queue instead of activity shifts slots to providers with more long waits. The provider table shows the signed change under **Net shift**. The national sum is zero. **Incoming slots** adds only positive changes, so a transfer counts once. Greater Glasgow and Clyde receives 71 of the 73.

The bars show potential matches. The DAX measures use `SUMX` to cap matches within each provider before aggregation. The import checks each allocation against local capacity. **Screening gain** isolates the effect of limiting eligibility while keeping activity weights. **Coverage** divides priority matches by long waits and stays blank where the denominator is zero.

## Test provider row-level security

The [Glasgow provider demo](MRI.SemanticModel/definition/roles/Glasgow%20provider%20demo.tmdl) is a read-only role with no members. Its single rule, `Allocation[code] = "S08000031"`, applies to the model’s only table. The supplied data are public aggregates. This exercise demonstrates Power BI filter scope. The project files, M source, CSVs, workbook, screenshots and offline planner remain public and contain the full national snapshot.

1. Clear all visual selections. Confirm the Scotland row above. In **Modeling → View as**, choose only **Glasgow provider demo**.
2. Check the second row above. The table and chart should show only Greater Glasgow and Clyde. **Screening gain** is 47, **Net shift** is +71, **Unmatched** is 344 and **Coverage** is 39.5% (225 divided by 569). The header identifies the national 400-slot budget. It stays fixed while the visible measures recalculate.
3. Clear all report filters again. Lothian should remain absent and the cards should still show the provider totals. Use **Stop viewing** to return to Scotland. Expect 945 long waits and 42.3% coverage again.

The role filters a precomputed national plan. It never reallocates the 400 slots to the visible provider. The [role tests](../tests/test_role.py) check the predicate, reject broader access and calculate the expected totals from embedded rows. Microsoft’s Tabular Object Model loaded one read-only role with one table permission and zero members. Desktop enforcement still requires the checks above.

No service deployment or identity assignment is included. For a separate controlled deployment, test with a Viewer assigned only to the intended role. Permissions across roles are additive. Workspace administrators, members and contributors have edit access and bypass row-level security.

## Rebuild the embedded data

Run from the repository root with Desktop closed. The review generates [allocation.csv](../report/allocation.csv) and [eligibility.csv](../report/eligibility.csv). The next command joins by provider code, checks the transfer arithmetic and replaces the embedded M rows. The final command verifies those rows and the report field bindings without writing.

```bash
python review.py
python powerbi/refresh.py
python powerbi/refresh.py --check
```

Reopen the report and refresh in Desktop. For a new release, review the date in the page header, provider list, expected totals and acceptance checks before changing any guardrails.

## Verification

Project metadata and report definitions passed [Microsoft Fabric JSON schema](https://github.com/microsoft/json-schemas/tree/main/fabric) checks. The theme passed Microsoft’s theme schema 2.157. Microsoft’s Power Query parser accepted the embedded query and Tabular Object Model 19.114.8 loaded ten columns, thirteen measures and one partition. The release check reconciles 15 providers and checks nine visual definitions. Desktop rendering, interactions and DAX execution still need the Windows checks above.

[Data source and decision memo](../README.md) · [Implementation guide](../IMPLEMENTATION.md)
