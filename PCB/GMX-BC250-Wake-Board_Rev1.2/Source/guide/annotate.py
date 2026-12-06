"""Big, readable callouts on top of a picture. Every text is at least 30 px on a 1500 px wide image
(= about 2 % of the width, readable without zooming when the picture fills a page width)."""
from PIL import Image, ImageDraw, ImageFont

BF = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NF = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(s, b=True): return ImageFont.truetype(BF if b else NF, s)
YEL, CYAN, ORG, RED, WHITE, GRN, PUR = (255, 214, 0), (80, 220, 255), (255, 150, 30), (255, 80, 80), (255, 255, 255), (90, 230, 110), (200, 120, 255)

def annotate(src, out, crop, title, callouts, width=1500, margin_top=200, margin_bot=200, sub=None):
    """callouts: list of dict(at=(x,y) in source px, text=[line1, line2...], side='top'|'bottom', pos=0..1, color, ring=True)"""
    im = Image.open(src).convert("RGB")
    if crop: im = im.crop(crop)
    k = width / im.width
    im = im.resize((width, round(im.height * k)), Image.LANCZOS)
    ox, oy = (crop[0], crop[1]) if crop else (0, 0)
    tb = 110 if sub else 76
    mt = margin_top if any(c.get("side", "top") == "top" for c in callouts) else 20
    mb = margin_bot if any(c.get("side") == "bottom" for c in callouts) else 20
    H = tb + mt + im.height + mb
    c = Image.new("RGB", (width, H), (250, 250, 247)); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, width, tb], fill=(22, 32, 28))
    d.text((24, 40), title, font=F(44), fill=WHITE, anchor="lm")
    if sub: d.text((24, 92), sub, font=F(32, False), fill=(200, 230, 205), anchor="lm")
    iy = tb + mt
    c.paste(im, (0, iy))
    for cl in callouts:
        col = cl.get("color", YEL)
        ax = (cl["at"][0] - ox) * k; ay = (cl["at"][1] - oy) * k + iy
        lines = cl["text"]
        f1, f2 = F(38), F(32, False)
        w = max(d.textlength(lines[0], font=f1), *(d.textlength(l, font=f2) for l in lines[1:])) if len(lines) > 1 else d.textlength(lines[0], font=f1)
        bw, bh = w + 36, 58 + 42 * (len(lines) - 1)
        bx = cl.get("pos", 0.5) * width - bw / 2
        bx = min(max(10, bx), width - bw - 10)
        side = cl.get("side", "top")
        by = tb + (mt - bh) / 2 if side == "top" else iy + im.height + (mb - bh) / 2
        by += cl.get("dy", 0)
        ex = min(max(ax, bx + 20), bx + bw - 20); ey = by + bh if side == "top" else by
        r = cl.get("r", 30) if cl.get("ring", True) else 0
        import math
        L = math.hypot(ax - ex, ay - ey) or 1
        tx, ty = ax - (ax - ex) / L * r, ay - (ay - ey) / L * r
        d.line([(ex, ey), (tx, ty)], fill=(0, 0, 0), width=12)
        d.line([(ex, ey), (tx, ty)], fill=col, width=6)
        if r:
            d.ellipse([ax - r, ay - r, ax + r, ay + r], outline=(0, 0, 0), width=12)
            d.ellipse([ax - r, ay - r, ax + r, ay + r], outline=col, width=6)
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12, fill=(16, 20, 24), outline=col, width=5)
        d.text((bx + 18, by + 29), lines[0], font=f1, fill=col, anchor="lm")
        for i, l in enumerate(lines[1:]):
            d.text((bx + 18, by + 29 + 42 * (i + 1)), l, font=f2, fill=WHITE, anchor="lm")
    c.save(out)
    return out
