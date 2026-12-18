"""Immutable audit-log viewer (read-only for all roles)."""
from typing import Any, Dict

import pandas as pd
import streamlit as st

from database.models import AuditLog


def render(session: Any, user: Dict[str, str]) -> None:
    st.header("Audit Log")
    st.caption(
        "Append-only history of all control, risk, and evidence changes. "
        "Entries cannot be edited or deleted from the UI."
    )

    logs = (
        session.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .limit(1000)
        .all()
    )

    col1, col2 = st.columns(2)
    entity = col1.selectbox(
        "Entity type",
        ["All"] + sorted({a.entity_type for a in logs if a.entity_type}),
    )
    if entity != "All":
        logs = [a for a in logs if a.entity_type == entity]
    col2.metric("Entries shown", len(logs))

    if logs:
        df = pd.DataFrame([
            {
                "Timestamp": a.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "User": a.username,
                "Entity": a.entity_type,
                "Entity ID": a.entity_id,
                "Field": a.field_changed,
                "Old": (a.old_value or "")[:80],
                "New": (a.new_value or "")[:80],
            }
            for a in logs
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No audit entries yet.")
