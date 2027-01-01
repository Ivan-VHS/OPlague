# 500 UAH — native budget planner

The budget planner is part of the packaged OPlague desktop workbench. Open it
from the **Budget Planner** action in the native Tk/ttk application. Its UI is
implemented in `budget_planner.py` and opened with
`open_budget_planner(parent)`; no browser page or client-side script is used.

## Default weekly allocation

| Category | Amount |
|---|---:|
| Food | 280 UAH |
| Transport | 120 UAH |
| Household | 0 UAH |
| Digital and learning | 0 UAH |
| Leisure and coffee | 50 UAH |
| Reserve | 50 UAH |
| **Total** | **500 UAH** |

The planner supports weekly, groceries, transport, coffee, household,
learning and reserve scenarios, plus bounded manual category overrides.

## Data and assumptions

The reference data is local and illustrative. It does not query live prices or
transport tariffs. The budget model is exposed by `calculate_budget()` and
returns the cap, allocations, remaining amount, overage, transport estimates
and price-basis note. The values must be reviewed against actual local costs.
