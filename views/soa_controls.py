"""Statement of Applicability: filtering, status updates, and evidence notes."""
from datetime import datetime
from typing import Any, Dict

import pandas as pd
import streamlit as st

from config import CONTROL_STATUSES
from database.db import log_change
from database.models import Control
from services.auth import has_permission


def render(session: Any, user: Dict[str, str]) -> None:
    st.header("Statement of Applicability (SoA)")
    can_edit = has_permission(user["role"], "edit")
    if not can_edit:
        st.info("Read-only view — your role does not permit editing.")

    controls = session.query(Control).all()

    # Filters
    themes = ["All"] + sorted({c.theme for c in controls})
    statuses = ["All"] + CONTROL_STATUSES
    col1, col2, col3 = st.columns([1, 1, 2])
    f_theme = col1.selectbox("Theme", themes, key="soa_theme")
    f_status = col2.selectbox("Status", statuses, key="soa_status")
    f_search = col3.text_input("Search control ID or title", key="soa_search")

    filtered = controls
    if f_theme != "All":
        filtered = [c for c in filtered if c.theme == f_theme]
    if f_status != "All":
        filtered = [c for c in filtered if c.status == f_status]
    if f_search:
        q = f_search.lower()
        filtered = [c for c in filtered if q in c.control_id.lower() or q in c.title.lower()]

    st.write(f"Showing **{len(filtered)}** of **{len(controls)}** controls")

    table_df = pd.DataFrame([
        {
            "Control": c.control_id,
            "Theme": c.theme,
            "Title": c.title,
            "SOC 2": c.soc2_mapping,
            "Applicable": c.applicable,
            "Status": c.status,
            "Effectiveness": c.effectiveness,
            "Owner": c.owner,
        }
        for c in filtered
    ])
    st.dataframe(table_df, use_container_width=True, hide_index=True)

    if not filtered:
        return

    st.subheader("Edit control")
    label_map = {f"{c.control_id} — {c.title}": c for c in filtered}
    chosen_label = st.selectbox("Select a control", list(label_map.keys()), key="soa_choice")
    ctrl: Control = label_map[chosen_label]

    with st.form(f"soa_edit_{ctrl.id}"):
        col1, col2 = st.columns(2)
        applicable = col1.selectbox(
            "Applicable", ["Yes", "No"],
            index=0 if ctrl.applicable == "Yes" else 1,
            disabled=not can_edit,
        )
        status = col2.selectbox(
            "Status", CONTROL_STATUSES,
            index=CONTROL_STATUSES.index(ctrl.status) if ctrl.status in CONTROL_STATUSES else 0,
            disabled=not can_edit,
        )
        effectiveness = st.slider(
            "Effectiveness", 0.0, 1.0, float(ctrl.effectiveness or 0.0), 0.05,
            disabled=not can_edit,
        )
        owner = st.text_input("Owner", ctrl.owner or "", disabled=not can_edit)
        justification = st.text_area("Justification", ctrl.justification or "", disabled=not can_edit)
        evidence_note = st.text_area("Evidence note", ctrl.evidence_note or "", disabled=not can_edit)
        submitted = st.form_submit_button("💾 Save changes", disabled=not can_edit)

    if submitted:
        updates = {
            "applicable": applicable,
            "status": status,
            "effectiveness": round(effectiveness, 2),
            "owner": owner,
            "justification": justification,
            "evidence_note": evidence_note,
        }
        changed = False
        for field, new_value in updates.items():
            old_value = getattr(ctrl, field)
            if str(old_value) != str(new_value):
                log_change(session, user["username"], "Control", ctrl.id, field, old_value, new_value)
                setattr(ctrl, field, new_value)
                changed = True
        if changed:
            ctrl.updated_at = datetime.utcnow()
            session.commit()
            st.success("Control updated and audit-logged.")
            st.rerun()
        else:
            st.info("No changes detected.")
