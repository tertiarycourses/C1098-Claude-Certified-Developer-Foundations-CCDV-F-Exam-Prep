#!/usr/bin/env python3
"""Render every labs/lab-*/README.md (and labs/README.md) to a README.pdf beside it.

Usage:  python3 build/labs_pdf.py            # all guides
        python3 build/labs_pdf.py lab-03     # one guide

Markdown subset: # title, ## section, paragraphs, - bullets, 1. numbered steps,
fenced ``` code blocks, | tables |, **bold** and `code` inline. Each block
renders as its own flowable, so code never collapses into the step heading.
"""
import re, sys, json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle, KeepTogether, ListFlowable, ListItem)

SRC = Path(__file__).resolve().parent
LABS = SRC.parent / "labs"

INK = colors.HexColor("#1F2328"); ACCENT = colors.HexColor("#C2410C"); MUTED = colors.HexColor("#6B7280")
CODE_BG = colors.HexColor("#F3F4F6"); RULE = colors.HexColor("#D1D5DB")
S = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=INK, spaceAfter=4),
    "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13.5, leading=17, textColor=ACCENT, spaceBefore=12, spaceAfter=5, keepWithNext=1),
    "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK, spaceAfter=6),
    "step": ParagraphStyle("step", fontName="Helvetica-Bold", fontSize=10.5, leading=15, textColor=INK, spaceBefore=6, spaceAfter=3, keepWithNext=1),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.8, leading=11.5, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9.2, leading=12, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Helvetica-Bold", fontSize=9.2, leading=12, textColor=INK),
}


def inline(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    codes = []
    def stash(m):
        codes.append(m.group(1).replace("*", "&#42;")); return f"\x00{len(codes)-1}\x00"
    text = re.sub(r"`([^`]+)`", stash, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![*\w])\*([^*\n]+?)\*(?![*\w])", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: f"<font face='Courier' size='9.2' color='#9A3412'>{codes[int(m.group(1))]}</font>", text)
    return text


def parse(md):
    lines = md.splitlines(); i = 0; out = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            out.append(("code", "\n".join(buf))); i += 1; continue
        if ln.startswith("# "):
            out.append(("title", ln[2:].strip()))
        elif ln.startswith("## "):
            out.append(("h2", ln[3:].strip()))
        elif ln.startswith("### "):
            out.append(("h3", ln[4:].strip()))
        elif ln.startswith("> "):
            out.append(("meta", ln[2:].strip()))
        elif re.match(r"^\d+\.\s", ln):
            out.append(("step", (re.match(r"^(\d+)\.", ln).group(1), re.sub(r"^\d+\.\s", "", ln).strip())))
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip()); i += 1
            out.append(("bullets", items)); continue
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(("table", rows)); continue
        elif ln.strip():
            buf = [ln.strip()]
            while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(r"^(#|- |\d+\.\s|```|\||> )", lines[i + 1]):
                i += 1; buf.append(lines[i].strip())
            out.append(("p", " ".join(buf)))
        i += 1
    return out


def flow(blocks):
    story = []
    for kind, val in blocks:
        if kind == "title":
            story.append(Paragraph(inline(val), S["title"]))
        elif kind == "meta":
            story.append(Paragraph(inline(val), S["meta"]))
        elif kind == "h2":
            story.append(Paragraph(inline(val), S["h2"]))
        elif kind == "p":
            story.append(Paragraph(inline(val), S["body"]))
        elif kind == "h3":
            story.append(Paragraph(inline(val), S["h3"]))
        elif kind == "step":
            story.append(Paragraph(f"{val[0]}.&nbsp;&nbsp;{inline(val[1])}", S["step"]))
        elif kind == "code":
            import textwrap
            wrapped = "\n".join("\n    ".join(textwrap.wrap(l, 92, break_long_words=False, break_on_hyphens=False)) or "" for l in val.splitlines())
            box = Table([[Preformatted(wrapped, S["code"])]], colWidths=[A4[0] - 40 * mm])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CODE_BG), ("BOX", (0, 0), (-1, -1), 0.4, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            story += [box, Spacer(1, 7)]
        elif kind == "bullets":
            story.append(ListFlowable([ListItem(Paragraph(inline(v), S["bullet"]), leftIndent=12) for v in val], bulletType="bullet", start="•", leftIndent=14, bulletFontSize=9, spaceAfter=6))
        elif kind == "table":
            data = [[Paragraph(inline(c), S["cellh" if r == 0 else "cell"]) for c in row] for r, row in enumerate(val)]
            ncol = max(len(r) for r in data)
            total = A4[0] - 40 * mm
            weights = [max(18, min(60, max(len(r[c]) for r in val if c < len(r)))) for c in range(ncol)]
            widths = [total * w / sum(weights) for w in weights]
            t = Table(data, colWidths=widths, repeatRows=1)
            t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT), ("LINEBELOW", (0, 1), (-1, -1), 0.3, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            story += [t, Spacer(1, 8)]
    return story


def build(src, dest, title_meta):
    def deco(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 8.5); canvas.setFillColor(ACCENT)
        canvas.drawString(20 * mm, A4[1] - 12 * mm, "NON-WSQ COURSEWARE  |  Lab Guide")
        canvas.setFont("Helvetica", 8.5); canvas.setFillColor(MUTED)
        canvas.drawRightString(A4[0] - 20 * mm, A4[1] - 12 * mm, "Claude Certified Developer – Foundations  ·  C1098")
        canvas.setStrokeColor(RULE); canvas.line(20 * mm, A4[1] - 14.5 * mm, A4[0] - 20 * mm, A4[1] - 14.5 * mm)
        canvas.drawString(20 * mm, 10 * mm, "© 2026 Tertiary Infotech Academy · UEN 201200696W")
        canvas.drawRightString(A4[0] - 20 * mm, 10 * mm, f"{title_meta}  ·  Page {doc.page}")
        canvas.restoreState()
    doc = BaseDocTemplate(str(dest), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=22 * mm, bottomMargin=18 * mm, title=title_meta, author="Tertiary Infotech Academy")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=deco)])
    doc.build(flow(parse(src.read_text())))


if __name__ == "__main__":
    only = sys.argv[1:]
    srcs = sorted(LABS.glob("domain-*/lab-*/README.md")) + [LABS / "README.md"]
    for src in srcs:
        if not src.exists() or (only and not any(o in str(src.parent.relative_to(LABS)) for o in only)):
            continue
        dest = src.with_suffix(".pdf")
        title = re.search(r"^# (.+)$", src.read_text(), flags=re.M).group(1)
        build(src, dest, title.split(":")[0].split(" · ")[0])
        print("rendered", dest.relative_to(LABS.parent))
