# buildopt/pdf_report.py
from __future__ import annotations
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


_PRIMARY   = colors.HexColor("#1E3A5F")
_ACCENT    = colors.HexColor("#2563EB")
_GREEN     = colors.HexColor("#16A34A")
_RED       = colors.HexColor("#DC2626")
_LIGHT_BG  = colors.HexColor("#F3F4F6")
_WHITE     = colors.white


def _styles():
    ss = getSampleStyleSheet()
    title   = ParagraphStyle("bo_title",   parent=ss["Normal"], fontSize=22, textColor=_PRIMARY,  spaceAfter=6,  spaceBefore=0, fontName="Helvetica-Bold", alignment=TA_CENTER)
    sub     = ParagraphStyle("bo_sub",     parent=ss["Normal"], fontSize=11, textColor=_ACCENT,   spaceAfter=14, spaceBefore=0, fontName="Helvetica",      alignment=TA_CENTER)
    h2      = ParagraphStyle("bo_h2",      parent=ss["Normal"], fontSize=13, textColor=_PRIMARY,  spaceAfter=6,  spaceBefore=14,fontName="Helvetica-Bold")
    normal  = ParagraphStyle("bo_normal",  parent=ss["Normal"], fontSize=10, textColor=colors.HexColor("#111827"), spaceAfter=4, fontName="Helvetica")
    small   = ParagraphStyle("bo_small",   parent=ss["Normal"], fontSize=8,  textColor=colors.HexColor("#6B7280"), spaceAfter=2, fontName="Helvetica-Oblique")
    return title, sub, h2, normal, small


def make_pdf_report(data: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm,
    )
    title_s, sub_s, h2_s, normal_s, small_s = _styles()
    story = []

    # ── Başlık ───────────────────────────────────────────────────────────
    story.append(Paragraph("BuildOpt – Fizibilite Raporu", title_s))
    story.append(Paragraph(f"Oluşturulma tarihi: {data['timestamp']}", sub_s))
    story.append(HRFlowable(width="100%", thickness=2, color=_ACCENT, spaceAfter=12))

    # ── Girdiler ─────────────────────────────────────────────────────────
    story.append(Paragraph("Proje Girdileri", h2_s))
    inp_rows = [[k, v] for k, v in data["inputs"].items()]
    inp_table = Table(
        [["Alan", "Değer"]] + inp_rows,
        colWidths=[7*cm, 10*cm],
    )
    inp_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0),  _PRIMARY),
        ("TEXTCOLOR",    (0,0), (-1,0),  _WHITE),
        ("FONTNAME",     (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [_LIGHT_BG, _WHITE]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(inp_table)
    story.append(Spacer(1, 14))

    # ── Baz Senaryo ──────────────────────────────────────────────────────
    story.append(Paragraph("Baz Senaryo Sonuçları", h2_s))
    base_rows = [[k, v] for k, v in data["base"].items()]
    base_table = Table([["Metrik", "Değer"]] + base_rows, colWidths=[7*cm, 10*cm])
    base_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), _ACCENT),
        ("TEXTCOLOR",    (0,0), (-1,0), _WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [_LIGHT_BG, _WHITE]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(base_table)
    story.append(Spacer(1, 14))

    # ── En Kötü Senaryo ───────────────────────────────────────────────────
    story.append(Paragraph("En Kötü Senaryo Sonuçları", h2_s))
    worst_rows = [[k, v] for k, v in data["worst"].items()]
    worst_table = Table([["Metrik", "Değer"]] + worst_rows, colWidths=[7*cm, 10*cm])
    worst_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), _RED),
        ("TEXTCOLOR",    (0,0), (-1,0), _WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.HexColor("#FEE2E2"), _WHITE]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(worst_table)
    story.append(Spacer(1, 20))

    # ── Dipnot ───────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=_ACCENT, spaceAfter=8))
    story.append(Paragraph(
        "Not: Tahminler MVP varsayımlarına dayalıdır; profesyonel doğrulama önerilir.",
        small_s,
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()
