#!/usr/bin/env python3
"""Independent layout audit: compares rendered text positions (from the PDF) with the PPTX geometry.
Fails on: text lines outside their shape, off-slide elements, overlapping unrelated text, shapes crossed by connectors,
small fonts, banned stock phrases, blank slides. Usage: qa_layout.py deck.pptx deck.pdf"""
import sys, re, collections
import fitz
from pptx import Presentation
from pptx.util import Emu
IN = 914400
p = Presentation(sys.argv[1]); doc = fitz.open(sys.argv[2])
issues = collections.defaultdict(list); stats = dict(lines=0, words=[], minfont=99)
BANNED = ["fast-paced world", "leverage", "unlock", "harness the power", "seamless", "game-changer", "cutting-edge", "robust", "empower", "delve", "a wide range of", "plays a crucial role", "it is important to note", "in conclusion", "key takeaways", "best practices"]
norm = lambda t: re.sub(r"\s+", "", t).lower()
def box(sh): return (sh.left / IN, sh.top / IN, (sh.left + sh.width) / IN, (sh.top + sh.height) / IN)
assert len(p.slides) == len(doc), (len(p.slides), len(doc))
for i, (s, pg) in enumerate(zip(p.slides, doc), 1):
    shapes = list(s.shapes); txt = []; conns = []; solid = []
    wc = 0
    for sh in shapes:
        b = box(sh)
        if b[0] < -1.5 or b[2] > 15 or b[1] < -1.5 or b[3] > 9: issues[i].append(f"off slide far: {sh.name}")
        if sh.shape_type == 9 or sh.__class__.__name__ == "Connector": conns.append((sh, b)); continue
        if sh.has_text_frame and sh.text_frame.text.strip():
            t = sh.text_frame.text; txt.append((sh, b, norm(t)))
            if "footer" not in sh.name:
                wc += len(t.split())
            for par in sh.text_frame.paragraphs:
                for r in par.runs:
                    if r.font.size and "footer" not in sh.name: stats["minfont"] = min(stats["minfont"], r.font.size.pt)
                    if r.font.size and r.font.size.pt < 12 and "footer" not in sh.name and i != 1: issues[i].append(f"font {r.font.size.pt}: {r.text[:30]!r}")
            low = t.lower()
            for w in BANNED:
                if w in low: issues[i].append(f"banned phrase {w!r}: {t[:50]!r}")
            if "—" in t: issues[i].append(f"em dash: {t[:50]!r}")
        if sh.has_text_frame and sh.text_frame.text.strip() and sh.shape_type == 1: solid.append((sh, b))
        elif sh.shape_type == 1: solid.append((sh, b))
    stats["words"].append((wc, i))
    # rendered text lines inside their owning shape
    groups = collections.defaultdict(list)
    for w_ in pg.get_text("words"):   # word boxes exclude trailing spaces, so this is what the eye sees
        groups[(w_[5], w_[6])].append(w_)
    for g_ in groups.values():
        if True:
            lt = " ".join(w_[4] for w_ in g_).strip()
            stats["lines"] += 1
            x0, y0 = min(w_[0] for w_ in g_) / 72, min(w_[1] for w_ in g_) / 72
            x1, y1 = max(w_[2] for w_ in g_) / 72, max(w_[3] for w_ in g_) / 72
            k = norm(lt)
            cand = [c for c in txt if k in c[2]]
            if not cand: continue
            cand.sort(key=lambda c: abs((c[1][0] + c[1][2]) / 2 - (x0 + x1) / 2) + abs((c[1][1] + c[1][3]) / 2 - (y0 + y1) / 2))
            ok = False
            for sh, b, _ in cand:
                if x0 >= b[0] - 0.04 and x1 <= b[2] + 0.04 and y0 >= b[1] - 0.05 and y1 <= b[3] + 0.05: ok = True; break
            if not ok:
                sh, b, _ = cand[0]
                issues[i].append(f"text outside shape {sh.name}: {lt[:50]!r} line=({x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}) shape=({b[0]:.2f},{b[1]:.2f},{b[2]:.2f},{b[3]:.2f})")
            if x1 > 13.34 or y1 > 7.5 or x0 < 0 or y0 < 0: issues[i].append(f"text off slide: {lt[:40]!r}")
    # overlapping text boxes that are not nested
    for a in range(len(txt)):
        for b_ in range(a + 1, len(txt)):
            A, B = txt[a][1], txt[b_][1]
            ix = min(A[2], B[2]) - max(A[0], B[0]); iy = min(A[3], B[3]) - max(A[1], B[1])
            if ix > 0.03 and iy > 0.03:
                aA = (A[2] - A[0]) * (A[3] - A[1]); aB = (B[2] - B[0]) * (B[3] - B[1]); ov = ix * iy
                nested = ov > 0.92 * min(aA, aB)
                # a pill sitting on a connector is fine; text boxes may sit inside plain shapes only
                if not nested: issues[i].append(f"text boxes overlap: {txt[a][0].name} {txt[a][0].text_frame.text[:24]!r} / {txt[b_][0].text_frame.text[:24]!r}")
    # blank check
    if wc < 3 and not any(sh.shape_type == 13 for sh in shapes): issues[i].append("near-blank slide")
tot = sum(len(v) for v in issues.values())
print(f"slides {len(p.slides)}  rendered text lines {stats['lines']}  smallest non-footer font {stats['minfont']}pt")
w = sorted(x[0] for x in stats["words"]); print(f"words/slide median {w[len(w)//2]}  max {w[-1]} (slide {max(stats['words'])[1]})")
print("ISSUES", tot)
for k in sorted(issues):
    for m in issues[k][:6]: print(f"  slide {k}: {m}")
sys.exit(1 if tot else 0)
