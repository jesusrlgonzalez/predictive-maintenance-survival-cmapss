"""Inspection cost: arithmetic and the published break-even figures."""

from __future__ import annotations

from pathlib import Path

import _support  # noqa: F401  (puts src/ on sys.path)
import pandas as pd
import pytest

from pm_survival import inspection as I

DEMO = Path(__file__).resolve().parents[2] / "reports" / "demo" / "policy_by_ratio.csv"


def test_break_even_equalises_both_policies():
    limit = I.break_even(9.0, 5.0)
    assert I.cost_with_inspection(5.0, limit) == pytest.approx(9.0)
    assert I.cost_with_inspection(5.0, limit * 1.1) > 9.0 > I.cost_with_inspection(5.0, limit * 0.9)


def test_less_frequent_inspections_can_cost_more_each():
    assert I.break_even(9.0, 5.0, step=10) == pytest.approx(2 * I.break_even(9.0, 5.0, step=5))


def test_no_room_when_condition_is_already_dearer():
    assert I.break_even(5.0, 6.0) == 0.0


def test_published_figures():
    t = I.by_ratio(pd.read_csv(DEMO))
    assert t["saving"].round(2).to_dict() == {2.0: 0.28, 3.0: 0.28, 5.0: 0.31, 10.0: 0.40, 20.0: 0.45, 50.0: 0.44}
    assert (100 * t["break_even"]).round(1).to_dict() == {2.0: 1.0, 3.0: 1.0, 5.0: 1.2, 10.0: 1.9, 20.0: 2.5, 50.0: 3.1}
    # 95 % CI of the difference at ratio 10 (reports/landmark_FD001.md): 2.77 to 4.49 per 1,000 cycles
    assert [round(100 * I.break_even(d, 0.0), 1) for d in (2.77, 4.49)] == [1.4, 2.2]
