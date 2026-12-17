#!/usr/bin/env python3
"""The clock lost: a frantic alarm clock, a cat using it as a snooze button.
Stdlib-only deterministic PNG renderer, 1024x1024, no text anywhere."""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, c)
        return
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        lo = hi = None
        for x in range(int(cx - R), int(cx + R) + 1):
            px, py = x - cx, y - cy
            u = (px * ca + py * sa) / rx
            v = (-px * sa + py * ca) / ry
            if u * u + v * v <= 1:
                if lo is None:
                    lo = x
                hi = x
        if lo is not None:
            span(y, lo, hi, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def outlined_ellipse(cx, cy, rx, ry, fill, ink, rot=0.0, ow=9):
    ellipse(cx, cy, rx + ow, ry + ow, ink, rot)
    ellipse(cx, cy, rx, ry, fill, rot)


# palette
INK = (38, 30, 46)
NAVY = (24, 34, 72)
TEAL = (31, 92, 102)
CREAM = (255, 240, 205)
ORANGE = (245, 140, 40)
ORANGE_D = (214, 102, 24)
ORANGE_L = (255, 178, 84)
BELLY = (255, 226, 178)
PINK = (255, 138, 150)
RED = (222, 52, 52)
RED_D = (172, 32, 40)
GOLD = (255, 196, 64)
GOLD_D = (222, 148, 32)
WHITE = (255, 252, 244)
BLUE = (120, 205, 255)
PURPLE = (104, 72, 150)
RUG = (150, 62, 96)
RUG_D = (118, 44, 76)

# ---- background: night gradient + spotlight disc + floor ----
for y in range(H):
    t = y / H
    c = tuple(int(NAVY[i] + (TEAL[i] - NAVY[i]) * t) for i in range(3))
    span(y, 0, W - 1, c)
circle(540, 500, 470, (52, 116, 120))
circle(540, 500, 430, (66, 132, 130))
# stars (dots only, no text)
seed = 7
for _ in range(90):
    seed = (seed * 1103515245 + 12345) % 2147483648
    sx = seed % W
    seed = (seed * 1103515245 + 12345) % 2147483648
    sy = seed % 430
    r = 2 + seed % 3
    circle(sx, sy, r, (210, 230, 255))
# crescent moon top right
circle(905, 105, 52, CREAM)
circle(930, 92, 46, (30, 52, 88))
# floor + rug
rect(0, 850, W, H, (44, 40, 84))
ellipse(540, 905, 500, 105, RUG_D)
ellipse(540, 895, 470, 92, RUG)
ellipse(540, 895, 380, 66, (172, 82, 112))
ellipse(665, 902, 330, 52, (138, 58, 88))
ellipse(262, 898, 190, 40, (138, 58, 88))

# ---- CAT: huge, belly-up, blissfully asleep (right 2/3 of frame) ----
# tail curling around the front
arc(905, 760, 120, -0.4, 2.4, 58, INK)
arc(905, 760, 120, -0.4, 2.4, 42, ORANGE)
for a in (0.1, 0.7, 1.3, 1.9):
    tx, ty = 905 + 120 * math.cos(a), 760 + 120 * math.sin(a)
    line(tx - 14, ty - 20, tx + 14, ty + 20, 13, ORANGE_D)
# body
outlined_ellipse(660, 665, 320, 245, ORANGE, INK, rot=-0.08, ow=10)
ellipse(640, 700, 205, 165, BELLY, rot=-0.08)
# body stripes
for (sx, sy, ang) in [(905, 560, 0.7), (935, 640, 0.5), (920, 725, 0.3), (400, 585, -0.8)]:
    line(sx - 34 * math.cos(ang), sy - 34 * math.sin(ang),
         sx + 34 * math.cos(ang), sy + 34 * math.sin(ang), 17, ORANGE_D)
# hind feet with toe beans, kicked up in contentment
for (fx, fy, rot) in [(455, 855, -0.5), (860, 860, 0.45)]:
    outlined_ellipse(fx, fy, 92, 62, ORANGE, INK, rot=rot, ow=9)
    ellipse(fx, fy + 8, 44, 30, PINK, rot=rot)
    for k in (-1, 0, 1):
        circle(fx + k * 42 * math.cos(rot), fy - 34 + abs(k) * 8, 15, PINK)
# head
# ears (one folded flat over the ear facing the clock: soundproofing)
poly([(545, 300), (520, 130), (665, 215)], INK)
poly([(552, 285), (538, 162), (640, 222)], ORANGE)
poly([(560, 268), (552, 192), (612, 228)], PINK)
poly([(800, 215), (905, 120), (905, 300)], INK)
poly([(805, 228), (882, 152), (884, 288)], ORANGE)
poly([(820, 232), (862, 182), (862, 262)], PINK)
outlined_ellipse(715, 385, 215, 190, ORANGE, INK, ow=10)
# forehead stripes
for dx in (-70, 0, 70):
    line(715 + dx, 215, 715 + dx * 1.15, 275, 16, ORANGE_D)
# muzzle
ellipse(690, 470, 118, 78, BELLY)
# closed blissful eyes (deep downward arcs)
arc(612, 385, 52, 0.25, math.pi - 0.25, 15, INK)
arc(800, 385, 52, 0.25, math.pi - 0.25, 15, INK)
# nose + open snoring mouth with tongue
poly([(672, 440), (716, 440), (694, 466)], PINK)
ellipse(694, 512, 42, 34, (120, 36, 52))
ellipse(694, 530, 30, 18, PINK)
# whiskers, limp
for (y0, y1) in [(455, 440), (480, 488), (505, 535)]:
    line(585, y0, 455, y1, 7, WHITE)
    line(800, y0, 925, y1 - 12, 7, WHITE)
# rosy cheeks: deep, happy sleep
ellipse(575, 455, 42, 24, (255, 166, 130))
ellipse(845, 455, 42, 24, (255, 166, 130))
# sleep bubbles rising from the nose
for (bx, by, br) in [(822, 408, 14), (872, 338, 22), (922, 258, 30)]:
    circle(bx, by, br, (190, 225, 255))
    circle(bx - br // 3, by - br // 3, max(4, br // 4), WHITE)

# ---- CLOCK: small, red, screaming itself hoarse (left) ----
CX, CY = 268, 600
# legs, braced and trembling
line(CX - 80, CY + 130, CX - 118, CY + 225, 26, INK)
line(CX + 80, CY + 130, CX + 128, CY + 222, 26, INK)
ellipse(CX - 128, CY + 232, 42, 17, INK)
ellipse(CX + 140, CY + 230, 42, 17, INK)
# bells: one still ringing, hammer mid-swing
outlined_ellipse(CX - 118, CY - 168, 82, 52, GOLD, INK, rot=-0.65, ow=8)
outlined_ellipse(CX + 118, CY - 168, 82, 52, GOLD, INK, rot=0.65, ow=8)
ellipse(CX - 140, CY - 188, 34, 18, (255, 226, 140), rot=-0.65)
ellipse(CX + 96, CY - 188, 34, 18, (255, 226, 140), rot=0.65)
line(CX, CY - 150, CX + 44, CY - 215, 15, INK)
circle(CX + 50, CY - 220, 21, INK)
circle(CX + 50, CY - 220, 14, RED)
# body
circle(CX, CY, 168, INK)
circle(CX, CY, 158, RED)
circle(CX, CY, 132, CREAM)
# hour dots (no numerals: no text of any kind)
for k in range(12):
    a = k * math.pi / 6
    r = 112
    circle(CX + r * math.cos(a), CY + r * math.sin(a), 9 if k % 3 == 0 else 6, INK)
# hands flung wide in panic
line(CX, CY, CX - 62, CY - 88, 17, INK)
line(CX, CY, CX + 96, CY - 40, 13, RED_D)
circle(CX, CY, 15, INK)
# bulging eyes staring at the cat, squeezed brows
for ex in (CX - 52, CX + 52):
    circle(ex, CY - 58, 33, INK)
    circle(ex, CY - 58, 27, WHITE)
    circle(ex + 13, CY - 58, 12, INK)
    circle(ex + 17, CY - 63, 4, WHITE)
line(CX - 88, CY - 108, CX - 24, CY - 88, 13, INK)
line(CX + 88, CY - 108, CX + 24, CY - 88, 13, INK)
# screaming mouth
ellipse(CX, CY + 62, 46, 56, INK)
ellipse(CX, CY + 62, 38, 48, (120, 36, 52))
ellipse(CX, CY + 92, 26, 18, PINK)
rect(CX - 30, CY + 18, CX + 30, CY + 34, WHITE)
# sweat flying off
for (sx, sy) in [(CX - 185, CY - 90), (CX - 205, CY + 5), (CX + 185, CY - 120), (CX - 160, CY - 185)]:
    ellipse(sx, sy, 12, 21, BLUE)
    circle(sx, sy - 18, 8, BLUE)
# ringing motion arcs around both bells
for rr in (104, 136):
    arc(CX - 118, CY - 175, rr, 2.6, 4.3, 11, GOLD)
    arc(CX + 118, CY - 175, rr, -1.2, 0.5, 11, GOLD)

# cat's foreleg reaches over first (trumpet will cross in front of it)
line(545, 545, 400, 410, 78, INK)
line(545, 545, 400, 410, 58, ORANGE)
line(505, 500, 462, 452, 14, ORANGE_D)

# clock's arm: trumpet blasted straight at the cat's folded ear
line(CX + 135, CY + 55, 430, 545, 20, INK)
line(430, 545, 458, 452, 20, INK)
poly([(438, 402), (470, 478), (600, 398), (548, 268)], INK)
poly([(450, 408), (472, 462), (588, 392), (546, 286)], GOLD)
ellipse(572, 338, 26, 76, GOLD_D, rot=0.62)
ellipse(572, 338, 14, 60, (150, 92, 20), rot=0.62)
line(452, 440, 412, 472, 16, GOLD_D)
circle(458, 446, 17, INK)  # hand gripping the trumpet
# gold sound rings hitting the ear and dying there
for rr, ww in [(46, 11), (82, 9)]:
    arc(612, 330, rr, -0.9, 0.55, ww, GOLD)
# feather arm tickling the nose: big, pink, impossible to miss
line(CX + 120, CY + 105, 478, 655, 18, INK)
circle(484, 657, 16, INK)
line(484, 657, 642, 478, 10, (190, 70, 110))
for t in (0.15, 0.35, 0.55, 0.75, 0.92):
    fx = 484 + (642 - 484) * t
    fy = 657 + (478 - 657) * t
    s = 34 + 24 * t
    ellipse(fx - 16, fy - 26, s, 15, PINK, rot=-1.05)
    ellipse(fx + 18, fy + 18, s, 15, (255, 170, 185), rot=-0.1)

# ---- THE PUNCHLINE: the cat's paw presses snooze on the clock's head ----
# snooze button squashed flat, visible either side of the paw
rect(CX - 58, CY - 198, CX + 118, CY - 170, INK)
rect(CX - 50, CY - 193, CX + 110, CY - 176, RED_D)
outlined_ellipse(382, 398, 86, 56, ORANGE, INK, rot=-0.5, ow=9)
for k in (-1, 0, 1):
    circle(382 + k * 43, 378 - abs(k) * 6, 17, PINK)
ellipse(382, 414, 36, 24, PINK, rot=-0.5)

# ---- evidence of a long, losing night on the floor ----
# fallen spare bell, dented, knob up
outlined_ellipse(145, 902, 68, 42, GOLD, INK, rot=0.3, ow=7)
ellipse(122, 884, 30, 15, (255, 226, 140), rot=0.3)
circle(185, 872, 13, INK)
line(105, 888, 148, 922, 8, GOLD_D)
line(148, 922, 132, 938, 8, GOLD_D)
# tipped-over coffee cup, puddle spreading toward the cat (untouched)
poly([(318, 868), (418, 868), (400, 942), (336, 942)], INK)
poly([(328, 878), (408, 878), (394, 932), (342, 932)], WHITE)
rect(332, 888, 404, 906, RED)
ellipse(478, 948, 88, 16, (96, 58, 34))
arc(416, 902, 30, -1.2, 1.2, 11, INK)
# exhausted wind-up key, drooping
line(CX - 158, CY + 60, CX - 205, CY + 105, 14, INK)
arc(CX - 228, CY + 128, 30, 0, 2 * math.pi, 12, GOLD_D)
line(CX - 228, CY + 98, CX - 228, CY + 158, 10, GOLD_D)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))
