"""Executive overview: compliance %, theme breakdown, and Plotly risk heatmap."""
from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from database.models import Control, Risk
from services.risk_engine import is_overdue, severity


def compliance_pct(controls: List[Control]) -> float:
    applicable = [c for c in controls if c.applicable == "Yes"]
    if not applicable:
        return 0.0
    implemented = sum(1 for c in applicable if c.status == "Implemented")
    return round(100.0 * implemented / len(applicable), 1)


def theme_breakdown(controls: List[Control]) -> Dict[str, Dict[str, Any]]:
    themes: Dict[str, Dict[str, Any]] = {}
    for c in controls:
        if c.applicable != "Yes":
            continue
        entry = themes.setdefault(c.theme, {"implemented": 0, "total": 0})
        entry["total"] += 1
        if c.status == "Implemented":
            entry["implemented"] += 1
    for entry in themes.values():
        entry["pct"] = round(100.0 * entry["implemented"] / entry["total"], 1) if entry["total"] else 0.0
    return themes


def risk_heatmap(risks: List[Risk]) -> go.Figure:
    """5x5 heatmap with inherent and residual risk positions overlaid."""
    z = [[0] * 5 for _ in range(5)]
    for r in risks:
        l, i = r.residual_likelihood, r.residual_impact
        if 1 <= l <= 5 and 1 <= i <= 5:
            z[i - 1][l - 1] += 1

    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=z,
        x=[1, 2, 3, 4, 5],
        y=[1, 2, 3, 4, 5],
        colorscale=[
            [0.0, "#E8F5E9"], [0.25, "#FFF59D"],
            [0.5, "#FFB74D"], [0.75, "#E57373"], [1.0, "#B71C1C"],
        ],
        showscale=False,
        zmin=0,
        zmax=max(1, max((max(row) for row in z), default=1)),
        hoverinfo="skip",
    ))

    for label, key, symbol, color in [
        ("Inherent", "inherent", "circle-open", "#1F77B4"),
        ("Residual", "residual", "circle", "#D62728"),
    ]:
        xs, ys, texts = [], [], []
        for r in risks:
            l = getattr(r, f"{key}_likelihood")
            i = getattr(r, f"{key}_impact")
            xs.append(l)
            ys.append(i)
            texts.append(
                f"<b>{r.asset_name}</b><br>"
                f"{label} score: {getattr(r, f'{key}_score')} "
                f"({severity(getattr(r, f'{key}_score'))})<br>"
                f"Control: {r.control.control_id if r.control else '—'}"
            )
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers", name=label,
            marker=dict(symbol=symbol, size=13, color=color, line=dict(width=1.5)),
            text=texts, hoverinfo="text",
        ))

    fig.update_layout(
        title="5×5 Risk Heatmap — Inherent vs. Residual",
        xaxis=dict(title="Likelihood", tickmode="array", tickvals=[1, 2, 3, 4, 5]),
        yaxis=dict(title="Impact", tickmode="array", tickvals=[1, 2, 3, 4, 5]),
        height=540,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def render(session: Any, user: Dict[str, str]) -> None:
    st.header("Executive Dashboard")
    controls = session.query(Control).all()
    risks = session.query(Risk).all()

    comp = compliance_pct(controls)
    themes = theme_breakdown(controls)
    overdue = [r for r in risks if is_overdue(r)]
    critical = [r for r in risks if r.residual_score >= 17]
    applicable = [c for c in controls if c.applicable == "Yes"]
    implemented = sum(1 for c in applicable if c.status == "Implemented")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall Compliance", f"{comp}%")
    c2.metric("Controls Implemented", f"{implemented}/{len(applicable)}")
    c3.metric("Critical Residual Risks", len(critical))
    c4.metric("Overdue SLA Risks", len(overdue))

    st.subheader("Compliance by Theme")
    if themes:
        cols = st.columns(len(themes))
        for col, (theme, data) in zip(cols, themes.items()):
            col.metric(theme, f"{data['pct']}%", f"{data['implemented']}/{data['total']}")

    st.subheader("Risk Heatmap")
    st.plotly_chart(risk_heatmap(risks), use_container_width=True)

    st.subheader("Compliance % by Theme")
    fig = go.Figure(go.Bar(
        x=list(themes.keys()),
        y=[v["pct"] for v in themes.values()],
        marker_color="#1F4E78",
        text=[f"{v['pct']}%" for v in themes.values()],
        textposition="outside",
    ))
    fig.update_layout(yaxis=dict(title="%", range=[0, 105]), height=360)
    st.plotly_chart(fig, use_container_width=True)
