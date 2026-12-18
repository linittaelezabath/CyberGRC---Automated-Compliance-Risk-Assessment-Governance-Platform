"""Automated evidence ingestion and cross-framework mapping."""
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import pandas as pd
import streamlit as st

from database.db import log_change
from database.models import Control
from services.auth import has_permission
from services.evidence_parser import parse_file

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "sample_aws_iam.json"


def render(session: Any, user: Dict[str, str]) -> None:
    st.header("Automated Evidence Ingestion")
    can_run = has_permission(user["role"], "run_automation")

    st.markdown(
        "Upload an **AWS IAM / Okta / GitHub** report (JSON or CSV). The engine "
        "evaluates automated rules and maps pass/fail results to ISO 27001:2022 controls."
    )

    col1, col2 = st.columns([2, 1])
    uploaded = col1.file_uploader("Upload evidence report", type=["json", "csv"])
    if col2.button("📥 Load sample AWS IAM report", disabled=not can_run):
        if SAMPLE_PATH.exists():
            st.session_state["automation_result"] = parse_file(
                SAMPLE_PATH.read_bytes(), SAMPLE_PATH.name
            )
        else:
            st.error(f"Sample file not found: {SAMPLE_PATH}")

    if uploaded is not None:
        try:
            st.session_state["automation_result"] = parse_file(uploaded.getvalue(), uploaded.name)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Parse error: {exc}")

    result = st.session_state.get("automation_result")
    if not result:
        st.info("No report loaded yet.")
        return

    st.subheader("Evaluation results")
    metrics = result["metrics"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("IAM Users", metrics["total_users"])
    c2.metric("MFA Coverage", f"{metrics['mfa_pct']}%")
    c3.metric("Root MFA", "Yes" if metrics["root_mfa"] else "No")
    c4.metric("Stale Keys > 90d", len(metrics["stale_keys"]))

    checks_df = pd.DataFrame([
        {
            "Rule": chk["rule"],
            "Actual": chk["actual"],
            "Result": "✅ PASS" if chk["passed"] else "❌ FAIL",
            "Controls": ", ".join(chk["controls"]),
            "Severity": chk["severity"],
            "Recommendation": chk["recommendation"],
        }
        for chk in result["checks"]
    ])
    st.dataframe(checks_df, use_container_width=True, hide_index=True)

    st.subheader("Cross-framework mapping (ISO 27001 → SOC 2)")
    affected_ids = sorted({cid for chk in result["checks"] for cid in chk["controls"]})
    controls = (
        session.query(Control).filter(Control.control_id.in_(affected_ids)).all()
    )
    map_df = pd.DataFrame([
        {
            "ISO 27001": c.control_id,
            "Title": c.title,
            "SOC 2": c.soc2_mapping,
            "Current Status": c.status,
            "Effectiveness": c.effectiveness,
        }
        for c in controls
    ])
    st.dataframe(map_df, use_container_width=True, hide_index=True)

    if can_run and st.button("🔄 Sync results to controls"):
        updated = 0
        for chk in result["checks"]:
            new_status = "Implemented" if chk["passed"] else "In Progress"
            new_eff = 0.95 if chk["passed"] else 0.40
            for cid in chk["controls"]:
                ctrl = next((c for c in controls if c.control_id == cid), None)
                if ctrl is None:
                    continue
                if ctrl.status != new_status:
                    log_change(
                        session, user["username"], "Control", ctrl.id,
                        "status", ctrl.status, new_status,
                    )
                    ctrl.status = new_status
                    ctrl.effectiveness = new_eff
                    ctrl.evidence_note = (
                        f"Auto-evaluated from {result['source']} on "
                        f"{datetime.utcnow().strftime('%Y-%m-%d')}: "
                        f"{chk['rule']} → {chk['actual']}"
                    )
                    log_change(
                        session, user["username"], "Evidence", ctrl.id,
                        "automated_source", "", result["source"],
                    )
                    updated += 1
        session.commit()
        if updated:
            st.success(f"Synced {updated} control(s) and recorded audit entries.")
            st.rerun()
        else:
            st.info("Controls already up to date — no sync performed.")
