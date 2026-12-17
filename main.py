#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Procedurally draws one 1024x768 PNG: a cat sitting on a keyboard,
one paw still planted on the keys, the other raised in denial,
staring innocently at the viewer while the monitor glows with
the gibberish it just typed. Standard library only, deterministic.
"""
import math
import os
import struct
import zlib

W, H = 1024, 768
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i + 3] = bytes(c)


def rrect(x0, y0, x1, y1, r, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            dx = max(x0 + r - x, 0, x - (x1 - r - 1))
            dy = max(y0 + r - y, 0, y - (y1 - r - 1))
            if dx * dx + dy * dy <= r * r:
                set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(cy - R, cy + R + 1):
        for x in range(cx - R, cx + R + 1):
            dx, dy = x - cx, y - cy
            u = dx * cr + dy * sr
            v = -dx * sr + dy * cr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                set_px(x, y, c)


def poly(points, c):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    r = w / 2.0
    for s in range(steps + 1):
        t = s / steps
        ellipse(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                r, r, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        ellipse(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                w / 2.0, w / 2.0, c)


# palette
BG = (24, 42, 66)
BG2 = (16, 30, 50)
WALL_DOT = (34, 58, 88)
DESK = (122, 74, 44)
DESK_D = (92, 54, 32)
MON = (28, 30, 40)
SCR = (168, 236, 255)
SCR_D = (110, 200, 235)
INK = (18, 60, 92)
INK2 = (200, 60, 90)
KB = (42, 46, 62)
KB_D = (28, 30, 44)
KEY = (232, 236, 245)
KEY_D = (190, 198, 214)
KEY_HI = (255, 205, 70)
CAT = (245, 150, 55)
CAT_D = (205, 108, 32)
CAT_L = (255, 205, 140)
CREAM = (255, 240, 218)
PINK = (250, 140, 160)
WHITE = (255, 255, 255)
BLACK = (22, 20, 28)
EYE = (30, 140, 90)


def draw():
    # background wall gradient + dots
    for y in range(H):
        t = y / H
        c = tuple(int(BG[i] * (1 - t) + BG2[i] * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    for gy in range(40, 560, 72):
        for gx in range(36, W, 72):
            ellipse(gx + (36 if (gy // 72) % 2 else 0), gy, 5, 5, WALL_DOT)

    # desk
    rect(0, 600, W, H, DESK)
    rect(0, 600, W, 618, DESK_D)
    for x in range(-40, W, 170):
        line(x, 640, x + 90, 768, 4, DESK_D)

    # ---- monitor (upper left, glowing) ----
    # glow halo
    for r in range(46, 0, -6):
        for y in range(60 - r // 3, 470 + r // 3, 4):
            for x in range(52 - r // 2, 560 + r // 2, 4):
                blend_px(x, y, (90, 200, 240), 0.05)
    rrect(52, 62, 560, 462, 22, MON)
    rrect(72, 82, 540, 416, 12, SCR)
    # screen inner shading bottom
    rect(72, 380, 540, 416, SCR_D)
    # title bar dots
    for i, c in enumerate([(240, 90, 90), (250, 200, 80), (90, 210, 130)]):
        ellipse(100 + i * 34, 108, 11, 11, c)
    rect(210, 100, 430, 116, (140, 215, 245))
    # gibberish rows: real typed letters (home-row mash) in a tiny
    # 5x7 bitmap font, scaled up so it reads as typing at thumbnail size
    FONT = {
        'a': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
        's': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
        'd': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
        'f': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
        'g': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
        'h': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
        'j': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
        'k': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
        'l': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
        'q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
        'w': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
        'e': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
        'r': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
        't': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
        'y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
        'u': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
        'i': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
        'o': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
        'p': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
        'z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
        'x': ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
        'c': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
        'v': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
        'b': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
        'n': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
        'm': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
        ';': ("00000", "00110", "00110", "00000", "00110", "00100", "01000"),
        ' ': ("00000",) * 7,
    }
    lines = [
        "asdfjkl; asdf",
        "qwertyuioppp",
        "zxcvbnm asdf",
        "lkjhgfdsa;;;",
        "ppppooooiiii",
        "asdf asdf asd",
    ]
    sc = 3
    y = 140
    for li, text in enumerate(lines):
        x = 94
        for ch in text:
            glyph = FONT[ch]
            c = INK2 if (li == 3 and ch == ';') else INK
            for gy, bits in enumerate(glyph):
                for gx, bit in enumerate(bits):
                    if bit == '1':
                        rect(x + gx * sc, y + gy * sc,
                             x + gx * sc + sc, y + gy * sc + sc, c)
            x += 6 * sc + 5
        y += 40
    # blinking cursor block after the last mash
    rect(94, y + 2, 118, y + 26, INK2)
    # monitor stand
    poly([(270, 462), (342, 462), (366, 540), (246, 540)], MON)
    rrect(190, 536, 422, 562, 12, MON)

    # ---- keyboard (big, bottom, slight perspective) ----
    poly([(70, 612), (880, 560), (985, 712), (120, 768)], KB_D)
    poly([(84, 604), (872, 552), (968, 700), (132, 752)], KB)
    # key rows in perspective
    for row in range(4):
        t = row / 3.0
        y_top = 588 + row * 34
        x_start = 130 + row * 14
        x_end = 900 - row * 6
        n = 11
        kw = (x_end - x_start) / n
        for k in range(n):
            kx = int(x_start + k * kw)
            # pressed/highlighted keys where the planted paw lands
            hot = (row >= 1 and 3 <= k <= 6)
            c = KEY_HI if hot else KEY
            poly([(kx + 4, y_top), (kx + int(kw) - 6, y_top - 3),
                  (kx + int(kw) - 2, y_top + 24), (kx + 8, y_top + 27)], c)
            poly([(kx + 4, y_top + 24), (kx + int(kw) - 2, y_top + 21),
                  (kx + int(kw) - 2, y_top + 27), (kx + 8, y_top + 30)],
                 KEY_D)
    # spacebar
    poly([(300, 730), (640, 716), (652, 744), (312, 758)], KEY)

    # ---- cat body sitting on keyboard (right of center) ----
    # tail curling around left side, tip up
    arc(560, 640, 120, math.radians(150), math.radians(330), 34, CAT_D)
    ellipse(452, 560, 26, 34, CAT, rot=0.4)
    ellipse(452, 548, 16, 22, CREAM, rot=0.4)
    # haunches / body
    ellipse(712, 560, 185, 150, CAT)
    ellipse(712, 585, 128, 112, CAT_L)          # belly
    ellipse(578, 640, 78, 52, CAT_D)            # left haunch
    ellipse(852, 640, 78, 52, CAT_D)            # right haunch
    # body stripes
    for sx, sy, rot in [(590, 500, 0.5), (575, 555, 0.3), (845, 500, -0.5),
                        (858, 555, -0.3)]:
        ellipse(sx, sy, 34, 11, CAT_D, rot=rot)
    # hind feet on desk/keyboard edge
    ellipse(612, 692, 46, 24, CAT)
    ellipse(868, 688, 52, 26, CAT)
    for fx in (592, 612, 632, 844, 868, 892):
        line(fx, 672, fx, 692, 5, CAT_D)

    # planted front leg reaching left-down -> paw ON the highlighted
    # keys, clear of the body so the crime reads at thumbnail size
    line(640, 545, 512, 632, 64, CAT)
    ellipse(492, 652, 62, 37, CAT)              # paw planted on keys
    ellipse(492, 644, 62, 33, CAT_L)
    for tx in (454, 480, 506, 532):             # toe separations
        line(tx, 620, tx - 3, 652, 7, CAT_D)
    ellipse(492, 666, 22, 11, PINK)             # main pad hint

    # raised denial paw (right side, up by face, palm out, waving "no")
    line(800, 545, 910, 425, 58, CAT)
    # denial wave arcs beside the raised paw
    arc(922, 392, 82, math.radians(-55), math.radians(15), 10,
        (255, 220, 120))
    arc(922, 392, 104, math.radians(-45), math.radians(5), 10,
        (255, 220, 120))
    ellipse(922, 392, 52, 60, CAT)              # raised paw
    ellipse(922, 398, 40, 48, CAT_L)
    ellipse(922, 416, 20, 16, PINK)             # palm pad
    for bx, by in [(892, 362), (916, 348), (942, 356), (954, 380)]:
        ellipse(bx, by, 11, 14, PINK)           # toe beans

    # ---- head (large) ----
    # head-shake "no no no" motion marks tight beside the cheeks
    for (mx, my, r, a0, a1) in [(915, 250, 40, -1.2, 0.1)]:
        arc(mx, my, r, a0, a1, 11, (255, 220, 120))
    # ears
    poly([(545, 235), (565, 108), (672, 185)], CAT)
    poly([(875, 235), (855, 108), (748, 185)], CAT)
    poly([(572, 212), (584, 142), (640, 190)], PINK)
    poly([(848, 212), (836, 142), (780, 190)], PINK)
    # face
    ellipse(710, 330, 196, 168, CAT)
    ellipse(710, 392, 128, 92, CREAM)          # muzzle area
    # forehead stripes
    for sx in (655, 710, 765):
        line(sx, 178, sx, 222, 13, CAT_D)
    for sx, sy, rot in [(545, 330, 0.15), (875, 330, -0.15),
                        (555, 385, 0.3), (865, 385, -0.3)]:
        ellipse(sx, sy, 36, 10, CAT_D, rot=rot)
    # wide innocent eyes looking straight at viewer
    for ex in (632, 788):
        ellipse(ex, 318, 52, 58, WHITE)
        ellipse(ex, 322, 34, 42, EYE)
        ellipse(ex, 322, 17, 30, BLACK)         # big dilated pupil
        ellipse(ex - 12, 300, 12, 12, WHITE)    # catchlight
        ellipse(ex + 13, 340, 6, 6, WHITE)
        # raised innocent brows
        arc(ex, 252, 46, math.radians(205), math.radians(335), 10, CAT_D)
    # nose + tiny "who, me?" mouth
    poly([(688, 398), (732, 398), (710, 422)], PINK)
    arc(688, 424, 24, math.radians(15), math.radians(150), 7, BLACK)
    arc(732, 424, 24, math.radians(30), math.radians(165), 7, BLACK)
    # flat, tight "wasn't me" mouth under the w
    line(682, 462, 738, 462, 8, BLACK)
    # one guilty sweat drop flying off the forehead
    poly([(892, 150), (872, 194), (912, 194)], (140, 220, 255))
    ellipse(892, 196, 20, 18, (140, 220, 255))
    ellipse(884, 188, 6, 8, WHITE)
    # whiskers
    for (x0, y0, x1, y1) in [(600, 405, 470, 385), (600, 428, 478, 432),
                             (600, 450, 492, 478), (820, 405, 950, 385),
                             (820, 428, 942, 432), (820, 450, 928, 478)]:
        line(x0, y0, x1, y1, 5, WHITE)
    # blush of guilt
    for bx in (560, 860):
        for yy in range(392, 432, 3):
            for xx in range(bx - 34, bx + 34, 3):
                if ((xx - bx) / 34) ** 2 + ((yy - 412) / 20) ** 2 <= 1:
                    blend_px(xx, yy, PINK, 0.35)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
