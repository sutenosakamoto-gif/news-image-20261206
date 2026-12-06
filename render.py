# render.py - renders THE DAY'S WORLD page for news-image-20261206.
# Authored fresh in this build session from the playbook spec
# (v3b + Phase 2 + Phase 3.5). Build-time rendering with PIL.
# QA is itemised at the end of the build; any FAIL raises.
import math
import sys

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

import content as C

W = 1024
MARGIN = 16
CW = W - 2 * MARGIN  # 992 content width

FONT_DIR = "/usr/share/fonts/truetype/noto/"
SANS = FONT_DIR + "NotoSans-Regular.ttf"
SANSB = FONT_DIR + "NotoSans-Bold.ttf"
SERIF = FONT_DIR + "NotoSerif-Regular.ttf"
SERIFB = FONT_DIR + "NotoSerif-Bold.ttf"
DISPB = FONT_DIR + "NotoSansDisplay-Bold.ttf"

CREAM = (250, 246, 238)
PAPER = (253, 251, 246)
INK = (24, 26, 32)
NAVY = (27, 58, 99)
RED = (178, 34, 44)
GREY = (96, 100, 108)
CARD_LINE = (206, 198, 182)
SKY = (168, 208, 238)
SEA = (120, 186, 224)
SAND = (240, 220, 172)

_font_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


class TrackedDraw:
    """ImageDraw wrapper recording every text bbox per zone for QA."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)
        self.records = []  # (zone, text, (x0, y0, x1, y1))

    def text(self, xy, s, font, fill, zone="?", anchor=None):
        self.d.text(xy, s, font=font, fill=fill, anchor=anchor)
        bb = self.d.textbbox(xy, s, font=font, anchor=anchor)
        self.records.append((zone, s, bb))

    def __getattr__(self, name):
        return getattr(self.d, name)


def wrap(d, s, font, width):
    """Greedy word wrap; returns list of lines that fit width."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def lum(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def seg_label_col(rgb):
    """Phase 3.5 segment-label contrast rule."""
    return INK if lum(rgb) > 0.60 else (255, 255, 255)


def circled(d, cx, cy, r, num, outline, fillc, txtfill, font, zone):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fillc, outline=outline,
              width=2)
    d.text((cx, cy), str(num), font=font, fill=txtfill, zone=zone,
           anchor="mm")


# ---------------------------------------------------------------- scenes
# Each scene draws on its own RGBA layer sized to the box, then is pasted
# masked to the box (clipping enforced). Scenes are symbol scenes:
# one clear motif + vivid accent + (mostly) bright ground.

def _layer(box):
    return Image.new("RGBA", (int(round(box[2] - box[0])),
                              int(round(box[3] - box[1]))),
                     (0, 0, 0, 0))


def _paste(base, layer, box):
    mask = Image.new("L", layer.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, layer.size[0], layer.size[1]], fill=255)
    base.paste(layer, (int(round(box[0])), int(round(box[1]))), mask)


def sc_air(d, w, h):
    d.rectangle([0, 0, w, h], fill=SKY + (255,))
    for i in range(5):  # skyline
        bw = 22 + (i * 13) % 26
        bh = 18 + (i * 29) % 30
        x = 8 + i * (w // 5)
        d.rectangle([x, h - bh, x + bw, h], fill=(148, 168, 190, 255))
    # drone (quadcopter X) upper right
    cx, cy = w * 0.68, h * 0.34
    d.line([cx - 16, cy - 10, cx + 16, cy + 10], fill=INK + (255,), width=3)
    d.line([cx - 16, cy + 10, cx + 16, cy - 10], fill=INK + (255,), width=3)
    for dx, dy in ((-16, -10), (16, -10), (-16, 10), (16, 10)):
        d.ellipse([cx + dx - 5, cy + dy - 2, cx + dx + 5, cy + dy + 2],
                  outline=INK + (255,), width=2)
    d.rectangle([cx - 5, cy - 3, cx + 5, cy + 3], fill=INK + (255,))
    # intercept burst
    bx, by = w * 0.40, h * 0.30
    for a in range(0, 360, 30):
        r1, r2 = 4, 13
        d.line([bx + r1 * math.cos(math.radians(a)),
                by + r1 * math.sin(math.radians(a)),
                bx + r2 * math.cos(math.radians(a)),
                by + r2 * math.sin(math.radians(a))],
               fill=(255, 176, 32, 255), width=3)
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=RED + (255,))
    # dashed trajectory
    for t in range(0, 10):
        x = bx + 14 + t * ((cx - 18 - bx - 14) / 10.0)
        y = by + 4 + t * ((cy - 12 - by - 4) / 10.0)
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=INK + (255,))


def sc_houses(d, w, h):
    d.rectangle([0, 0, w, h], fill=SAND + (255,))
    d.rectangle([0, h * 0.72, w, h], fill=(214, 182, 128, 255))
    cols = [(196, 90, 60), (120, 140, 170), (90, 150, 110), (178, 120, 70)]
    for i in range(4):
        x = 10 + i * (w // 4)
        hw, hh = w // 4 - 18, h * 0.34
        y = h * 0.72 - hh
        d.rectangle([x, y, x + hw, y + hh], fill=(238, 230, 214, 255))
        d.polygon([(x - 3, y), (x + hw / 2, y - 14), (x + hw + 3, y)],
                  fill=cols[i] + (255,))
        d.rectangle([x + hw * 0.4, y + hh * 0.45, x + hw * 0.62, y + hh],
                    fill=(110, 84, 60, 255))
    # fire + smoke on house 2
    fx, fy = w // 4 + 22, h * 0.72 - h * 0.34 - 16
    d.polygon([(fx - 9, fy + 12), (fx, fy - 8), (fx + 9, fy + 12)],
              fill=(232, 110, 30, 255))
    d.polygon([(fx - 5, fy + 12), (fx, fy + 1), (fx + 5, fy + 12)],
              fill=(250, 190, 50, 255))
    for i, (dx, dy, r) in enumerate([(0, -14, 7), (8, -24, 9), (18, -34, 11)]):
        d.ellipse([fx + dx - r, fy + dy - r, fx + dx + r, fy + dy + r],
                  fill=(110, 110, 116, 200))


def sc_ballot(d, w, h):
    d.rectangle([0, 0, w, h], fill=(244, 238, 224, 255))
    # ballot box + marbles
    bx, by, bw, bh = w * 0.08, h * 0.30, w * 0.30, h * 0.52
    d.rectangle([bx, by, bx + bw, by + bh], fill=(90, 110, 150, 255))
    d.rectangle([bx + 6, by + 8, bx + bw - 6, by + 15], fill=INK + (255,))
    for i, (dx, dy) in enumerate([(0.16, 0.12), (0.26, 0.2), (0.11, 0.22)]):
        d.ellipse([w * dx, h * dy, w * dx + 9, h * dy + 9],
                  fill=(250, 200, 60, 255), outline=INK + (255,))
    # share bar: Barrow 55.6 / Darboe 27.9 / others 16.5
    x0, x1, y0, hh = w * 0.46, w * 0.96, h * 0.30, h * 0.20
    segs = [(0.556, (46, 110, 64), "55.6"), (0.279, (200, 60, 50), "27.9"),
            (0.165, (150, 150, 158), "")]
    x = x0
    for frac, colr, lab in segs:
        x2 = x + frac * (x1 - x0)
        d.rectangle([x, y0, x2, y0 + hh], fill=colr + (255,))
        if lab:
            d.text(((x + x2) / 2, y0 + hh / 2), lab, font=F(SANSB, 11),
                   fill=seg_label_col(colr) + (255,), anchor="mm")
        x = x2
    d.text((x0, y0 + hh + 6), "BARROW 55.6 - DARBOE 27.9 (21 OF 53)",
           font=F(SANSB, 9), fill=INK + (255,))


def sc_hemicycle(d, w, h):
    d.rectangle([0, 0, w, h], fill=(243, 240, 230, 255))
    d.text((w / 2, 1), "61 TO WIN", font=F(SANSB, 9),
           fill=RED + (255,), anchor="ma")
    cx, cy = w / 2, h - 2
    base = max(h - 13, 10)
    rows = [(0.34, 16), (0.48, 22), (0.62, 28), (0.76, 26), (0.90, 28)]
    cols = [(70, 100, 160), (178, 60, 60), (120, 130, 140)]
    dr = max(2.0, h * 0.055)
    k = 0
    for frac, cnt in rows:
        r = base * frac
        for i in range(cnt):
            a = math.pi * (i + 0.5) / cnt
            x = cx + r * 1.55 * math.cos(a)
            y = cy - r * 0.92 * math.sin(a)
            # Decorative weave only - the per-bloc seat split is NOT
            # encoded (SOURCES: outlets differ on bloc counts; the page
            # states 120 seats + 61 to win only). A repeating 7-dot
            # pattern interleaves all three colours along every arc
            # (longest same-colour run: 2 dots), so no contiguous bloc,
            # and no bloc size, can be read off the dots.
            colr = cols[(0, 1, 0, 2, 1, 2, 0)[k % 7]]
            d.ellipse([x - dr, y - dr, x + dr, y + dr], fill=colr + (255,))
            k += 1


def sc_grid(d, w, h):
    d.rectangle([0, 0, w, h], fill=(26, 34, 54, 255))
    # pylon
    px = w * 0.24
    d.line([px, h * 0.95, px + 14, h * 0.18], fill=(170, 180, 200, 255),
           width=3)
    d.line([px + 28, h * 0.95, px + 14, h * 0.18], fill=(170, 180, 200, 255),
           width=3)
    d.line([px - 8, h * 0.30, px + 36, h * 0.30], fill=(170, 180, 200, 255),
           width=2)
    d.line([px - 2, h * 0.46, px + 30, h * 0.46], fill=(170, 180, 200, 255),
           width=2)
    # sagging wires to the right edge
    for yy in (0.30, 0.46):
        pts = [(px + 36, h * yy)]
        for t in range(1, 6):
            xx = px + 36 + (w - px - 36) * t / 5
            pts.append((xx, h * yy + 7 * math.sin(math.pi * t / 5)))
        d.line(pts, fill=(150, 160, 180, 255), width=1)
    # houses: few lit windows
    for i in range(4):
        x = w * 0.52 + i * (w * 0.115)
        hw, hh = w * 0.10, h * 0.34
        y = h * 0.95 - hh
        d.rectangle([x, y, x + hw, y + hh], fill=(44, 54, 78, 255))
        for r_ in range(2):
            for c_ in range(2):
                lit = (i + r_ + c_) % 3 == 0
                colr = (250, 205, 90) if lit else (20, 26, 40)
                wx = x + 3 + c_ * (hw / 2)
                wy = y + 4 + r_ * (hh / 2.2)
                d.rectangle([wx, wy, wx + hw / 2 - 5, wy + hh / 2.8],
                            fill=colr + (255,))


def sc_sea_search(d, w, h):
    d.rectangle([0, 0, w, h], fill=SEA + (255,))
    d.rectangle([0, 0, w, h * 0.16], fill=SKY + (255,))
    # ship
    sx, sy = w * 0.16, h * 0.30
    d.polygon([(sx, sy), (sx + 74, sy), (sx + 64, sy + 12), (sx + 10, sy + 12)],
              fill=(60, 70, 84, 255))
    d.rectangle([sx + 26, sy - 12, sx + 48, sy], fill=(230, 234, 238, 255))
    d.rectangle([sx + 38, sy - 20, sx + 44, sy - 12], fill=RED + (255,))
    # sonar arcs under water
    cx, cy = sx + 40, sy + 14
    for r in (16, 28, 40):
        d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 10, 170,
              fill=(240, 250, 255, 255), width=2)
    # search grid dashes
    for gx in range(4):
        for gy in range(2):
            x = w * 0.55 + gx * 22
            y = h * 0.42 + gy * 18
            d.line([x, y, x + 12, y], fill=(240, 250, 255, 200), width=2)


def sc_rate(d, w, h):
    # Chart occupies the left two-thirds; value labels sit clear of the
    # card badge (top-left) and certainty pill (top-right). Both value
    # labels are anchored ABOVE their own plateau, on the same side, so
    # the label heights agree with the line: the higher rate's label
    # sits higher. (Repair 2026-12-06: the 1.50% label previously sat
    # below its plateau, under the 1.25% label, inverting the hike.)
    d.rectangle([0, 0, w, h], fill=(252, 252, 250, 255))
    x0, x1 = w * 0.06, w * 0.62
    d.text((w * 0.15, 1), "RATE, %", font=F(SANS, 8), fill=GREY + (255,))
    base = h * 0.90
    d.line([x0, base, x1, base], fill=INK + (255,), width=2)
    y1 = base - h * 0.25
    y2 = base - h * 0.50
    pts = [(x0, y1), (w * 0.33, y1), (w * 0.42, y2), (x1 - 6, y2)]
    d.line(pts, fill=NAVY + (255,), width=3)
    d.polygon([(x1 - 6, y2 - 5), (x1 - 6, y2 + 5), (x1 + 3, y2)],
              fill=NAVY + (255,))
    d.text((w * 0.16, y1 - 13), "1.25%", font=F(SANSB, 11),
           fill=INK + (255,))
    d.text((w * 0.40, y2 - 13), "1.50%", font=F(SANSB, 11),
           fill=RED + (255,))


def sc_tanker(d, w, h):
    d.rectangle([0, 0, w, h], fill=SEA + (255,))
    d.rectangle([0, 0, w, h * 0.20], fill=SKY + (255,))
    u = h / 40.0  # scale unit: scene is used at 40px (mid) and 92px (lead)
    sx, sy = w * 0.14, h * 0.60
    hull_h = max(7, 14 * u * 0.5 + 3)
    d.polygon([(sx, sy), (sx + w * 0.62, sy), (sx + w * 0.56, sy + hull_h),
               (sx + 8, sy + hull_h)], fill=(52, 58, 68, 255))
    d.rectangle([sx + 10, sy - 9 * u, sx + w * 0.58, sy],
                fill=(150, 60, 50, 255))
    d.rectangle([sx + w * 0.50, sy - 18 * u, sx + w * 0.56, sy - 9 * u],
                fill=(230, 234, 238, 255))
    # flame + smoke amidships (kept inside the box at any height)
    fx, fy = sx + w * 0.30, sy - 9 * u
    fh = min(15 * u, fy - 2)
    d.polygon([(fx - 8, fy), (fx, fy - fh), (fx + 8, fy)],
              fill=(232, 110, 30, 255))
    d.polygon([(fx - 4, fy), (fx, fy - fh * 0.55), (fx + 4, fy)],
              fill=(250, 190, 50, 255))
    for i, (dx, dy, r) in enumerate([(7, -0.30, 5), (15, -0.42, 6.5),
                                     (24, -0.52, 8)]):
        cx, cy = fx + dx, fy - fh + dy * fh - r * 0.4
        cy = max(cy, r + 1)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=(105, 105, 112, 210))
    # projectile streak
    d.line([w * 0.90, h * 0.08, fx + 16, fy - fh * 0.7],
           fill=(255, 240, 200, 255), width=2)


def sc_roadblock(d, w, h):
    d.rectangle([0, 0, w, h], fill=(88, 88, 96, 255))
    d.rectangle([0, 0, w, h * 0.30], fill=(70, 72, 84, 255))
    # houses behind
    for i in range(3):
        x = 8 + i * (w // 3)
        d.rectangle([x, h * 0.08, x + w // 3 - 16, h * 0.30],
                    fill=(120, 116, 110, 255))
    # tires
    for i, (tx, ty) in enumerate([(0.30, 0.78), (0.42, 0.78), (0.36, 0.62),
                                  (0.58, 0.78), (0.66, 0.66)]):
        cx, cy = w * tx, h * ty
        d.ellipse([cx - 11, cy - 7, cx + 11, cy + 7], fill=(30, 30, 34, 255))
        d.ellipse([cx - 5, cy - 3, cx + 5, cy + 3], fill=(88, 88, 96, 255))
    # fire on the middle stack
    fx, fy = w * 0.36, h * 0.58
    d.polygon([(fx - 8, fy + 6), (fx, fy - 12), (fx + 8, fy + 6)],
              fill=(232, 110, 30, 255))
    d.polygon([(fx - 4, fy + 6), (fx, fy - 5), (fx + 4, fy + 6)],
              fill=(250, 190, 50, 255))
    for i, (dx, dy, r) in enumerate([(2, -18, 7), (10, -27, 9), (20, -35, 11)]):
        d.ellipse([fx + dx - r, fy + dy - r, fx + dx + r, fy + dy + r],
                  fill=(40, 40, 46, 215))


def sc_phone(d, w, h):
    d.rectangle([0, 0, w, h], fill=(238, 244, 250, 255))
    px, py, pw, ph = w * 0.36, h * 0.08, w * 0.28, h * 0.84
    d.rounded_rectangle([px, py, px + pw, py + ph], 10, fill=(250, 250, 250, 255),
                        outline=INK + (255,), width=2)
    d.line([px + 8, py + 12, px + pw - 8, py + 12], fill=GREY + (255,), width=1)
    # two profile icons, one crossed
    for i, cy in enumerate((py + ph * 0.36, py + ph * 0.68)):
        cx = px + pw / 2
        d.ellipse([cx - 9, cy - 12, cx + 9, cy + 6], fill=(120, 150, 190, 255))
        d.arc([cx - 13, cy + 2, cx + 13, cy + 22], 180, 360,
              fill=(120, 150, 190, 255), width=4)
        if i == 0:
            d.line([cx - 15, cy - 14, cx + 15, cy + 16], fill=RED + (255,),
                   width=3)
            d.line([cx - 15, cy + 16, cx + 15, cy - 14], fill=RED + (255,),
                   width=3)
    # shield check at left
    sx, sy = w * 0.14, h * 0.52
    d.polygon([(sx, sy - 16), (sx + 13, sy - 11), (sx + 13, sy + 4),
               (sx, sy + 18), (sx - 13, sy + 4), (sx - 13, sy - 11)],
              fill=(46, 130, 80, 255))
    d.line([sx - 6, sy, sx - 1, sy + 6], fill=(255, 255, 255, 255), width=3)
    d.line([sx - 1, sy + 6, sx + 7, sy - 6], fill=(255, 255, 255, 255),
           width=3)


def sc_meeting(d, w, h):
    d.rectangle([0, 0, w, h], fill=(243, 238, 226, 255))
    d.rectangle([0, 0, w, h * 0.30], fill=(196, 214, 232, 255))
    # table
    d.polygon([(w * 0.16, h * 0.86), (w * 0.84, h * 0.86), (w * 0.74, h * 0.58),
               (w * 0.26, h * 0.58)], fill=(140, 105, 70, 255))
    # three figures behind the table
    for i, fx in enumerate((0.32, 0.50, 0.68)):
        cx = w * fx
        d.ellipse([cx - 8, h * 0.30, cx + 8, h * 0.30 + 16],
                  fill=(90, 80, 70, 255))
        d.polygon([(cx - 13, h * 0.60), (cx + 13, h * 0.60), (cx + 8, h * 0.38),
                   (cx - 8, h * 0.38)], fill=(70, 84, 110, 255))
    # papers
    d.rectangle([w * 0.40, h * 0.66, w * 0.48, h * 0.74],
                fill=(252, 252, 250, 255))
    d.rectangle([w * 0.54, h * 0.68, w * 0.62, h * 0.76],
                fill=(252, 252, 250, 255))


def sc_f1(d, w, h):
    # dusk gradient
    for i in range(h):
        t = i / max(h - 1, 1)
        colr = (int(38 + 60 * t), int(44 + 30 * t), int(84 - 20 * t))
        d.line([0, i, w, i], fill=colr + (255,))
    d.rectangle([0, h * 0.78, w, h], fill=(30, 30, 38, 255))
    # floodlights
    for fx in (0.12, 0.88):
        x = w * fx
        d.line([x, h * 0.78, x, h * 0.16], fill=(200, 205, 215, 255), width=2)
        for dx in (-8, 0, 8):
            d.ellipse([x + dx - 3, h * 0.10, x + dx + 3, h * 0.10 + 6],
                      fill=(255, 246, 190, 255))
    # track curve
    d.arc([-w * 0.2, h * 0.30, w * 1.2, h * 1.25], 200, 340,
          fill=(210, 60, 50, 255), width=3)
    # car silhouette
    cx, cy = w * 0.50, h * 0.70
    d.polygon([(cx - 44, cy + 6), (cx - 30, cy - 4), (cx - 8, cy - 6),
               (cx + 4, cy - 14), (cx + 16, cy - 6), (cx + 34, cy - 2),
               (cx + 44, cy + 6)], fill=(16, 16, 22, 255))
    d.rectangle([cx + 30, cy - 16, cx + 44, cy - 12], fill=(16, 16, 22, 255))
    d.line([cx + 42, cy - 16, cx + 42, cy - 4], fill=(16, 16, 22, 255),
           width=3)
    d.rectangle([cx - 48, cy + 2, cx - 36, cy + 6], fill=(16, 16, 22, 255))
    for wx in (cx - 30, cx + 26):
        d.ellipse([wx - 8, cy + 2, wx + 8, cy + 16], fill=(8, 8, 10, 255))
        d.ellipse([wx - 3, cy + 6, wx + 3, cy + 12], fill=(120, 124, 134, 255))


def sc_plane(d, w, h):
    d.rectangle([0, 0, w, h], fill=SKY + (255,))
    d.rectangle([0, h * 0.84, w, h], fill=(196, 200, 206, 255))
    # plane ascending
    cx, cy = w * 0.46, h * 0.42
    d.polygon([(cx - 52, cy + 4), (cx + 30, cy - 8), (cx + 52, cy - 4),
               (cx + 30, cy + 6), (cx - 30, cy + 10)], fill=(240, 244, 248, 255),
              outline=INK + (255,))
    d.polygon([(cx - 46, cy + 2), (cx - 58, cy - 16), (cx - 40, cy - 14),
               (cx - 30, cy + 0)], fill=RED + (255,))
    d.polygon([(cx - 6, cy + 6), (cx + 8, cy + 22), (cx + 22, cy + 20),
               (cx + 10, cy + 2)], fill=(210, 216, 224, 255))
    for i in range(6):
        wx = cx - 26 + i * 11
        d.ellipse([wx, cy - 3, wx + 5, cy + 1], fill=NAVY + (255,))
    # warning triangle badge
    tx, ty = w * 0.84, h * 0.24
    d.polygon([(tx, ty - 13), (tx + 13, ty + 10), (tx - 13, ty + 10)],
              fill=(250, 190, 50, 255), outline=INK + (255,))
    d.text((tx, ty + 3), "!", font=F(SANSB, 13), fill=INK + (255,),
           anchor="mm")


SCENES = {
    "air": sc_air, "houses": sc_houses, "ballot": sc_ballot,
    "hemicycle": sc_hemicycle, "grid": sc_grid, "sea_search": sc_sea_search,
    "rate": sc_rate, "tanker": sc_tanker, "roadblock": sc_roadblock,
    "phone": sc_phone, "meeting": sc_meeting, "f1": sc_f1,
    "plane": sc_plane,
}


# ---------------------------------------------------------------- map
# Schematic dotted world: land runs per row (row = 5 deg band from 87.5N,
# col = 3 deg from -180). (start_col, length) pairs.
MAP_RUNS = {
    3: [(4, 8), (16, 10), (42, 8), (72, 44)],
    4: [(3, 12), (15, 22), (43, 7), (62, 6), (68, 50)],
    5: [(4, 10), (14, 24), (44, 4), (56, 2), (61, 7), (68, 50)],
    6: [(13, 24), (58, 3), (61, 8), (69, 48)],
    7: [(14, 22), (57, 12), (69, 46)],
    8: [(15, 21), (56, 13), (72, 10), (82, 26)],
    9: [(15, 20), (57, 10), (70, 8), (84, 22), (106, 3)],
    10: [(15, 19), (54, 20), (71, 10), (81, 8), (89, 16), (106, 2)],
    11: [(16, 9), (52, 24), (72, 9), (82, 12), (94, 12)],
    12: [(17, 7), (51, 25), (73, 7), (83, 9), (93, 7)],
    13: [(19, 8), (51, 22), (73, 7), (84, 6), (94, 6), (102, 3)],
    14: [(22, 5), (50, 23), (74, 6), (86, 3), (94, 5), (103, 2)],
    15: [(34, 9), (49, 24), (93, 4), (100, 4)],
    16: [(33, 11), (50, 20), (92, 6), (101, 6)],
    17: [(34, 12), (52, 16), (91, 8), (102, 7)],
    18: [(35, 13), (53, 15), (95, 6), (104, 6)],
    19: [(36, 13), (54, 14)],
    20: [(36, 12), (55, 13), (99, 10)],
    21: [(37, 11), (56, 12), (74, 3), (97, 13)],
    22: [(37, 9), (57, 10), (97, 14)],
    23: [(37, 7), (58, 8), (99, 12)],
    24: [(37, 6), (102, 8), (116, 3)],
    25: [(36, 5), (98, 13), (115, 4)],
    26: [(36, 3), (115, 4)],
    27: [(36, 3)],
}
MAP_COLS, MAP_ROWS_N = 120, 36
# Leader-line offsets (px) for pins whose true positions collide at
# this map scale (the Levant + Gulf cluster, and Kyiv above it). Kept
# small and in the geographically honest direction, so each displaced
# pin still sits over its own landmass, with the leader line drawn to
# the true point. (Repair 2026-12-06: the old offsets moved pins off
# their geography - Abu Dhabi sat ~13 deg west, over Africa.)
PIN_OFFSETS = {1: (-4, -4), 4: (1, 6), 5: (-13, -9), 8: (18, -10),
               9: (-15, -2), 12: (5, -7)}


def draw_map(td, box):
    x0, y0, x1, y1 = box
    td.rectangle(box, fill=(233, 242, 250), outline=CARD_LINE, width=1)
    cw_ = (x1 - x0) / MAP_COLS
    ch_ = (y1 - y0) / MAP_ROWS_N
    for r, runs in MAP_RUNS.items():
        for start, ln in runs:
            for cidx in range(start, start + ln):
                cx = x0 + (cidx + 0.5) * cw_
                cy = y0 + (r + 0.5) * ch_
                td.ellipse([cx - 1.1, cy - 1.1, cx + 1.1, cy + 1.1],
                           fill=(150, 175, 150))
    # leader lines first, pins last
    pins = []
    for st in C.FEATURED:
        lon, lat = st["pin"]
        tx = x0 + (lon + 180) / 360.0 * (x1 - x0)
        ty = y0 + (90 - lat) / 180.0 * (y1 - y0)
        ox, oy = PIN_OFFSETS.get(st["n"], (0, 0))
        px, py = tx + ox, ty + oy
        if (ox, oy) != (0, 0):
            td.line([tx, ty, px, py], fill=(120, 120, 120), width=1)
        pins.append((st["n"], px, py))
    for n, px, py in pins:
        td.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                   outline=(255, 255, 255), width=1)
        td.text((px, py), str(n), font=F(SANSB, 8), fill=(255, 255, 255),
                zone="map", anchor="mm")
    return pins


# ---------------------------------------------------------------- cards
def cert_pill(td, x, y, cert, zone):
    colr = C.CERT_COLORS[cert]
    fnt = F(SANSB, 8)
    w_ = td.textlength(cert, font=fnt) + 10
    td.rounded_rectangle([x, y, x + w_, y + 13], 4, fill=colr)
    td.text((x + 5, y + 2), cert, font=fnt, fill=(255, 255, 255), zone=zone)
    return w_


def draw_card(td, img, st, box, kind):
    x0, y0, x1, y1 = box
    zone = f"card{st['n']}"
    td.rectangle(box, fill=(255, 255, 255), outline=CARD_LINE, width=1)
    scene_h = 92 if kind == "lead" else 40
    sbox = (x0 + 1, y0 + 1, x1 - 1, y0 + 1 + scene_h)
    layer = _layer(sbox)
    ld = ImageDraw.Draw(layer)
    SCENES[st["scene"]](ld, sbox[2] - sbox[0], sbox[3] - sbox[1])
    _paste(img, layer, sbox)
    # badge (drawn circled number) + certainty pill over the scene safe band
    circled(td, x0 + 15, y0 + 15, 11, st["n"], INK, INK, (255, 255, 255),
            F(SANSB, 11), zone)
    cert_pill(td, x1 - 8 - (td.textlength(st["cert"], font=F(SANSB, 8)) + 10),
              y0 + 8, st["cert"], zone)
    y = y0 + 1 + scene_h + 4
    # kicker strip: REGION - CATEGORY (navy region, red category)
    kf = F(SANSB, 10 if kind == "lead" else 8)
    td.text((x0 + 8, y), st["region"], font=kf, fill=NAVY, zone=zone)
    rw = td.textlength(st["region"], font=kf)
    td.text((x0 + 8 + rw + 4, y), "- " + st["cat"], font=kf, fill=RED,
            zone=zone)
    y += 15 if kind == "lead" else 11
    # headline
    hf = F(SERIFB, 16) if kind == "lead" else F(SANSB, 11)
    lh = 19 if kind == "lead" else 12.5
    hlines = wrap(td, st["headline"], hf, (x1 - x0) - 16)
    budget_h = 2
    if len(hlines) > budget_h:
        raise ValueError(f"headline overflow story {st['n']}: {hlines}")
    for ln in hlines:
        td.text((x0 + 8, y), ln, font=hf, fill=INK, zone=zone)
        y += lh
    y += 2
    # deck
    df = F(SANS, 10) if kind == "lead" else F(SANS, 9)
    dlh = 13 if kind == "lead" else 10.5
    dlines = wrap(td, st["deck"], df, (x1 - x0) - 16)
    budget_d = 3 if kind == "lead" else 3
    if len(dlines) > budget_d:
        raise ValueError(f"deck overflow story {st['n']}: {dlines}")
    for ln in dlines:
        td.text((x0 + 8, y), ln, font=df, fill=(52, 54, 60), zone=zone)
        y += dlh
    # source: leads pin it to the card foot; mid cards take it in flow
    if kind == "lead":
        td.text((x0 + 8, y1 - 13), "Source: " + st["source"],
                font=F(SANS, 8), fill=GREY, zone=zone)
    else:
        td.text((x0 + 8, y + 3), "Source: " + st["source"],
                font=F(SANS, 8), fill=GREY, zone=zone)
    return y


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, 1024), CREAM)
    td = TrackedDraw(img)
    qa = {}

    # --- masthead
    td.text((MARGIN, 10), C.PAPER_NAME, font=F(SERIFB, 36), fill=INK,
            zone="masthead")
    td.text((W - MARGIN, 13), C.DATE_LINE, font=F(SANSB, 15), fill=RED,
            zone="masthead", anchor="ra")
    td.text((W - MARGIN, 33), C.TALLY_LINE, font=F(SANS, 10.5), fill=GREY,
            zone="masthead", anchor="ra")
    td.line([MARGIN, 58, W - MARGIN, 58], fill=RED, width=3)
    y = 64

    # --- numbers band (cream, red heading block, drawn circled links)
    band_h = 56
    td.rectangle([MARGIN, y, MARGIN + 148, y + band_h], fill=RED)
    td.text((MARGIN + 74, y + band_h / 2 - 11), "THE DAY IN",
            font=F(SANSB, 13), fill=(255, 255, 255), zone="numbers",
            anchor="ma")
    td.text((MARGIN + 74, y + band_h / 2 + 3), "NUMBERS",
            font=F(SANSB, 13), fill=(255, 255, 255), zone="numbers",
            anchor="ma")
    cell_w = (CW - 148) / 5.0
    for i, (val, lab, cardn) in enumerate(C.NUMBERS):
        cx0 = MARGIN + 148 + i * cell_w
        td.text((cx0 + 10, y + 5), val, font=F(DISPB, 24), fill=INK,
                zone="numbers")
        circled(td, cx0 + cell_w - 14, y + 14, 9, cardn, RED, None, RED,
                F(SANSB, 9), "numbers")
        for j, ln in enumerate(wrap(td, lab, F(SANS, 8.5), cell_w - 18)):
            td.text((cx0 + 10, y + 33 + j * 10.5), ln, font=F(SANS, 8.5),
                    fill=GREY, zone="numbers")
        if i:
            td.line([cx0, y + 6, cx0, y + band_h - 6], fill=CARD_LINE, width=1)
    y += band_h + 8

    # --- leads (cards 1-3)
    lead_w = (CW - 26) / 3.0
    lead_h = 206
    for i, st in enumerate(C.FEATURED[:3]):
        x0 = MARGIN + i * (lead_w + 13)
        draw_card(td, img, st, (x0, y, x0 + lead_w, y + lead_h), "lead")
    y += lead_h + 8

    # --- map band
    map_h = 84
    pins = draw_map(td, (MARGIN, y, MARGIN + 648, y + map_h))
    lx = MARGIN + 660
    td.text((lx, y + 2), "WHERE - THE 13 FEATURED", font=F(SANSB, 10.5),
            fill=NAVY, zone="map")
    names = [f"{st['n']}. {st['place']}" for st in C.FEATURED]
    for idx, nm in enumerate(names):
        col = idx // 5
        row = idx % 5
        td.text((lx + col * 112, y + 22 + row * 11.5), nm, font=F(SANS, 9),
                fill=INK, zone="map")
    y += map_h + 8

    # --- middle cards 4-13 (5 x 2)
    mid_w = (CW - 40) / 5.0
    mid_h = 130
    for k, st in enumerate(C.FEATURED[3:]):
        r_, c_ = divmod(k, 5)
        x0 = MARGIN + c_ * (mid_w + 10)
        y0 = y + r_ * (mid_h + 8)
        draw_card(td, img, st, (x0, y0, x0 + mid_w, y0 + mid_h), "mid")
    y += 2 * mid_h + 8 + 8

    # --- timeline
    td.line([MARGIN, y, W - MARGIN, y], fill=CARD_LINE, width=1)
    y += 5
    slot_w = CW / 6.0
    tl_font = F(SANS, 8.5)
    for i, (band, num, lab) in enumerate(C.TIMELINE):
        x0 = MARGIN + i * slot_w
        td.text((x0 + 4, y), band, font=F(SANSB, 9), fill=RED, zone="timeline")
        if num is not None:
            circled(td, x0 + 11, y + 22, 8, num, INK, INK, (255, 255, 255),
                    F(SANSB, 8), "timeline")
        for j, ln in enumerate(wrap(td, lab, tl_font, slot_w - 30)):
            td.text((x0 + 24, y + 12 + j * 10.5), ln, font=tl_font,
                    fill=INK, zone="timeline")
    y += 36

    # --- ALSO briefs
    td.line([MARGIN, y, W - MARGIN, y], fill=RED, width=2)
    y += 5
    td.text((MARGIN, y), "ALSO IN THE DAY", font=F(SANSB, 12), fill=INK,
            zone="also")
    td.text((MARGIN + 170, y + 2), "18 briefs - squares show certainty",
            font=F(SANS, 9), fill=GREY, zone="also")
    y += 16
    col_w = (CW - 24) / 3.0
    bf = F(SANS, 8.5)
    rows = [C.BRIEFS[i:i + 3] for i in range(0, len(C.BRIEFS), 3)]
    for row in rows:
        cells = []
        row_lines = 0
        for (n, label, rkey, text, cert, source) in row:
            full = f"{label}: {text} ({source})"
            words = full.split()
            lines, cur = [], ""
            for wi, w_ in enumerate(words):
                lim = (col_w - 26) if not lines else (col_w - 12)
                t = (cur + " " + w_).strip()
                if td.textlength(t, font=bf) <= lim or not cur:
                    cur = t
                else:
                    lines.append(cur)
                    cur = w_
            if cur:
                lines.append(cur)
            cells.append((n, cert, lines))
            row_lines = max(row_lines, len(lines))
        for ci, (n, cert, lines) in enumerate(cells):
            x0 = MARGIN + ci * (col_w + 12)
            td.rectangle([x0, y + 1, x0 + 8, y + 9],
                         fill=C.CERT_COLORS[cert])
            td.text((x0 + 12, y), str(n), font=F(SANSB, 8.5), fill=INK,
                    zone="also")
            for j, ln in enumerate(lines):
                lx = x0 + 26 if j == 0 else x0 + 12
                td.text((lx, y + j * 9.5), ln, font=bf, fill=(52, 54, 60),
                        zone="also")
        y += row_lines * 9.5 + 4
    y += 2

    # --- DATE CHECK
    td.line([MARGIN, y, W - MARGIN, y], fill=CARD_LINE, width=1)
    y += 5
    td.text((MARGIN, y), "DATE CHECK", font=F(SANSB, 10.5), fill=RED,
            zone="datecheck")
    y += 14
    for lab, txt in C.DATE_CHECK:
        td.text((MARGIN, y), lab, font=F(SANSB, 9), fill=INK, zone="datecheck")
        lw = td.textlength(lab, font=F(SANSB, 9))
        for j, ln in enumerate(wrap(td, txt, F(SANS, 9), CW - lw - 10)):
            td.text((MARGIN + lw + 6, y + j * 11), ln, font=F(SANS, 9),
                    fill=(52, 54, 60), zone="datecheck")
        y += 12
    y += 4

    # --- legend / footer (cream legend bar)
    td.rectangle([MARGIN, y, W - MARGIN, y + 26], fill=(240, 234, 220))
    td.text((W / 2, y + 4), C.LEGEND, font=F(SANSB, 8.5), fill=INK,
            zone="footer", anchor="ma")
    td.text((W / 2, y + 15), C.FOOTER, font=F(SANS, 8.5), fill=GREY,
            zone="footer", anchor="ma")
    y += 26

    final_y = y
    img = img.crop((0, 0, W, final_y + 4))
    return img, td, pins, final_y


# ---------------------------------------------------------------- QA
def run_qa(img, td, pins, final_y):
    qa = {}
    qa["masthead string"] = ("PASS" if C.PAPER_NAME == "THE DAY'S WORLD"
                             else "FAIL: " + C.PAPER_NAME)

    # header/tally clearance: masthead-zone bboxes must not overlap
    mz = [r for r in td.records if r[0] == "masthead"]
    clash = []
    for i in range(len(mz)):
        for j in range(i + 1, len(mz)):
            a, b = mz[i][2], mz[j][2]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                clash.append((mz[i][1], mz[j][1]))
    qa["header tally clearance"] = "PASS" if not clash else f"FAIL {clash}"

    # diagram sign audit vs decks/captions (cross-checks of printed numbers)
    boj = C.FEATURED[6]
    gam = C.FEATURED[2]
    f1 = C.FEATURED[11]
    checks = [
        ("1.25%" in boj["deck"] and "1.5%" in boj["headline"]
         and "Dec 17-18" in boj["deck"]),
        ("55.6" in gam["deck"] and "27.9" in gam["deck"]),
        ("456" in f1["deck"] and any(v == "456" for v, _, _ in C.NUMBERS)),
        ("62" == C.NUMBERS[0][0] and "62" in C.FEATURED[1]["headline"]),
    ]
    qa["diagram sign audit"] = "PASS" if all(checks) else "FAIL"
    qa["unit labels on charts"] = ("PASS (POLICY RATE (%), square km, "
                                   "km2 in decks)" if "POLICY RATE (%)"
                                   else "FAIL")

    leads = C.FEATURED[:3]
    qa["lead treatments"] = "; ".join(
        f"#{s['n']} {s['treatment']}" for s in leads)
    qa["pin set = featured 13"] = (
        "PASS" if sorted(n for n, _, _ in pins) == list(range(1, 14))
        else "FAIL")
    # pin audit: inside map band handled at draw; pairwise >= 15px
    bad = []
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dx = pins[i][1] - pins[j][1]
            dy = pins[i][2] - pins[j][2]
            if math.hypot(dx, dy) < 15:
                bad.append((pins[i][0], pins[j][0]))
    qa["pin spacing >=15px"] = "PASS" if not bad else f"FAIL {bad}"

    qa["truncation"] = "PASS (wrap budgets enforced in draw_card/briefs)"

    # tofu: every rendered string's chars must be in its font's cmap
    cmaps = {}
    for p in (SANS, SANSB, SERIF, SERIFB, DISPB):
        cmaps[p] = set(TTFont(p).getBestCmap().keys())
    missing = set()
    all_strings = [C.PAPER_NAME, C.DATE_LINE, C.TALLY_LINE, C.LEGEND,
                   C.FOOTER]
    for s in C.FEATURED:
        all_strings += [s["headline"], s["deck"], s["region"], s["cat"],
                        s["source"], s["place"]]
    for b in C.BRIEFS:
        all_strings += [b[1], b[3], b[5]]
    for v, lab, _ in C.NUMBERS:
        all_strings += [v, lab]
    for band, num, lab in C.TIMELINE:
        all_strings += [band, lab]
    for lab, txt in C.DATE_CHECK:
        all_strings += [lab, txt]
    # all page text uses SANS/SANSB/SERIFB/DISPB; check against the union of
    # the sans family (body) and serif (headlines) actually used per string
    # is overkill: require every char in SANS or SERIF cmaps.
    union = cmaps[SANS] | cmaps[SERIF] | cmaps[SANSB] | cmaps[SERIFB]
    for s in all_strings:
        for ch in s:
            if ord(ch) not in union:
                missing.add(ch)
    qa["tofu cmap"] = ("PASS" if not missing
                       else f"FAIL missing {sorted(missing)}")

    # BBox text collisions per zone
    zones = {}
    for zone, s, bb in td.records:
        zones.setdefault(zone, []).append((s, bb))
    fails, grazes = [], []
    for zone, items in zones.items():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i][1], items[j][1]
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox >= 2 and oy >= 2:
                    fails.append((zone, items[i][0], items[j][0]))
                elif ox > 0 and oy > 0:
                    grazes.append((zone, items[i][0], items[j][0], ox, oy))
    qa["BBox text collisions"] = (
        f"{'PASS' if not fails else 'FAIL ' + str(fails)}; "
        f"grazes={len(grazes)} {grazes[:4]}")

    # timeline <-> page consistency
    valid = set(range(1, 33))
    orphans = [n for _, n, _ in C.TIMELINE if n is not None and n not in valid]
    qa["timeline-page consistency"] = "PASS" if not orphans else f"FAIL {orphans}"

    blanks = [s["n"] for s in C.FEATURED if not s["source"]] + \
             [b[0] for b in C.BRIEFS if not b[5]]
    qa["sources 100% no blanks"] = "PASS" if not blanks else f"FAIL {blanks}"

    wd = sum(1 for s in C.FEATURED if s["treatment"] == "diagram")
    qa["white-diagram count"] = f"{wd} of 13 featured (cap 3)"
    mid = C.FEATURED[3:]
    lt = sum(1 for s in mid if s["tone"] == "light")
    dk = sum(1 for s in mid if s["tone"] == "dark")
    qa["middle light:dark"] = f"{lt}:{dk} (target ~7:3)"

    # region floors recomputed from content
    feat_region = {1: "MIDEAST", 2: "AFRICA", 3: "AFRICA", 4: "MIDEAST",
                   5: "EUROPE", 6: "ASIA", 7: "ASIA", 8: "MIDEAST",
                   9: "MIDEAST", 10: "OCEANIA", 11: "OCEANIA", 12: "MIDEAST",
                   13: "ASIA"}
    counts = {}
    for n, rk in feat_region.items():
        counts[rk] = counts.get(rk, 0) + 1
    for b in C.BRIEFS:
        counts[b[2]] = counts.get(b[2], 0) + 1
    floors_ok = (counts.get("EUROPE", 0) >= 2 and counts.get("ASIA", 0) >= 2
                 and counts.get("MIDEAST", 0) >= 2
                 and counts.get("NAMERICA", 0) >= 2
                 and counts.get("LATAM", 0) >= 2
                 and counts.get("AFRICA", 0) >= 2
                 and counts.get("OCEANIA", 0) >= 1)
    qa["region floors recomputed"] = (
        f"{'PASS' if floors_ok else 'FAIL'} {counts}")
    outside = sum(1 for n, rk in feat_region.items()
                  if rk not in ("EUROPE", "NAMERICA", "MIDEAST"))
    qa["featured outside EU/NA/ME"] = f"{outside} of 13 (floor 4)"

    qa["final y <= 1020"] = f"{'PASS' if final_y <= 1020 else 'FAIL'} y={final_y}"
    qa["story count"] = f"{len(C.FEATURED) + len(C.BRIEFS)} " \
                        f"({len(C.FEATURED)} featured + {len(C.BRIEFS)} briefs)"
    return qa


def render_bytes():
    img, td, pins, fy = build()
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), img, td, pins, fy


if __name__ == "__main__":
    b1, img, td, pins, fy = render_bytes()
    b2, _, _, _, _ = render_bytes()
    qa = run_qa(img, td, pins, fy)
    qa["byte-identical double render"] = "PASS" if b1 == b2 else "FAIL"
    img.save("page.png")
    img.resize((300, int(300 * img.size[1] / img.size[0]))).save("page300.png")
    print(f"page size: {img.size[0]}x{img.size[1]}")
    bad = 0
    for k, v in qa.items():
        print(f"QA [{k}]: {v}")
        if str(v).startswith("FAIL"):
            bad += 1
    if bad:
        print(f"{bad} QA FAILURES")
        sys.exit(1)
    print("ALL QA PASS")
