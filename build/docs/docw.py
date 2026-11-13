"""DOCX writer for the C1098 Lesson Plan and Learner Guide: house cover (non-WSQ, Course Code line),
Document Version Control Record, page-numbered Table of Contents (two-pass, then a live Word TOC field),
Arial body, "Page X of Y" footer, and an optional Markdown mirror. Adapted from the CCAR-F docout.py."""
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import prodoc as PD  # noqa: E402  (non-WSQ variant: "Course Code", no TGS line)
import course as CO  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

LOGO = str(HERE / "tertiary-infotech-logo.png")
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
MONO = "Courier New"


def to_pdf(docx):
    docx = Path(docx); pdf = docx.with_suffix(".pdf"); pdf.unlink(missing_ok=True)
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", str(docx.parent), str(docx)], capture_output=True, timeout=300)
    if not pdf.exists(): raise SystemExit(f"LibreOffice produced no PDF for {docx}")
    return pdf


def page_lines(pdf):
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
    return [[re.sub(r"\s+", " ", l).strip() for l in pg.splitlines() if l.strip()] for pg in out if pg.strip()]


def norm(t): return re.sub(r"\s+", " ", t).strip()


def _widths(t, widths):
    t.autofit = False; tblPr = t._tbl.tblPr
    for tag in ("w:tblLayout", "w:tblW"):
        for el in tblPr.findall(qn(tag)): tblPr.remove(el)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths) * 1440))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
    for i, gc in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))):
        if i < len(widths): gc.set(qn("w:w"), str(int(widths[i] * 1440)))
    for row in t.rows:
        for i, w in enumerate(widths):
            if i < len(row.cells): row.cells[i].width = Inches(w)


def _repeat_header(row):
    el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); row._tr.get_or_add_trPr().append(el)


class W:
    def __init__(self, kind, version, versions, md=False):
        self.d = Document(); sec = self.d.sections[0]
        sec.left_margin = sec.right_margin = Inches(1.0); sec.top_margin = sec.bottom_margin = Inches(0.9)
        st = self.d.styles["Normal"]; st.font.name = "Arial"; st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial"); st.font.size = Pt(11)
        st.paragraph_format.space_after = Pt(4)
        PD.style_headings(self.d)
        for name in ("Heading 1", "Heading 2", "Heading 3"):
            pf = self.d.styles[name].paragraph_format; pf.space_before = Pt(14 if name == "Heading 1" else 10); pf.space_after = Pt(6); pf.keep_with_next = True
        self.heads = []; self.break_next = False; self.kind = kind
        PD.add_cover_page(self.d, kind, CO.TITLE, version, org_logo=LOGO, course_logo=None, course_code=CO.CODE)
        PD.add_version_control(self.d, versions); _widths(self.d.tables[-1], (0.9, 1.2, 3.3, 1.1))
        h_ = self.d.add_paragraph(); r_ = h_.add_run("TABLE OF CONTENTS"); r_.bold, r_.font.size, r_.font.color.rgb = True, Pt(12), PD.DARK
        h_.paragraph_format.space_after = Pt(6)
        self.toc_anchor = self.d.add_paragraph(); self.break_next = True
        PD.add_page_numbers(self.d)
        self.md = [] if md else None
        if md: self.md += [f"# {CO.TITLE}: {kind}", "", f"**Course code:** {CO.CODE}  ", f"**Version:** {version}, {CO.DATE}", ""]

    # ------------------------------------------------------------ text
    def _runs(self, para, text, size=None, bold=False):
        for chunk in re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", text):
            if not chunk: continue
            if chunk.startswith("`"):
                r = para.add_run(chunk[1:-1]); r.font.name = MONO; r.font.size = Pt((size or 11) - 1)
            elif chunk.startswith("**"):
                r = para.add_run(chunk[2:-2]); r.bold = True
                if size: r.font.size = Pt(size)
            else:
                r = para.add_run(chunk); r.bold = bold or None
                if size: r.font.size = Pt(size)

    def h(self, t, lvl=1, page_break=False):
        if page_break: self.break_next = True
        hp = self.d.add_heading(t, lvl)
        if self.break_next:
            hp.paragraph_format.page_break_before = True; self.break_next = False
        self.heads.append((lvl, t))
        if self.md is not None: self.md += ["", "#" * (lvl + 1) + " " + t, ""]

    def p(self, t, after=6, italic=False):
        para = self.d.add_paragraph(); self._runs(para, t); para.paragraph_format.space_after = Pt(after)
        if italic:
            for r in para.runs: r.italic = True
        if self.md is not None: self.md += [t, ""]

    def bullets(self, items):
        for it in items:
            para = self.d.add_paragraph(style="List Bullet"); self._runs(para, it); para.paragraph_format.space_after = Pt(3)
        if self.md is not None: self.md += [f"- {x}" for x in items] + [""]

    def numbered(self, items):
        for i, it in enumerate(items, 1):
            para = self.d.add_paragraph(); pf = para.paragraph_format
            pf.left_indent = Inches(0.3); pf.first_line_indent = Inches(-0.3); pf.space_after = Pt(3)
            para.add_run(f"{i}.\t"); self._runs(para, it); pf.tab_stops.add_tab_stop(Inches(0.3))
        if self.md is not None: self.md += [f"{i}. {x}" for i, x in enumerate(items, 1)] + [""]

    def code(self, text):
        t = self.d.add_table(rows=1, cols=1); t.style = "Table Grid"; c = t.rows[0].cells[0]; PD._shade_cell(c, "F3EFE6"); c.text = ""
        for i, l in enumerate(text.split("\n")):
            para = c.paragraphs[0] if i == 0 else c.add_paragraph(); para.paragraph_format.space_after = Pt(0)
            r = para.add_run(l); r.font.name = MONO; r.font.size = Pt(9)
        _widths(t, (6.5,)); self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        if self.md is not None: self.md += ["```", text, "```", ""]

    def table(self, header, rows, widths, size=9.5):
        t = self.d.add_table(rows=0, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        hr = t.add_row(); _repeat_header(hr)
        for i, x in enumerate(header):
            c = hr.cells[i]; c.text = ""; r = c.paragraphs[0].add_run(x); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(255, 255, 255)
            PD._shade_cell(c, "1F6FEB")
        for row in rows:
            r_ = t.add_row(); r_._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for i, v in enumerate(row):
                cell = r_.cells[i]; cell.text = ""
                for j, line in enumerate(str(v).split("\n")):
                    para = cell.paragraphs[0] if j == 0 else cell.add_paragraph(); para.paragraph_format.space_after = Pt(1); self._runs(para, line, size=size)
        _widths(t, widths); self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        if self.md is not None:
            esc = lambda s: str(s).replace("|", "\\|").replace("\n", "<br>")
            self.md += ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows] + [""]

    def box(self, text, fill="E6F1EE"):
        t = self.d.add_table(rows=1, cols=1); t.style = "Table Grid"; c = t.rows[0].cells[0]; PD._shade_cell(c, fill); c.text = ""
        para = c.paragraphs[0]; para.paragraph_format.space_after = Pt(1); self._runs(para, text, size=10.5)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit")); _widths(t, (6.5,)); self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        if self.md is not None: self.md += ["> " + text, ""]

    def image(self, path, alt, width=6.5):
        para = self.d.add_paragraph(); para.alignment = 1; para.add_run().add_picture(str(path), width=Inches(width))
        para.paragraph_format.space_after = Pt(6)
        if self.md is not None: self.md += [f"*Diagram: {alt}*", ""]

    # ------------------------------------------------------------ TOC + save
    def _toc_line(self, level, text, page):
        p = OxmlElement("w:p"); self.toc_anchor._p.addprevious(p)
        from docx.text.paragraph import Paragraph
        para = Paragraph(p, self.toc_anchor._parent); pf = para.paragraph_format
        pf.left_indent = Inches(0.0 if level == 1 else 0.3); pf.space_after = Pt(3 if level == 1 else 1)
        pf.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = para.add_run(f"{text}\t{page}"); r.font.size = Pt(10.5 if level == 1 else 10); r.bold = level == 1
        return para

    def finish(self, out):
        """Two-pass TOC: fill page numbers from the render, wrap them in a live TOC field, re-render, check."""
        out = Path(out); entries = [(l, t) for l, t in self.heads if l <= 2]
        pf_ = self.toc_anchor.paragraph_format; pf_.space_after = Pt(0); pf_.space_before = Pt(0); pf_.line_spacing = Pt(1)
        lines = [self._toc_line(l, t, "00") for l, t in entries]
        PD.enable_update_fields(self.d); self.d.save(str(out))

        def locate(pdf):
            pages = page_lines(pdf); toc = next(i for i, p in enumerate(pages) if "TABLE OF CONTENTS" in p)
            while toc + 1 < len(pages) and pages[toc + 1] and re.search(r"\.{3,}\s*\d+$|\s\d+$", pages[toc + 1][0]) and not any(l.startswith(norm(entries[0][1])) and not re.search(r"\d+$", l) for l in pages[toc + 1]):
                toc += 1
            cur, nums = toc + 1, []
            for _, t in entries:
                k = norm(t)[:60]
                hit = next((i for i in range(cur, len(pages)) if any(l.startswith(k) for l in pages[i])), None)
                if hit is None: raise SystemExit(f"TOC: heading not found in render: {t!r}")
                nums.append(hit + 1); cur = hit
            return nums, len(pages)

        pdf = to_pdf(out); nums, _ = locate(pdf)
        for _ in range(4):
            for para, n in zip(lines, nums): para.runs[0].text = para.runs[0].text.rsplit("\t", 1)[0] + f"\t{n}"
            self.d.save(str(out)); pdf = to_pdf(out); new, total = locate(pdf)
            if new == nums: break
            nums = new
        else: raise SystemExit("TOC did not settle")

        def fld(kind):
            r = OxmlElement("w:r"); c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), kind); r.append(c); return r
        ins = OxmlElement("w:r"); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = ' TOC \\o "1-2" \\h \\z \\u '; ins.append(it)
        first = lines[0]._p; pos = list(first).index(first.find(qn("w:r")))
        for j, el in enumerate((fld("begin"), ins, fld("separate"))): first.insert(pos + j, el)
        lines[-1]._p.append(fld("end"))
        self.d.save(str(out)); pdf = to_pdf(out); after, total = locate(pdf)
        if after != nums: raise SystemExit(f"TOC moved after wrapping the field: {nums[:5]} vs {after[:5]}")
        if re.search(r"\.{3,}\s*00\b", " ".join(" ".join(p) for p in page_lines(pdf)[:6])): raise SystemExit("placeholder page numbers left")
        import fitz
        _d = fitz.open(pdf); blank = [i + 1 for i, pg in enumerate(page_lines(pdf)) if len(pg) <= 2 and not _d[i].get_images()]
        if blank: raise SystemExit(f"blank pages: {blank}")
        if self.md is not None: out.with_suffix(".md").write_text("\n".join(self.md).rstrip() + "\n")
        return pdf, total
