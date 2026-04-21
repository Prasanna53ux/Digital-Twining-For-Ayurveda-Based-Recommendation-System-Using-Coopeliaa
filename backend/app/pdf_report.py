"""Generate PDF report (ReportLab)."""
from __future__ import annotations

import io
from datetime import datetime, timezone
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_pdf(
    input_data: dict[str, Any],
    result: dict[str, Any],
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "T",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.HexColor("#1a472a"),
    )
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=14, spaceAfter=8)
    body = ParagraphStyle("B", parent=styles["Normal"], fontSize=10, leading=14)
    story: list[Any] = []

    story.append(Paragraph("Ayurveda Digital Twin — Assessment Report", title_style))
    story.append(
        Paragraph(
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} — Educational demo, not medical advice.",
            body,
        )
    )
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("1. Your inputs", h2))
    rows = [["Field", "Value"]]
    for k, v in input_data.items():
        rows.append([str(k).replace("_", " ").title(), str(v)])
    t = Table(rows, colWidths=[2.8 * inch, 3.5 * inch])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f5e9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 0.15 * inch))

    dosha = result.get("dosha", "—")
    story.append(Paragraph("2. Predicted dosha tendency", h2))
    story.append(Paragraph(f"<b>Dominant label:</b> {dosha}", body))

    pct = result.get("dosha_percentages") or {}
    if pct:
        story.append(Paragraph("<b>Percentage distribution:</b>", body))
        for name in sorted(pct.keys()):
            story.append(Paragraph(f"&nbsp;&nbsp;• {name}: {pct[name]:.1f}%", body))

    probs = result.get("probabilities") or {}
    if probs and not pct:
        story.append(Paragraph("<b>Model probabilities:</b>", body))
        for name, p in probs.items():
            story.append(Paragraph(f"&nbsp;&nbsp;• {name}: {p * 100:.1f}%", body))

    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("3. Explainable AI summary", h2))
    expl = result.get("explanation") or {}
    if expl.get("summary"):
        story.append(Paragraph(expl["summary"], body))
    for fac in (expl.get("factors") or [])[:6]:
        label = fac.get("label") or fac.get("feature", "")
        if fac.get("typical_for_prediction"):
            detail = fac["typical_for_prediction"]
            line = f"<b>{label}</b> (your value: {fac.get('your_value')}): {detail}"
        elif fac.get("shap_value") is not None:
            line = (
                f"<b>{label}</b>: SHAP contribution {float(fac['shap_value']):.4f} "
                f"({fac.get('direction', '')})"
            )
        else:
            line = f"<b>{label}</b>: {fac.get('direction', '')}"
        story.append(Paragraph(line, body))

    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("4. Health snapshot (heuristic index)", h2))
    hs = result.get("health_summary") or {}
    if hs:
        story.append(
            Paragraph(
                f"Overall wellness index (demo): <b>{hs.get('overall_wellness_index', '—')}</b> / 100",
                body,
            )
        )
        comps = hs.get("components") or {}
        for ck, cv in comps.items():
            story.append(Paragraph(f"{ck.replace('_', ' ').title()}: {cv}", body))
        for fl in hs.get("flags") or []:
            story.append(Paragraph(f"• {fl}", body))

    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("5. Recommendations", h2))
    rec = result.get("recommendations") or {}
    for section in ("diet", "lifestyle", "yoga"):
        items = rec.get(section) or []
        if not items:
            continue
        story.append(Paragraph(f"<b>{section.title()}</b>", body))
        for it in items:
            story.append(Paragraph(f"• {it}", body))

    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("6. Daily routine (suggested)", h2))
    dr = result.get("daily_routine") or {}
    for block in ("morning", "midday", "evening"):
        items = dr.get(block) or []
        if not items:
            continue
        story.append(Paragraph(f"<b>{block.title()}</b>", body))
        for it in items:
            story.append(Paragraph(f"• {it}", body))

    story.append(Spacer(1, 0.2 * inch))
    story.append(
        Paragraph(
            "<i>This report was produced by an educational ML demo. It does not constitute medical advice.</i>",
            body,
        )
    )

    doc.build(story)
    return buf.getvalue()
