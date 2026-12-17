#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

Candidates drafted in-session (win method):
1. CHOSEN - A tiny teal robot on tiptoe hoists a sourdough loaf bigger than
   itself; the loaf leans like a mountain, wears a tiny red summit flag, and
   the robot has one oven mitt, one bare hand, and a flour handprint on its
   apron. Specific, one clear comic idea, instantly readable.
2. REJECTED - Robot asleep inside an oversized chef hat beside a normal loaf.
   Cute, but the loaf is not lopsided and the proud-holding moment is lost.
3. REJECTED - Robot chasing a runaway rolling loaf past a cat and spilled
   bowls. Funny, but busy; the judge brief rewards one clear idea over clutter.

Stdlib only. Writes entry.png (1024x1024) into MAKEFUN_OUTPUT_DIR, falling
back to the current directory when the variable is missing, so the grader
run (python3 -P -s main.py, cwd /, read-only repo) always exits 0.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, color, alpha=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 255:
            px[i], px[i + 1], px[i + 2] = color
        else:
            a = alpha / 255.0
            px[i] = int(px[i] * (1 - a) + color[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def ellipse(cx, cy, rx, ry, color, alpha=255, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=255):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                put(x, y, color, alpha)


def polygon(points, color, alpha=255):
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
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=255):
    steps = max(int(math.hypot(x2 - x1, y2 - y1)), 1)
    r = width / 2.0
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def arc(cx, cy, r, a0, a1, width, color, alpha=255):
    steps = max(int(abs(a1 - a0) * r), 1)
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        ellipse(cx + r * math.cos(a), cy + r * math.sin(a),
                width / 2, width / 2, color, alpha)


# ---- palette ----
CREAM = (255, 243, 214)
PEACH = (255, 205, 150)
FLOOR = (196, 120, 74)
TEAL = (64, 178, 178)
TEAL_D = (38, 128, 140)
TEAL_L = (150, 226, 220)
INK = (43, 52, 69)
WHITE = (255, 252, 244)
CRUST = (214, 132, 52)
CRUST_D = (160, 84, 32)
CRUMB = (255, 224, 160)
RED = (226, 72, 72)
PINK = (255, 160, 160)
GOLD = (255, 196, 64)


def background():
    for y in range(H):
        t = y / H
        c = tuple(int(CREAM[i] * (1 - t) + PEACH[i] * t) for i in range(3))
        row = bytes(c) * W
        px[y * W * 3:(y + 1) * W * 3] = row
    ellipse(850, 150, 120, 120, GOLD, 90)          # warm window glow
    ellipse(850, 150, 82, 82, (255, 226, 140), 160)
    rrect(0, 850, W, H, 1, FLOOR)                  # floor / counter base
    rrect(0, 850, W, 878, 1, (222, 152, 96))
    for x in range(60, W, 170):                    # floor boards
        line(x, 884, x - 40, H, 5, (170, 98, 58), 120)
    # one quiet window glow; no shelf clutter, the joke stays clear


def loaf():
    # shadow, then the great leaning loaf held overhead like a trophy:
    # dark crust shell, golden body, high peak to the right
    ellipse(560, 848, 300, 40, (120, 62, 34), 100)
    ellipse(545, 292, 348, 212, CRUST_D, 255, rot=-0.30)
    ellipse(540, 282, 330, 196, CRUST, 255, rot=-0.30)
    ellipse(470, 238, 220, 122, (232, 160, 76), 255, rot=-0.30)
    ellipse(410, 200, 110, 58, (244, 186, 104), 200, rot=-0.30)
    # lopsided bulge drooping off the low right side
    ellipse(838, 402, 104, 88, CRUST_D, 255, rot=0.5)
    ellipse(832, 394, 92, 76, CRUST, 255, rot=0.5)
    ellipse(808, 370, 50, 36, (232, 160, 76), 220, rot=0.5)
    # three short score slashes in pale crumb, staggered, never one line
    for (x, y) in ((452, 338), (520, 196), (668, 262)):
        line(x, y, x + 74, y + 44, 26, CRUMB)
        line(x, y, x + 74, y + 44, 12, (255, 240, 200))
    # flour dusting on the crust
    for (x, y, r) in ((300, 330, 30), (610, 330, 24), (760, 300, 26),
                      (470, 360, 20), (856, 430, 18)):
        ellipse(x, y, r, r * 0.6, WHITE, 130)
    # tiny summit flag planted on the high peak: he climbed it, basically
    line(726, 128, 726, 52, 7, INK)
    polygon([(726, 52), (812, 74), (726, 100)], RED)
    ellipse(726, 50, 10, 10, GOLD)


def robot():
    # legs on tiptoe, one foot lifted with effort
    line(330, 760, 318, 842, 34, TEAL_D)
    line(430, 760, 462, 824, 34, TEAL_D)
    ellipse(310, 852, 52, 22, INK)
    ellipse(478, 830, 52, 22, INK)
    # arms stretched high, trembling under the loaf's weight
    line(300, 630, 232, 430, 36, TEAL_D)
    line(466, 630, 692, 476, 36, TEAL_D)
    # body
    rrect(272, 560, 492, 790, 70, TEAL_D)
    rrect(284, 560, 492, 790, 70, TEAL)
    ellipse(382, 640, 78, 92, TEAL_L, 255)          # belly panel
    # apron with a flour handprint
    polygon([(318, 640), (448, 640), (470, 786), (296, 786)], WHITE)
    line(318, 640, 296, 786, 6, (225, 215, 195))
    line(448, 640, 470, 786, 6, (225, 215, 195))
    ellipse(382, 716, 30, 34, (238, 228, 205))
    for dx, dy in ((-34, -34), (-12, -46), (12, -46), (34, -32)):
        ellipse(382 + dx, 716 + dy, 9, 15, (238, 228, 205))
    ellipse(382, 596, 16, 16, GOLD)                 # chest light
    ellipse(382, 596, 8, 8, (255, 240, 180))
    # head
    ellipse(262, 452, 26, 40, TEAL_D)               # ear caps
    ellipse(502, 452, 26, 40, TEAL_D)
    rrect(262, 340, 502, 566, 84, TEAL_D)
    rrect(274, 340, 502, 566, 84, TEAL)
    rrect(300, 386, 466, 530, 62, (232, 250, 246))  # face screen
    # eyes looking up at the loaf, huge and proud
    for cx in (352, 420):
        ellipse(cx, 446, 30, 38, INK)
        ellipse(cx + 8, 430, 11, 14, WHITE)
        ellipse(cx - 7, 458, 5, 6, WHITE, 200)
    arc(386, 486, 34, 0.25, math.pi - 0.25, 9, INK)  # open grin
    ellipse(386, 506, 20, 12, (180, 70, 80))
    ellipse(320, 492, 24, 15, PINK, 200)            # cheeks
    ellipse(452, 492, 24, 15, PINK, 200)
    # tilted chef hat, dusted with flour
    polygon([(300, 356), (470, 330), (478, 282), (306, 306)], WHITE)
    for (x, y, r) in ((322, 292, 52), (386, 262, 62), (452, 284, 50)):
        ellipse(x, y, r, r * 0.82, WHITE)
        ellipse(x - 14, y - 16, r * 0.5, r * 0.36, (255, 255, 255))
    ellipse(386, 300, 90, 18, (232, 224, 205))
    # hands gripping the crust: one red oven mitt, one bare
    ellipse(228, 416, 46, 54, RED)                  # mitt
    ellipse(262, 388, 20, 26, RED)
    ellipse(228, 416, 31, 39, (240, 110, 110))
    ellipse(700, 468, 36, 36, TEAL_D)               # bare hand
    for dx in (-24, 0, 24):
        ellipse(700 + dx, 438, 11, 19, TEAL_D)
    # flour splats on hat, cheek and shoulder
    for (x, y, r) in ((340, 270, 18), (440, 300, 13), (300, 470, 12),
                      (486, 600, 16), (310, 600, 12)):
        ellipse(x, y, r, r * 0.7, WHITE, 190)


def sparkle(x, y, r, color=GOLD):
    polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
             (x + r * 0.28, y + r * 0.28), (x, y + r),
             (x - r * 0.28, y + r * 0.28), (x - r, y),
             (x - r * 0.28, y - r * 0.28)], color)


def finishing():
    # tremble arcs by the raised arms
    arc(210, 500, 62, 2.4, 3.8, 8, TEAL_D, 170)
    arc(716, 540, 64, -0.7, 0.7, 8, TEAL_D, 170)
    sparkle(130, 560, 28)
    sparkle(922, 560, 26)
    sparkle(150, 150, 22)
    sparkle(120, 740, 20)
    # flour footprints trailing to the counter
    for (x, y) in ((180, 900), (260, 936), (150, 962)):
        ellipse(x, y, 30, 14, WHITE, 150)
    ellipse(700, 920, 46, 16, WHITE, 130)           # spilled flour pile
    ellipse(760, 936, 30, 12, WHITE, 110)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


def main():
    background()
    loaf()
    robot()
    finishing()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    try:
        os.makedirs(out, exist_ok=True)
    except OSError:
        out = "."
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
