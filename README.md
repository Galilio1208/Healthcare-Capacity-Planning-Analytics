# MRI capacity planning across NHS Scotland

[![Verify analysis](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/actions/workflows/analysis.yml/badge.svg?branch=main)](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/actions/workflows/analysis.yml) · [Portfolio](https://galilio1208.github.io/Galilio1208/) · [Business requirements and acceptance tests](BUSINESS_CASE.md) · [Live dashboard](https://galilio1208.github.io/Galilio1208/dashboards/mri.html)

[Interactive case study](https://galilio1208.github.io/Galilio1208/cases/mri.html) · [2-minute walkthrough](https://galilio1208.github.io/Galilio1208/cases/mri.html#film) · [Implementation guide](IMPLEMENTATION.md)

[Saurabh Malik](https://github.com/Galilio1208) · Python · SQLite · Power BI · DAX · Excel · [Download project ZIP](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/archive/refs/heads/main.zip)

**How should a planning team divide 400 extra MRI appointments among 15 providers?** This independent case study uses Public Health Scotland's published waiting lists and activity figures. The additional appointments and staffing limits are planning assumptions.

![Scottish MRI waits over 13 weeks by region from May to October 2026, with proposed slot allocations for October](report/review.svg)

## Explore the allocation

[Download the interactive planner](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/raw/refs/heads/main/dashboard.html) · [Power BI project](powerbi/) · [Provider row-level security demo](powerbi/README.md#test-provider-row-level-security) · [Excel cost model](MRI.xlsx) · [Approval checklist](HANDOVER.md)

Save the HTML file and open it in a browser. Try 600 slots with a 5% ceiling, then raise it to 8%. The difference shows where provider capacity limits the value of buying more appointments.

[![Interactive planner comparing slot allocations and possible matches for each provider](dashboard.png)](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/raw/refs/heads/main/dashboard.html)

The [Power BI report](powerbi/), Excel and the planner compare all three rules. In the planner, switch the provider markers to **Screened activity** to see how the proposed distribution changes once all slots are reserved for long waits. Download the full project folder and refresh it in Power BI Desktop. In Excel, change the completion rate and cost per allocated slot. The illustrative £140 rate is a planning assumption. The workbook charges for all 400 slots, including any used for shorter waits.

## Executive decision memo

**First cap each provider’s allocation at its eligible long waits.** This change alone raises possible matches from 284 to 400. If booking will take two months, provisionally weight by long waits and offer Greater Glasgow and Clyde 225 slots and Lothian 71. Issue final bookings only after clinical teams validate the list and confirm staff, scanners and reporting time. [Review all 15 allocations](report/allocation.csv).

Scotland had **24,123 open MRI waits** on 31 October 2026. Of these, 4,809 exceeded six weeks and 945 exceeded 13 weeks. The national count above 13 weeks fell from 975 in June to 945 in October. That small change masks a sharp shift. Greater Glasgow and Clyde rose from 318 to 569, while the rest of Scotland fell from 657 to 376.

### What actually explains the 116 extra matches?

The original comparison changed two things at once. A third rule keeps the activity weights but limits each provider to its 92-day queue. All three rules use 400 slots and the same 5% staffing assumption.

| Allocation | Potential matches now | Mean matches two months later | Glasgow and Clyde slots now |
| --- | ---: | ---: | ---: |
| Recent activity, any wait eligible | 284 | 313.4 | 107 |
| Recent activity, long waits only | 400 | 375.3 | 154 |
| Long waits as weights, long waits only | 400 | 383.6 | 225 |

**Eligibility explains the full gain on the October list.** Changing the weights then shifts [73 appointments between providers](report/eligibility.csv) without increasing the national count. The 116 slots that miss the target group under ordinary activity allocation could still serve people with shorter waits.

The two-month column averages eight earlier plans tested against later lists, separately from the October snapshot. Weighting by long waits beats screened activity in seven checks, by **8.4 matches on average** across all eight. In April’s plan, screened activity wins by nine. Use a fresh list when possible and challenge the proposed redistribution with local teams.

### How much extra capacity is usable?

| Operating constraint | Potential matches by activity | Potential matches by long waits | Decision |
|---|---:|---:|---|
| 2% ceiling, 400 slots | 239 | 239 | Confirm capacity before buying more sessions |
| 5% ceiling, 400 slots | 284 | 400 | Reserve by long waits and verify locally |
| 5% ceiling, 600 slots | 414 | 533 | Hold 67 slots pending a new capacity offer |
| 8% ceiling, 600 slots | 414 | 600 | Validate extra staffing and costs before scaling |

At 90% completion, 400 matched appointments would yield **360 completed scans** if all matched waits were eligible. [Explore 27 scenarios](report/scenarios.csv), including 80% completion.

### Where the plan could fail

- **Rural access.** Western Isles has 44 waits over 13 weeks out of 230 open waits, yet its median monthly volume of 52 tests limits it to two extra slots. Ask local teams about visiting capacity, travel support and patient preferences before accepting this split.
- **Outdated lists.** A two-month delay reduced potential matches to an average of **384 versus 313** for the activity rule across [eight historical comparisons](report/replay.csv). Both plans restricted to long waits beat ordinary activity in all eight. Refresh the allocation before bookings open. The comparisons use overlapping windows and revised census data, so they measure sensitivity to stale information.
- **Clinical priority.** Urgent care and individual suitability take precedence over wait duration. Track completed additional scans for eligible long waits, cancellations, displaced routine sessions and new six-week breaches alongside cost per additional scan. Pause expansion if extra sessions displace urgent work.

## How the model works

1. [SQLite](sql/monthly.sql) separates monthly completed tests from month-end waiting lists. Each board's figures must reconcile in aggregate to Scotland's published totals for every month and wait band. A rolling three-month median of completed tests estimates typical activity.
2. [Python](review.py) caps additional slots at the chosen percentage of that median, rounded down. The long-wait rule weights each provider by open waits of 92 days or more. The comparator weights providers by median test volume. Both respect the same activity ceiling. Screened activity keeps the same activity weights but restricts slots to the long-wait queue, as the long-wait rule does. Ordinary activity can allocate up to the whole waiting list.
3. All three rules use **Webster apportionment** with caps. For every available slot, choose the eligible provider with the lowest `(2 × allocated + 1) / weight`. Break exact ties by board code. This minimises the sum of squared allocations divided by weight at a fixed assigned volume, keeping shares proportional where caps allow.
4. For each provider, potential matches equal the minimum of allocated slots, open long waits and the applicable activity ceiling. The historical check freezes the proposed split at month *t* and recalculates that minimum using counts and ceilings at *t + 2*. The final replay column shows the upper bound from reallocating at the later date.

Waiting lists count **waits**, potentially several per person. Aggregates cannot identify which waits persist, what would have happened under routine care, or whether an additional session could be staffed. Actual impact requires follow-up on bookings and incremental completions. The 13-week cutoff defines this exercise's priority group.

## Reproduce the review

Run `python verify.py` from the project root to rebuild the reports and dashboard, check Power BI and run all tests. To inspect each step individually, use the commands below.

Run from this folder with Python 3.10+ and its standard SQLite module. The included snapshot supports an offline run without package installation.

```sh
python review.py
python dashboard.py
python powerbi/refresh.py --check
python -m unittest discover -s tests -v
```

The review validates the inputs and regenerates the four CSV reports and [decision graphic](report/review.svg). Tests cover missing counts, duplicate rows, age-band reconciliation, caps, allocation optimality and historical results.

## Data and attribution

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Source data © Public Health Scotland. This independent analysis carries no NHS endorsement.

- [Diagnostic waiting times](https://www.opendata.nhs.scot/dataset/diagnostic-waiting-times) supplies the board and national waiting and activity tables for the October 2026 release. The [snapshot](data/mri.csv) retains MRI only, November 2025 through October 2026, with 17 waiting bands and one total activity row per geography and month. The `tests` measure is the activity total. `S92000003` is the national control.
- [Health board codes](https://www.opendata.nhs.scot/dataset/geography-codes-and-labels) and [special health board codes](https://www.opendata.nhs.scot/dataset/non-standard-geography-codes-and-labels/resource/0450a5a2-f600-4569-a9ae-5d6317141899) provide [display names](data/providers.csv). The extract shortens common prefixes.
- Optionally run `python extract.py` before the review to redownload and verify the six source files. [Exact URLs and SHA-256 checksums](extract.py) pin this release. Public Health Scotland may replace files as statistics are revised. The committed snapshot remains usable offline.

The dashboard generator checks the published scenario results before embedding them in the HTML file. The Excel test compares the saved base case with the CSV. See the [handover notes](HANDOVER.md) for the refresh steps.
