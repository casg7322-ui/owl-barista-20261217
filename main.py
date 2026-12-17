#!/usr/bin/env python3
"""A sleepy owl barista pours a hilariously crooked latte heart.

Procedural PIL illustration, drawn at 2x and downscaled to 1024x1024.
Writes only to $MAKEFUN_OUTPUT_DIR (default /output).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = 1024 * S
rng = random.Random(20261217)

INK = (62, 40, 34)
WALL_TOP = (255, 233, 196)
WALL_BOT = (248, 205, 158)
BROWN = (146, 96, 62)
BROWN_D = (104, 64, 42)
OWL = (168, 112, 74)
OWL_D = (128, 80, 50)
OWL_L = (222, 178, 132)
CREAM = (255, 246, 226)
TEAL = (44, 128, 132)
CORAL = (232, 102, 84)
COFFEE = (122, 72, 40)
COFFEE_D = (92, 50, 28)
MILK = (255, 250, 238)
STEEL = (206, 220, 226)
STEEL_D = (124, 150, 162)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, sc(size))
    return ImageFont.load_default()


def ellipse(d, b, fill, outline=None, width=5):
    d.ellipse(box(*b), fill=fill, outline=outline, width=sc(width) if outline else 1)


def rrect(d, b, r, fill, outline=None, width=5):
    d.rounded_rectangle(box(*b), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def line(d, seq, fill, width=8):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        ellipse(d, (x - r, y - r, x + r, y + r), fill)


def shadow(img, draw_fn, blur=13, offset=(0, 14), alpha=80):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), (74, 44, 26, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    img.alpha_composite(layer, (sc(offset[0]), sc(offset[1])))


def gradient(img, top, bottom, y1=1024):
    d = ImageDraw.Draw(img)
    for y in range(y1):
        t = y / y1
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (W, sc(y))], fill=c, width=S)


def star(d, cx, cy, r, fill):
    p = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        p.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts(p), fill=fill)


def crooked_heart_points(cx, cy, s):
    """A heart with one huge lobe, one tiny lobe and a bent tail."""
    p = []
    for i in range(90):
        t = i / 90 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        # squash the right lobe, stretch the left, bend the tail left
        if x > 0:
            x *= 0.52
            y = y * 0.82 - 1.6
        else:
            x *= 1.18
        if y < -4:
            x += (y + 4) * 0.55
        p.append((cx + x * s / 16, cy - y * s / 16 * 0.62))
    return p


def draw_background(img):
    gradient(img, WALL_TOP, WALL_BOT)
    d = ImageDraw.Draw(img)
    # dawn window, left, with a rising sun and rooftops
    rrect(d, (48, 84, 356, 520), 26, (250, 214, 168), INK, 7)
    rrect(d, (68, 104, 336, 500), 18, (255, 224, 178))
    for i in range(9):  # dawn bands
        y = 104 + i * 46
        d.rectangle(box(68, y, 336, y + 46),
                    fill=(255, 224 - i * 6, 178 - i * 12))
    ellipse(d, (128, 300, 276, 448), (255, 196, 96))
    ellipse(d, (146, 318, 258, 430), (255, 214, 120))
    d.polygon(pts([(68, 500), (68, 428), (150, 428), (150, 392), (238, 392),
                   (238, 438), (336, 438), (336, 500)]), fill=(150, 96, 92))
    for x, y in ((96, 452), (186, 416), (272, 462)):
        rrect(d, (x, y, x + 26, y + 32), 4, (255, 226, 150))
    line(d, [(202, 108), (202, 496)], INK, 6)
    line(d, [(72, 300), (332, 300)], INK, 6)
    rrect(d, (48, 84, 356, 520), 26, None, INK, 7)
    # menu board, right
    rrect(d, (716, 78, 982, 386), 18, (52, 74, 70), INK, 7)
    rrect(d, (732, 94, 966, 370), 12, (64, 92, 86))
    f = font(34)
    label = "MENU"
    tw = d.textlength(label, font=f)
    d.text((sc(849) - tw / 2, sc(112)), label, font=f, fill=(255, 240, 210))
    line(d, [(772, 166), (926, 166)], (255, 240, 210), 4)
    f2 = font(25)
    for i, (item, price) in enumerate((("LATTE", "4"), ("MOCHA", "5"), ("NAP", "FREE"))):
        y = 188 + i * 54
        d.text((sc(758), sc(y)), item, font=f2, fill=(255, 248, 230))
        tw = d.textlength(price, font=f2)
        d.text((sc(940) - tw, sc(y)), price, font=f2, fill=(255, 214, 140))
        for x in range(880, 916, 12):
            ellipse(d, (x, y + 24, x + 5, y + 29), (200, 220, 210))
    # pendant lamps
    for cx in (452,):
        line(d, [(cx, 0), (cx, 92)], INK, 6)
        d.polygon(pts([(cx - 56, 150), (cx + 56, 150), (cx + 26, 92), (cx - 26, 92)]),
                  fill=TEAL, outline=INK, width=sc(6))
        ellipse(d, (cx - 20, 140, cx + 20, 176), (255, 222, 140), INK, 4)
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        ellipse(gd, (cx - 110, 96, cx + 110, 300), (255, 214, 130, 52))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(30))))
    d = ImageDraw.Draw(img)


def draw_owl(img):
    d = ImageDraw.Draw(img)
    cx, cy = 392, 512
    # tail feathers behind the counter
    for i, ang in enumerate((-0.5, -0.18, 0.18, 0.5)):
        ex = cx + 190 * math.sin(ang)
        d.polygon(pts([(cx - 60, cy + 250), (cx + 60, cy + 250),
                       (ex + 34, cy + 380), (ex - 34, cy + 380)]),
                  fill=OWL_D, outline=INK, width=sc(5))
    # body
    shadow(img, lambda dd, c: dd.ellipse(box(cx - 212, cy - 238, cx + 212, cy + 300), fill=c),
           blur=14, offset=(0, 16), alpha=75)
    d = ImageDraw.Draw(img)
    ellipse(d, (cx - 212, cy - 238, cx + 212, cy + 300), OWL, INK, 8)
    ellipse(d, (cx - 212, cy - 238, cx + 40, cy + 300), (186, 130, 88))
    d.polygon(pts([(cx - 212, cy - 60), (cx - 120, cy - 238), (cx + 40, cy - 238),
                   (cx - 60, cy + 300), (cx - 212, cy + 300)]), fill=(186, 130, 88))
    ellipse(d, (cx - 212, cy - 238, cx + 212, cy + 300), None, INK, 8)
    # belly scallops
    for row in range(4):
        for col in range(5):
            x = cx - 128 + col * 64 + (32 if row % 2 else 0)
            y = cy + 96 + row * 46
            if (x - cx) ** 2 / 190 ** 2 + (y - cy - 40) ** 2 / 260 ** 2 < 1:
                d.arc(box(x - 30, y - 22, x + 30, y + 26), start=15, end=165,
                      fill=OWL_D, width=sc(5))
    # ear tufts, one flopped with sleep
    d.polygon(pts([(cx - 168, cy - 196), (cx - 214, cy - 318), (cx - 92, cy - 240)]),
              fill=OWL, outline=INK, width=sc(7))
    d.polygon(pts([(cx + 168, cy - 196), (cx + 238, cy - 268), (cx + 92, cy - 240)]),
              fill=OWL, outline=INK, width=sc(7))
    d.polygon(pts([(cx - 162, cy - 214), (cx - 192, cy - 290), (cx - 112, cy - 238)]), fill=OWL_D)
    # face disc
    ellipse(d, (cx - 168, cy - 224, cx + 168, cy + 66), OWL_L, INK, 6)
    ellipse(d, (cx - 150, cy - 206, cx + 150, cy + 48), (238, 202, 156))
    # ruffled feather spikes around the disc
    for i in range(9):
        a = math.pi * 1.18 + i / 8 * math.pi * 0.64
        x0, y0 = cx + 156 * math.cos(a), cy - 79 + 138 * math.sin(a)
        x1, y1 = cx + 178 * math.cos(a), cy - 79 + 158 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], OWL_D, 10)
    # eyes: left wide awake-ish, right half-shut and drooping
    for side, lid in ((-1, 0.06), (1, 0.56)):
        ex, ey = cx + side * 76, cy - 108
        ellipse(d, (ex - 58, ey - 62, ex + 58, ey + 62), (255, 255, 255), INK, 6)
        ellipse(d, (ex - 34, ey - 36, ex + 34, ey + 36), (58, 38, 30))
        ellipse(d, (ex - 20, ey - 22, ex + 20, ey + 22), (30, 20, 18))
        ellipse(d, (ex - 16, ey - 30, ex + 2, ey - 12), (255, 255, 255))
        ellipse(d, (ex + 8, ey + 8, ex + 20, ey + 20), (255, 255, 255))
        # heavy eyelid
        lid_y = ey - 62 + 124 * lid
        seg = []
        for k in range(25):
            a = math.pi + k / 24 * math.pi
            seg.append((ex + 58 * math.cos(a), ey + 62 * math.sin(a)))
        # keep only the part of the arc above the lid line, close with chord
        seg = [(x, min(y, lid_y)) for x, y in seg]
        d.polygon(pts(seg + [(ex + 58, lid_y), (ex - 58, lid_y)]), fill=OWL)
        d.arc(box(ex - 58, ey - 62, ex + 58, ey + 62), start=180, end=360, fill=INK, width=sc(6))
        half_w = 58 * math.sqrt(max(0.0, 1 - ((lid_y - ey) / 62) ** 2))
        line(d, [(ex - half_w, lid_y), (ex + half_w, lid_y)], INK, 7)
        # sleepy lashes on the drooping eye
        if side > 0:
            for dx in (-34, 0, 34):
                line(d, [(ex + dx, lid_y + 2), (ex + dx - 6, lid_y + 18)], INK, 6)
        # brow: one raised, one flat with exhaustion
        if side < 0:
            d.arc(box(ex - 52, ey - 116, ex + 52, ey - 56), start=205, end=330, fill=INK, width=sc(9))
        else:
            line(d, [(ex - 48, ey - 84), (ex + 48, ey - 74)], INK, 9)
    # tiny beak, open in a yawn
    d.polygon(pts([(cx - 28, cy - 38), (cx + 28, cy - 38), (cx, cy - 2)]),
              fill=(245, 164, 66), outline=INK, width=sc(5))
    d.polygon(pts([(cx - 20, cy + 2), (cx + 20, cy + 2), (cx, cy + 30)]),
              fill=(232, 138, 54), outline=INK, width=sc(5))
    # rosy cheeks
    for side in (-1, 1):
        ellipse(d, (cx + side * 128 - 30, cy - 30, cx + side * 128 + 30, cy + 4), (244, 158, 138))
    # apron with pocket and a name tag
    d.polygon(pts([(cx - 138, cy + 92), (cx + 138, cy + 92),
                   (cx + 168, cy + 300), (cx - 168, cy + 300)]),
              fill=TEAL, outline=INK, width=sc(7))
    line(d, [(cx - 116, cy + 96), (cx - 58, cy + 44)], TEAL, 15)
    line(d, [(cx + 116, cy + 96), (cx + 58, cy + 44)], TEAL, 15)
    rrect(d, (cx - 168, cy + 196, cx + 168, cy + 222), 8, (32, 102, 108))
    rrect(d, (cx - 66, cy + 232, cx + 66, cy + 292), 12, (32, 102, 108), INK, 5)
    # spoon + order ticket in the pocket
    line(d, [(cx + 30, cy + 252), (cx + 52, cy + 196)], STEEL_D, 9)
    ellipse(d, (cx + 38, cy + 168, cx + 70, cy + 206), STEEL, INK, 4)
    rrect(d, (cx - 56, cy + 206, cx - 6, cy + 262), 5, (255, 252, 244), INK, 4)
    for i in range(3):
        line(d, [(cx - 48, cy + 220 + i * 13), (cx - 16, cy + 220 + i * 13)], (170, 170, 170), 4)
    # name tag: OWL, barista
    rrect(d, (cx + 52, cy + 118, cx + 140, cy + 154), 8, (255, 252, 244), INK, 4)
    f = font(24)
    tw = d.textlength("OWL", font=f)
    d.text((sc(cx + 96) - tw / 2, sc(cy + 123)), "OWL", font=f, fill=INK)
    # left wing resting on the counter, feathers splayed
    wing = [(cx - 196, cy + 60), (cx - 268, cy + 210), (cx - 238, cy + 300),
            (cx - 150, cy + 286), (cx - 128, cy + 140)]
    d.polygon(pts(wing), fill=OWL_D, outline=INK, width=sc(7))
    for i in range(4):
        line(d, [(cx - 190 + i * 8, cy + 120 + i * 34),
                 (cx - 244 + i * 14, cy + 238 + i * 12)], OWL, 8)
    for i in range(3):
        ellipse(d, (cx - 252 + i * 34, cy + 262, cx - 212 + i * 34, cy + 312), OWL_D, INK, 5)
    # sleepy Zzz drifting up
    fz = font(54)
    for i, (zx, zy, s) in enumerate(((cx + 188, cy - 268, 34), (cx + 234, cy - 330, 46),
                                     (cx + 282, cy - 402, 58))):
        d.text((sc(zx), sc(zy)), "Z", font=font(s), fill=(110, 140, 170))


def draw_counter_and_mug(img):
    d = ImageDraw.Draw(img)
    # counter
    d.polygon(pts([(0, 856), (1024, 856), (1024, 1024), (0, 1024)]), fill=BROWN_D)
    rrect(d, (-10, 828, 1034, 876), 14, BROWN, INK, 6)
    for x in range(48, 1024, 150):
        rrect(d, (x, 904, x + 104, 986), 12, None, (84, 50, 34), 6)
    # saucer + giant mug, foreground right, heart readable at thumbnail size
    shadow(img, lambda dd, c: dd.ellipse(box(512, 884, 972, 968), fill=c),
           blur=12, offset=(0, 10), alpha=85)
    d = ImageDraw.Draw(img)
    ellipse(d, (512, 884, 972, 968), (255, 252, 246), INK, 7)
    ellipse(d, (566, 902, 918, 950), (240, 228, 208))
    # mug body
    mug = [(560, 612), (924, 612), (896, 910), (588, 910)]
    d.polygon(pts(mug), fill=CORAL, outline=INK, width=sc(8))
    d.polygon(pts([(560, 612), (668, 612), (652, 910), (588, 910)]), fill=(244, 132, 112))
    d.polygon(pts(mug), outline=INK, width=sc(8))
    # handle
    d.arc(box(842, 672, 1002, 838), start=-90, end=90, fill=INK, width=sc(34))
    d.arc(box(842, 672, 1002, 838), start=-90, end=90, fill=CORAL, width=sc(20))
    # sleepy face printed on the mug
    for ex in (682, 802):
        d.arc(box(ex - 34, 748, ex + 34, 792), start=15, end=165, fill=(255, 246, 226), width=sc(9))
    d.arc(box(716, 786, 768, 826), start=20, end=160, fill=(255, 246, 226), width=sc(8))
    for ex in (640, 844):
        ellipse(d, (ex - 24, 782, ex + 24, 808), (250, 170, 152))
    # coffee surface (ellipse, seen from above-ish)
    ellipse(d, (560, 552, 924, 672), COFFEE_D, INK, 8)
    ellipse(d, (580, 564, 904, 660), COFFEE)
    # crema swirls
    for b in ((620, 584, 760, 640), (700, 576, 864, 648)):
        d.arc(box(*b), start=20, end=300, fill=(168, 108, 62), width=sc(9))
    # THE crooked heart, big and unmistakable
    hp = crooked_heart_points(742, 606, 150)
    d.polygon(pts(hp), fill=MILK, outline=(255, 255, 255), width=sc(4))
    # a stray milk drip escaping the heart
    ellipse(d, (842, 624, 872, 646), MILK)
    ellipse(d, (876, 640, 894, 656), MILK)
    # steam curls
    # croissant on a plate, left foreground
    ellipse(d, (66, 892, 330, 962), (255, 252, 246), INK, 6)
    for i, (cx, cy, r) in enumerate(((128, 904, 40), (180, 888, 50), (238, 890, 48), (284, 906, 36))):
        ellipse(d, (cx - r, cy - r * 0.72, cx + r, cy + r * 0.72),
                (222, 156, 84) if i % 2 else (236, 176, 102), INK, 5)
    for cx in (156, 210, 262):
        d.arc(box(cx - 26, 862, cx + 26, 922), start=300, end=70, fill=BROWN_D, width=sc(6))
    # scattered coffee beans
    for _ in range(16):
        x = rng.uniform(380, 540)
        y = rng.uniform(884, 940)
        ellipse(d, (x - 13, y - 9, x + 13, y + 9), COFFEE_D, INK, 3)
        line(d, [(x - 9, y), (x + 9, y)], (60, 34, 20), 3)


def draw_pouring_wing(img):
    """Right wing holding a steel pitcher, milk streaming into the mug."""
    d = ImageDraw.Draw(img)
    # wing reaching from the owl toward the mug
    wing = [(540, 600), (676, 496), (742, 524), (664, 620), (566, 682)]
    d.polygon(pts(wing), fill=OWL_D, outline=INK, width=sc(7))
    for i in range(4):
        line(d, [(592 + i * 24, 610 - i * 10), (672 + i * 16, 552 - i * 4)], OWL, 9)
    # pitcher, tilted, spout over the mug's heart
    pitcher = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pitcher)
    body = [(716, 372), (856, 372), (838, 540), (734, 540)]
    pd.polygon(pts(body), fill=STEEL, outline=INK, width=sc(8))
    pd.polygon(pts([(716, 372), (766, 372), (758, 540), (734, 540)]), fill=(238, 246, 248))
    pd.polygon(pts(body), outline=INK, width=sc(8))
    ellipse(pd, (716, 344, 856, 400), STEEL_D, INK, 6)
    ellipse(pd, (732, 354, 840, 390), MILK)
    # spout
    pd.polygon(pts([(724, 380), (664, 424), (726, 438)]), fill=STEEL, outline=INK, width=sc(6))
    # handle gripped by wing-tip feathers
    pd.arc(box(836, 396, 930, 512), start=-80, end=80, fill=INK, width=sc(26))
    pd.arc(box(836, 396, 930, 512), start=-80, end=80, fill=STEEL_D, width=sc(14))
    pitcher = pitcher.rotate(24, center=(sc(786), sc(452)), resample=Image.BICUBIC)
    img.alpha_composite(pitcher)
    d = ImageDraw.Draw(img)
    # feather fingers over the handle
    for i, dy in enumerate((-26, 0, 26)):
        ellipse(d, (852, 452 + dy, 902, 484 + dy), OWL_D, INK, 5)
def draw_stream(img):
    d = ImageDraw.Draw(img)
    # milk stream: a wobbly ribbon from spout to heart, with splash crowns
    stream = [(664 + (706 - 664) * (y - 452) / 128 + 7 * math.sin(y / 24), y) for y in range(452, 582, 10)]
    line(d, stream, MILK, 21)
    line(d, [(x - 5, y) for x, y in stream], (255, 255, 255), 7)
    for ang in (-0.9, -0.45, 0, 0.45, 0.9):
        ex = 706 + 42 * math.sin(ang)
        ey = 590 - 28 * math.cos(ang)
        line(d, [(706, 590), (ex, ey)], MILK, 9)
        ellipse(d, (ex - 8, ey - 8, ex + 8, ey + 8), MILK)
    # one heroic milk droplet escaping sideways
    ellipse(d, (606, 520, 630, 548), MILK, (220, 210, 196), 3)




def main():
    img = Image.new("RGBA", (W, W), CREAM + (255,))
    draw_background(img)
    draw_owl(img)
    draw_pouring_wing(img)      # wing and pitcher sit behind the mug
    draw_counter_and_mug(img)   # mug and crooked heart in front, unobstructed
    draw_stream(img)            # milk stream lands on the heart
    d = ImageDraw.Draw(img)
    for cx, cy in ((392, 140), (612, 330), (120, 600)):
        star(d, cx, cy, 16, (255, 196, 84))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(
        os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
