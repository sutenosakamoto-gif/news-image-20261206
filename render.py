# safe_render.py - Procedure A: the minimal safe page for
# news-image-20261206. Same content as the candidate, plain text layout:
# no scenes, no map. Exists so a submittable version is always ready.
from PIL import Image, ImageDraw, ImageFont

import content as C

FD = "/usr/share/fonts/truetype/noto/"
SANS = FD + "NotoSans-Regular.ttf"
SANSB = FD + "NotoSans-Bold.ttf"
SERIFB = FD + "NotoSerif-Bold.ttf"
INK = (24, 26, 32)
RED = (178, 34, 44)
NAVY = (27, 58, 99)
GREY = (96, 100, 108)
CREAM = (250, 246, 238)


def F(p, s):
    return ImageFont.truetype(p, s)


def wrap(d, s, font, width):
    out, cur = [], ""
    for w_ in s.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w_
    if cur:
        out.append(cur)
    return out


def build():
    img = Image.new("RGB", (1024, 1024), CREAM)
    d = ImageDraw.Draw(img)
    M = 28
    W = 1024 - 2 * M
    d.text((M, 14), C.PAPER_NAME, font=F(SERIFB, 34), fill=INK)
    d.text((1024 - M, 18), C.DATE_LINE, font=F(SANSB, 14), fill=RED,
           anchor="ra")
    d.text((1024 - M, 38), C.TALLY_LINE, font=F(SANS, 10), fill=GREY,
           anchor="ra")
    d.line([M, 58, 1024 - M, 58], fill=RED, width=3)
    y = 68
    d.text((M, y), "THE LEADS", font=F(SANSB, 13), fill=RED)
    y += 20
    for st in C.FEATURED[:3]:
        d.text((M, y), f"{st['n']}. {st['region']} - {st['cat']} "
                       f"[{st['cert']}]", font=F(SANSB, 10.5), fill=NAVY)
        y += 14
        for ln in wrap(d, st["headline"], F(SERIFB, 15), W):
            d.text((M, y), ln, font=F(SERIFB, 15), fill=INK)
            y += 18
        for ln in wrap(d, st["deck"], F(SANS, 10), W):
            d.text((M, y), ln, font=F(SANS, 10), fill=(52, 54, 60))
            y += 13
        d.text((M, y), "Source: " + st["source"], font=F(SANS, 8.5),
               fill=GREY)
        y += 20
    d.line([M, y, 1024 - M, y], fill=GREY, width=1)
    y += 8
    d.text((M, y), "ALSO FEATURED", font=F(SANSB, 13), fill=RED)
    y += 20
    for st in C.FEATURED[3:]:
        head = (f"{st['n']}. {st['region']} - {st['headline']} "
                f"[{st['cert']}] ({st['source']})")
        for ln in wrap(d, head, F(SANSB, 10.5), W):
            d.text((M, y), ln, font=F(SANSB, 10.5), fill=INK)
            y += 13.5
        for ln in wrap(d, st["deck"], F(SANS, 9.5), W):
            d.text((M, y), ln, font=F(SANS, 9.5), fill=(52, 54, 60))
            y += 12
        y += 5
    d.line([M, y, 1024 - M, y], fill=GREY, width=1)
    y += 8
    d.text((M, y), "ALSO IN THE DAY", font=F(SANSB, 13), fill=RED)
    y += 20
    for (n, label, rk, text, cert, source) in C.BRIEFS:
        para = f"{n}. {label}: {text} [{cert}] ({source})"
        for ln in wrap(d, para, F(SANS, 9.5), W):
            d.text((M, y), ln, font=F(SANS, 9.5), fill=(52, 54, 60))
            y += 12
        y += 2.5
    d.line([M, y, 1024 - M, y], fill=GREY, width=1)
    y += 8
    for lab, txt in C.DATE_CHECK:
        for ln in wrap(d, lab + " " + txt, F(SANS, 9.5), W):
            d.text((M, y), ln, font=F(SANS, 9.5), fill=INK)
            y += 12
    y += 6
    d.text((M, y), C.LEGEND, font=F(SANSB, 8.5), fill=INK)
    y += 12
    d.text((M, y), C.FOOTER, font=F(SANS, 8.5), fill=GREY)
    y += 14
    assert y <= 1020, f"safe page overflow: y={y}"
    return img.crop((0, 0, 1024, y))


if __name__ == "__main__":
    build().save("page_safe.png")
    print("safe page written")
