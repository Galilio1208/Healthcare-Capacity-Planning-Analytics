# MRI capacity planning · Release guide

[Decision memo](README.md) · [Business case](BUSINESS_CASE.md) · [Offline planner](dashboard.html) · [Power BI](powerbi/) · [Excel](MRI.xlsx) · [Handover](HANDOVER.md)

## Executive decision

**Reserve up to 400 extra appointments for waits of 92 days or more, subject to local confirmation.** For the October census, screening alone raises potential matches from 284 to 400. The choice of weights then changes which providers receive 73 appointments. Greater Glasgow and Clyde accounts for 71 of those transfers. Confirm that it can staff 225 slots before adopting the long-wait split.

If booking is delayed by two months, long-wait weights produced an average of 8.4 more matches than screened activity in eight [historical checks](report/replay.csv). Screened activity won by nine in the April plan. Refresh the list before release whenever possible.

## Business requirements and proposed owners

| ID | Owner and decision | Requirement | Release evidence |
| --- | --- | --- | --- |
| M1 | Data lead · accept the census | Stop on an absent, duplicate, negative or unreconciled count, including changes that cancel across bands | [Source tests](tests/test_review.py) and [monthly SQL](sql/monthly.sql) |
| M2 | Planning lead · choose a rule | Keep budget and ceiling fixed while changing eligibility, then weights | [27 comparisons](report/scenarios.csv) |
| M3 | Operations · confirm offers | Show gross transfers, signed changes and unused capacity separately | [15 providers](report/eligibility.csv) and [Power BI checks](powerbi/README.md) |
| M4 | Booking lead · handle delay | Compare each frozen allocation with the census two months later | [Eight comparisons](report/replay.csv) |
| M5 | Finance · assess affordability | Charge each funded slot and divide spend by expected qualifying completions | [Workbook checks](tests/test_workbook.py) |

## Data architecture

```mermaid
flowchart LR
  S[Public MRI snapshot] --> Q[SQLite monthly controls]
  K[Provider codes] --> Q
  Q --> A[Python capped allocation]
  A --> B[Base allocation and eligibility CSVs]
  A --> C[Scenarios and historical checks]
  B --> J[Join on provider code]
  J --> P[Power Query import and DAX]
  J --> X[Excel base case]
  C --> D[Offline planner]
  A --> D
```

The [snapshot](data/mri.csv) covers November 2025 through October 2026. Its 3,456 records span 12 months, 15 providers plus a separate Scotland control, and 17 waiting bands plus completed tests. The control never enters the allocator. The release checks found no missing cells or national differences. October contains **24,123 open waits**, including 4,809 beyond six weeks and 945 beyond 13 weeks.

The allocator rounds down the selected share of each provider’s three-month median completed tests and assigns whole slots by capped Webster apportionment. A match is limited locally by slots, long waits and the ceiling. Aggregate after applying those limits. The [Power BI import](powerbi/refresh.py) matches the two base-case files by code even when row order differs. Excel uses the same alignment in a saved snapshot. Only the planner varies budget and ceiling.

## Operational process

```mermaid
flowchart TD
  A[Freeze census and assumptions] --> B{Controls pass?}
  B -->|No| R[Hold release and resolve source discrepancy]
  R --> A
  B -->|Yes| C[Review screening gain and provider shifts]
  C --> D{Local lists and staffed sessions confirmed?}
  D -->|No| E[Lower unsupported offers and recalculate]
  E --> C
  D -->|Yes| F[Local clinical review and booking]
  F --> G[Track completions, costs and displaced care]
```

## Acceptance and release checks

Run `python verify.py` from the repository root. The offline suite rebuilds the outputs, checks the embedded model and compares saved Excel values and dashboard scenarios with the CSVs. The [publication tests](tests/test_publication.py) also reject duplicated codes and inconsistent transfers.

| User acceptance step | Expected result |
| --- | --- |
| Open the planner at 400 slots and 5%. Switch provider markers to screened activity | Matches are 284, 400 and 400 in activity, screened and priority order. Greater Glasgow and Clyde moves from 154 screened slots to 225 priority slots |
| Change the ceiling to 2% | All three rules match 239. The priority plan leaves 161 slots unassigned |
| Refresh [MRI.pbip](powerbi/MRI.pbip) and clear all selections | National screening gain is 116. Net shift is zero. Incoming slots total 73 because only increases count |
| Use [View as](powerbi/README.md#test-provider-row-level-security) for the Glasgow provider demo, then clear visual selections | Only one provider remains. Coverage uses the visible 569 long waits and 225 priority matches, giving 39.5%. Stop viewing to restore Scotland |
| In Excel set C9 to 80% and F9 to £140 | Both screened plans yield 320 expected scans at £175 each. Restore 90% for 360 at £155.56 each. Spend remains £56,000 |
| Inspect the April plan against June | The screened activity and priority results are 393 and 384 respectively |

The source checks, saved workbook values and browser controls were tested offline. Native Excel recalculation and Power BI Desktop rendering, DAX, interactions and row-level security enforcement remain release checks. No operational sign-off is implied.

## Staged rollout and limits

1. **Shadow planning.** Validate current lists, staff, scanner time, reporting cover and travel barriers. Hold unsupported slots. Western Isles has 44 long waits and a modelled ceiling of two.
2. **Limited pilot.** Preserve routine capacity and clinical urgency. Record cancellations, eligible additional completions and full programme cost inside approved local systems.
3. **Review before expansion.** Compare completion changes with similar providers awaiting rollout. Investigate displaced urgent work immediately and hold expansion until resolved.

The source counts waits and can include several for one person. The capacity percentages, completion rates and unit costs are illustrative. Overlapping historical comparisons cannot establish a causal reduction in waiting time.
