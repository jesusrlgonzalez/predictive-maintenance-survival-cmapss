"""How much can an inspection cost before condition-based maintenance stops paying off?

The backtest assumes free inspections. Here each inspection (every ``step`` cycles, from the first one)
adds a cost, in units of a preventive job, and is compared with age replacement, which needs none.
"""

from __future__ import annotations

import pandas as pd

STEP = 5  # cycles between inspections in the backtest


def cost_with_inspection(cost_per_1000: float, inspection: float, step: int = STEP) -> float:
    """Cost per 1,000 cycles once every inspection costs ``inspection`` preventive jobs."""
    return cost_per_1000 + inspection * 1000.0 / step


def break_even(age_cost: float, condition_cost: float, step: int = STEP) -> float:
    """Inspection cost at which both policies cost the same (0 if condition is already dearer)."""
    return max(0.0, (age_cost - condition_cost) * step / 1000.0)


def by_ratio(policies: pd.DataFrame, step: int = STEP) -> pd.DataFrame:
    """Saving with free inspections and the highest inspection cost that still pays off, per cost ratio."""
    wide = policies.pivot(index="ratio", columns="policy", values="cost_per_1000_cycles")
    return pd.DataFrame(
        {
            "saving": 1.0 - wide["condition"] / wide["age"],
            "break_even": [break_even(a, c, step) for a, c in zip(wide["age"], wide["condition"], strict=True)],
        }
    )
