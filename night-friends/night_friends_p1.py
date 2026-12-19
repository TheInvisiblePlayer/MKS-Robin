#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P1 · NIGHT FRIENDS  —  A3 landscape blueprint addendum
Afterglow / Organic Air series · paediatric nightlights · Bambu Lab H2C edition · REV B

2D concept stage only: no 3D meshes, STL files or renders are produced here.

Outputs (next to this script unless --out is given):
    P1_Night_Friends_A3.pdf   vector, A3 420 x 297 mm, fonts embedded (TrueType)
    P1_Night_Friends_A3.png   300 dpi raster of the same sheet

Requirements: Python 3.9+, numpy, matplotlib >= 3.5, shapely >= 2.0

Fonts: Georgia (titles), Segoe UI (body) and Consolas (labels) are used when
installed. Otherwise metric-compatible / close open fonts are used: Gelasio,
Selawik or Open Sans, and Inconsolata. Drop TTFs into ./fonts or point
NF_FONT_DIR at a folder. Last resort: DejaVu.

All lamp geometry below is written in real millimetres (x = across the front,
y = up from the table) and mapped to paper with a Lamp frame at 1:3.3.
Every figure on the sheet is a design target, not a tested or certified value.
"""
import argparse
import glob
import itertools
import math
import os
import re

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib import font_manager as fm                         # noqa: E402
from matplotlib.colors import to_rgba                             # noqa: E402
from matplotlib.font_manager import FontProperties                # noqa: E402
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle  # noqa: E402
from matplotlib.textpath import TextToPath                        # noqa: E402
from shapely.geometry import Point, box, LineString               # noqa: E402
from shapely.geometry import Polygon as SPoly                     # noqa: E402
from shapely.ops import polylabel, unary_union                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------------------- #
#  Fonts
# --------------------------------------------------------------------------- #
for d in (os.path.join(HERE, "fonts"), os.environ.get("NF_FONT_DIR", "")):
    if d and os.path.isdir(d):
        for f in sorted(glob.glob(os.path.join(d, "*.[ot]tf"))):
            fm.fontManager.addfont(f)


def _pick(*names):
    have = {f.name for f in fm.fontManager.ttflist}
    for n in names:
        if n in have:
            return n
    return names[-1]


SERIF = _pick("Georgia", "Gelasio", "DejaVu Serif")
SANS = _pick("Segoe UI", "Selawik", "Open Sans", "DejaVu Sans")
MONO = _pick("Consolas", "Inconsolata", "DejaVu Sans Mono")

plt.rcParams.update({
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "text.parse_math": False, "axes.unicode_minus": False,
    "lines.solid_capstyle": "round", "lines.dash_capstyle": "round",
})

# --------------------------------------------------------------------------- #
#  Palette  (brief: blueprint blue, warm-white ink, pale-cyan dims, gold glow)
# --------------------------------------------------------------------------- #
BG = "#11304A"      # sheet
FILL = "#143753"    # opaque bodies (masks the grid)
BUB = "#0F2B43"     # detail bubble field
INK = "#F2E9D8"     # linework
DIMC = "#A7C6D7"    # dimensions
GOLD = "#E7B46B"    # glow / translucent
MUTED = "#7FA4BA"   # secondary text

PT = 25.4 / 72.0    # mm per typographic point
W, H = 420.0, 297.0
SCALE = 1 / 3.3     # elevations
HIDDEN = (0, (3.2, 2.0))
CENTRE = (0, (9, 2, 1.6, 2))

fig = plt.figure(figsize=(W / 25.4, H / 25.4), dpi=100)
fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

_CLIP = [None]       # current clip patch (used inside detail bubbles)
_ttp = TextToPath()
CHECKS = []          # design-rule checks collected while drawing (printed at the end)


def _clip(a):
    if _CLIP[0] is not None:
        a.set_clip_path(_CLIP[0])
    return a


class clipping:
    def __init__(self, patch):
        self.patch = patch

    def __enter__(self):
        _CLIP[0] = self.patch

    def __exit__(self, *exc):
        _CLIP[0] = None


# --------------------------------------------------------------------------- #
#  Primitive helpers (paper mm)
# --------------------------------------------------------------------------- #
def rgba(c, a):
    return to_rgba(c, a)


def shape(P, fc=FILL, ec=INK, lw=0.8, z=5, ls="-", alpha=1.0, fa=None):
    face = "none" if fc is None else (rgba(fc, fa) if fa is not None else fc)
    p = Polygon(np.asarray(P), closed=True, facecolor=face,
                edgecolor=rgba(ec, alpha) if ec else "none", lw=lw, ls=ls,
                zorder=z, joinstyle="round")
    ax.add_patch(p)
    return _clip(p)


def line(P, c=INK, lw=0.6, ls="-", alpha=1.0, z=7):
    P = np.asarray(P, float)
    (l,) = ax.plot(P[:, 0], P[:, 1], color=c, lw=lw, ls=ls, alpha=alpha, zorder=z,
                   solid_capstyle="round", dash_capstyle="round", solid_joinstyle="round")
    return _clip(l)


def circle(cx, cy, r, fc="none", ec=INK, lw=0.6, z=6, ls="-", alpha=1.0, fa=None):
    face = "none" if fc == "none" else (rgba(fc, fa) if fa is not None else fc)
    c = Circle((cx, cy), r, facecolor=face, edgecolor=rgba(ec, alpha) if ec else "none",
               lw=lw, ls=ls, zorder=z)
    ax.add_patch(c)
    return _clip(c)


def glow(cx, cy, r, spread=2.7, steps=16, a=0.02, z=1, rx_scale=1.0):
    """Soft vector halo: stacked low-alpha discs (stays vector in the PDF)."""
    for i in range(steps):
        rr = r * spread - (r * spread - r * 0.55) * i / (steps - 1)
        e = Ellipse((cx, cy), 2 * rr * rx_scale, 2 * rr, facecolor=rgba(GOLD, a),
                    edgecolor="none", zorder=z)
        ax.add_patch(e)
        _clip(e)


def T(x, y, s, family=None, size=6.0, color=INK, ha="left", va="baseline",
      track=0.0, z=9, **kw):
    """Text in paper mm. track = extra letter spacing in mm (tracked caps)."""
    family = family or SANS
    if track:
        ref = text_w("|", family, size)
        xs = [text_w(s[:i] + "|", family, size) - ref + i * track for i in range(len(s))]
        total = text_w(s + "|", family, size) - ref + (len(s) - 1) * track
        x0 = x - {"left": 0.0, "center": total / 2, "right": total}[ha]
        for ch, xi in zip(s, xs):
            if ch != " ":
                ax.text(x0 + xi, y, ch, fontfamily=family, fontsize=size, color=color,
                        ha="left", va=va, zorder=z, **kw)
        return None
    t = ax.text(x, y, s, fontfamily=family, fontsize=size, color=color,
                ha=ha, va=va, zorder=z, **kw)
    return _clip(t)


_WCACHE = {}


def text_w(s, family, size):
    key = (s, family, size)
    if key in _WCACHE:
        return _WCACHE[key]
    w, _, _ = _ttp.get_text_width_height_descent(s, FontProperties(family=family, size=size),
                                                 ismath=False)
    _WCACHE[key] = w * PT
    return w * PT


def wrap(s, family, size, width):
    # keep a number with its unit on one line ("40 °C", "1.5 W", "18 mm")
    s = re.sub(r"(\d) (°C|W|K|mm|%)(?=[\s,.;:)]|$)", "\\1\u00a0\\2", s)
    out, cur = [], ""
    for word in s.split(" "):
        t = (cur + " " + word).strip()
        if not cur or text_w(t, family, size) <= width:
            cur = t
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(x, y, s, width, family=None, size=5.8, lh=1.42, color=INK, **kw):
    family = family or SANS
    lines = wrap(s, family, size, width)
    for i, l in enumerate(lines):
        T(x, y - i * size * PT * lh, l, family, size, color, **kw)
    return y - len(lines) * size * PT * lh


def arrowhead(x, y, ang, size=1.25, c=DIMC, z=8):
    tip = np.array([x, y])
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]]) * size * 0.30
    back = tip - d * size
    p = Polygon([tip, back + n, back - n], closed=True, fc=c, ec="none", zorder=z)
    ax.add_patch(p)
    _clip(p)


def dim_h(x1, x2, y, label, ext=(), size=5.0, c=DIMC, above=True, z=8):
    """Horizontal dimension; ext = [(x, y_feature), ...] extension lines."""
    for ex, ey in ext:
        sgn = 1 if y > ey else -1
        line([[ex, ey + 0.9 * sgn], [ex, y + 1.0 * sgn]], c=c, lw=0.3, alpha=0.8, z=z)
    line([[x1, y], [x2, y]], c=c, lw=0.38, z=z)
    arrowhead(x1, y, math.pi, c=c)
    arrowhead(x2, y, 0.0, c=c)
    T((x1 + x2) / 2, y + (0.8 if above else -0.8), label, MONO, size, c, ha="center",
      va="bottom" if above else "top", z=z)


def dim_v(x, y1, y2, label, ext=(), size=5.0, c=DIMC, z=8):
    for ex, ey in ext:
        sgn = 1 if x > ex else -1
        line([[ex + 0.9 * sgn, ey], [x + 1.0 * sgn, ey]], c=c, lw=0.3, alpha=0.8, z=z)
    line([[x, y1], [x, y2]], c=c, lw=0.38, z=z)
    arrowhead(x, y1, -math.pi / 2, c=c)
    arrowhead(x, y2, math.pi / 2, c=c)
    T(x - 0.8, (y1 + y2) / 2, label, MONO, size, c, ha="right", va="center",
      rotation=90, z=z)


def callout(px, py, tx, ty, lines, side="right", size=4.7, z=9, dot=True):
    """Leader from a feature (px,py) to a note at (tx,ty)."""
    sh = 2.2 if side == "right" else -2.2
    line([[px, py], [tx, ty], [tx + sh, ty]], c=MUTED, lw=0.32, z=z)
    if dot:
        circle(px, py, 0.42, fc=MUTED, ec=None, z=z)
    ha = "left" if side == "right" else "right"
    x = tx + sh + (0.7 if side == "right" else -0.7)
    for i, l in enumerate(lines):
        T(x, ty - i * size * PT * 1.32, l, MONO, size, INK if i == 0 else MUTED,
          ha=ha, va="center", z=z)


# --------------------------------------------------------------------------- #
#  Geometry helpers (real mm)
# --------------------------------------------------------------------------- #
def _cr_seg(p0, p1, p2, p3, n, alpha=0.5):
    def tj(ti, a, b):
        return ti + max(np.linalg.norm(b - a), 1e-6) ** alpha
    t0 = 0.0
    t1 = tj(t0, p0, p1)
    t2 = tj(t1, p1, p2)
    t3 = tj(t2, p2, p3)
    t = np.linspace(t1, t2, n, endpoint=False)[:, None]
    a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
    a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
    a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
    b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
    b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
    return (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2


def cr(pts, closed=True, n=18):
    """Centripetal Catmull-Rom spline through pts (smooth organic outlines)."""
    P = [np.asarray(p, float) for p in pts]
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = [_cr_seg(P[i - 1], P[i], P[i + 1], P[i + 2], n) for i in range(1, len(P) - 2)]
    if not closed:
        out.append(P[-2][None, :])
    return np.vstack(out)


def tube(centre_pts, widths, n=16):
    C = cr(centre_pts, closed=False, n=n)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    t = d / d[-1]
    w = np.interp(t, np.linspace(0, 1, len(widths)), widths)
    tg = np.gradient(C, axis=0)
    tg /= np.linalg.norm(tg, axis=1)[:, None]
    nrm = np.column_stack([-tg[:, 1], tg[:, 0]])
    Lft = C + nrm * (w / 2)[:, None]
    Rgt = C - nrm * (w / 2)[:, None]
    return C, np.vstack([Lft, Rgt[::-1]]), w


def ellipse_pts(cx, cy, rx, ry, a0=0, a1=2 * math.pi, n=60):
    t = np.linspace(a0, a1, n)
    return np.column_stack([cx + rx * np.cos(t), cy + ry * np.sin(t)])


def capsule_pts(cx, cy, w, h, n=28):
    r = w / 2
    top, bot = cy + h / 2 - r, cy - h / 2 + r
    t1 = np.linspace(0, math.pi, n)
    t2 = np.linspace(math.pi, 2 * math.pi, n)
    return np.vstack([np.column_stack([cx + r * np.cos(t1), top + r * np.sin(t1)]),
                      np.column_stack([cx + r * np.cos(t2), bot + r * np.sin(t2)])])


def rrect_pts(x0, y0, x1, y1, r):
    g = box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=8)
    return np.asarray(g.exterior.coords)


def ext(geom):
    return np.asarray(geom.exterior.coords)


def gap_check(name, a_pts, b_pts, rule="open"):
    """2D clearance between two outlines (lamp mm). 3D clearance is >= this value."""
    g = SPoly(a_pts).buffer(0).distance(SPoly(b_pts).buffer(0))
    ok = g <= 4.0 or g >= 12.0
    CHECKS.append(f"{name:<38s} {g:6.1f} mm  {'OK' if ok else 'CHECK'}")
    return g


class Lamp:
    """Maps real-mm lamp coordinates to paper mm."""
    def __init__(self, ox, oy, s=SCALE):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, pts):
        a = np.asarray(pts, float).reshape(-1, 2)
        return np.column_stack([self.ox + a[:, 0] * self.s, self.oy + a[:, 1] * self.s])

    def x(self, v):
        return self.ox + v * self.s

    def y(self, v):
        return self.oy + v * self.s

    def xy(self, x, y):
        return self.x(x), self.y(y)


def pebble(halfw, h, crown=0.6):
    """Soft plinth profile, flat underside."""
    pts = [(-halfw + 6, 0), (-halfw * 0.5, 0), (0, 0), (halfw * 0.5, 0), (halfw - 6, 0),
           (halfw - 1.5, 2.5), (halfw, h * 0.42), (halfw - 1.5, h * 0.7), (halfw - 8, h * 0.9),
           (halfw * 0.6, h - 0.6), (0, h + crown), (-halfw * 0.6, h - 0.6), (-halfw + 8, h * 0.9),
           (-halfw + 1.5, h * 0.7), (-halfw, h * 0.42), (-halfw + 1.5, 2.5)]
    return cr(pts, closed=True, n=10)


def draw_plinth(L, halfw, h, ring_half, tpu=True, lid_y=5.5, ballast=None, board=None,
                usb_x=0.0, label_rear=True):
    prof = pebble(halfw, h)
    pl = shape(L.p(prof), lw=0.85, z=6)
    with clipping(pl):
        # base lid seam (separate tool-closed part)
        line(L.p([(-halfw - 5, lid_y), (halfw + 5, lid_y)]), lw=0.35, alpha=0.85, z=7)
        if tpu:  # co-printed / captured TPU anti-slip ring, hatched
            ry0, ry1 = 0.0, 2.2
            shape(L.p([(-ring_half, ry0), (ring_half, ry0), (ring_half, ry1), (-ring_half, ry1)]),
                  fc=DIMC, fa=0.10, ec=None, lw=0, z=7)
            for xx in np.arange(-ring_half, ring_half, 4.0):
                line(L.p([(xx, ry0), (xx + 2.2, ry1)]), c=DIMC, lw=0.25, alpha=0.7, z=7)
        if ballast:
            bx, b0, b1 = ballast
            shape(L.p([(-bx, b0), (bx, b0), (bx, b1), (-bx, b1)]), fc=None, ec=INK, lw=0.4,
                  ls=HIDDEN, alpha=0.75, z=7)
        if board:
            x0, x1, y0, y1 = board
            shape(L.p(rrect_pts(x0, y0, x1, y1, 1.0)), fc=None, ec=INK, lw=0.4, ls=HIDDEN,
                  alpha=0.75, z=7)
        # USB-C inlet on the rear face (hidden in front elevation)
        shape(L.p(rrect_pts(usb_x - 5, lid_y + 3, usb_x + 5, lid_y + 6.5, 1.6)), fc=None,
              ec=GOLD, lw=0.45, ls=HIDDEN, alpha=0.95, z=8)
    return prof


# --------------------------------------------------------------------------- #
#  Sheet furniture
# --------------------------------------------------------------------------- #
def sheet():
    # grid (10 mm, 50 mm emphasis) inside the inner border
    for gx in range(10, 411, 10):
        a = 0.11 if gx % 50 == 0 else 0.055
        ax.plot([gx, gx], [8.5, 288.5], color=DIMC, lw=0.25, alpha=a, zorder=0)
    for gy in range(10, 289, 10):
        a = 0.11 if gy % 50 == 0 else 0.055
        ax.plot([8.5, 411.5], [gy, gy], color=DIMC, lw=0.25, alpha=a, zorder=0)
    # double border + centring marks
    ax.add_patch(Rectangle((6, 6), 408, 285, fill=False, ec=INK, lw=0.9, zorder=10))
    ax.add_patch(Rectangle((8.5, 8.5), 403, 280, fill=False, ec=INK, lw=0.35, zorder=10))
    for (x, y, dx, dy) in [(210, 6, 0, 2.5), (210, 291, 0, -2.5), (6, 148.5, 2.5, 0),
                           (414, 148.5, -2.5, 0)]:
        ax.plot([x, x + dx], [y, y + dy], color=INK, lw=0.6, zorder=10)
    # header
    T(16, 280.2, "AFTERGLOW / ORGANIC AIR SERIES", MONO, 6.4, GOLD, track=0.62)
    T(15.6, 266.6, "P1\u2002NIGHT FRIENDS", SERIF, 27, INK)
    T(16.2, 259.6, "Paediatric nightlight addendum  \u00b7  three animal friends, one sealed "
                   "5 V light engine  \u00b7  2D concept elevations before any 3D modelling",
      SANS, 7.4, MUTED)
    # meta (top right)
    mx, vx, my = 322.5, 338.5, 281.0
    rows = [("SHEET", "P1 / ADDENDUM"), ("SCALE", "ELEVATIONS 1:3.3 \u00b7 DETAILS AS NOTED"),
            ("UNITS", "mm"), ("REV", "B \u00b7 H2C EDITION \u00b7 2026-12-19")]
    for i, (k, v) in enumerate(rows):
        T(mx, my - i * 4.6, k, MONO, 5.4, MUTED, track=0.32)
        T(vx, my - i * 4.6, v, MONO, 5.9, INK)
    ax.plot([12, 408], [254.5, 254.5], color=INK, lw=0.4, zorder=10)
    ax.plot([317.0, 317.0], [30.0, 254.5], color=INK, lw=0.3, alpha=0.6, zorder=10)


def title_block():
    y0, y1 = 8.5, 28.5
    ax.add_patch(Rectangle((8.5, y0), 403, y1 - y0, facecolor=BG, ec=INK, lw=0.5, zorder=10))
    for x in (128, 206, 317):
        ax.plot([x, x], [y0, y1], color=INK, lw=0.35, zorder=10)
    # cell 1 - sheet name
    T(12.5, 24.0, "AFTERGLOW / ORGANIC AIR SERIES", MONO, 4.9, MUTED, track=0.3, z=11)
    T(12.5, 16.4, "P1 \u00b7 Night Friends", SERIF, 13.5, INK, z=11)
    T(12.5, 11.6, "Paediatric nightlight addendum \u00b7 Hush \u00b7 Sprout \u00b7 Puddle",
      SANS, 5.6, MUTED, z=11)
    # cell 2 - stage
    T(132, 24.0, "STAGE", MONO, 4.9, MUTED, track=0.3, z=11)
    T(132, 18.2, "2D CONCEPT \u2014 PRE-3D", MONO, 7.0, GOLD, z=11)
    T(132, 13.6, "No meshes, STL or renders this phase.", SANS, 5.3, INK, z=11)
    T(132, 10.6, "Sign-off required before 3D modelling.", SANS, 5.3, MUTED, z=11)
    # cell 3 - legend
    T(210, 24.0, "LEGEND", MONO, 4.9, MUTED, track=0.3, z=11)
    lx, ly = 210, 19.2
    items = [("outline \u00b7 opaque print", INK, "-", 0.8), ("hidden \u00b7 cable \u00b7 inner part", INK, HIDDEN, 0.45),
             ("translucent shade \u00b7 light", GOLD, "-", 0.7), ("dimension (mm)", DIMC, "-", 0.4),
             ("centre line", DIMC, CENTRE, 0.35), ("USB-C rear inlet (hidden)", GOLD, HIDDEN, 0.45)]
    for i, (lab, c, ls, lw) in enumerate(items):
        cx = lx + (i // 3) * 54
        cy = ly - (i % 3) * 3.9
        ax.plot([cx, cx + 8], [cy + 0.6, cy + 0.6], color=c, lw=lw, ls=ls, zorder=11)
        T(cx + 10, cy, lab, MONO, 4.7, INK, z=11)
    # cell 4 - meta grid
    cells = [("SHEET", "P1 / ADD."), ("REV", "B"), ("SCALE", "1:3.3"),
             ("DATE", "2026-12-19"), ("UNITS", "mm"), ("PRINTER", "BAMBU LAB H2C")]
    cw, ch = (411.5 - 317) / 3, (y1 - y0) / 2
    for i, (k, v) in enumerate(cells):
        cx = 317 + (i % 3) * cw
        cy = y1 - (i // 3 + 1) * ch
        if i % 3:
            ax.plot([cx, cx], [cy, cy + ch], color=INK, lw=0.3, zorder=10)
        T(cx + 2, cy + ch - 3.4, k, MONO, 4.6, MUTED, track=0.3, z=11)
        T(cx + 2, cy + 2.6, v, MONO, 6.6, INK, z=11)
    ax.plot([317, 411.5], [y0 + ch, y0 + ch], color=INK, lw=0.3, zorder=10)


def table_line(y, x0, x1):
    ax.plot([x0, x1], [y, y], color=INK, lw=0.55, zorder=4)
    for xx in np.arange(x0 + 1, x1 - 1, 2.4):
        ax.plot([xx, xx - 1.6], [y - 0.3, y - 1.9], color=INK, lw=0.25, alpha=0.35, zorder=4)


def detail_bubble(cx, cy, r, letter, title, sub, note_lines, note_side="right"):
    ax.add_patch(Circle((cx, cy), r + 1.0, fill=False, ec=INK, lw=0.28, alpha=0.55, zorder=6))
    c = Circle((cx, cy), r, facecolor=BUB, ec=INK, lw=0.65, zorder=6)
    ax.add_patch(c)
    # tag
    tx = cx + r * math.cos(math.radians(130))
    ty = cy + r * math.sin(math.radians(130))
    circle(tx, ty, 3.0, fc=BG, ec=GOLD, lw=0.6, z=12)
    T(tx, ty - 0.05, letter, SERIF, 7.6, GOLD, ha="center", va="center", z=13)
    # notes beside the bubble
    if note_side == "right":
        nx, ha = cx + r + 4.0, "left"
    else:
        nx, ha = cx - r - 4.0, "right"
    T(nx, cy + 13.0, f"DETAIL {letter}", MONO, 5.2, GOLD, ha=ha, track=0.32)
    T(nx, cy + 8.4, title, SERIF, 8.6, INK, ha=ha)
    T(nx, cy + 4.6, sub, MONO, 4.9, MUTED, ha=ha)
    for i, l in enumerate(note_lines):
        T(nx, cy - 0.4 - i * 3.0, l, SANS, 5.0, INK, ha=ha)
    return c


def detail_marker(x, y, r, letter, bx, by, br):
    """Small circle on the elevation + leader to its bubble."""
    circle(x, y, r, ec=GOLD, lw=0.45, ls=(0, (1.6, 1.2)), z=12)
    v = np.array([bx - x, by - y])
    v /= np.linalg.norm(v)
    a = np.array([x, y]) + v * r
    b = np.array([bx, by]) - v * (br + 1.0)
    line([a, b], c=GOLD, lw=0.35, alpha=0.8, z=12)


# --------------------------------------------------------------------------- #
#  Shared character helpers
# --------------------------------------------------------------------------- #
def geom_patch(geom, mapper, fc=GOLD, fa=0.5, ec=GOLD, lw=0.45, z=8):
    """Filled shapely polygon (with holes) as one compound path."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for pg in polys:
        rings = [np.asarray(pg.exterior.coords)] + [np.asarray(h.coords) for h in pg.interiors]
        verts, codes = [], []
        for rg in rings:
            P = np.asarray([mapper(*q) for q in rg])
            verts += list(P)
            codes += [Path.MOVETO] + [Path.LINETO] * (len(P) - 2) + [Path.CLOSEPOLY]
        pp = PathPatch(Path(verts, codes), facecolor=rgba(fc, fa), edgecolor=ec, lw=lw, zorder=z)
        ax.add_patch(pp)
        _clip(pp)


def seed_pts(cx, cy, rx=20.0, ry=28.0, n=90):
    """Common SEED module: ovoid opal shell, 40 x 56 mm."""
    t = np.linspace(0, 2 * math.pi, n)
    return np.column_stack([cx + rx * np.cos(t) * (1 - 0.07 * np.sin(t)), cy + ry * np.sin(t)])


def draw_seed(L, cx, cy, ls="-", z=4, a=0.30):
    shape(L.p(seed_pts(cx, cy)), fc=GOLD, fa=a, ec=GOLD, lw=0.7, ls=ls, z=z)
    shape(L.p(seed_pts(cx, cy - 1.5, 12.5, 18)), fc=GOLD, fa=0.26, ec=None, lw=0, z=z)


def foot_sole(L, cx, cy, rx, ry, z=9):
    """Big forward-facing sole: in-print colour pad + three flush toe beans."""
    shape(L.p(ellipse_pts(cx, cy, rx, ry)), lw=0.75, z=z)
    dot = (0, (1, 1.1))
    shape(L.p(ellipse_pts(cx, cy - ry * 0.18, rx * 0.50, ry * 0.44)), fc=INK, fa=0.13, ec=INK,
          lw=0.38, ls=dot, z=z)
    for k in (-1, 0, 1):
        bx = cx + k * rx * 0.46
        by = cy + ry * 0.50 - abs(k) * ry * 0.13
        shape(L.p(ellipse_pts(bx, by, rx * 0.15, ry * 0.15)), fc=INK, fa=0.13, ec=INK, lw=0.33,
              ls=dot, z=z)


def sleepy_eye(L, x, y, w=4.8, h=2.6, z=12):
    line(L.p(ellipse_pts(x, y, w, h, math.pi * 1.08, math.pi * 1.92, 20)), lw=0.8, z=z)


def blush(L, x, y, rx=5.2, ry=3.3, z=12):
    shape(L.p(ellipse_pts(x, y, rx, ry)), fc=INK, fa=0.10, ec=INK, lw=0.35, ls=(0, (1, 1.1)),
          alpha=0.85, z=z)


def limb(centre, widths, tip_r):
    """Rounded limb: tube + round end (paw / tip >= R8 where it matters)."""
    C, poly, _ = tube(centre, widths)
    return ext(unary_union([SPoly(poly).buffer(0), Point(*centre[-1]).buffer(tip_r),
                            Point(*centre[0]).buffer(widths[0] / 2)]))


# --------------------------------------------------------------------------- #
#  01  HUSH  —  moon hare holding a dandelion clock
# --------------------------------------------------------------------------- #
HUSH = dict(R=70.0, r_in=34.0, cx=26.0, cy=226.0, petals=12)


def hush_puff_geom():
    R, r_in = HUSH["R"], HUSH["r_in"]
    zc = math.sqrt(R * R - r_in * r_in)
    a_top, a_bot = math.atan2(zc, r_in), -math.pi / 4
    A = np.linspace(a_top, a_bot, 140)
    u = (A - a_top) / (a_bot - a_top)
    rr = R - 3.0 * (1 - np.cos(2 * np.pi * 5 * u)) / 2          # 5 soft seed-tuft lobes
    arc = np.column_stack([rr * np.cos(A), rr * np.sin(A)])
    P0 = np.array([R * math.cos(a_bot), R * math.sin(a_bot)])
    P3 = np.array([16.0, -78.0])
    P1 = P0 + 14.0 * np.array([-1, -1]) / math.sqrt(2)
    P2 = P3 + np.array([0.0, 12.0])
    t = np.linspace(0, 1, 80)[:, None]
    flare = (1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2 + t ** 3 * P3
    im = int(np.argmax(flare[:, 0] <= r_in))
    paddle = np.vstack([[r_in, zc], arc, flare[:im], [r_in, flare[im, 1]]])
    return dict(zc=zc, zm=float(flare[im, 1]), paddle=paddle, cup=flare[im:])


def draw_hush(L):
    g = hush_puff_geom()
    R, r_in, pcx, pcy = HUSH["R"], HUSH["r_in"], HUSH["cx"], HUSH["cy"]

    glow(*L.xy(pcx, pcy), 20 * L.s, spread=3.6, steps=18, a=0.022, z=1)
    thetas = np.radians(np.arange(0, 360, 30))

    def paddle_xy(th):
        P = g["paddle"]
        return np.column_stack([pcx + P[:, 0] * math.cos(th), pcy + P[:, 1]])

    for th in thetas:                                   # petals behind the axis
        if math.sin(th) > 1e-6:
            shape(L.p(paddle_xy(th)), fc=GOLD, fa=0.035, ec=GOLD, lw=0.4, alpha=0.38, z=2)
    # riser + sealed SEED
    shape(L.p(rrect_pts(pcx - 12, pcy - 80, pcx + 12, pcy - 26, 2)), lw=0.55, z=3)
    draw_seed(L, pcx, pcy, z=3)
    # opal receptacle cup (fused petal roots), collar, crown ring
    cup = g["cup"]
    cup_poly = np.vstack([np.column_stack([pcx + cup[:, 0], pcy + cup[:, 1]]),
                          np.column_stack([pcx - cup[::-1, 0], pcy + cup[::-1, 1]])])
    shape(L.p(cup_poly), fc=GOLD, fa=0.12, ec=GOLD, lw=0.65, z=4)
    shape(L.p(rrect_pts(pcx - 18, pcy - 82, pcx + 18, pcy - 74, 2.5)), fc=FILL, ec=GOLD, lw=0.6, z=4)
    zc = g["zc"]
    shape(L.p(rrect_pts(pcx - r_in - 3, pcy + zc - 3, pcx + r_in + 3, pcy + zc + 3, 3)),
          fc=GOLD, fa=0.16, ec=GOLD, lw=0.6, z=5)
    for th in thetas:                                   # front + silhouette petals
        s = math.sin(th)
        if abs(math.cos(th)) < 1e-6 and s < 0:
            line(L.p([(pcx, pcy + g["zm"]), (pcx, pcy + zc)]), c=GOLD, lw=0.75, z=5)
        elif s < -1e-6:
            shape(L.p(paddle_xy(th)), fc=GOLD, fa=0.05, ec=GOLD, lw=0.55, alpha=0.95, z=5)
        elif abs(s) <= 1e-6:
            shape(L.p(paddle_xy(th)), fc=GOLD, fa=0.06, ec=GOLD, lw=0.8, z=5)

    # stalk (hollow, cable inside) rising beside the hare, root flare at the plinth
    C, stalk, _ = tube([(50, 16), (54, 56), (52, 92), (44, 118), (32, 138), (pcx, pcy - 80)],
                       [40, 29, 28, 28, 28, 27])
    shape(L.p(stalk), lw=0.8, z=6)
    line(L.p(np.vstack([C[3:], [(pcx, pcy - 28)]])), lw=0.45, ls=HIDDEN, alpha=0.7, z=7)

    # ---- hare: sits teddy-style, one paw grips the stalk (oat / blush / cocoa)
    ear2 = cr([(-46, 147), (-52, 166), (-60, 188), (-68, 207), (-70.5, 215), (-64, 216.5),
               (-57, 205), (-49, 186), (-41, 166), (-34, 150)], n=14)
    ear1 = cr([(-58, 144), (-66, 164), (-76, 187), (-86, 209), (-88, 218), (-81, 220),
               (-73, 208), (-62, 186), (-53, 166), (-45, 150)], n=14)
    for ear, tip in ((ear2, (-65, 211)), (ear1, (-83, 214))):
        shape(L.p(ear), lw=0.8, z=8)
        shape(L.p(ext(SPoly(ear).buffer(-4.3))), fc=None, ec=INK, lw=0.35, ls=(0, (1, 1.2)),
              alpha=0.85, z=8)
        tipg = SPoly(ear).buffer(0).intersection(Point(*tip).buffer(13))
        shape(L.p(ext(tipg)), fc=INK, fa=0.28, ec=None, lw=0, z=8)     # cocoa ear tips
    shape(L.p(ellipse_pts(-71, 184, 4.6, 9.0)), fc=None, ec=GOLD, lw=0.4, ls=HIDDEN, z=8)

    body = cr([(-40, 22), (-8, 22), (2, 30), (4, 46), (0, 64), (-8, 82), (-18, 96), (-40, 103),
               (-62, 96), (-72, 82), (-80, 64), (-84, 46), (-82, 30), (-72, 22)], n=14)
    shape(L.p(body), lw=0.85, z=9)
    arm_up = limb([(-16, 84), (-2, 90), (14, 103), (30, 116)], [19, 17, 16, 16], 9.0)
    shape(L.p(arm_up), lw=0.8, z=10)
    head = cr([(-40, 157), (-22, 153), (-11, 140), (-10, 125), (-17, 110), (-40, 102),
               (-63, 110), (-70, 125), (-69, 140), (-58, 153)], n=14)
    shape(L.p(head), lw=0.85, z=11)
    sleepy_eye(L, -50, 133)
    sleepy_eye(L, -30, 133)
    shape(L.p(cr([(-43.6, 125.5), (-36.4, 125.5), (-40, 121.2)], n=8)), fc=INK, fa=0.75, ec=INK,
          lw=0.4, z=12)
    line(L.p([(-40, 121.2), (-40, 118.6)]), lw=0.45, z=12)
    line(L.p(ellipse_pts(-42.6, 118.6, 2.6, 1.8, math.pi, 2 * math.pi, 12)), lw=0.45, z=12)
    line(L.p(ellipse_pts(-37.4, 118.6, 2.6, 1.8, math.pi, 2 * math.pi, 12)), lw=0.45, z=12)
    blush(L, -56, 122)
    blush(L, -24, 122)
    arm_rest = limb([(-66, 86), (-70, 74), (-62, 63), (-50, 59)], [17, 17, 16, 15], 8.5)
    shape(L.p(arm_rest), lw=0.8, z=12)
    foot_sole(L, -64, 38, 17, 15, z=13)
    foot_sole(L, -18, 38, 17, 15, z=13)

    draw_plinth(L, 95, 24, 84, ballast=(66, 7.0, 12.0), board=(16, 54, 13.5, 18.5), usb_x=50)
    line(L.p(cr([(44, 16), (50, 20), (50, 30)], closed=False)), lw=0.45, ls=HIDDEN, alpha=0.7)
    line(L.p([(pcx, pcy - 92), (pcx, pcy + R + 6)]), c=DIMC, lw=0.3, ls=CENTRE, alpha=0.8, z=8)

    puff_sil = np.vstack([np.column_stack([pcx + g["paddle"][:, 0], pcy + g["paddle"][:, 1]]),
                          np.column_stack([pcx - g["paddle"][::-1, 0], pcy + g["paddle"][::-1, 1]])])
    puff_env = ext(unary_union([SPoly(puff_sil).buffer(0), SPoly(cup_poly).buffer(0),
                                Point(pcx, pcy).buffer(R)]).convex_hull)
    gap_check("Hush  rear ear  <> dandelion puff", ear2, puff_env)
    gap_check("Hush  touch ear <> dandelion puff", ear1, puff_env)
    gap_check("Hush  head <> stalk", head, stalk)
    gap_check("Hush  body <> stalk (under the arm)", body, stalk)
    gap_check("Hush  raised arm <> head", arm_up, head)
    bay = 2 * r_in * math.sin(math.pi / HUSH["petals"]) - 1.2
    CHECKS.append(f"{'Hush  petal bay at inner edge r34':<38s} {bay:6.1f} mm  {'OK' if bay >= 14 else 'CHECK'}")
    CHECKS.append(f"{'Hush  seed <> petal inner edges':<38s} {r_in - 20:6.1f} mm  OK")


# --------------------------------------------------------------------------- #
#  02  SPROUT  —  dormouse holding up a pleated leaf umbrella
# --------------------------------------------------------------------------- #
SPR = dict(RC=125.0, ZA=264.0, ZR=196.0, PW=1.45, ribs=10, bud=(0.0, 210.0))


def spr_z(r):
    return SPR["ZA"] - (SPR["ZA"] - SPR["ZR"]) * (np.clip(r, 0, SPR["RC"]) / SPR["RC"]) ** SPR["PW"]


def spr_rim(phi):
    step = 360.0 / SPR["ribs"]
    u = np.mod(np.degrees(phi), step) / step
    b = np.sin(np.pi * u)
    return SPR["RC"] - 6.0 * b, SPR["ZR"] + 9.0 * b ** 1.3


def spr_slit(phi_s, r0=53.0, r1=79.0, half=7.0, n=24):
    """Slit 40 x 14 mm, R7 ends, laid radially on the leaf (local r, s)."""
    pts = [(r, half) for r in np.linspace(r0, r1, n)]
    pts += [(r1 + half * math.sin(t), half * math.cos(t)) for t in np.linspace(0, math.pi, n)]
    pts += [(r, -half) for r in np.linspace(r1, r0, n)]
    pts += [(r0 - half * math.sin(t), -half * math.cos(t)) for t in np.linspace(0, math.pi, n)]
    return np.array([(r * math.cos(phi_s + s / r), float(spr_z(r))) for r, s in pts])


def mirror(pts):
    """Right-half points (x>=0, top to bottom) -> closed symmetric outline."""
    P = np.asarray(pts, float)
    return np.vstack([P, (P[::-1] * [-1, 1])[1:-1]])


def draw_sprout(L):
    RC = SPR["RC"]
    bx, by = SPR["bud"]
    glow(*L.xy(bx, by), 22 * L.s, spread=3.3, steps=18, a=0.022, z=1)
    glow(*L.xy(0, 60), 22 * L.s, spread=2.6, steps=12, a=0.014, z=1, rx_scale=1.9)

    # stem rises behind the body (fused to its back), collar, opal bud
    shape(L.p(rrect_pts(-15, 18, 15, 172, 3)), lw=0.8, z=5)
    line(L.p([(0, 24), (0, 182)]), lw=0.45, ls=HIDDEN, alpha=0.7, z=5)
    bud = cr([(0, 175.5), (15, 178.5), (25.5, 188), (28.5, 202), (26, 220), (20, 238),
              (14, 252), (0, 260), (-14, 252), (-20, 238), (-26, 220), (-28.5, 202),
              (-25.5, 188), (-15, 178.5)], n=12)
    shape(L.p(bud), fc=GOLD, fa=0.16, ec=GOLD, lw=0.7, z=5)
    draw_seed(L, bx, by, ls=HIDDEN, z=5, a=0.22)
    collar = rrect_pts(-19, 165, 19, 177, 3)
    shape(L.p(collar), lw=0.7, z=6)

    # leaf canopy: translucent front surface, veins, slits, rim, apex boss
    xs = np.linspace(-RC, RC, 240)
    top = np.column_stack([xs, spr_z(np.abs(xs))])
    ph = np.linspace(0, -math.pi, 400)
    rr, zz = spr_rim(ph)
    rim = np.column_stack([rr * np.cos(ph), zz])
    shape(L.p(np.vstack([top, rim])), fc=GOLD, fa=0.10, ec=None, lw=0, z=7)
    for k in range(SPR["ribs"]):
        phi = math.radians(k * 36.0)
        if math.sin(phi) < -1e-6:
            r = np.linspace(9, RC, 120)
            line(L.p(np.column_stack([r * math.cos(phi), spr_z(r)])), c=GOLD, lw=0.5, alpha=0.85, z=8)
    for phs in (-54.0, -126.0):
        shape(L.p(spr_slit(math.radians(phs))), fc=GOLD, fa=0.42, ec=GOLD, lw=0.55, z=8)
    line(L.p(top), c=GOLD, lw=0.85, z=8)
    line(L.p(rim), c=GOLD, lw=0.8, z=8)
    shape(L.p(ellipse_pts(0, 263.2, 8.0, 6.8, 0, math.pi, 30)), fc=GOLD, fa=0.25, ec=GOLD, lw=0.6, z=8)

    # ---- dormouse: sits, both paws up gripping the collar (cream / caramel)
    tail = limb([(42, 30), (62, 28.5), (77, 34), (84, 47), (81, 59)], [14, 13.5, 13, 12.5, 12], 6.5)
    shape(L.p(tail), lw=0.8, z=8)
    shape(L.p(ellipse_pts(81, 59, 4.2, 4.2)), fc=None, ec=GOLD, lw=0.4, ls=HIDDEN, z=8)
    ears = []
    for sx in (-1, 1):
        ec_ = (sx * 46.0, 151.0)
        circle(*L.xy(*ec_), 19.0 * L.s, fc=FILL, ec=INK, lw=0.75, z=9)
        circle(*L.xy(sx * 48.0, 152.0), 12.0 * L.s, fc=INK, fa=0.12, ec=INK, lw=0.35,
               ls=(0, (1, 1.1)), z=9)
        ears.append(ellipse_pts(*ec_, 19.0, 19.0))
    body = cr(mirror([(0, 107), (20, 104), (38, 95), (48, 80), (51, 60), (47, 40), (36, 26),
                      (18, 22), (0, 22)]), n=12)
    shape(L.p(body), lw=0.85, z=9)
    line(L.p(cr([(-22, 34), (-28, 58), (-22, 80), (0, 88), (22, 80), (28, 58), (22, 34)],
                closed=False)), lw=0.38, alpha=0.7, ls=(0, (1, 1.2)), z=10)       # cream belly
    head = cr(mirror([(0, 150), (17, 148), (27, 141), (31, 126), (27, 111), (16, 102), (0, 99)]), n=12)
    arms = []
    for sx in (-1, 1):
        a = limb([(sx * 38, 90), (sx * 40.5, 108), (sx * 39.5, 126), (sx * 34, 146), (sx * 25, 166)],
                 [18, 17, 16.5, 16, 15], 8.5)
        arms.append(a)
    shape(L.p(head), lw=0.85, z=10)
    for a in arms:
        shape(L.p(a), lw=0.8, z=11)
    sleepy_eye(L, -12, 130)
    sleepy_eye(L, 12, 130)
    circle(*L.xy(0, 120), 2.8 * L.s, fc=INK, fa=0.8, ec=INK, lw=0.3, z=12)
    line(L.p(ellipse_pts(-2.4, 116.4, 2.4, 1.7, math.pi, 2 * math.pi, 12)), lw=0.45, z=12)
    line(L.p(ellipse_pts(2.4, 116.4, 2.4, 1.7, math.pi, 2 * math.pi, 12)), lw=0.45, z=12)
    blush(L, -19, 118)
    blush(L, 19, 118)
    foot_sole(L, -26, 36, 16, 14, z=13)
    foot_sole(L, 26, 36, 16, 14, z=13)

    draw_plinth(L, 100, 22, 88, ballast=(70, 7.0, 12.0), board=(-30, 6, 12.5, 17.5), usb_x=0)
    line(L.p([(0, 156), (0, 278)]), c=DIMC, lw=0.3, ls=CENTRE, alpha=0.7, z=9)

    stem = rrect_pts(-15, 18, 15, 172, 3)
    gap_check("Sprout paw <> head (hole above head)", arms[1], head)
    gap_check("Sprout arm <> stem", arms[1], stem)
    gap_check("Sprout ear <> leaf rim", ears[1], np.vstack([rim, [(RC, 300), (-RC, 300)]]))
    gap_check("Sprout tail <> body", tail, body)
    # pocket framed by the raised arms, the crown and the collar: keep it clearly >= 12 mm
    solid = unary_union([SPoly(head).buffer(0), SPoly(collar).buffer(0)] +
                        [SPoly(a).buffer(0) for a in arms])
    pk = [g for g in getattr(box(-27.5, 135, 27.5, 172).difference(solid), "geoms",
                             [box(-27.5, 135, 27.5, 172).difference(solid)])
          if g.area > 50 and g.bounds[0] < 0 < g.bounds[2]][0]
    d = 2 * pk.exterior.distance(polylabel(pk, 0.05))
    CHECKS.append(f"{'Sprout pocket above crown (front)':<38s} {d:6.1f} mm  {'OK' if d >= 14 else 'CHECK'}")
    CHECKS.append(f"{'Sprout air slit (plan)':<38s} {'40x14':>6s} mm  R7 ends OK")


# --------------------------------------------------------------------------- #
#  03  PUDDLE  —  baby whale sitting up on its tail, bubble spout
# --------------------------------------------------------------------------- #
PUD = dict(x0=0.0, dz=18.0, wall=1.4, bubbles=[
    # (rho, azimuth deg, z, r) about the spout axis; az 270 = towards the viewer
    (0.0, 0.0, 152.0, 34.0),
    (6.8, 340.1, 204.1, 24.4),
    (16.7, 179.0, 179.2, 23.0),
    (12.5, 7.0, 176.2, 19.3),
    (25.0, 338.1, 225.4, 16.6)])
PUD["seed_z"] = 152.0 + PUD["dz"]


def pud_centres():
    out = []
    for rho, az, z, r in PUD["bubbles"]:
        a = math.radians(az)
        out.append((np.array([PUD["x0"] + rho * math.cos(a), rho * math.sin(a), z + PUD["dz"]]), r))
    return out


def pud_necks():
    res = []
    for (i, (ci, ri)), (j, (cj, rj)) in itertools.combinations(enumerate(pud_centres()), 2):
        d = float(np.linalg.norm(ci - cj))
        if d < ri + rj:
            x = (d * d - rj * rj + ri * ri) / (2 * d)
            res.append((i, j, 2 * math.sqrt(max(ri * ri - x * x, 0.0)), d))
        else:
            res.append((i, j, -(d - ri - rj), d))
    return res


def draw_puddle(L):
    cents = pud_centres()
    x0, sz = PUD["x0"], PUD["seed_z"]
    glow(*L.xy(x0, sz), 20 * L.s, spread=3.4, steps=18, a=0.024, z=1)
    glow(*L.xy(x0 + 6, 222), 18 * L.s, spread=2.6, steps=10, a=0.014, z=1)

    # bubble spout: projected spheres, union with R6 crevice fillets
    discs = [Point(c[0], c[2]).buffer(r, quad_segs=32) for c, r in cents]
    U = ext(unary_union(discs).buffer(6.0, quad_segs=16).buffer(-6.0, quad_segs=16))
    shape(L.p(U), fc=GOLD, fa=0.08, ec=None, lw=0, z=3)
    for k in sorted(range(len(cents)), key=lambda k: -cents[k][0][1]):
        c, r = cents[k]
        back = c[1] > 5
        circle(*L.xy(c[0], c[2]), r * L.s, fc=GOLD, fa=0.03 if back else 0.05, ec=GOLD, lw=0.4,
               alpha=0.4 if back else 0.75, z=3, ls=HIDDEN if back else "-")
    draw_seed(L, x0, sz, z=4)
    line(L.p(U), c=GOLD, lw=0.85, z=5)
    shape(L.p(rrect_pts(x0 - 19, 126, x0 + 19, 138, 3.5)), lw=0.75, z=6)      # blowhole collar

    # ---- whale (deep teal / bone): sits up on its curled tail, flippers out
    fl = []
    for sx in (-1, 1):
        f = cr([(sx * p[0], p[1]) for p in [(62, 74), (80, 81), (95, 96), (101.5, 111), (95, 117.5),
                                             (82, 108), (66, 95)]], n=10)
        shape(L.p(f), lw=0.8, z=6)
        fl.append(f)
    fluke = cr([(52, 19), (90, 19), (101, 25), (106, 38), (107, 52), (103, 62), (95, 65),
                (88, 58), (80, 46), (66, 34)], n=10)
    shape(L.p(fluke), lw=0.8, z=6)
    line(L.p(cr([(78, 24), (92, 32), (100, 50)], closed=False)), lw=0.38, ls=(0, (1, 1.2)),
         alpha=0.85, z=6)
    body = cr(mirror([(0, 130), (20, 129), (40, 124), (58, 112), (70, 94), (76, 72), (74, 50),
                      (62, 30), (40, 20), (0, 19)]), n=12)
    shape(L.p(body), lw=0.85, z=7)
    for sx in (-1, 1):                                                          # bone throat / belly
        line(L.p(cr([(sx * 27, 80), (sx * 44, 62), (sx * 51, 42), (sx * 47, 24)], closed=False)),
             lw=0.45, alpha=0.9, z=8)
    sleepy_eye(L, -36, 94, 5.4, 2.8)
    sleepy_eye(L, 36, 94, 5.4, 2.8)
    blush(L, -50, 83, 6.0, 3.6)
    blush(L, 50, 83, 6.0, 3.6)
    shape(L.p(ellipse_pts(0, 114, 13, 5.5)), fc=None, ec=GOLD, lw=0.4, ls=HIDDEN, z=8)   # brow touch
    line(L.p(cr([(-24, 81), (-12, 76.5), (0, 75.5), (12, 76.5), (24, 81)], closed=False)), lw=0.55, z=8)
    line(L.p(cr([(30, 12), (24, 30), (8, 70), (0, 110), (0, sz - 28)], closed=False)), lw=0.45,
         ls=HIDDEN, alpha=0.7, z=8)

    draw_plinth(L, 110, 18, 98, lid_y=5.0, ballast=(78, 6.5, 10.5), board=(-24, 22, 11, 15.5), usb_x=30)
    line(L.p([(x0, 122), (x0, 268)]), c=DIMC, lw=0.3, ls=CENTRE, alpha=0.7, z=9)

    for i, j, n, d in pud_necks():
        tag = f"Puddle bubble B{i + 1}-B{j + 1}"
        if n > 0:
            CHECKS.append(f"{tag + ' neck':<38s} {n:6.1f} mm  {'OK' if n >= 22 else 'CHECK'}")
        else:
            CHECKS.append(f"{tag + ' gap':<38s} {-n:6.1f} mm  {'OK' if -n >= 12 else 'CHECK'}")
    gap_check("Puddle flipper <> spout", fl[1], U)
    gap_check("Puddle flipper <> fluke tip", fl[1], fluke)


# --------------------------------------------------------------------------- #
#  Detail bubbles
# --------------------------------------------------------------------------- #
def detail_A(cx, cy, r):
    """Hush - plan section at the puff equator, 1:2."""
    c = detail_bubble(cx, cy, r, "A", "Fused petals", "PLAN AT EQUATOR \u00b7 1:2",
                      ["12 radial petals, 1.2 mm opal PETG,", "\u00d83 rounded bead on every edge;",
                       "bays let a finger out, never wedge", "it; open crown vents warm air."])
    s = 0.5
    ox, oy = cx, cy - 40 * s

    def P(x, y):
        return ox + x * s, oy + y * s

    def pol(rad, deg):
        a = math.radians(deg)
        return np.array([math.cos(a), math.sin(a)]) * rad

    with clipping(c):
        glow(*P(0, 0), 20 * s, spread=2.2, steps=10, a=0.03, z=7)
        circle(*P(0, 0), 20 * s, fc=GOLD, fa=0.30, ec=GOLD, lw=0.7, z=7)
        circle(*P(0, 0), 19 * s, ec=GOLD, lw=0.35, z=7)
        circle(*P(0, 0), 34 * s, ec=DIMC, lw=0.3, ls=CENTRE, z=7)
        circle(*P(0, 0), 70 * s, ec=DIMC, lw=0.3, ls=CENTRE, alpha=0.6, z=7)
        for k in range(12):
            d = pol(1, k * 30)
            n = np.array([-d[1], d[0]])
            a0, a1 = 34, 68.5
            quad = [d * a0 + n * 0.6, d * a1 + n * 0.6, d * a1 - n * 0.6, d * a0 - n * 0.6]
            shape([P(*q) for q in quad], fc=GOLD, ec=GOLD, lw=0.3, z=8)
            for rb in (a0, a1):
                circle(*P(*(d * rb)), 1.5 * s, fc=GOLD, ec=GOLD, lw=0.3, z=8)
        bay = 2 * 34 * math.sin(math.radians(15)) - 1.2
        line([P(*pol(34, 90)), P(*pol(34, 120))], c=DIMC, lw=0.4, z=9)
        T(*P(*pol(46, 105)), f"{bay:.1f}", MONO, 5.0, DIMC, ha="center", va="center", z=9)
        T(*P(*pol(56, 105)), "\u2265 14", MONO, 4.4, DIMC, ha="center", va="center", z=9)
        q0, q1 = pol(20, 75), pol(34, 75)
        line([P(*q0), P(*q1)], c=DIMC, lw=0.38, z=9)
        arrowhead(*P(*q0), math.radians(75) + math.pi, size=0.9)
        arrowhead(*P(*q1), math.radians(75), size=0.9)
        T(*P(*pol(29, 52)), "14", MONO, 4.6, DIMC, ha="center", va="center", z=9)
        T(*P(0, 8), "SEED \u00d840", MONO, 4.4, BG, ha="center", z=9)
        T(*P(*pol(62, 75)), "30\u00b0\u00d712", MONO, 4.2, DIMC, ha="center", va="center",
          rotation=-15, z=9)
    return c


def detail_B(cx, cy, r):
    """Sprout - leaf slit between two veins, plan on the leaf, 1:1.5."""
    c = detail_bubble(cx, cy, r, "B", "Leaf slit + veins", "PLAN ON LEAF \u00b7 1:1.5",
                      ["1.8 mm translucent sage skin;", "raised veins 3 mm high, R1.5 crest,",
                       "fold the leaf into stiff pleats;", "4 slits vent the warm bud."])
    s = 1 / 1.5

    def P(x, y):
        return cx + x * s, cy + y * s

    with clipping(c):
        hub = np.array([0.0, -68.0])
        glow(*P(0, -40), 14 * s, spread=2.8, steps=10, a=0.03, z=7)
        for side in (-1, 1):
            ang = math.radians(90 + side * 18)
            d = np.array([math.cos(ang), math.sin(ang)])
            nn = np.array([-d[1], d[0]])
            pts = [hub + d * t for t in (0, 140)]
            for o in (-2.0, 2.0):
                line([P(*(pts[0] + nn * o)), P(*(pts[1] + nn * o))], c=GOLD, lw=0.45, z=8)
            shape([P(*(pts[0] + nn * 2)), P(*(pts[1] + nn * 2)), P(*(pts[1] - nn * 2)),
                   P(*(pts[0] - nn * 2))], fc=GOLD, fa=0.22, ec=None, lw=0, z=8)
        line([P(0, -40), P(0, 40)], c=DIMC, lw=0.3, ls=CENTRE, z=8)
        sl = rrect_pts(-7, -20, 7, 20, 6.999)
        shape([P(*q) for q in sl], fc=GOLD, fa=0.45, ec=GOLD, lw=0.65, z=9)
        dim_v(P(-12.5, 0)[0], P(0, -20)[1], P(0, 20)[1], "40", size=4.6)
        line([P(-13.3, -20), P(-1, -20)], c=DIMC, lw=0.25)
        line([P(-13.3, 20), P(-1, 20)], c=DIMC, lw=0.25)
        dim_h(P(-7, 0)[0], P(7, 0)[0], P(0, -25.0)[1], "14", size=4.6, above=False)
        line([P(-7, -25.4), P(-7, -12)], c=DIMC, lw=0.25)
        line([P(7, -25.4), P(7, -12)], c=DIMC, lw=0.25)
        T(*P(9.0, 19.5), "R7", MONO, 4.6, DIMC, z=10)
        T(*P(14.8, -14), "VEIN", MONO, 4.0, GOLD, ha="center", va="center", rotation=72, z=10)
    return c


def detail_C(cx, cy, r):
    """Puddle - section through the two fused bubbles with the smallest neck, 1:1.5."""
    necks = [n for n in pud_necks() if n[2] > 0]
    i, j, nd, d = min(necks, key=lambda t: t[2])
    (ci, ri), (cj, rj) = pud_centres()[i], pud_centres()[j]
    c = detail_bubble(cx, cy, r, "C", "Fused bubble neck",
                      "SECTION B%d\u2013B%d \u00b7 1:1.5" % (i + 1, j + 1),
                      ["1.4 mm opal walls; every neck", "\u2265 22 mm, every crevice R6,",
                       "so nothing narrow can snap off", "or trap a fingertip."], note_side="left")
    s = 1 / 1.5
    x = (d * d - rj * rj + ri * ri) / (2 * d)
    A = np.array([0.0, -x])
    B = np.array([0.0, d - x])

    def P(px, py):
        return cx + px * s, cy + py * s

    wall = PUD["wall"]
    outer = unary_union([Point(*A).buffer(ri, quad_segs=48), Point(*B).buffer(rj, quad_segs=48)])
    outer = outer.buffer(6, quad_segs=16).buffer(-6, quad_segs=16)
    inner = unary_union([Point(*A).buffer(ri - wall, quad_segs=48),
                         Point(*B).buffer(rj - wall, quad_segs=48)])
    inner = inner.buffer(4.6, quad_segs=16).buffer(-4.6, quad_segs=16)
    with clipping(c):
        glow(*P(*A), 20 * s, spread=2.0, steps=10, a=0.04, z=7)
        if i == 0:
            shape([P(*q) for q in seed_pts(A[0], A[1])], fc=GOLD, fa=0.30, ec=GOLD, lw=0.5, z=7)
        geom_patch(outer.difference(inner), P, fc=GOLD, fa=0.55, ec=GOLD, lw=0.45, z=8)
        dim_h(P(-nd / 2, 0)[0], P(nd / 2, 0)[0], P(0, 0)[1], f"\u00d8{nd:.0f}", size=4.6)
        T(*P(0, -6.5), "NECK \u2265 22", MONO, 4.2, DIMC, ha="center", z=10)
        T(*P(0, 13), "WALL 1.4", MONO, 4.4, DIMC, ha="center", z=10)
        T(*P(-21, 1.5), "R6", MONO, 4.6, DIMC, ha="center", z=10)
        T(*P(21, 1.5), "R6", MONO, 4.6, DIMC, ha="center", z=10)
    return c


# --------------------------------------------------------------------------- #
#  Text blocks, sidebar, SEED module
# --------------------------------------------------------------------------- #
def concept_block(x, y, num, name, kind, line1, rows, width=94.0):
    T(x, y, num, SERIF, 15, GOLD)
    T(x + 11.5, y, name, SERIF, 15, INK)
    T(x + 12.0 + text_w(name, SERIF, 15) + 2.0, y + 0.2, kind, SANS, 6.6, MUTED)
    yy = para(x, y - 6.4, line1, width, SERIF, 7.0, lh=1.35, color=INK, style="italic") - 1.4
    for k, v in rows:
        T(x, yy, k, MONO, 5.1, GOLD, track=0.32)
        yy = para(x + 13.0, yy, v, width - 13.0, SANS, 5.75, lh=1.40) - 1.15
    return yy


SIDEBAR_SAFETY = [
    "5 V USB-C (SELV) only, \u2264 1.5 W. Sealed SEED LED module behind a fixed 1.0 mm opal "
    "diffuser; no bulbs, coin cells or mains wiring in the lamp.",
    "Cool-touch target: every outer surface < 40 \u00b0C at steady state and after 1 h "
    "\u2014 to be verified by thermal test; derate if needed.",
    "2200 K warm white, CRI 90+, flicker-free constant-current dimming to 1 %; 1800 K amber "
    "night mode; no bare emitter, hotspot or blue-rich light.",
    "Everything fused: faces, cheeks, foot pads, petals and bubbles printed in colour \u2014 no "
    "beads, buttons, glue, paint or decals; nothing detaches without a tool (T10).",
    "Openings \u2264 4 mm or \u2265 12 mm; bays and slits \u2265 14 mm with R7 ends; ear tips, "
    "flippers and paws \u2265 R8; every edge rounded.",
    "Low and wide: sealed steel ballast plate in each plinth, TPU anti-slip ring, short "
    "rigid stems; \u2265 15\u00b0 tilt target \u2014 to be verified.",
    "Cable leaves at the rear, strain-relieved; short cable or a certified 5 V battery pack "
    "in a tool-closed bay. Never route a cord over a cot rail.",
    "Wipe-clean PETG; no fabric, fuzz, glitter or loose fill. PC-FR / ABS-FR housing "
    "route held open for certification.",
]

PARTS = [  # id, part, bbox X x Y x Z (mm, 2D-stage estimate), nozzle
    ("H1", "hare + stalk", (155, 110, 185), "0.4"),
    ("H2", "plinth + lid", (190, 190, 24), "0.6"),
    ("H3", "puff shade", (140, 140, 142), "0.4"),
    ("S1", "dormouse + stem", (137, 115, 155), "0.4"),
    ("S2", "plinth + lid", (200, 200, 22), "0.6"),
    ("S3", "leaf + opal bud", (250, 250, 95), "0.4"),
    ("P1", "whale + tail", (209, 130, 120), "0.4"),
    ("P2", "puddle + lid", (220, 160, 18), "0.6"),
    ("P3", "bubble spout", (80, 70, 124), "0.4"),
    ("C1", "SEED shell \u00d73", (40, 40, 56), "0.4"),
]
ENVELOPE = (300, 320, 320)   # Bambu Lab published H2C build volume, both nozzles
BRIM = 5


def seed_section(x, y):
    """Common SEED module, section 1:2.5 (paper origin x, top y)."""
    s = 0.4
    cx, cy = x + 10.0, y - 16.5

    def P(px, py):
        return cx + px * s, cy + py * s

    glow(*P(0, 0), 20 * s, spread=1.9, steps=10, a=0.03, z=6)
    shape([P(*q) for q in seed_pts(0, 0)], fc=GOLD, fa=0.12, ec=GOLD, lw=0.7, z=7)
    shape([P(*q) for q in seed_pts(0, 0, 19.0, 27.0)], fc=None, ec=GOLD, lw=0.35, z=7)
    shape([P(*q) for q in rrect_pts(-6, -26, 6, -2, 1)], fc=FILL, ec=INK, lw=0.5, z=8)   # Al post
    shape([P(*q) for q in rrect_pts(-9, -2, 9, 0.6, 0.5)], fc=FILL, ec=INK, lw=0.5, z=8)  # LED board
    for ex in (-5, 0, 5):
        shape([P(*q) for q in rrect_pts(ex - 1.6, 0.6, ex + 1.6, 2.0, 0.3)], fc=GOLD, ec=GOLD, lw=0.3, z=8)
    shape([P(*q) for q in rrect_pts(-18, -36, 18, -24, 2.5)], fc=FILL, ec=INK, lw=0.6, z=8)  # collar
    line([P(-18.5, -26.5), P(18.5, -26.5)], c=GOLD, lw=0.4, z=9)                          # weld line
    shape([P(*q) for q in rrect_pts(-12, -52, 12, -36, 1.5)], fc=FILL, ec=INK, lw=0.6, z=8)  # riser
    line([P(0, -51), P(0, -3)], lw=0.4, ls=HIDDEN, alpha=0.8, z=9)
    circle(*P(15.5, -30), 1.3, fc=FILL, ec=INK, lw=0.4, z=9)                      # T10
    notes = [((0, 22), "OPAL SHELL 1.0 mm \u00b7 \u00d840 \u00d7 56"),
             ((7, 2.5), "LED BOARD \u00b7 2200 K + 1800 K, \u2265 18 mm to shell"),
             ((5, -14), "ALUMINIUM SPREADER POST"),
             ((-17, -26.5), "SHELL WELDED TO COLLAR \u2014 not openable"),
             ((16, -30), "T10 FIXING TO STEM \u00b7 tool-closed"),
             ((0, -48), "5 V LEAD IN RISER \u00b7 driver in plinth")]
    tx = x + 24.0
    for k, ((px, py), s_) in enumerate(notes):
        ty = y - 3.0 - k * 4.0
        line([P(px, py), (tx - 1.2, ty + 0.6)], c=MUTED, lw=0.3, z=9)
        circle(*P(px, py), 0.35, fc=MUTED, ec=None, z=10)
        T(tx, ty, s_, MONO, 4.5, INK, z=10)
    return cy + (-52) * s


def sidebar(x, y, w):
    def head(yh, s):
        T(x, yh, s, MONO, 5.9, GOLD, track=0.32)
        ax.plot([x, x + w], [yh - 1.6, yh - 1.6], color=GOLD, lw=0.3, alpha=0.5, zorder=9)
        return yh - 5.2

    y = head(y, "WHY THIS SERIES")
    y = para(x, y, "The nursery favourite \u2014 a friend sitting up with its light held high \u2014 "
                   "rebuilt for the printer. Three calm animals share one sealed light engine; each "
                   "holds a single airy shade grown from its own world (a seed-head, a leaf, a "
                   "breath of bubbles) so warm light is filtered by geometry, not hidden behind "
                   "fabric. Colour, faces and foot pads are fused in the print; plinths are low "
                   "and weighted.", w, SANS, 5.85) - 3.2

    y = head(y, "SAFETY SPINE \u00b7 ALL THREE")
    T(x, y + 0.6, "Design targets for testing \u2014 never certified facts.", SANS, 5.2, MUTED,
      style="italic")
    y -= 3.6
    for i, s in enumerate(SIDEBAR_SAFETY):
        T(x, y, f"{i + 1:02d}", MONO, 5.4, GOLD)
        y = para(x + 5.6, y, s, w - 5.6, SANS, 5.55, lh=1.36) - 1.0
    y = para(x, y - 0.5, "Not certified. Not a toy, sleep or medical device. Real use needs "
                         "formal testing to the luminaire and toy-safety standards of the "
                         "destination market, plus adult supervision.", w, SANS, 5.2,
             color=MUTED, style="italic") - 3.0

    y = head(y, "H2C ROUTE")
    y = para(x, y, "Bambu Lab published envelope: 300 \u00d7 320 \u00d7 320 mm with both nozzles "
                   "(325 \u00d7 320 \u00d7 325 left only). Three jobs per friend plus one shared "
                   "SEED job; Vortek hotends carry body colours, faces and pads in-print "
                   "(\u2264 4 per friend, no paint or decals). 0.4 mm nozzle at 0.16\u20130.20 mm "
                   "for bodies and shades; 0.6 mm at 0.20 mm for plinths and lids. BVOH only under "
                   "the Sprout canopy and two offset Puddle bubbles; no supports on visible faces. "
                   "PETG prototypes, chamber cool and vented; 65 \u00b0C chamber + 350 \u00b0C "
                   "hotend kept for a PC-FR / ABS-FR housing path.", w, SANS, 5.5, lh=1.36) - 3.0

    y = head(y, "PART FIT \u00b7 DUAL ENVELOPE + 5 mm BRIM")
    cols = [0, 6.5, 30.5, 57.5, 70.5]
    for cx_, s in zip(cols, ["ID", "PART", "X \u00d7 Y \u00d7 Z", "NOZ", "FIT"]):
        T(x + cx_, y, s, MONO, 4.7, MUTED)
    y -= 3.2
    for pid, name, (bx, by, bz), noz in PARTS:
        fit = (bz <= ENVELOPE[2]) and (
            (bx + 2 * BRIM <= ENVELOPE[0] and by + 2 * BRIM <= ENVELOPE[1])
            or (by + 2 * BRIM <= ENVELOPE[0] and bx + 2 * BRIM <= ENVELOPE[1]))
        T(x + cols[0], y, pid, MONO, 5.0, GOLD)
        T(x + cols[1], y, name, MONO, 5.0, INK)
        T(x + cols[2], y, f"{bx}\u00d7{by}\u00d7{bz}", MONO, 5.0, INK)
        T(x + cols[3], y, noz, MONO, 5.0, INK)
        T(x + cols[4], y, "\u2713" if fit else "\u2717", MONO, 5.4, GOLD if fit else "#E98A6B")
        y -= 2.95
    T(x, y - 0.3, "Bounding boxes are 2D-stage estimates; confirm in the slicer.", SANS, 5.0,
      MUTED, style="italic")
    y -= 6.6

    y = head(y, "SEED MODULE \u00b7 COMMON \u00b7 SECTION 1:2.5")
    yb = seed_section(x, y)
    para(x, yb - 3.2, "Hand estimate: ~1.1 W of heat over ~6 400 mm\u00b2 of shell \u2248 +13\u201316 K "
                      "at full output \u2014 tight against 40 \u00b0C. Verify; derate to ~1.0 W or "
                      "enlarge the shell if needed.", w, SANS, 5.0, lh=1.32, color=MUTED, style="italic")
    return y


def build(out_dir, dpi):
    sheet()
    table_y = 100.0
    table_line(table_y, 13.0, 313.0)

    LH, LS, LP = Lamp(57.0, table_y), Lamp(164.0, table_y), Lamp(268.0, table_y)
    draw_hush(LH)
    draw_sprout(LS)
    draw_puddle(LP)

    # ---------------- dimensions ----------------
    hc = HUSH["cx"]
    dim_v(LH.x(-110), LH.y(0), LH.y(290), "290", ext=[(LH.x(-95), LH.y(0)), (LH.x(hc), LH.y(290))])
    dim_h(LH.x(-95), LH.x(95), LH.y(-13), "\u00d8190", ext=[(LH.x(-95), LH.y(9)), (LH.x(95), LH.y(9))],
          above=False)
    dim_h(LH.x(hc - 70), LH.x(hc + 70), LH.y(302), "\u00d8140 SHADE",
          ext=[(LH.x(hc - 70), LH.y(226)), (LH.x(hc + 70), LH.y(226))])
    dim_v(LS.x(-140), LS.y(0), LS.y(270), "270", ext=[(LS.x(-100), LS.y(0)), (LS.x(-8), LS.y(270))])
    dim_h(LS.x(-125), LS.x(125), LS.y(283), "\u00d8250 LEAF",
          ext=[(LS.x(-125), LS.y(196)), (LS.x(125), LS.y(196))])
    dim_h(LS.x(-100), LS.x(100), LS.y(-13), "\u00d8200", ext=[(LS.x(-100), LS.y(9)), (LS.x(100), LS.y(9))],
          above=False)
    dim_v(LP.x(-124), LP.y(0), LP.y(260), "260", ext=[(LP.x(-110), LP.y(0)), (LP.x(15), LP.y(260))])
    dim_h(LP.x(-110), LP.x(110), LP.y(-13), "220  (160 DEEP)",
          ext=[(LP.x(-110), LP.y(8)), (LP.x(110), LP.y(8))], above=False)
    dim_v(LP.x(58), LP.y(136), LP.y(260), "124", ext=[(LP.x(19), LP.y(136)), (LP.x(30), LP.y(260))])

    # ---------------- callouts ----------------
    callout(LH.x(-71), LH.y(184), LH.x(-104), LH.y(316), ["TOUCH EAR \u00b7 sealed pad"], side="right")
    callout(LH.x(44), LH.y(236), LH.x(108), LH.y(268), ["OPAL SEED \u00d840", "1.0 mm \u00b7 sealed"])
    callout(LH.x(33), LH.y(117), LH.x(108), LH.y(150), ["PAW FUSED", "to stalk \u00d828"])
    callout(LH.x(-18), LH.y(30), LH.x(108), LH.y(64), ["FOOT PADS", "in-print blush"])
    callout(LH.x(76), LH.y(9.5), LH.x(108), LH.y(30), ["BALLAST \u00b7 TPU", "USB-C rear"])

    callout(LS.x(-62), LS.y(236), LS.x(-150), LS.y(300), ["10 VEINS \u00b7 PLEATS"], side="left")
    callout(LS.x(-24), LS.y(172), LS.x(-150), LS.y(160), ["PAWS GRIP", "COLLAR"], side="left")
    callout(LS.x(22), LS.y(190), LS.x(128), LS.y(168), ["OPAL BUD", "SEED inside"])
    callout(LS.x(9), LS.y(158), LS.x(128), LS.y(134), ["STEM \u00d830", "behind body"])
    callout(LS.x(81), LS.y(59), LS.x(128), LS.y(84), ["TAIL TIP", "touch to step"])
    callout(LS.x(26), LS.y(30), LS.x(128), LS.y(46), ["FOOT PADS"])

    callout(LP.x(10), LP.y(114), LP.x(104), LP.y(146), ["TAP BROW"])
    callout(LP.x(34), LP.y(236), LP.x(102), LP.y(252), ["5 BUBBLES", "1.4 opal"])
    callout(LP.x(103), LP.y(52), LP.x(106), LP.y(74), ["CURLED TAIL", "R8, fused"])
    callout(LP.x(99), LP.y(112), LP.x(104), LP.y(122), ["FLIPPER R8"], dot=True)

    # ---------------- detail bubbles ----------------
    br = 18.0
    bA = (LH.x(hc) - 16, 229.0)
    bB = (LS.x(0) - 22, 229.0)
    bC = (LP.x(0) + 26, 229.0)
    detail_A(*bA, br)
    detail_B(*bB, br)
    detail_C(*bC, br)
    detail_marker(LH.x(hc), LH.y(HUSH["cy"]), 9.0, "A", *bA, br)
    detail_marker(LS.x(-48), LS.y(spr_z(66) - 4), 6.5, "B", *bB, br)
    detail_marker(LP.x(3), LP.y(202), 6.0, "C", *bC, br)

    # ---------------- concept text blocks ----------------
    ty = 81.5
    concept_block(15.0, ty, "01", "Hush", "moon hare \u00b7 dandelion clock",
                  "A moon hare sits up and holds a dandelion clock gone to seed; the seed-head is the light.",
                  [("SIZE", "\u00d8190 plinth \u00d7 H 290 \u00b7 shade \u00d8140 \u00b7 stalk \u00d828"),
                   ("SHADE", "12 fused radial petals, 1.2 mm opal PETG with rounded beads, around the "
                             "opal seed; bays \u2265 14 mm; open crown vents warm air"),
                   ("LIGHT", "SEED \u2264 1.5 W \u00b7 2200 K CRI 90+ \u00b7 1800 K amber; stroke the "
                             "ear: 100 / 30 / 1 % / amber / off"),
                   ("H2C", "3 jobs \u00b7 hare + stalk oat / blush / cocoa (0.4) \u00b7 plinth oat + "
                           "TPU (0.6) \u00b7 puff opal, upright, no supports (0.4)"),
                   ("GLOW", "Starburst halo: petal edges catch the light, bays breathe it out.")])
    concept_block(117.0, ty, "02", "Sprout", "dormouse \u00b7 leaf umbrella",
                  "A dormouse sits up and holds a pleated leaf like an umbrella; a warm bud glows beneath it.",
                  [("SIZE", "\u00d8200 plinth \u00d7 H 270 \u00b7 leaf \u00d8250 \u00b7 stem \u00d830"),
                   ("SHADE", "Peltate leaf, 1.8 mm translucent sage PETG; 10 raised veins (3 mm) pleat "
                             "and stiffen it; 4 air slits 40 \u00d7 14 mm, R7 ends"),
                   ("LIGHT", "SEED inside an opal bud under the leaf hub; 2200 K / 1800 K amber; "
                             "touch the tail tip to step"),
                   ("H2C", "3 jobs \u00b7 dormouse + stem cream / caramel (0.4) \u00b7 plinth caramel "
                           "+ TPU (0.6) \u00b7 leaf sage + opal bud, BVOH under canopy only (0.4)"),
                   ("GLOW", "Dappled: green-gold leaf above, a warm pool on the friend below.")])
    concept_block(219.0, ty, "03", "Puddle", "baby whale \u00b7 bubble spout",
                  "A baby whale sits up on its curled tail and blows a column of fused bubbles of light.",
                  [("SIZE", "220 \u00d7 160 puddle \u00d7 H 260 \u00b7 spout 124 high"),
                   ("SHADE", "5 fused bubbles, 1.4 mm opal PETG, necks \u2265 22 mm, R6 crevices; the "
                             "opal seed sits in the lowest bubble"),
                   ("LIGHT", "SEED \u2264 1.5 W \u00b7 2200 K / 1800 K amber; tap the brow: "
                             "100 / 30 / 1 % / amber / off"),
                   ("H2C", "3 jobs \u00b7 whale deep teal / bone (0.4) \u00b7 puddle sand + TPU "
                           "(0.6) \u00b7 spout opal, BVOH under 2 offset bubbles (0.4)"),
                   ("GLOW", "Rising column: brightest low, fading to a pale crown.")])

    sidebar(323.0, 248.0, 82.0)
    title_block()

    os.makedirs(out_dir, exist_ok=True)
    pdf = os.path.join(out_dir, "P1_Night_Friends_A3.pdf")
    png = os.path.join(out_dir, "P1_Night_Friends_A3.png")
    meta = {"Title": "P1 Night Friends - A3 blueprint addendum (REV B, H2C edition)",
            "Subject": "Afterglow / Organic Air series - paediatric nightlights - 2D concept stage",
            "Keywords": "nightlight, blueprint, Bambu Lab H2C, concept"}
    fig.savefig(pdf, facecolor=BG, metadata=meta)
    fig.savefig(png, dpi=dpi, facecolor=BG)
    return pdf, png


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="P1 Night Friends A3 blueprint generator")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()
    pdf, png = build(a.out, a.dpi)
    print(f"fonts: serif={SERIF}  sans={SANS}  mono={MONO}")
    print("design-rule checks (2D clearances; true 3D clearance is >= these):")
    for c in CHECKS:
        print("  " + c)
    print(pdf)
    print(png)
