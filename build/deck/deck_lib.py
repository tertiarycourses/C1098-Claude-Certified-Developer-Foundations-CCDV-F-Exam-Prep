"""Component library for the CCAR-F deck. Every text placement is measured with PowerPoint's own
Calibri/Cambria/Consolas metrics; text that cannot fit at its minimum size is logged as a hard failure."""
import re, copy
from functools import lru_cache
from PIL import ImageFont
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

def C(h): return RGBColor.from_string(h)
CREAM, INK, ORANGE, TEAL, GREY, WHITE = C("FAF9F5"), C("21201C"), C("C9603A"), C("2F6F6D"), C("5F5C56"), C("FFFFFF")
RUST, GOLD, RED, DARK, LINE, VIOLET = C("A84F2E"), C("A06A12"), C("A93F32"), C("21201C"), C("D9D4C8"), C("5B4BB8")
PEACH, MINT, ROSE, SAND, LILAC = C("FBEDE6"), C("E3F1F0"), C("F8E6E3"), C("F6EEDD"), C("ECE9F8")
CODEG, CODEY, CODEO = C("9AD6C8"), C("F2D398"), C("F0A58A")
DOM = {0: ORANGE, 1: ORANGE, 2: TEAL, 3: RUST, 4: GOLD, 5: RED}
SW, SH = 13.333, 7.5
L, R, BT, BB = 0.55, 12.8, 1.82, 6.88   # body area
FD = '/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/'
FONTS = {("Calibri", 0): "Calibri.ttf", ("Calibri", 1): "Calibrib.ttf", ("Consolas", 0): "Consola.ttf", ("Consolas", 1): "Consolab.ttf",
         ("Cambria", 1): "Cambriab.ttf", ("Cambria", 0): "Cambriab.ttf"}
LH = {"Calibri": 1.22, "Cambria": 1.18, "Consolas": 1.17}
PROBLEMS = []
CUR = {"n": 0}

@lru_cache(maxsize=None)
def _font(name, bold):
    return ImageFont.truetype(FD + FONTS[(name, int(bool(bold)))], 200)

def twidth(s, size, font="Calibri", bold=False):
    # LibreOffice's mono fallback is wider than Consolas, so mono is sized for the wider of the two
    k = 1.0 if font != "Consolas" else 1.09
    return _font(font, bold).getlength(s) / 200 * size / 72 * 1.025 * k

TOK = re.compile(r'(\*\*.+?\*\*|`.+?`)')
def parse_runs(par, font, bold):
    out = []
    for t in TOK.split(par):
        if not t: continue
        if t.startswith("**"): out.append((t[2:-2], font, True))
        elif t.startswith("`"): out.append((t[1:-1], "Consolas", bold))
        else: out.append((t, font, bold))
    return out

def wrap_lines(par, size, width, font, bold):
    """Greedy wrap over mixed runs; returns line count (a word wider than the box returns a large count)."""
    words = []
    for txt, f, b in parse_runs(par, font, bold):
        for w in re.findall(r'\S+\s*', txt) or [txt]:
            words.append((w, f, b))
    lines, cur = 1, 0.0
    for w, f, b in words:
        ww = twidth(w.rstrip(), size, f, b); full = twidth(w, size, f, b)
        if ww > width: return 99
        if cur + ww > width and cur > 0:
            lines += 1; cur = 0.0
        cur += full
    return lines

def text_h(text, size, width, font="Calibri", bold=False, space=0):
    pars = text.split("\n")
    n = sum(wrap_lines(p, size, width, font, bold) if p.strip() else 1 for p in pars)
    return n * size * LH[font] / 72 + (len(pars) - 1) * space / 72

def fit(text, size, width, height, font="Calibri", bold=False, min_size=None, space=0):
    min_size = min_size or size
    s = size
    while s >= min_size:
        if text_h(text, s, width, font, bold, space) <= height: return s, True
        s -= 0.5
    return min_size, False

def _fill(tf, text, size, color, font, bold, align, space, italic=False):
    tf.word_wrap = True
    pars = text.split("\n")
    for i, par in enumerate(pars):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if i and space: p.space_before = Pt(space)
        for txt, f, b in parse_runs(par, font, bold):
            r = p.add_run(); r.text = txt
            r.font.size = Pt(size); r.font.name = f; r.font.bold = b; r.font.color.rgb = color; r.font.italic = italic

def tb(s, x, y, w, h, text, size=16, color=INK, font="Calibri", bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, min_size=None, space=0, italic=False, name=None):
    sz, ok = fit(text, size, w, h, font, bold, min_size, space)
    if not ok: PROBLEMS.append(f"slide {CUR['n']}: text box does not fit ({w:.2f}x{h:.2f} at {sz}): {text[:70]!r}")
    t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: t.name = name
    tf = t.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    _fill(tf, text, sz, color, font, bold, align, space, italic)
    return t

def rect(s, x, y, w, h, fill=WHITE, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0, adj=None, name=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if adj is not None:
        try: sh.adjustments[0] = adj
        except Exception: pass
    if fill is None: sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
    if name: sh.name = name
    return sh

def box(s, x, y, w, h, text, fill=WHITE, color=INK, size=16, line=None, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.1, inset=0.1, min_size=None, font="Calibri", lw=1.0, space=0):
    """A filled shape holding its own text (so the text moves with the shape in PowerPoint)."""
    sh = rect(s, x, y, w, h, fill, line, shape, lw, adj)
    iw, ih = w - 2 * inset, h - 2 * min(inset, 0.06)
    sz, ok = fit(text, size, iw, ih, font, bold, min_size, space)
    if not ok: PROBLEMS.append(f"slide {CUR['n']}: shape text does not fit ({w:.2f}x{h:.2f} at {sz}): {text[:70]!r}")
    tf = sh.text_frame; tf.margin_left = tf.margin_right = Inches(inset); tf.margin_top = tf.margin_bottom = Inches(min(inset, 0.06))
    tf.vertical_anchor = anchor
    _fill(tf, text, sz, color, font, bold, align, space)
    return sh

def seg(s, x1, y1, x2, y2, color=GREY, head=False, w=2.0):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(w)
    if head:
        ln = c.line._get_or_add_ln()
        t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c

def arrow(s, x1, y1, x2, y2, color=GREY, w=2.25):
    return seg(s, x1, y1, x2, y2, color, True, w)

# ---------------------------------------------------------------- flow diagrams
KIND = {"start": (ORANGE, WHITE, None), "proc": (WHITE, INK, LINE), "dec": (SAND, INK, GOLD), "ok": (TEAL, WHITE, None),
        "bad": (RED, WHITE, None), "human": (GOLD, WHITE, None), "note": (LILAC, INK, VIOLET), "dark": (DARK, WHITE, None)}
EDGE_COL = [TEAL, ORANGE, VIOLET, RUST, GOLD, RED, GREY]

def _rects_hit(a, b, pad=0.0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])
def _seg_rect(sg, r):
    x1, y1, x2, y2 = sg
    return _rects_hit((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), r)

class Flow:
    def __init__(self, s, cols=4, rows=3, area=None, nw=None, nh=None):
        self.s = s; self.cols, self.rows = cols, rows
        a = area or (L, BT + 0.02, R, BB - 0.04)
        self.a = a
        tw, th = a[2] - a[0], a[3] - a[1]
        self.nw = nw or {3: 3.2, 4: 2.3, 5: 1.85, 6: 1.6, 2: 4.2}[cols]
        self.nh = nh or {1: 1.5, 2: 1.32, 3: 1.14, 4: 0.9}[rows]
        self.gx = (tw - cols * self.nw) / max(1, cols - 1)
        self.gy = (th - rows * self.nh) / max(1, rows - 1) if rows > 1 else 0
        self.nodes = {}; self.segs = []; self.pills = []; self.pill_shapes = []

    def node(self, key, kind, text, col, row, colspan=1, size=15.5):
        fill, fg, ln = KIND[kind]
        x = self.a[0] + col * (self.nw + self.gx); y = self.a[1] + row * (self.nh + self.gy)
        if self.rows == 1: y = self.a[1] + (self.a[3] - self.a[1] - self.nh) / 2
        w = self.nw * colspan + self.gx * (colspan - 1); h = self.nh
        if kind == "dec":
            rect(self.s, x, y, w, h, fill, ln, MSO_SHAPE.HEXAGON, 1.75, 0.16, name=f"decision {key}")
            g = grow(text, size, w - 0.52, h - 0.1, bold=True, maxgrow=2.5, fill=0.9) or size
            tb(self.s, x + 0.26, y + 0.05, w - 0.52, h - 0.1, text, g, fg, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, min_size=13)
        else:
            b_ = kind in ("start", "ok", "bad", "human", "dark")
            g = grow(text, size, w - 0.2, h - 0.12, bold=b_, maxgrow=3.5, fill=0.92) or size
            box(self.s, x, y, w, h, text, fill, fg, g, ln, bold=b_, adj=0.1, inset=0.1, min_size=13.5, lw=1.25)
        self.nodes[key] = (x, y, x + w, y + h)

    def _others(self, a, b):
        return [r for k, r in self.nodes.items() if k not in (a, b)]

    def _cands(self, A, B):
        ax1, ay1, ax2, ay2 = A; bx1, by1, bx2, by2 = B
        acx, acy, bcx, bcy = (ax1 + ax2) / 2, (ay1 + ay2) / 2, (bx1 + bx2) / 2, (by1 + by2) / 2
        c = []; self._pen = {}
        if abs(acy - bcy) < 0.01:
            if bx1 >= ax2: c.append([(ax2, acy), (bx1, bcy)])
            if ax1 >= bx2: c.append([(ax1, acy), (bx2, bcy)])
        if abs(acx - bcx) < 0.01:
            if by1 >= ay2: c.append([(acx, ay2), (bcx, by1)])
            if ay1 >= by2: c.append([(acx, ay1), (bcx, by2)])
        # horizontal then vertical
        sx = ax2 if bcx > acx else ax1
        if abs(acy - bcy) > 0.01 and abs(acx - bcx) > 0.01:
            c.append([(sx, acy), (bcx, acy), (bcx, by1 if bcy > acy else by2)])
            sy = ay2 if bcy > acy else ay1
            c.append([(acx, sy), (acx, bcy), (bx1 if bcx > acx else bx2, bcy)])
        # Z through a column gap, U/Z through a row gap, at several offsets so parallel arrows do not share a line
        for f in (0.5, 0.32, 0.68, 0.2, 0.8):
            if bx1 >= ax2 + 0.05:
                gx = ax2 + (bx1 - ax2) * f if bx1 - ax2 < self.gx * 1.5 else bx1 - self.gx * (1 - f)
                c.append([(ax2, acy), (gx, acy), (gx, bcy), (bx1, bcy)]); self._pen[id(c[-1])] = abs(f - .5) * 2
            if ax1 >= bx2 + 0.05:
                gx = bx2 + (ax1 - bx2) * f if ax1 - bx2 < self.gx * 1.5 else bx2 + self.gx * f
                c.append([(ax1, acy), (gx, acy), (gx, bcy), (bx2, bcy)]); self._pen[id(c[-1])] = abs(f - .5) * 2
            if self.gy > 0:
                ys = []
                if bcy > acy: ys.append((ay2, by1, ay2 + (by1 - ay2) * f if by1 - ay2 < self.gy * 1.5 else by1 - self.gy * (1 - f)))
                elif bcy < acy: ys.append((ay1, by2, by2 + (ay1 - by2) * f if ay1 - by2 < self.gy * 1.5 else by2 + self.gy * f))
                else:
                    ys.append((ay2, by2, ay2 + self.gy * f))   # same row: below
                    ys.append((ay1, by1, ay1 - self.gy * f))   # same row: above
                for sy, ty, gy in ys:
                    if self.a[1] - 0.05 <= gy <= self.a[3] + 0.05:
                        c.append([(acx, sy), (acx, gy), (bcx, gy), (bcx, ty)]); self._pen[id(c[-1])] = abs(f - .5) * 2
        return c

    def edge(self, a, b, label="", color=None):
        A, B = self.nodes[a], self.nodes[b]
        col = color or EDGE_COL[len(self.segs) % len(EDGE_COL)]
        others = self._others(a, b)
        best, bs = None, 1e9
        for pl in self._cands(A, B):
            sgs = [(pl[i][0], pl[i][1], pl[i + 1][0], pl[i + 1][1]) for i in range(len(pl) - 1)]
            if any(_seg_rect(g, (r[0] - 0.05, r[1] - 0.05, r[2] + 0.05, r[3] + 0.05)) for g in sgs for r in others): continue
            # the route may not run back across its own endpoints
            if any(_seg_rect(g, (A[0] + .02, A[1] + .02, A[2] - .02, A[3] - .02)) or _seg_rect(g, (B[0] + .02, B[1] + .02, B[2] - .02, B[3] - .02)) for g in sgs): continue
            score = (len(pl) - 2) * 0.6 + sum(abs(g[0] - g[2]) + abs(g[1] - g[3]) for g in sgs) * 0.05 + self._pen.get(id(pl), 0)
            for g in sgs:
                for h, _, ha, hb in self.segs:
                    gv, hv = abs(g[0] - g[2]) < 1e-3, abs(h[0] - h[2]) < 1e-3
                    if gv == hv:   # parallel: shared line is the worst outcome
                        same = abs(g[0] - h[0]) < 0.06 if gv else abs(g[1] - h[1]) < 0.06
                        if same:
                            lo = max(min(g[1], g[3]), min(h[1], h[3])) if gv else max(min(g[0], g[2]), min(h[0], h[2]))
                            hi = min(max(g[1], g[3]), max(h[1], h[3])) if gv else min(max(g[0], g[2]), max(h[0], h[2]))
                            if hi - lo > 0.02: score += (1 if (hb == b or ha == a) else 20)
                    else:
                        v, o = (g, h) if gv else (h, g)
                        if min(o[0], o[2]) + 0.02 < v[0] < max(o[0], o[2]) - 0.02 and min(v[1], v[3]) + 0.02 < o[1] < max(v[1], v[3]) - 0.02:
                            score += 3
            if score < bs: best, bs = pl, score
        if best is None:
            PROBLEMS.append(f"slide {CUR['n']}: no clear route {a}->{b}"); return
        if bs >= 20: PROBLEMS.append(f"slide {CUR['n']}: arrow {a}->{b} shares a line with another arrow")
        n = len(best) - 1
        for i in range(n):
            x1, y1 = best[i]; x2, y2 = best[i + 1]
            seg(self.s, x1, y1, x2, y2, col, head=i == n - 1)
            self.segs.append(((x1, y1, x2, y2), col, a, b))
        if label:
            self._pill(label, best, col, a, b)
        for sh in self.pill_shapes:   # labels always stay on top of arrows drawn later
            el = sh._element; par = el.getparent(); par.remove(el); par.append(el)

    def _pill(self, label, pl, col, a, b):
        pw = twidth(label, 13, "Calibri", True) + 0.22; ph = 0.3
        legs = [(pl[i], pl[i + 1]) for i in range(len(pl) - 1)]
        ln = lambda q: abs(q[0][0] - q[1][0]) + abs(q[0][1] - q[1][1])
        sgs = [legs[-1]] + sorted(legs[:-1], key=lambda q: -ln(q))
        if len(legs) > 1 and ln(legs[-1]) < ph + 0.35:   # too short to hold a label clear of its arrowhead
            sgs = sorted(legs[:-1], key=lambda q: -ln(q)) + [legs[-1]]
        rects = list(self.nodes.values())
        for (p, q) in sgs:
            for t in (0.5, 0.35, 0.65, 0.2, 0.8):
                cx, cy = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                rr = (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2)
                if any(_rects_hit(rr, r, 0.03) for r in rects): continue
                if any(_rects_hit(rr, r, 0.03) for r in self.pills): continue
                self.pills.append(rr)
                self.pill_shapes.append(box(self.s, rr[0], rr[1], pw, ph, label, WHITE, col, 13, col, True, adj=0.5, inset=0.03, lw=1.0))
                return
        PROBLEMS.append(f"slide {CUR['n']}: label {label!r} has no free spot on {a}->{b}")

def flow_from(s, nodes, edges, cols=4, rows=3, area=None, nw=None, nh=None):
    f = Flow(s, cols, rows, area, nw, nh)
    for n in nodes:
        f.node(*n)
    for e in edges:
        f.edge(*e)
    # labels were placed after nodes; re-check pills against later segments is unnecessary because pills sit on top
    return f

# ---------------------------------------------------------------- blocks
def grow(text, size, width, height, font="Calibri", bold=False, space=0, maxgrow=8, fill=0.86):
    """Largest size (up to size+maxgrow) whose text still leaves breathing room."""
    best = None; sz = size
    while sz <= size + maxgrow:
        if text_h(text, sz, width, font, bold, space) <= height * fill: best = sz
        sz += 0.5
    return best

def card(s, x, y, w, h, head, body, col=TEAL, fill=WHITE, hsize=15, size=16, min_size=14, head_color=None, body_color=INK, maxgrow=8):
    """Square-cornered card with a stripe that stays inside the card. Body text grows to use the space."""
    rect(s, x, y, w, h, fill, LINE, MSO_SHAPE.RECTANGLE, 1.0)
    rect(s, x, y, 0.09, h, col)
    px, pw = x + 0.24, w - 0.42
    hh = 0
    if head:
        hh = text_h(head, hsize, pw, "Calibri", True) + 0.05
        tb(s, px, y + 0.1, pw, hh, head, hsize, head_color or col, bold=True)
    if body:
        bh = h - hh - 0.2
        g = grow(body, size, pw, bh, space=3, maxgrow=maxgrow)
        tb(s, px, y + 0.1 + hh, pw, bh, body, g or size, body_color, min_size=min_size, space=3, anchor=MSO_ANCHOR.MIDDLE)

def code(s, x, y, w, h, src, size=14, head=None, min_size=13):
    """Dark code panel; lines never wrap, a too-long line is a hard failure."""
    rect(s, x, y, w, h, DARK, None, MSO_SHAPE.RECTANGLE)
    top = y + 0.12
    if head:
        tb(s, x + 0.2, top, w - 0.4, 0.28, head, 13.5, CODEY, bold=True); top += 0.33
    lines = src.split("\n"); iw = w - 0.4; ih = y + h - top - 0.1
    sz = size
    while sz > min_size and (max(twidth(l, sz, "Consolas") for l in lines) > iw or len(lines) * sz * LH["Consolas"] / 72 > ih):
        sz -= 0.5
    if max(twidth(l, sz, "Consolas") for l in lines) > iw or len(lines) * sz * LH["Consolas"] / 72 > ih:
        PROBLEMS.append(f"slide {CUR['n']}: code panel overflow ({w:.1f}x{h:.1f}): {max(lines, key=len)[:70]!r}")
    t = s.shapes.add_textbox(Inches(x + 0.2), Inches(top), Inches(iw), Inches(ih))
    tf = t.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.word_wrap = False
    for i, l in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        col = CODEG if l.lstrip().startswith(("#", "//")) else WHITE
        r = p.add_run(); r.text = l or " "; r.font.name = "Consolas"; r.font.size = Pt(sz); r.font.color.rgb = col

def bignum(s, x, y, w, h, num, label, col=ORANGE, fill=WHITE, nsize=48, lsize=15):
    rect(s, x, y, w, h, fill, LINE)
    ns = nsize
    while twidth(num, ns, "Cambria", True) > w - 0.2 and ns > 20: ns -= 1
    nh = ns * 1.25 / 72
    tb(s, x + 0.1, y + 0.1, w - 0.2, nh, num, ns, col, "Cambria", True, PP_ALIGN.CENTER)
    lh = h - nh - 0.2; g = grow(label, lsize, w - 0.24, lh, maxgrow=5)
    tb(s, x + 0.12, y + 0.12 + nh, w - 0.24, lh, label, g or lsize, INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, min_size=13.5)

def compare(s, lt, lb, rt, rb, y=None, h=None, lcol=RED, rcol=TEAL, size=17, label=None):
    y = y or BT + 0.05; h = h or (BB - y)
    w = 5.55; gap = R - L - 2 * w
    rect(s, L, y, w, 0.52, lcol); tb(s, L + 0.2, y, w - 0.4, 0.52, lt, 17, WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, min_size=14.5)
    rect(s, L, y + 0.52, w, h - 0.52, ROSE if lcol == RED else WHITE, LINE)
    lg = grow(lb, size, w - 0.44, h - 0.76, space=6, maxgrow=7) or size
    rg = grow(rb, size, w - 0.44, h - 0.76, space=6, maxgrow=7) or size
    sz_ = min(lg, rg)
    tb(s, L + 0.22, y + 0.6, w - 0.44, h - 0.68, lb, sz_, INK, min_size=14.5, space=6, anchor=MSO_ANCHOR.MIDDLE)
    rx = R - w
    rect(s, rx, y, w, 0.52, rcol); tb(s, rx + 0.2, y, w - 0.4, 0.52, rt, 17, WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, min_size=14.5)
    rect(s, rx, y + 0.52, w, h - 0.52, MINT if rcol == TEAL else WHITE, LINE)
    tb(s, rx + 0.22, y + 0.6, w - 0.44, h - 0.68, rb, sz_, INK, min_size=14.5, space=6, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, L + w + 0.08, y + h / 2, rx - 0.08, y + h / 2, ORANGE, 3)
    if label:
        tb(s, L + w, y + h / 2 - 0.42, gap, 0.3, label, 13, ORANGE, bold=True, align=PP_ALIGN.CENTER)

def matrix(s, headers, rows, widths, y=None, rh=None, hh=0.5, cols=None, size=15, x0=None, first_bold=True, min_size=13.5):
    y = y or BT + 0.05; x0 = L if x0 is None else x0
    cols = cols or [DARK] * len(headers)
    rh = rh or (BB - y - hh - 0.02) / len(rows)
    best = size
    for sz in (size + 0.5 * i for i in range(1, 9)):
        if all(text_h(cell, sz, w - 0.24, "Calibri", j == 0 and first_bold) <= (rh - 0.05 - 0.12) * 0.95 for row in rows for j, (cell, w) in enumerate(zip(row, widths))): best = sz
    size = best
    x = x0
    for h, w, c in zip(headers, widths, cols):
        box(s, x, y, w - 0.04, hh, h, c, WHITE, 15, None, True, shape=MSO_SHAPE.RECTANGLE, inset=0.08, min_size=13.5)
        x += w
    for i, row in enumerate(rows):
        x = x0; yy = y + hh + 0.04 + i * rh
        for j, (cell, w) in enumerate(zip(row, widths)):
            box(s, x, yy, w - 0.04, rh - 0.05, cell, WHITE if j else SAND, INK, size, LINE, bold=(j == 0 and first_bold), shape=MSO_SHAPE.RECTANGLE,
                align=PP_ALIGN.LEFT if j else PP_ALIGN.CENTER, inset=0.1, min_size=min_size)
            x += w

def chevrons(s, steps, y=None, h=1.5, x0=None, x1=None, cols=None, size=15):
    """Numbered chips joined by real arrows."""
    x0 = L if x0 is None else x0; x1 = R if x1 is None else x1
    y = y if y is not None else BT + 0.6
    n = len(steps); gap = 0.34; w = (x1 - x0 - gap * (n - 1)) / n
    palette = cols or [ORANGE, TEAL, RUST, GOLD, RED, VIOLET, GREY]
    for i, st in enumerate(steps):
        x = x0 + i * (w + gap); c = palette[i % len(palette)]
        rect(s, x, y, w, h, WHITE, c, MSO_SHAPE.RECTANGLE, 1.5)
        box(s, x + w / 2 - 0.2, y - 0.2, 0.4, 0.4, str(i + 1), c, WHITE, 15, None, True, shape=MSO_SHAPE.OVAL, inset=0, adj=None)
        g = grow(st, size, w - 0.2, h - 0.3, maxgrow=4, fill=0.9) or size
        tb(s, x + 0.1, y + 0.24, w - 0.2, h - 0.3, st, g, INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, min_size=13.5)
        if i < n - 1:
            arrow(s, x + w + 0.02, y + h / 2, x + w + gap - 0.02, y + h / 2, GREY)

def tiles(s, items, cols=2, y=None, h=None, size=15.5, gap=0.16, x0=None, x1=None, hsize=16):
    """items: (head, body, colour). Numbered badge is inside the tile."""
    y = y or BT + 0.05; x0 = L if x0 is None else x0; x1 = R if x1 is None else x1
    rows = (len(items) + cols - 1) // cols
    h = h or (BB - y - gap * (rows - 1)) / rows
    w = (x1 - x0 - gap * (cols - 1)) / cols
    for i, it in enumerate(items):
        hd, bd, c = it
        card(s, x0 + (i % cols) * (w + gap), y + (i // cols) * (h + gap), w, h, hd, bd, c, hsize=hsize, size=size, min_size=13.5)
