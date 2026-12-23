"""Wide eyes, one paw still on the mug, seven coffee pawprints.

Pure standard-library deterministic rasterizer: a huge orange tabby sits
calmly beside a freshly toppled red coffee mug, one front paw still
resting on it, coffee splashed on its chest, a trail of coffee pawprints
leading straight back to the cat -- while its enormous eyes glance
pointedly away. Drawn shape by shape at twice final size, box
downsampled, PNG-encoded with zlib. No text in the picture.
"""

import math
import os
import struct
import zlib

S = 2
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


def span(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0))
    x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int((y1 + 1) * S)):
        span(y, x0 * S, (x1 + 1) * S - 1, c)


def ell(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = ((yy / S - cy) / ry) ** 2
            if t >= 1:
                continue
            dx = rx * math.sqrt(1 - t)
            span(yy, (cx - dx) * S, (cx + dx) * S, c)
    else:
        r = max(rx, ry)
        cs, sn = math.cos(rot), math.sin(rot)
        for yy in range(int((cy - r) * S), int((cy + r) * S) + 1):
            for xx in range(int((cx - r) * S), int((cx + r) * S) + 1):
                px, py = xx / S - cx, yy / S - cy
                u = (px * cs + py * sn) / rx
                v = (-px * sn + py * cs) / ry
                if u * u + v * v <= 1:
                    i = (yy * SW + xx) * 3
                    buf[i:i + 3] = bytes(c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(n + 1):
        t = i / n
        ell(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    n = max(8, int(abs(a1 - a0) * max(rx, ry) / 3))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ell(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


def blob(cx, cy, rx, ry, c, wob):
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi
        k = 1 + sum(wob[j] * math.sin(a * (j + 2) + j * 1.7) for j in range(len(wob)))
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    poly(pts, c)


def pawprint(cx, cy, s, ang, c):
    cs, sn = math.cos(ang), math.sin(ang)
    def at(dx, dy, rx, ry):
        ell(cx + dx * cs - dy * sn, cy + dx * sn + dy * cs, rx, ry, c, ang)
    at(0, 6 * s, 17 * s, 13 * s)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        at(dx * s, dy * s, 6.5 * s, 8.5 * s)


# palette
INK = (74, 44, 32)
CREAM = (255, 243, 222)
ORANGE = (243, 146, 55)
ORANGE_D = (214, 105, 32)
ORANGE_L = (252, 184, 96)
PINK = (244, 139, 152)
RED = (205, 52, 52)
RED_D = (160, 32, 40)
COFFEE = (92, 50, 26)
COFFEE_D = (62, 32, 16)
COFFEE_L = (150, 94, 52)


def background():
    for y in range(0, 660):
        t = y / 660
        c = tuple(int(a + (b - a) * t) for a, b in zip((255, 226, 178), (250, 196, 140)))
        rect(0, y, 1024, y, c)
    # window with daylight, top right
    rect(688, 46, 968, 330, (146, 196, 205))
    rect(706, 64, 950, 312, (190, 228, 232))
    ell(884, 128, 42, 42, (255, 240, 170))
    blob(790, 250, 86, 30, (238, 250, 248), [0.10, 0.06])
    blob(896, 282, 70, 24, (238, 250, 248), [0.08, 0.05])
    rect(818, 46, 838, 330, (146, 196, 205))
    rect(688, 176, 968, 194, (146, 196, 205))
    poly([(700, 330), (956, 330), (1000, 660), (620, 660)], (252, 222, 168))
    # wall picture + shelf with jars, top left
    rect(56, 64, 252, 238, (120, 78, 52))
    rect(72, 80, 236, 222, (176, 220, 196))
    ell(154, 140, 40, 40, (255, 214, 110))
    poly([(72, 222), (140, 150), (196, 222)], (96, 160, 110))
    poly([(150, 222), (206, 164), (236, 222)], (76, 138, 94))
    # bunting strung across the top of the wall
    arc(512, -330, 560, 400, 0.55, 2.59, 5, (146, 96, 58))
    cols = [RED, (240, 180, 70), (64, 150, 160), (244, 139, 152)]
    for i in range(11):
        a = 0.72 + i * 0.17
        x, y = 512 + 560 * math.cos(a), -330 + 400 * math.sin(a)
        poly([(x - 26, y), (x + 26, y), (x, y + 52)], cols[i % 4])
    # table
    for y in range(660, 1024):
        t = (y - 660) / 364
        c = tuple(int(a + (b - a) * t) for a, b in zip((196, 132, 80), (150, 94, 54)))
        rect(0, y, 1024, y, c)
    rect(0, 652, 1024, 666, (120, 74, 42))
    for x in range(-200, 1200, 210):
        line(x, 1024, x + 130, 666, 5, (132, 84, 48))
    for y in (760, 872, 968):
        line(0, y, 1024, y, 4, (140, 90, 52))


def spill_and_mug():
    # big glossy coffee river across the foreground
    blob(790, 918, 330, 118, COFFEE_D, [0.10, 0.07, 0.05])
    blob(780, 906, 310, 104, COFFEE, [0.10, 0.07, 0.05])
    blob(700, 884, 170, 44, COFFEE_L, [0.12, 0.06])
    arc(640, 900, 110, 32, 3.6, 5.2, 9, (196, 138, 84))
    for x, y, r in ((512, 856, 15), (560, 916, 11), (470, 936, 9), (985, 822, 13),
                    (930, 772, 9), (620, 806, 8), (1006, 906, 10)):
        ell(x, y, r, r * 0.62, COFFEE)
    # saucer flipped at the spill's edge + spoon in the foreground
    ell(952, 884, 66, 22, (238, 240, 242))
    ell(952, 878, 50, 15, (205, 216, 222))
    # pawprints stepped through the coffee, trailing toward the cat
    for x, y, s, a in ((906, 952, 1.1, -0.6), (812, 918, 1.02, -1.0),
                       (724, 956, 0.95, -0.5), (642, 920, 0.88, -0.95),
                       (572, 958, 0.82, -0.55), (506, 924, 0.76, -0.9),
                       (448, 960, 0.7, -0.5)):
        pawprint(x, y, s, a, (216, 168, 112))
    # toppled mug on its side, mouth toward viewer-right, big in frame
    ell(812, 838, 150, 36, (110, 66, 36))            # shadow
    arc(776, 664, 70, 46, 3.25, 6.15, 30, RED)       # handle up
    arc(776, 664, 70, 46, 3.25, 6.15, 12, RED_D)
    poly([(682, 706), (862, 672), (896, 818), (706, 852)], RED)
    ell(694, 778, 38, 74, RED_D)                     # base end
    poly([(706, 728), (866, 696), (874, 732), (712, 766)], (232, 96, 88))
    ell(880, 744, 50, 76, (255, 250, 240))           # rim
    ell(880, 744, 39, 63, COFFEE_D)                  # coffee inside
    ell(868, 716, 17, 27, COFFEE_L)
    ell(796, 792, 24, 24, CREAM)                     # paw-print motif
    for dx, dy in ((-27, -21), (-9, -31), (9, -31), (27, -21)):
        ell(796 + dx, 792 + dy, 8, 11, CREAM)
    # soft steam wisps still rising from the spill
    for x0 in (796, 902):
        for i in range(26):
            t = i / 25
            ell(x0 + 20 * math.sin(t * 5.2), 648 - t * 150,
                9 - 4 * t, 13 - 5 * t, (255, 248, 232))


def cat():
    # tail curling round the front, striped, tip near the spill
    arc(360, 872, 300, 104, 0.15, 3.05, 64, ORANGE)
    arc(360, 872, 300, 104, 0.15, 3.05, 64, ORANGE)
    for a in (0.45, 0.85, 1.25, 1.7, 2.15, 2.6):
        x, y = 360 + 300 * math.cos(a), 872 + 104 * math.sin(a)
        ell(x, y, 17, 30, ORANGE_D, a + 1.57)
    ell(648, 892, 30, 24, ORANGE_L)                  # tail tip
    # body
    ell(392, 676, 252, 292, ORANGE)
    ell(392, 726, 168, 224, CREAM)                   # chest/belly
    for x, y, a in ((196, 620, 0.5), (182, 716, 0.3), (588, 620, -0.5), (600, 716, -0.3)):
        ell(x, y, 20, 52, ORANGE_D, a)
    # hind paws
    ell(238, 936, 92, 42, ORANGE)
    ell(548, 936, 92, 42, ORANGE)
    for x in (206, 244, 516, 554):
        line(x, 912, x, 946, 7, ORANGE_D)
    # left front leg planted primly, edged so it reads against the belly
    line(320, 700, 316, 920, 92, ORANGE_D)
    line(320, 700, 316, 920, 80, ORANGE)
    ell(316, 932, 58, 34, CREAM)
    for x in (292, 320, 348):
        line(x, 914, x, 944, 6, ORANGE_D)
    # ears
    poly([(238, 300), (196, 96), (356, 196)], ORANGE)
    poly([(546, 300), (588, 96), (428, 196)], ORANGE)
    poly([(248, 272), (228, 150), (322, 210)], PINK)
    poly([(536, 272), (556, 150), (462, 210)], PINK)
    # head, huge
    ell(392, 366, 228, 208, ORANGE)
    ell(392, 452, 140, 96, CREAM)                    # muzzle
    for x in (316, 366, 418, 468):                   # forehead stripes
        line(x, 178, x + (x - 392) // 6, 238, 17, ORANGE_D)
    for x, y, a in ((196, 400, 1.35), (204, 462, 1.2), (588, 400, -1.35), (580, 462, -1.2)):
        ell(x, y, 42, 15, ORANGE_D, a)
    # raised innocent brows
    arc(300, 292, 62, 34, 3.5, 5.9, 13, INK)
    arc(484, 292, 62, 34, 3.5, 5.9, 13, INK)
    # enormous wide eyes glancing AWAY from the mug (to the left)
    for cx in (300, 484):
        ell(cx, 366, 66, 76, (255, 255, 255))
        ell(cx - 26, 356, 30, 38, (64, 140, 92))
        ell(cx - 28, 356, 16, 26, (24, 24, 28))
        ell(cx - 38, 338, 10, 13, (255, 255, 255))
        ell(cx - 16, 376, 5, 6, (255, 255, 255))
        arc(cx, 366, 66, 76, 3.4, 6.0, 9, INK)
    # nose + tiny flat "who, me?" mouth
    poly([(368, 448), (416, 448), (392, 476)], PINK)
    line(392, 476, 392, 494, 7, INK)
    arc(370, 492, 24, 15, 0.3, 2.6, 7, INK)
    arc(414, 492, 24, 15, 0.5, 2.8, 7, INK)
    ell(282, 478, 34, 18, (250, 170, 140))           # blush
    ell(502, 478, 34, 18, (250, 170, 140))
    for dy, a in ((-16, -0.16), (4, 0.02), (24, 0.2)):
        line(262, 462 + dy, 96, 446 + dy * 2, 6, (255, 252, 244))
        line(522, 462 + dy, 688, 446 + dy * 2, 6, (255, 252, 244))
    # coffee evidence ON the cat: cheek splash + chest drips
    for x, y, r in ((540, 430, 13), (562, 462, 9), (522, 468, 7), (446, 636, 14),
                    (488, 664, 10), (424, 682, 8), (468, 714, 9), (506, 706, 7),
                    (438, 740, 7)):
        ell(x, y, r, r * 0.8, COFFEE)
    line(446, 644, 432, 676, 7, COFFEE)
    # right front leg stretched out, paw still resting on top of the mug
    line(512, 694, 714, 700, 88, ORANGE_D)
    line(512, 694, 714, 700, 76, ORANGE)
    ell(730, 698, 58, 38, CREAM, -0.15)
    for dx in (-28, 0, 28):
        line(730 + dx, 676, 734 + dx, 710, 7, ORANGE_D)
    pawprint(730, 694, 0.55, 0.4, COFFEE)            # coffee on the guilty paw


def main():
    background()
    spill_and_mug()
    cat()
    # four more coffee pawprints walking off toward the viewer
    pawprint(648, 988, 0.95, 2.7, (216, 168, 112))
    for x, y, s, a in ((486, 1000, 1.0, 3.1), (372, 984, 1.05, 2.75),
                       (252, 1002, 1.1, 3.05)):
        pawprint(x, y, s, a, COFFEE_D)
    # downsample 2x and encode PNG
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for ch in range(3):
                a = buf[((2 * y) * SW + 2 * x) * 3 + ch]
                b = buf[((2 * y) * SW + 2 * x + 1) * 3 + ch]
                c = buf[((2 * y + 1) * SW + 2 * x) * 3 + ch]
                d = buf[((2 * y + 1) * SW + 2 * x + 1) * 3 + ch]
                out[i + ch] = (a + b + c + d) // 4
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    dest = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(png)
    print(dest, len(png))


if __name__ == "__main__":
    main()
