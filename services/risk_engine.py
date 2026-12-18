"""Inherent vs. residual risk scoring, severity bands, and SLA calculation."""
from datetime import datetime, timedelta

from config import RISK_BANDS, SLA_DAYS


def inherent_score(likelihood: int, impact: int) -> int:
    """Compute a raw risk score (1–25) from likelihood and impact (1–5 each)."""
    return int(likelihood) * int(impact)


def severity(score: int) -> str:
    """Map a numeric score to a severity label using configured bands."""
    for low, high, label, _color in RISK_BANDS:
        if low <= score <= high:
            return label
    return "Unknown"


def severity_color(score: int) -> str:
    """Return the hex color associated with a score's severity band."""
    for low, high, _label, color in RISK_BANDS:
        if low <= score <= high:
            return color
    return "#9E9E9E"


def compute_residual(
    inherent_likelihood: int,
    inherent_impact: int,
    effectiveness: float,
) -> tuple[int, int]:
    """Derive residual likelihood/impact from control effectiveness (0.0–1.0).

    A fully effective control (1.0) reduces likelihood by 60% and impact by 40%,
    floored at 1 so residual values remain within the 1–5 matrix.
    """
    eff = max(0.0, min(1.0, float(effectiveness)))
    residual_likelihood = max(1, round(inherent_likelihood * (1.0 - 0.6 * eff)))
    residual_impact = max(1, round(inherent_impact * (1.0 - 0.4 * eff)))
    return int(residual_likelihood), int(residual_impact)


def sla_due_date(severity_label: str, base: datetime | None = None) -> datetime:
    """Return the remediation SLA deadline for a given severity label."""
    base = base or datetime.utcnow()
    days = SLA_DAYS.get(severity_label, 90)
    return base + timedelta(days=days)


def is_overdue(risk: object, now: datetime | None = None) -> bool:
    """Return True if a risk has a past SLA deadline and is not Closed."""
    now = now or datetime.utcnow()
    due = getattr(risk, "sla_due_date", None)
    status = getattr(risk, "status", "")
    return bool(due and due < now and status != "Closed")
