"""Seed the database with demo users, all 93 Annex A controls, and sample risks."""
import random
from datetime import datetime, timedelta
from typing import Any

from config import CONTROL_CATALOG, DEMO_USERS
from database.models import User, Control, Risk, AuditLog
from services.auth import hash_password
from services.risk_engine import inherent_score, compute_residual, severity, sla_due_date

NA_JUSTIFICATIONS = [
    "Control not applicable to Acme FinTech's cloud-only operations.",
    "No physical media handling in scope; fully SaaS-based.",
    "Requirement fulfilled by the AWS shared-responsibility model.",
    "No third-party development outsourcing in current scope.",
]

OWNERS = [
    "CISO", "Head of IT", "Compliance Lead",
    "SecOps Manager", "HR Director", "Facilities Manager", "CTO",
]

# Demo risk register for "Acme FinTech"
DEMO_RISKS = [
    {"asset": "Customer KYC Database", "threat": "Credential theft via phishing",
     "vuln": "Incomplete MFA rollout", "control_id": "A.5.17",
     "il": 4, "ii": 5, "treatment": "Mitigate", "status": "In Remediation", "owner": "CISO"},
    {"asset": "AWS Production Account", "threat": "Privilege escalation",
     "vuln": "Over-privileged IAM roles", "control_id": "A.8.2",
     "il": 4, "ii": 5, "treatment": "Mitigate", "status": "In Remediation", "owner": "Head of IT"},
    {"asset": "Payment API Gateway", "threat": "DDoS / outage",
     "vuln": "No rate limiting on legacy endpoint", "control_id": "A.8.20",
     "il": 3, "ii": 4, "treatment": "Mitigate", "status": "Open", "owner": "CTO"},
    {"asset": "HR Onboarding Portal", "threat": "Insider misuse",
     "vuln": "Delayed access revocation on exit", "control_id": "A.5.18",
     "il": 3, "ii": 4, "treatment": "Mitigate", "status": "In Remediation", "owner": "HR Director"},
    {"asset": "Customer PII Dataset", "threat": "Data breach",
     "vuln": "Unmasked PII in analytics export", "control_id": "A.8.11",
     "il": 3, "ii": 5, "treatment": "Mitigate", "status": "Open", "owner": "Compliance Lead"},
    {"asset": "CI/CD Pipeline", "threat": "Supply chain compromise",
     "vuln": "Unsigned build artifacts", "control_id": "A.8.32",
     "il": 3, "ii": 4, "treatment": "Mitigate", "status": "In Remediation", "owner": "SecOps Manager"},
    {"asset": "Backup Storage (S3)", "threat": "Ransomware",
     "vuln": "Backups not tested for restore", "control_id": "A.8.13",
     "il": 2, "ii": 5, "treatment": "Mitigate", "status": "Open", "owner": "Head of IT"},
    {"asset": "Corporate Laptops", "threat": "Lost/stolen device",
     "vuln": "Disk encryption not enforced on 5% of fleet", "control_id": "A.7.9",
     "il": 2, "ii": 4, "treatment": "Mitigate", "status": "In Remediation", "owner": "Head of IT"},
    {"asset": "Vendor SaaS (CRM)", "threat": "Third-party breach",
     "vuln": "No annual assurance review", "control_id": "A.5.22",
     "il": 3, "ii": 4, "treatment": "Transfer", "status": "Open", "owner": "Compliance Lead"},
    {"asset": "Security Logs (SIEM)", "threat": "Undetected intrusion",
     "vuln": "Alert tuning gaps", "control_id": "A.8.16",
     "il": 3, "ii": 4, "treatment": "Mitigate", "status": "In Remediation", "owner": "SecOps Manager"},
    {"asset": "Source Code Repos", "threat": "IP theft",
     "vuln": "Broad repo access for contractors", "control_id": "A.8.4",
     "il": 2, "ii": 4, "treatment": "Mitigate", "status": "Open", "owner": "CTO"},
    {"asset": "Office Network", "threat": "Unauthorized access",
     "vuln": "Guest Wi-Fi not segmented", "control_id": "A.8.22",
     "il": 2, "ii": 3, "treatment": "Mitigate", "status": "Closed", "owner": "Head of IT"},
]


def _status_for(rng: random.Random) -> str:
    r = rng.random()
    if r < 0.60:
        return "Implemented"
    if r < 0.85:
        return "In Progress"
    if r < 0.95:
        return "Not Started"
    return "Not Applicable"


def _effectiveness(rng: random.Random, status: str) -> float:
    if status == "Implemented":
        return round(rng.uniform(0.85, 1.0), 2)
    if status == "In Progress":
        return round(rng.uniform(0.35, 0.7), 2)
    return 0.0


def seed_if_empty(session: Any) -> bool:
    """Populate the database once. Returns True if seeding occurred."""
    if session.query(User).first() is not None:
        return False

    rng = random.Random(42)

    # Users
    for username, password, role in DEMO_USERS:
        session.add(User(username=username, password_hash=hash_password(password), role=role))

    # 93 Annex A controls
    control_by_id: dict[str, Control] = {}
    for cid, title, theme, soc2 in CONTROL_CATALOG:
        status = _status_for(rng)
        eff = _effectiveness(rng, status)
        justification = rng.choice(NA_JUSTIFICATIONS) if status == "Not Applicable" else ""
        ctrl = Control(
            control_id=cid,
            theme=theme,
            title=title,
            description=f"ISO 27001:2022 Annex A control {cid}: {title}.",
            soc2_mapping=soc2,
            applicable="No" if status == "Not Applicable" else "Yes",
            justification=justification,
            status=status,
            effectiveness=eff,
            owner=rng.choice(OWNERS),
            evidence_note="Auto-linked evidence available." if status == "Implemented" else "",
        )
        session.add(ctrl)
        control_by_id[cid] = ctrl
    session.flush()

    # Demo risks
    for spec in DEMO_RISKS:
        ctrl = control_by_id.get(spec["control_id"])
        inh = inherent_score(spec["il"], spec["ii"])
        if ctrl is not None:
            res_l, res_i = compute_residual(spec["il"], spec["ii"], ctrl.effectiveness)
        else:
            res_l, res_i = spec["il"], spec["ii"]
        due_base = datetime.utcnow() - timedelta(days=rng.randint(0, 40))
        session.add(Risk(
            asset_name=spec["asset"],
            threat=spec["threat"],
            vulnerability=spec["vuln"],
            linked_control_id=ctrl.id if ctrl else None,
            inherent_likelihood=spec["il"],
            inherent_impact=spec["ii"],
            inherent_score=inh,
            residual_likelihood=res_l,
            residual_impact=res_i,
            residual_score=res_l * res_i,
            treatment=spec["treatment"],
            status=spec["status"],
            owner=spec["owner"],
            sla_due_date=sla_due_date(severity(inh), due_base),
        ))
    session.flush()

    session.add(AuditLog(
        username="system",
        entity_type="System",
        entity_id=0,
        field_changed="seed",
        old_value="",
        new_value="Initial demo data seeded for Acme FinTech",
    ))
    session.commit()
    return True
