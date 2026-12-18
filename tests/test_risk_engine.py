"""Unit tests for the risk scoring engine."""
from datetime import datetime

from services.risk_engine import (
    compute_residual, inherent_score, is_overdue, severity, sla_due_date,
)


def test_inherent_score():
    assert inherent_score(4, 5) == 20
    assert inherent_score(1, 1) == 1
    assert inherent_score(5, 5) == 25


def test_severity_bands():
    assert severity(1) == "Low"
    assert severity(4) == "Low"
    assert severity(5) == "Medium"
    assert severity(9) == "Medium"
    assert severity(10) == "High"
    assert severity(16) == "High"
    assert severity(17) == "Critical"
    assert severity(25) == "Critical"


def test_residual_reduces_with_effectiveness():
    rl, ri = compute_residual(5, 5, 1.0)
    assert rl < 5 and ri < 5
    assert 1 <= rl <= 5 and 1 <= ri <= 5


def test_residual_no_reduction_at_zero_effectiveness():
    rl, ri = compute_residual(5, 5, 0.0)
    assert (rl, ri) == (5, 5)


def test_residual_floor_is_one():
    rl, ri = compute_residual(1, 1, 1.0)
    assert rl == 1 and ri == 1


def test_sla_days():
    base = datetime(2024, 1, 1)
    assert (sla_due_date("Critical", base) - base).days == 7
    assert (sla_due_date("High", base) - base).days == 30
    assert (sla_due_date("Medium", base) - base).days == 90
    assert (sla_due_date("Low", base) - base).days == 180


def test_is_overdue():
    class R:
        sla_due_date = datetime(2020, 1, 1)
        status = "Open"

    class R2:
        sla_due_date = datetime(2099, 1, 1)
        status = "Open"

    class R3:
        sla_due_date = datetime(2020, 1, 1)
        status = "Closed"

    assert is_overdue(R) is True
    assert is_overdue(R2) is False
    assert is_overdue(R3) is False
