"""Inherent vs. residual risk CRUD, treatment tracking, and SLA alerts."""
from typing import Any, Dict

import pandas as pd
import streamlit as st

from config import RISK_STATUSES, TREATMENTS
from database.db import log_change
from database.models import Control, Risk
from services.auth import has_permission
from services.risk_engine import (
    compute_residual, inherent_score, is_overdue, severity, sla_due_date,
)


def _controls_label_map(controls: list[Control]) -> dict[str, Control]:
    return {f"{c.control_id} — {c.title}": c for c in controls}


def render(session: Any, user: Dict[str, str]) -> None:
    st.header("Risk Register")
    can_edit = has_permission(user["role"], "manage_risks")
    if not can_edit:
        st.info("Read-only view — your role cannot modify risks.")

    risks = session.query(Risk).all()
    controls = session.query(Control).all()
    ctrl_map = _controls_label_map(controls)

    overdue = [r for r in risks if is_overdue(r)]
    critical = [r for r in risks if r.residual_score >= 17]
    open_ct = sum(1 for r in risks if r.status != "Closed")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Risks", len(risks))
    c2.metric("Open", open_ct)
    c3.metric("Critical Residual", len(critical))
    c4.metric("Overdue SLA", len(overdue))

    if risks:
        df = pd.DataFrame([
            {
                "ID": r.id,
                "Asset": r.asset_name,
                "Control": r.control.control_id if r.control else "—",
                "Inherent": f"{r.inherent_score} ({severity(r.inherent_score)})",
                "Residual": f"{r.residual_score} ({severity(r.residual_score)})",
                "Treatment": r.treatment,
                "Status": r.status,
                "Owner": r.owner,
                "SLA Due": r.sla_due_date.strftime("%Y-%m-%d") if r.sla_due_date else "—",
                "Overdue": "⚠️" if is_overdue(r) else "",
            }
            for r in risks
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)

    # ── Create new risk ────────────────────────────────────────────────────
    with st.expander("➕ Add new risk", expanded=False):
        with st.form("new_risk_form"):
            asset = st.text_input("Asset name")
            threat = st.text_area("Threat")
            vuln = st.text_area("Vulnerability")
            control_choice = st.selectbox(
                "Linked control",
                ["(none)"] + list(ctrl_map.keys()),
            )
            il = st.slider("Inherent likelihood", 1, 5, 3)
            ii = st.slider("Inherent impact", 1, 5, 3)
            treatment = st.selectbox("Treatment", TREATMENTS)
            status = st.selectbox("Status", RISK_STATUSES)
            owner = st.text_input("Owner")
            manual = st.checkbox("Manual residual override (Admin/Assessor only)")
            rl = st.slider("Residual likelihood (manual)", 1, 5, 3, disabled=not manual)
            ri = st.slider("Residual impact (manual)", 1, 5, 3, disabled=not manual)
            submitted = st.form_submit_button("Create risk", disabled=not can_edit)

        if submitted:
            if not asset.strip():
                st.error("Asset name is required.")
            else:
                linked = None
                if control_choice != "(none)":
                    linked = ctrl_map.get(control_choice)

                inh = inherent_score(il, ii)
                if manual:
                    res_l, res_i = rl, ri
                elif linked is not None:
                    res_l, res_i = compute_residual(il, ii, linked.effectiveness)
                else:
                    res_l, res_i = il, ii

                risk = Risk(
                    asset_name=asset.strip(),
                    threat=threat,
                    vulnerability=vuln,
                    linked_control_id=linked.id if linked else None,
                    inherent_likelihood=il,
                    inherent_impact=ii,
                    inherent_score=inh,
                    residual_likelihood=res_l,
                    residual_impact=res_i,
                    residual_score=res_l * res_i,
                    treatment=treatment,
                    status=status,
                    owner=owner,
                    sla_due_date=sla_due_date(severity(inh)),
                )
                session.add(risk)
                session.flush()
                log_change(session, user["username"], "Risk", risk.id, "created", "", asset.strip())
                session.commit()
                st.success("Risk created and audit-logged.")
                st.rerun()

    # ── Edit existing risk ─────────────────────────────────────────────────
    if risks:
        st.subheader("Edit risk")
        risk_map = {f"#{r.id} — {r.asset_name}": r for r in risks}
        chosen = st.selectbox("Select a risk", list(risk_map.keys()), key="risk_choice")
        r: Risk = risk_map[chosen]

        with st.form(f"edit_risk_{r.id}"):
            col1, col2 = st.columns(2)
            treatment = col1.selectbox(
                "Treatment", TREATMENTS,
                index=TREATMENTS.index(r.treatment) if r.treatment in TREATMENTS else 0,
                disabled=not can_edit,
            )
            status = col2.selectbox(
                "Status", RISK_STATUSES,
                index=RISK_STATUSES.index(r.status) if r.status in RISK_STATUSES else 0,
                disabled=not can_edit,
            )
            owner = st.text_input("Owner", r.owner or "", disabled=not can_edit)
            manual = st.checkbox(
                "Manual residual override",
                value=False, disabled=not can_edit,
                key=f"manual_{r.id}",
            )
            rl = st.slider(
                "Residual likelihood (manual)", 1, 5, int(r.residual_likelihood or 3),
                disabled=(not can_edit) or (not manual), key=f"rl_{r.id}",
            )
            ri = st.slider(
                "Residual impact (manual)", 1, 5, int(r.residual_impact or 3),
                disabled=(not can_edit) or (not manual), key=f"ri_{r.id}",
            )
            submitted = st.form_submit_button("💾 Save changes", disabled=not can_edit)

        if submitted:
            changes = 0
            for field, new_val in [("treatment", treatment), ("status", status), ("owner", owner)]:
                old_val = getattr(r, field)
                if str(old_val) != str(new_val):
                    log_change(session, user["username"], "Risk", r.id, field, old_val, new_val)
                    setattr(r, field, new_val)
                    changes += 1
            if manual:
                if (rl, ri) != (r.residual_likelihood, r.residual_impact):
                    log_change(
                        session, user["username"], "Risk", r.id,
                        "residual", f"{r.residual_likelihood}/{r.residual_impact}", f"{rl}/{ri}",
                    )
                    r.residual_likelihood, r.residual_impact = rl, ri
                    r.residual_score = rl * ri
                    changes += 1
            elif r.control is not None:
                new_l, new_i = compute_residual(
                    r.inherent_likelihood, r.inherent_impact, r.control.effectiveness,
                )
                if (new_l, new_i) != (r.residual_likelihood, r.residual_impact):
                    log_change(
                        session, user["username"], "Risk", r.id,
                        "residual_auto",
                        f"{r.residual_likelihood}/{r.residual_impact}",
                        f"{new_l}/{new_i}",
                    )
                    r.residual_likelihood, r.residual_impact = new_l, new_i
                    r.residual_score = new_l * new_i
                    changes += 1

            if changes:
                session.commit()
                st.success("Risk updated and audit-logged.")
                st.rerun()
            else:
                st.info("No changes detected.")
