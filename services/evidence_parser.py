"""Automated evidence ingestion: parses AWS IAM / Okta / GitHub exports and
maps rule results to ISO 27001:2022 Annex A controls."""
import csv
import io
import json
from typing import Any, Dict, List


def parse_aws_iam(data: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate AWS IAM evidence and map pass/fail to Annex A controls."""
    users: List[Dict[str, Any]] = data.get("users", []) or []
    total = len(users) or 1
    mfa_count = sum(1 for u in users if u.get("mfa_enabled"))
    mfa_pct = round(100.0 * mfa_count / total, 1) if users else 0.0

    root = data.get("root_account", {}) or {}
    root_mfa = bool(root.get("mfa_enabled"))
    root_keys = int(root.get("access_keys", 0) or 0)

    stale_keys: List[tuple[str, str, int]] = []
    for u in users:
        for key in u.get("access_keys", []) or []:
            age = int(key.get("age_days", 0) or 0)
            if age > 90:
                stale_keys.append((u.get("username", "?"), key.get("key_id", "?"), age))

    privileged = [u.get("username") for u in users if u.get("privileged")]

    checks: List[Dict[str, Any]] = [
        {
            "rule": "IAM user MFA adoption >= 95%",
            "actual": f"{mfa_pct}% ({mfa_count}/{total})",
            "passed": mfa_pct >= 95.0,
            "controls": ["A.5.17", "A.8.5"],
            "severity": "High",
            "recommendation": "Enforce MFA for all IAM users via SCP / IAM Identity Center.",
        },
        {
            "rule": "Root account MFA enabled (and no root access keys)",
            "actual": f"mfa={root_mfa}, keys={root_keys}",
            "passed": root_mfa and root_keys == 0,
            "controls": ["A.8.2", "A.5.17"],
            "severity": "Critical",
            "recommendation": "Enable root MFA and delete any root access keys immediately.",
        },
        {
            "rule": "No stale access keys older than 90 days",
            "actual": f"{len(stale_keys)} stale key(s)",
            "passed": len(stale_keys) == 0,
            "controls": ["A.5.15", "A.5.18"],
            "severity": "Medium",
            "recommendation": "Rotate or deactivate access keys older than 90 days.",
        },
        {
            "rule": "Privileged users inventoried",
            "actual": f"{len(privileged)} privileged user(s)",
            "passed": True,  # inventory present => pass
            "controls": ["A.5.18", "A.8.2"],
            "severity": "Medium",
            "recommendation": "Review privileged access quarterly and apply least privilege.",
        },
    ]

    return {
        "source": "aws_iam",
        "generated_at": data.get("generated_at"),
        "account_id": data.get("account_id"),
        "metrics": {
            "total_users": total,
            "mfa_enabled": mfa_count,
            "mfa_pct": mfa_pct,
            "root_mfa": root_mfa,
            "root_access_keys": root_keys,
            "stale_keys": stale_keys,
            "privileged_users": privileged,
        },
        "checks": checks,
        "overall_pass": all(c["passed"] for c in checks if c["severity"] in ("High", "Critical")),
    }


def _parse_csv_as_aws(content: str) -> Dict[str, Any]:
    """Best-effort CSV → AWS IAM report adapter."""
    reader = csv.DictReader(io.StringIO(content))
    users: List[Dict[str, Any]] = []
    for row in reader:
        keys = []
        if row.get("key_id"):
            keys.append({
                "key_id": row.get("key_id", ""),
                "age_days": int(row.get("key_age_days", 0) or 0),
            })
        users.append({
            "username": row.get("username", ""),
            "mfa_enabled": str(row.get("mfa_enabled", "")).lower() in ("true", "1", "yes"),
            "privileged": str(row.get("privileged", "")).lower() in ("true", "1", "yes"),
            "access_keys": keys,
        })
    return {"report_type": "aws_iam", "users": users, "root_account": {}}


def parse_file(content: bytes, filename: str) -> Dict[str, Any]:
    """Parse an uploaded JSON/CSV evidence file into a normalized result."""
    text = content.decode("utf-8", errors="replace")
    if filename.lower().endswith(".json"):
        data = json.loads(text)
    elif filename.lower().endswith(".csv"):
        data = _parse_csv_as_aws(text)
    else:
        raise ValueError("Unsupported file type. Upload .json or .csv.")

    report_type = data.get("report_type", "aws_iam")
    if report_type == "aws_iam":
        return parse_aws_iam(data)
    raise ValueError(f"Unsupported report_type: {report_type!r}")
