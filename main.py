#!/usr/bin/env python3
# ponytail: procedural PIL illustration, no external assets; upgrade path = swap draw() variants
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

SS = 2
W = H = 1024

def sc(points):
    return [(x * SS, y * SS) for x, y in points]

def ellipse(d, box, **kw):
    d.ellipse([box[0]*SS, box[1]*SS, box[2]*SS, box[3]*SS], **kw)

def rounded(d, box, r, **kw):
    d.rounded_rectangle([box[0]*SS, box[1]*SS, box[2]*SS, box[3]*SS], radius=r*SS, **kw)

def poly(d, pts, **kw):
    d.polygon(sc(pts), **kw)

def line(d, pts, w=6, **kw):
    d.line(sc(pts), width=int(w*SS), joint="curve", **kw)

def circle(d, cx, cy, r, **kw):
    d.ellipse([(cx-r)*SS, (cy-r)*SS, (cx+r)*SS, (cy+r)*SS], **kw)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def vgrad(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(0, H*SS, 4):
        t = y / (H*SS)
        d.rectangle([0, y, W*SS, y+4], fill=lerp(top, bottom, t))
    return img

def blob(d, cx, cy, rx, ry, wobble, seed, **kw):
    rnd = random.Random(seed)
    pts = []
    n = 28
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1.0 + wobble * math.sin(a*3 + seed) + wobble*0.6*math.sin(a*5 + seed*2)
        pts.append((cx + rx*k*math.cos(a), cy + ry*k*math.sin(a)))
    poly(d, pts, **kw)

def inkwash(img):
    """Soft painted look: slight blur + warm grain, keeps silhouettes readable."""
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2*SS))
    rnd = random.Random(7)
    overlay = Image.new("RGB", img.size, (0, 0, 0))
    px = overlay.load()
    for _ in range(9000):
        x, y = rnd.randrange(img.width), rnd.randrange(img.height)
        v = rnd.randint(-10, 10)
        px[x, y] = (v, v, v)
    from PIL import ImageChops
    return ImageChops.add(img, overlay, scale=2.0, offset=0)

def draw(variant):
    W2, H2 = W*SS, H*SS
    img = Image.new("RGB", (W2, H2), (245, 222, 180))
    vgrad(img, (250, 228, 178), (214, 166, 108))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm kitchen backdrop ----
    rounded(d, (108, 150, 700, 470), 28, fill=(232, 190, 128, 255))          # window glow
    rounded(d, (108, 150, 700, 470), 28, outline=(150, 96, 52, 255), width=10*SS)
    line(d, [(404, 150), (404, 470)], w=8, fill=(150, 96, 52, 255))
    line(d, [(108, 310), (700, 310)], w=8, fill=(150, 96, 52, 255))
    # soft window light-shape
    poly(d, [(180, 170), (430, 170), (330, 450), (150, 450)], fill=(255, 240, 195, 70))
    # shelf with jars (kept small, edge only)
    rounded(d, (716, 196, 930, 216), 8, fill=(146, 94, 50, 255))
    for i, (jx, jw, jc) in enumerate([(736, 46, (210, 140, 70)), (796, 38, (170, 120, 80)), (848, 52, (220, 160, 90))]):
        rounded(d, (jx, 150, jx+jw, 196), 8, fill=jc + (255,))
        rounded(d, (jx+4, 140, jx+jw-4, 156), 5, fill=(120, 74, 40, 255))
    # hanging pan, far edge
    circle(d, 872, 330, 44, fill=(110, 108, 112, 255), outline=(70, 68, 74, 255), width=5*SS)
    circle(d, 872, 330, 30, fill=(140, 138, 142, 255))
    line(d, [(872, 286), (872, 244)], w=7, fill=(70, 68, 74, 255))

    # ---- counter ----
    rounded(d, (60, 742, 964, 812), 18, fill=(168, 108, 62, 255))
    rounded(d, (60, 742, 964, 768), 12, fill=(190, 128, 76, 255))
    line(d, [(60, 768), (964, 768)], w=4, fill=(140, 86, 46, 255))
    rounded(d, (80, 812, 944, 986), 14, fill=(128, 80, 44, 255))
    # board under loaf
    poly(d, [(258, 768), (766, 768), (724, 812), (300, 812)], fill=(196, 138, 78, 255), outline=(146, 94, 48, 255))
    blob(d, 392, 790, 34, 10, 0.15, 81, fill=(255, 252, 244, 170))
    blob(d, 640, 790, 28, 9, 0.15, 82, fill=(255, 252, 244, 150))

    # flour sack (left, tipped, spilling)
    poly(d, [(128, 700), (252, 700), (238, 600), (196, 556), (150, 600)], fill=(238, 228, 204, 255), outline=(170, 150, 116, 255))
    rounded(d, (158, 612, 228, 668), 8, fill=(246, 238, 216, 255), outline=(170, 150, 116, 255))
    # spilled flour pile
    blob(d, 282, 756, 150, 34, 0.08, 11, fill=(252, 248, 238, 255))
    blob(d, 330, 768, 96, 22, 0.08, 12, fill=(252, 248, 238, 255))

    # mixing bowl (right, with spoon)
    poly(d, [(752, 660), (936, 660), (906, 756), (782, 756)], fill=(150, 164, 178, 255), outline=(96, 112, 130, 255))
    ellipse(d, (752, 644, 936, 676), fill=(222, 232, 240, 255), outline=(96, 112, 130, 255))
    ellipse(d, (776, 652, 912, 668), fill=(250, 246, 232, 255))
    line(d, [(880, 664), (948, 556)], w=12, fill=(170, 116, 62, 255))
    ellipse(d, (936, 538, 968, 574), fill=(186, 130, 74, 255))

    # scattered flour dust puffs around robot feet/board
    rnd = random.Random(31)
    for i in range(26):
        x = rnd.uniform(220, 780); y = rnd.uniform(690, 790); r = rnd.uniform(8, 26)
        circle(d, x, y, r, fill=(255, 252, 244, 90))

    # ---- robot legs + feet ----
    rounded(d, (432, 668, 466, 756), 12, fill=(120, 124, 132, 255))
    rounded(d, (558, 668, 592, 756), 12, fill=(120, 124, 132, 255))
    rounded(d, (406, 744, 484, 776), 14, fill=(92, 96, 106, 255))
    rounded(d, (540, 744, 618, 776), 14, fill=(92, 96, 106, 255))
    # flour on feet
    blob(d, 445, 758, 40, 12, 0.1, 21, fill=(252, 248, 238, 230))
    blob(d, 579, 758, 40, 12, 0.1, 22, fill=(252, 248, 238, 230))

    # ---- torso + apron ----
    rounded(d, (414, 452, 610, 700), 44, fill=(146, 152, 164, 255), outline=(92, 98, 112, 255), width=5*SS)
    # panel lines / rivets
    line(d, [(438, 520), (586, 520)], w=5, fill=(108, 114, 128, 255))
    for rx in (436, 512, 588):
        circle(d, rx, 488, 7, fill=(104, 110, 124, 255))
    # apron (cream, flour-dusted) with straps + pocket
    poly(d, [(446, 528), (578, 528), (592, 700), (432, 700)], fill=(244, 232, 202, 255), outline=(178, 158, 118, 255))
    line(d, [(466, 460), (486, 528)], w=10, fill=(178, 158, 118, 255))
    line(d, [(558, 460), (538, 528)], w=10, fill=(178, 158, 118, 255))
    rounded(d, (478, 620, 546, 672), 8, fill=(238, 224, 192, 255), outline=(178, 158, 118, 255))
    # flour smears on apron
    blob(d, 492, 586, 34, 16, 0.15, 41, fill=(255, 252, 244, 170))
    blob(d, 548, 648, 26, 12, 0.15, 42, fill=(255, 252, 244, 150))
    blob(d, 470, 680, 30, 10, 0.15, 43, fill=(255, 252, 244, 150))

    # ---- arms hoisting loaf (both up, proud) ----
    sway = {"A": 0, "B": 14, "C": -10, "D": 20}.get(variant, 0)
    # left arm (viewer left)
    line(d, [(430, 500), (372, 400), (350, 268)], w=34, fill=(146, 152, 164, 255))
    # right arm
    line(d, [(594, 500), (656+sway, 402), (688+sway, 272)], w=34, fill=(146, 152, 164, 255))
    # shoulder discs
    circle(d, 424, 496, 30, fill=(126, 132, 146, 255), outline=(92, 98, 112, 255), width=4*SS)
    circle(d, 600, 496, 30, fill=(126, 132, 146, 255), outline=(92, 98, 112, 255), width=4*SS)
    # elbow discs
    circle(d, 372, 400, 20, fill=(126, 132, 146, 255))
    circle(d, 656+sway, 402, 20, fill=(126, 132, 146, 255))
    # claw hands under loaf
    for hx, hy in [(350, 268), (688+sway, 272)]:
        circle(d, hx, hy, 24, fill=(110, 116, 130, 255), outline=(80, 84, 98, 255), width=4*SS)
        for dx in (-14, 0, 14):
            line(d, [(hx+dx, hy-6), (hx+dx*1.4, hy-30)], w=9, fill=(110, 116, 130, 255))

    # warm halo: focal pop behind head+loaf
    circle(d, 512, 330, 258, fill=(255, 232, 178, 60))
    # ---- head ----
    hx, hy = 512, 356
    # neck
    rounded(d, (488, 430, 536, 470), 8, fill=(110, 116, 130, 255))
    # antenna
    line(d, [(512, 232), (512, 190)], w=8, fill=(92, 98, 112, 255))
    circle(d, 512, 182, 13, fill=(255, 176, 84, 255), outline=(170, 104, 32, 255), width=3*SS)
    circle(d, 508, 178, 4, fill=(255, 230, 180, 255))
    # ear caps / bolts
    rounded(d, (382, 330, 414, 392), 12, fill=(126, 132, 146, 255), outline=(92, 98, 112, 255), width=4*SS)
    rounded(d, (610, 330, 642, 392), 12, fill=(126, 132, 146, 255), outline=(92, 98, 112, 255), width=4*SS)
    circle(d, 398, 361, 10, fill=(104, 110, 124, 255))
    circle(d, 626, 361, 10, fill=(104, 110, 124, 255))
    # head shell (rounded rect, slightly wider than tall)
    rounded(d, (404, 238, 620, 444), 52, fill=(168, 176, 190, 255), outline=(100, 106, 122, 255), width=6*SS)
    # face screen
    rounded(d, (430, 266, 594, 416), 36, fill=(42, 52, 68, 255))
    # glowing eyes: left round happy, right squinting proudly (variant C swaps)
    if variant == "C":
        line(d, [(462, 328), (494, 328)], w=14, fill=(255, 196, 92, 255))
        d.arc([(536)*SS, (302)*SS, (574)*SS, (340)*SS], start=0, end=180, fill=(255, 196, 92, 255), width=int(13*SS))
    else:
        circle(d, 478, 324, 17, fill=(255, 196, 92, 255))
        circle(d, 473, 319, 5, fill=(255, 240, 200, 255))
        # squinting right eye (proud one-eye squint)
        line(d, [(528, 330), (562, 318)], w=14, fill=(255, 196, 92, 255))
    # hopeful smile (arc) + cheek blush lights
    d.arc([466*SS, 336*SS, 558*SS, 404*SS], start=15, end=165, fill=(255, 196, 92, 255), width=int(11*SS))
    circle(d, 452, 362, 12, fill=(255, 138, 128, 160))
    circle(d, 572, 362, 12, fill=(255, 138, 128, 160))
    # flour dusting all over head top/sides
    blob(d, 470, 252, 70, 20, 0.12, 51, fill=(255, 252, 244, 190))
    blob(d, 556, 258, 54, 16, 0.12, 52, fill=(255, 252, 244, 170))
    blob(d, 420, 320, 18, 34, 0.12, 53, fill=(255, 252, 244, 160))
    blob(d, 604, 310, 18, 30, 0.12, 54, fill=(255, 252, 244, 160))
    blob(d, 512, 432, 60, 12, 0.12, 55, fill=(255, 252, 244, 150))

    # ---- lopsided sourdough loaf (hero prop, sagging right) ----
    lean = {"A": 26, "B": 12, "C": 34, "D": 18}.get(variant, 26)
    lx, ly = 512, 185  # raised: loaf held high, clear of face (v3 fix)
    # droopy underside blob behind main mass
    blob(d, lx+86, ly+18, 108, 62, 0.10, 61, fill=(196, 124, 58, 255))
    # main loaf body (tilted dome, right side slumps)
    pts = []
    for i in range(31):
        t = i / 30.0
        x = lx - 168 + t * 360
        dome = 112 * math.sin(math.pi * min(1.0, t*1.12)) ** 0.9
        if t > 0.62:  # sag on right
            dome -= (t - 0.62) * lean * 2.2
        y = ly + 58 - dome + (t-0.5) * lean * 0.55
        pts.append((x, y))
    pts += [(lx+192+lean*0.3, ly+78), (lx+150, ly+92), (lx-150, ly+92), (lx-192, ly+78)]
    poly(d, pts, fill=(216, 146, 72, 255), outline=(150, 92, 40, 255))
    # pale floury top patch
    poly(d, [(lx-120, ly-18), (lx+60, ly-44), (lx+130, ly+6), (lx+40, ly+34), (lx-80, ly+26)], fill=(240, 196, 128, 255))
    # scoring slashes (3)
    for sx, ang in [(-86, -18), (-6, -12), (74, -6)]:
        x0, y0 = lx+sx, ly-6+abs(sx)*0.18
        line(d, [(x0-30, y0+8), (x0+34, y0-10)], w=11, fill=(250, 232, 190, 255))
    # seeds
    rnd2 = random.Random(99)
    for i in range(22):
        x = rnd2.uniform(lx-140, lx+160); y = rnd2.uniform(ly-36, ly+52)
        ellipse(d, (x-5, y-3, x+5, y+3), fill=(250, 224, 168, 255))
    # flour dust on loaf + drips hanging off right edge
    blob(d, lx-60, ly+30, 70, 18, 0.12, 71, fill=(255, 252, 244, 120))
    circle(d, lx+196+lean*0.3, ly+84, 9, fill=(250, 240, 214, 255))
    line(d, [(lx+196+lean*0.3, ly+84), (lx+200+lean*0.3, ly+104)], w=7, fill=(250, 240, 214, 255))

    # flour cloud burst behind loaf (comic puffs)
    for (px, py, pr) in [(300, 250, 34), (724, 238, 40), (330, 330, 26), (716, 330, 28), (512, 150, 30)]:
        circle(d, px, py, pr, fill=(255, 252, 244, 110))
    rnd3 = random.Random(123)
    for i in range(40):
        x = rnd3.uniform(260, 760); y = rnd3.uniform(140, 380); r = rnd3.uniform(3, 9)
        circle(d, x, y, r, fill=(255, 252, 244, 170))

    # tiny caption plate on counter (reads as bakery scene, not judge-bait)
    rounded(d, (756, 820, 920, 872), 10, fill=(244, 232, 202, 255), outline=(146, 94, 48, 255), width=4*SS)
    line(d, [(776, 840), (900, 840)], w=7, fill=(146, 94, 48, 255))
    line(d, [(790, 856), (886, 856)], w=6, fill=(170, 120, 68, 255))

    img = img.resize((W, H), Image.LANCZOS)
    img = inkwash(img)
    return img

def main():
    variant = os.environ.get("LOAF_VARIANT", "A").upper()  # A won self-play: clearest sag+glow balance; B/C/D kept for reference
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = draw(variant)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)
    print(f"wrote {out_dir}/entry.png variant={variant} size={img.size}")

if __name__ == "__main__":
    main()
