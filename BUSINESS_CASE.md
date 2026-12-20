# MRI capacity | Which appointments should the planning team reserve?

[Analysis](README.md) · [Provider allocations](report/allocation.csv) · [Cost model](MRI.xlsx) · [Operational handover](HANDOVER.md)

**Propose reserving up to 400 additional MRI slots for waits of at least 92 days.** On the 31 October 2026 census, screening for eligibility raises potential matches from 284 to 400. Changing the weights then moves 73 slots between providers with no further national gain.

This independent exercise uses public Scottish data. Funding, staffing, clinical approvals and patient outcomes remain unconfirmed.

## Business requirements and accountability

Under the proposal, the diagnostic services lead decides whether to release slots across 15 providers. The analyst reconciles the census. Operations confirms scanners, staffing and reporting cover. Finance validates costs.

Clinical leads determine urgency and suitability. Individual referrals and scheduling stay in local systems. The 92-day threshold applies only to capacity planning.

## From a benchmark to a booking decision

The baseline is hypothetical. Local booking procedures need confirmation.

| Starting assumption | Proposed process |
| --- | --- |
| Allocate in proportion to recent test volumes across the whole queue | Limit offers to local long waits first. Compare activity and long-wait weights on that same eligible group |
| Hold the split for two months | Refresh before booking. If a delay is unavoidable, provisionally weight by long waits and review transfers with providers |
| Treat historic throughput as spare capacity | Confirm each rota and investigate travel barriers. Western Isles has 44 long waits but only two modelled slots |

```mermaid
flowchart TD
  A[Freeze monthly census] --> B{National controls reconcile?}
  B -->|No| C[Hold release and correct source]
  C --> A
  B -->|Yes| D[Compare eligible plans and local caps]
  D --> E{Current list, staffed sessions and clinical cover confirmed?}
  E -->|No| F[Hold affected slots and revise capacity]
  F --> D
  E -->|Yes| G[Release locally approved appointments]
  G --> H[Review completions, cost and displaced care]
```

## KPI and data dictionary

| Measure | Definition | Decision use |
| --- | --- | --- |
| Open long waits | Sum [waiting bands](data/mri.csv) starting at 92 days by month-end and provider. A person can have multiple waits | Set the local eligibility limit |
| Provider ceiling | [Median monthly tests](sql/monthly.sql) over the latest three months × assumed capacity percentage, rounded down | Estimate extra whole slots pending rota validation |
| Possible matches | Sum each provider’s minimum of assigned slots, long waits and ceiling | Estimate how many slots could reach the target group |
| Slots reassigned | Sum positive changes from screened activity to long-wait weighting at the same total | Count each transfer once |
| Cost per qualifying scan | Actual additional programme spend divided by completed additional long-wait scans. Leave undefined at zero completions | Proposed weekly measure requiring local completion and finance records |

## Functional requirements and acceptance tests

Proposed user acceptance tests for the October release follow.

| ID and user story | Required behaviour | Acceptance example and evidence |
| --- | --- | --- |
| M1 · As data lead I need reliable counts | Reject missing rows and reconcile every wait band to the national control | October totals are 24,123 waits and 945 long waits. Removing a zero row must stop processing. [Source tests](tests/test_review.py) |
| M2 · As planner I need to isolate the effect of eligibility | Compare all three rules under identical constraints | At 5% and 400 slots, [scenarios](report/scenarios.csv) show 284 activity matches, 400 screened and 400 long-weighted |
| M3 · As operations lead I need to see transfers | Report signed changes and unassigned slots | In [provider S08000031](report/eligibility.csv), 154 becomes 225. At 600 slots and 5%, [both screened plans](report/scenarios.csv) leave 67 unassigned |
| M4 · As booking lead I need to assess delays | Recheck frozen allocations against the census two months later | The [30 April plan checked on 30 June](report/replay.csv) yields 393 screened activity matches and 384 long-weighted matches. Retain this exception |
| M5 · As finance lead I need the spend tied to qualifying scans | Reconcile the two original plans to the workbook | [Workbook checks](tests/test_workbook.py) verify D6 and D7 at 284 and 400 matches, E7 at 360 expected scans and F7 at £56,000 |

## Pilot economics and rollout

At an illustrative **£140 per funded slot**, 400 slots cost **£56,000** under either original plan. At 90% completion, 400 possible matches imply 360 qualifying scans at £155.56 each. At 80%, that rises to £175 per qualifying scan. Finance should price reporting, travel and overtime before approving the offer. Slots serving shorter waits can still deliver care.

1. **Shadow review.** Reproduce the [eligibility tests](tests/test_eligibility.py). Confirm Greater Glasgow and Clyde can staff 71 extra slots above screened activity. Review rural access locally.
2. **Limited release.** Refresh the census, record baseline routine and urgent activity and release only confirmed sessions. At a 2% ceiling, hold the 161 unassigned slots in the long-wait plan.
3. **Expand or pause.** Review qualifying completions and cost against comparable providers awaiting rollout. Pause expansion if urgent work is displaced. Use the [handover checklist](HANDOVER.md) to record exceptions and owners before the next cycle.
