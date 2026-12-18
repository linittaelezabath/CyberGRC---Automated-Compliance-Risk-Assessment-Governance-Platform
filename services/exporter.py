"""Auditor-ready exports: multi-tab Excel workbook and executive PDF."""
import io
from datetime import datetime
from typing import Any, Dict, Iterable, List

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from services.risk_engine import severity

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
_THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=_THIN, right=_THIN, top=_THIN, bottom=_THIN)

_GREEN = PatternFill("solid", fgColor="C6EFCE")
_YELLOW = PatternFill("solid", fgColor="FFEB9C")
_RED = PatternFill("solid", fgColor="FFC7CE")


def _style_header(ws: Any, row: int = 1) -> None:
    for cell in ws[row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BORDER


def _autosize(wb: Workbook, cap: int = 50) -> None:
    for sheet in wb.worksheets:
        for col in sheet.columns:
            length = max((len(str(c.value or "")) for c in col), default=10)
            sheet.column_dimensions[col[0].column_letter].width = min(cap, length + 2)


def export_xlsx(
    controls: Iterable[Any],
    risks: Iterable[Any],
    audit_logs: Iterable[Any],
    kpis: Dict[str, Any],
) -> bytes:
    """Build a 4-tab formatted Excel workbook and return its bytes."""
    wb = Workbook()

    # ── Tab 1: Executive Summary ───────────────────────────────────────────
    ws = wb.active
    ws.title = "Executive Summary"
    ws.append(["Metric", "Value"])
    for key, value in kpis.items():
        ws.append([key, value])
    _style_header(ws)

    # ── Tab 2: Statement of Applicability ──────────────────────────────────
    ws2 = wb.create_sheet("Statement of Applicability")
    ws2.append([
        "Control ID", "Theme", "Title", "SOC 2 Mapping", "Applicable",
        "Status", "Effectiveness", "Owner", "Justification",
    ])
    for c in controls:
        ws2.append([
            c.control_id, c.theme, c.title, c.soc2_mapping, c.applicable,
            c.status, c.effectiveness, c.owner, c.justification,
        ])
    _style_header(ws2)
    last = ws2.max_row
    if last > 1:
        ws2.conditional_formatting.add(
            f"F2:F{last}", CellIsRule(operator="equal", formula=['"Implemented"'], fill=_GREEN)
        )
        ws2.conditional_formatting.add(
            f"F2:F{last}", CellIsRule(operator="equal", formula=['"In Progress"'], fill=_YELLOW)
        )
        ws2.conditional_formatting.add(
            f"F2:F{last}", CellIsRule(operator="equal", formula=['"Not Started"'], fill=_RED)
        )

    # ── Tab 3: Risk Register ───────────────────────────────────────────────
    ws3 = wb.create_sheet("Risk Register")
    ws3.append([
        "ID", "Asset", "Threat", "Vulnerability", "Linked Control",
        "Inherent L", "Inherent I", "Inherent Score", "Inherent Severity",
        "Residual L", "Residual I", "Residual Score", "Residual Severity",
        "Treatment", "Status", "Owner", "SLA Due",
    ])
    for r in risks:
        ws3.append([
            r.id, r.asset_name, r.threat, r.vulnerability,
            r.control.control_id if r.control else "",
            r.inherent_likelihood, r.inherent_impact, r.inherent_score, severity(r.inherent_score),
            r.residual_likelihood, r.residual_impact, r.residual_score, severity(r.residual_score),
            r.treatment, r.status, r.owner,
            r.sla_due_date.strftime("%Y-%m-%d") if r.sla_due_date else "",
        ])
    _style_header(ws3)

    # ── Tab 4: Audit Log ───────────────────────────────────────────────────
    ws4 = wb.create_sheet("Audit Log")
    ws4.append(["Timestamp", "Username", "Entity", "Entity ID", "Field", "Old Value", "New Value"])
    for a in audit_logs:
        ws4.append([
            a.timestamp.strftime("%Y-%m-%d %H:%M:%S"), a.username,
            a.entity_type, a.entity_id, a.field_changed, a.old_value, a.new_value,
        ])
    _style_header(ws4)

    _autosize(wb)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_pdf(
    kpis: Dict[str, Any],
    theme_breakdown: Dict[str, Dict[str, Any]],
    top_gaps: List[Any],
    overdue_risks: List[Any],
) -> bytes:
    """Build an executive summary PDF and return its bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, title="CyberGRC Executive Summary")
    styles = getSampleStyleSheet()
    story: List[Any] = [
        Paragraph("CyberGRC — Executive Summary", styles["Title"]),
        Paragraph(
            f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
            styles["Normal"],
        ),
        Spacer(1, 0.2 * inch),
    ]

    # KPI table
    kpi_rows = [["KPI", "Value"]] + [[k, str(v)] for k, v in kpis.items()]
    t1 = Table(kpi_rows, hAlign="LEFT")
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story += [t1, Spacer(1, 0.3 * inch)]

    # Theme breakdown
    story.append(Paragraph("Theme Breakdown", styles["Heading2"]))
    theme_rows = [["Theme", "Implemented", "Total", "Compliance %"]] + [
        [theme, v["implemented"], v["total"], f"{v['pct']}%"]
        for theme, v in theme_breakdown.items()
    ]
    t2 = Table(theme_rows, hAlign="LEFT")
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story += [t2, Spacer(1, 0.3 * inch)]

    # Top 5 critical gaps
    story.append(Paragraph("Top 5 Critical Gaps", styles["Heading2"]))
    gap_rows = [["Control", "Title", "Status"]] + [
        [g.control_id, g.title[:60], g.status] for g in top_gaps
    ]
    t3 = Table(gap_rows, hAlign="LEFT")
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#C00000")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story += [t3, Spacer(1, 0.3 * inch)]

    # Overdue SLA risks
    story.append(Paragraph("Overdue SLA Risks", styles["Heading2"]))
    if overdue_risks:
        rows = [["Asset", "Residual Score", "Severity", "SLA Due"]] + [
            [
                r.asset_name,
                r.residual_score,
                severity(r.residual_score),
                r.sla_due_date.strftime("%Y-%m-%d") if r.sla_due_date else "",
            ]
            for r in overdue_risks
        ]
        t4 = Table(rows, hAlign="LEFT")
        t4.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#C00000")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(t4)
    else:
        story.append(Paragraph("None — all SLA targets met.", styles["Normal"]))

    doc.build(story)
    return buf.getvalue()
