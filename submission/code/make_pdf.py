"""Đổi Markdown (một tập con đơn giản) sang PDF bằng reportlab, hỗ trợ tiếng Việt.

Dùng: python make_pdf.py <input.md> <output.pdf>
"""
from __future__ import annotations

import re
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

FONT = "C:/Windows/Fonts/arial.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Arial", FONT))
    pdfmetrics.registerFont(TTFont("Arial-Bold", FONT_BOLD))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")


def esc(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"<font face='Arial'>\1</font>", text)
    return text


def build_styles() -> dict:
    base = getSampleStyleSheet()
    styles = {
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName="Arial-Bold", fontSize=15,
                             leading=19, spaceAfter=6, textColor=colors.HexColor("#1f3864")),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Arial-Bold", fontSize=12,
                             leading=16, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2f5496")),
        "h3": ParagraphStyle("h3", parent=base["Heading3"], fontName="Arial-Bold", fontSize=10.5,
                             leading=14, spaceBefore=6, spaceAfter=3),
        "p": ParagraphStyle("p", parent=base["BodyText"], fontName="Arial", fontSize=9.5, leading=13.5,
                            alignment=TA_LEFT, spaceAfter=4),
        "li": ParagraphStyle("li", parent=base["BodyText"], fontName="Arial", fontSize=9.5, leading=13.5,
                             leftIndent=10, bulletIndent=2, spaceAfter=2),
        "cell": ParagraphStyle("cell", parent=base["BodyText"], fontName="Arial", fontSize=8.5, leading=11),
        "cellb": ParagraphStyle("cellb", parent=base["BodyText"], fontName="Arial-Bold", fontSize=8.5, leading=11),
    }
    return styles


def parse(md: str) -> list:
    styles = build_styles()
    flow = []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            header = [c.strip() for c in line.strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            data = [[Paragraph(esc(c), styles["cellb"]) for c in header]]
            for r in rows:
                data.append([Paragraph(esc(c), styles["cell"]) for c in r])
            table = Table(data, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9e2f3")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#8ea9db")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]))
            flow.append(table)
            flow.append(Spacer(1, 6))
            continue
        if line.startswith("### "):
            flow.append(Paragraph(esc(line[4:]), styles["h3"]))
        elif line.startswith("## "):
            flow.append(Paragraph(esc(line[3:]), styles["h2"]))
        elif line.startswith("# "):
            flow.append(Paragraph(esc(line[2:]), styles["h1"]))
        elif line.lstrip().startswith(("- ", "* ")):
            flow.append(Paragraph("• " + esc(line.lstrip()[2:]), styles["li"]))
        elif re.match(r"^\d+\.\s", line.strip()):
            flow.append(Paragraph(esc(line.strip()), styles["li"]))
        elif line.strip() == "---":
            flow.append(Spacer(1, 6))
        else:
            flow.append(Paragraph(esc(line.strip()), styles["p"]))
        i += 1
    return flow


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    register_fonts()
    md = open(src, encoding="utf-8").read()
    doc = SimpleDocTemplate(dst, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title=src, author="T001")
    doc.build(parse(md))
    print(f"Đã ghi {dst}")


if __name__ == "__main__":
    main()
