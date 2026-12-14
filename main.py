#!/usr/bin/env python3
# ponytail: pure-stdlib rasterizer (zlib PNG out, no Pillow) — sandbox has no third-party packages.
# Layout mirrors v1 PIL art; soft edges via 2x supersample + box downsample.
import math, os, random, struct, zlib

W = H = 1024
SS = 2
RW, RH = W * SS, H * SS

def draw(variant):
    buf = bytearray(RW * RH * 3)
    for y in range(RH):
        t = y / RH
        r = int(250 + (214 - 250) * t); g = int(228 + (166 - 228) * t); b = int(178 + (108 - 178) * t)
        row = bytes((r, g, b)) * RW
        buf[y*RW*3:(y+1)*RW*3] = row

    def px(x, y, col, alpha=255):
        x = int(x); y = int(y)
        if 0 <= x < RW and 0 <= y < RH:
            i = (y * RW + x) * 3
            if alpha >= 255:
                buf[i] = col[0]; buf[i+1] = col[1]; buf[i+2] = col[2]
            else:
                a = alpha / 255.0
                buf[i] = int(buf[i] * (1-a) + col[0] * a)
                buf[i+1] = int(buf[i+1] * (1-a) + col[1] * a)
                buf[i+2] = int(buf[i+2] * (1-a) + col[2] * a)

    def rrect(x0, y0, x1, y1, r, col, alpha=255):
        r = r * SS
        for y in range(int(y0*SS), int(y1*SS)):
            for x in range(int(x0*SS), int(x1*SS)):
                cx = min(max(x, x0*SS + r), x1*SS - r)
                cy = min(max(y, y0*SS + r), y1*SS - r)
                if (x-cx)**2 + (y-cy)**2 <= r*r or (x0*SS+r <= x <= x1*SS-r) or (y0*SS+r <= y <= y1*SS-r):
                    px(x, y, col, alpha)

    def ellipse(cx, cy, rx, ry, col, alpha=255):
        x0 = int((cx-rx)*SS); x1 = int((cx+rx)*SS)
        y0 = int((cy-ry)*SS); y1 = int((cy+ry)*SS)
        for y in range(max(0, y0), min(RH, y1)):
            for x in range(max(0, x0), min(RW, x1)):
                if ((x/SS-cx)/rx)**2 + ((y/SS-cy)/ry)**2 <= 1.0:
                    px(x, y, col, alpha)

    def poly(pts, col, alpha=255):
        pts2 = [(x*SS, y*SS) for x, y in pts]
        ys = [p[1] for p in pts2]
        for y in range(max(0, int(min(ys))), min(RH, int(max(ys))+1)):
            xs = []
            n = len(pts2)
            for i in range(n):
                x1, y1 = pts2[i]; x2, y2 = pts2[(i+1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            if len(xs) >= 2:
                xs.sort()
                for k in range(0, len(xs)-1, 2):
                    for x in range(max(0, int(xs[k])), min(RW, int(xs[k+1])+1)):
                        px(x, y, col, alpha)

    def thick_line(x0, y0, x1, y1, w, col, alpha=255):
        steps = max(2, int(math.hypot(x1-x0, y1-y0) * SS * 2))
        r = w * SS / 2
        for s in range(steps+1):
            t = s / steps
            cx = (x0 + (x1-x0)*t) * SS; cy = (y0 + (y1-y0)*t) * SS
            xi0 = int(cx-r); xi1 = int(cx+r); yi0 = int(cy-r); yi1 = int(cy+r)
            for y in range(max(0, yi0), min(RH, yi1)):
                for x in range(max(0, xi0), min(RW, xi1)):
                    if (x-cx)**2 + (y-cy)**2 <= r*r:
                        px(x, y, col, alpha)

    def blob(cx, cy, rx, ry, wob, seed, col, alpha=255):
        pts = []
        n = 24
        for i in range(n):
            a = 2 * math.pi * i / n
            k = 1.0 + wob * math.sin(a*3 + seed) + wob*0.6*math.sin(a*5 + seed*2)
            pts.append((cx + rx*k*math.cos(a), cy + ry*k*math.sin(a)))
        poly(pts, col, alpha)

    def arc(cx, cy, rx, ry, a0, a1, col, w=11):
        steps = 40
        prev = None
        for s in range(steps+1):
            a = math.radians(a0 + (a1-a0)*s/steps)
            x = cx + rx*math.cos(a); y = cy + ry*math.sin(a)
            if prev:
                thick_line(prev[0], prev[1], x, y, w, col)
            prev = (x, y)

    sway = {"A": 0, "B": 14, "C": -10, "D": 20}.get(variant, 0)
    lean = {"A": 26, "B": 12, "C": 34, "D": 18}.get(variant, 26)

    rrect(108, 150, 700, 470, 28, (232, 190, 128))
    thick_line(404, 150, 404, 470, 8, (150, 96, 52))
    thick_line(108, 310, 700, 310, 8, (150, 96, 52))
    poly([(180, 170), (430, 170), (330, 450), (150, 450)], (255, 240, 195), 60)
    rrect(716, 196, 930, 216, 8, (146, 94, 50))
    for jx, jw, jc in [(736, 46, (210, 140, 70)), (796, 38, (170, 120, 80)), (848, 52, (220, 160, 90))]:
        rrect(jx, 150, jx+jw, 196, 8, jc)
    ellipse(872, 330, 44, 44, (110, 108, 112))
    ellipse(872, 330, 30, 30, (140, 138, 142))
    rrect(60, 742, 964, 812, 18, (168, 108, 62))
    rrect(80, 812, 944, 986, 14, (128, 80, 44))
    poly([(258, 768), (766, 768), (724, 812), (300, 812)], (196, 138, 78))
    blob(392, 790, 34, 10, 0.15, 81, (255, 252, 244), 170)
    blob(640, 790, 28, 9, 0.15, 82, (255, 252, 244), 150)
    poly([(128, 700), (252, 700), (238, 600), (196, 556), (150, 600)], (238, 228, 204))
    rrect(158, 612, 228, 668, 8, (246, 238, 216))
    blob(282, 756, 150, 34, 0.08, 11, (252, 248, 238))
    blob(330, 768, 96, 22, 0.08, 12, (252, 248, 238))
    poly([(752, 660), (936, 660), (906, 756), (782, 756)], (150, 164, 178))
    ellipse(844, 660, 92, 16, (222, 232, 240))
    ellipse(844, 660, 68, 8, (250, 246, 232))
    thick_line(880, 664, 948, 556, 12, (170, 116, 62))
    ellipse(952, 556, 16, 18, (186, 130, 74))
    rndd = random.Random(31)
    for _ in range(26):
        ellipse(rndd.uniform(220, 780), rndd.uniform(690, 790), rndd.uniform(8, 26), rndd.uniform(8, 26), (255, 252, 244), 80)
    rrect(432, 668, 466, 756, 12, (120, 124, 132))
    rrect(558, 668, 592, 756, 12, (120, 124, 132))
    rrect(406, 744, 484, 776, 14, (92, 96, 106))
    rrect(540, 744, 618, 776, 14, (92, 96, 106))
    blob(445, 758, 40, 12, 0.1, 21, (252, 248, 238), 220)
    blob(579, 758, 40, 12, 0.1, 22, (252, 248, 238), 220)
    rrect(414, 452, 610, 700, 44, (146, 152, 164))
    poly([(446, 528), (578, 528), (592, 700), (432, 700)], (244, 232, 202))
    thick_line(466, 460, 486, 528, 10, (178, 158, 118))
    thick_line(558, 460, 538, 528, 10, (178, 158, 118))
    rrect(478, 620, 546, 672, 8, (238, 224, 192))
    blob(492, 586, 34, 16, 0.15, 41, (255, 252, 244), 160)
    blob(548, 648, 26, 12, 0.15, 42, (255, 252, 244), 140)
    blob(470, 680, 30, 10, 0.15, 43, (255, 252, 244), 140)
    thick_line(430, 500, 372, 400, 34, (146, 152, 164))
    thick_line(372, 400, 350, 268, 34, (146, 152, 164))
    thick_line(594, 500, 656+sway, 402, 34, (146, 152, 164))
    thick_line(656+sway, 402, 688+sway, 272, 34, (146, 152, 164))
    ellipse(424, 496, 30, 30, (126, 132, 146))
    ellipse(600, 496, 30, 30, (126, 132, 146))
    ellipse(372, 400, 20, 20, (126, 132, 146))
    ellipse(656+sway, 402, 20, 20, (126, 132, 146))
    for hx, hy in [(350, 268), (688+sway, 272)]:
        ellipse(hx, hy, 24, 24, (110, 116, 130))
        for dx in (-14, 0, 14):
            thick_line(hx+dx, hy-6, hx+dx*1.4, hy-30, 9, (110, 116, 130))
    ellipse(512, 330, 258, 258, (255, 232, 178), 55)
    rrect(488, 430, 536, 470, 8, (110, 116, 130))
    thick_line(512, 232, 512, 190, 8, (92, 98, 112))
    ellipse(512, 182, 13, 13, (255, 176, 84))
    ellipse(508, 178, 4, 4, (255, 230, 180))
    rrect(382, 330, 414, 392, 12, (126, 132, 146))
    rrect(610, 330, 642, 392, 12, (126, 132, 146))
    ellipse(398, 361, 10, 10, (104, 110, 124))
    ellipse(626, 361, 10, 10, (104, 110, 124))
    rrect(404, 238, 620, 444, 52, (168, 176, 190))
    rrect(430, 266, 594, 416, 36, (42, 52, 68))
    if variant == "C":
        thick_line(462, 328, 494, 328, 14, (255, 196, 92))
        arc(555, 321, 19, 19, 0, 180, (255, 196, 92), 13)
    else:
        ellipse(478, 324, 17, 17, (255, 196, 92))
        ellipse(473, 319, 5, 5, (255, 240, 200))
        thick_line(528, 330, 562, 318, 14, (255, 196, 92))
    arc(512, 370, 46, 34, 15, 165, (255, 196, 92), 11)
    ellipse(452, 362, 12, 12, (255, 138, 128), 150)
    ellipse(572, 362, 12, 12, (255, 138, 128), 150)
    blob(470, 252, 70, 20, 0.12, 51, (255, 252, 244), 185)
    blob(556, 258, 54, 16, 0.12, 52, (255, 252, 244), 165)
    blob(420, 320, 18, 34, 0.12, 53, (255, 252, 244), 155)
    blob(604, 310, 18, 30, 0.12, 54, (255, 252, 244), 155)
    blob(512, 432, 60, 12, 0.12, 55, (255, 252, 244), 145)
    lx, ly = 512, 185
    blob(lx+86, ly+18, 108, 62, 0.10, 61, (196, 124, 58))
    pts = []
    for i in range(31):
        t = i / 30.0
        x = lx - 168 + t * 360
        dome = 112 * math.sin(math.pi * min(1.0, t*1.12)) ** 0.9
        if t > 0.62:
            dome -= (t - 0.62) * lean * 2.2
        y = ly + 58 - dome + (t-0.5) * lean * 0.55
        pts.append((x, y))
    pts += [(lx+192+lean*0.3, ly+78), (lx+150, ly+92), (lx-150, ly+92), (lx-192, ly+78)]
    poly(pts, (216, 146, 72))
    poly([(lx-120, ly-18), (lx+60, ly-44), (lx+130, ly+6), (lx+40, ly+34), (lx-80, ly+26)], (240, 196, 128))
    for sx in (-86, -6, 74):
        y0 = ly - 6 + abs(sx)*0.18
        thick_line(lx+sx-30, y0+8, lx+sx+34, y0-10, 11, (250, 232, 190))
    rnd2 = random.Random(99)
    for _ in range(22):
        x = rnd2.uniform(lx-140, lx+160); y = rnd2.uniform(ly-36, ly+52)
        ellipse(x, y, 5, 3, (250, 224, 168))
    blob(lx-60, ly+30, 70, 18, 0.12, 71, (255, 252, 244), 115)
    ellipse(lx+196+lean*0.3, ly+84, 9, 9, (250, 240, 214))
    thick_line(lx+196+lean*0.3, ly+84, lx+200+lean*0.3, ly+104, 7, (250, 240, 214))
    for (pxx, pyy, pr) in [(300, 250, 34), (724, 238, 40), (330, 330, 26), (716, 330, 28), (512, 150, 30)]:
        ellipse(pxx, pyy, pr, pr, (255, 252, 244), 100)
    rnd3 = random.Random(123)
    for _ in range(40):
        ellipse(rnd3.uniform(260, 760), rnd3.uniform(140, 380), rnd3.uniform(3, 9), rnd3.uniform(3, 9), (255, 252, 244), 165)
    rrect(756, 820, 920, 872, 10, (244, 232, 202))
    thick_line(776, 840, 900, 840, 7, (146, 94, 48))
    thick_line(790, 856, 886, 856, 6, (170, 120, 68))
    return buf

def downsample(buf):
    out = bytearray(W * H * 3)
    n = SS * SS
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                for dx in range(SS):
                    i = ((y*SS+dy) * RW + (x*SS+dx)) * 3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            o = (y * W + x) * 3
            out[o] = r // n; out[o+1] = g // n; out[o+2] = b // n
    return bytes(out)

def chunk(t, data):
    return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xffffffff)

def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y*stride:(y+1)*stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)

def main():
    variant = os.environ.get("LOAF_VARIANT", "A").upper()  # A won self-play: clearest sag+glow balance
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    rgb = downsample(draw(variant))
    write_png(os.path.join(out_dir, "entry.png"), rgb)
    print(f"wrote {out_dir}/entry.png variant={variant} {W}x{H}")

if __name__ == "__main__":
    main()
