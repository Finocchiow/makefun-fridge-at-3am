#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Draws ONE PNG with the standard library only (zlib + struct): three
leftover containers caught mid-meeting when the fridge door opens at
3 a.m. The tall pickle jar leads from the middle, spoon-gavel raised;
a tub and a ketchup bottle freeze beside it, all eyes on the door
light. Milk and cake keep small and dim at the edges, pretending
nothing happened. Deterministic: same bytes every run.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, thick, color):
    for y in range(cy - r - thick, cy + r + thick + 1):
        for x in range(cx - r - thick, cx + r + thick + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r + thick:
                blend(x, y, color)


def line(x0, y0, x1, y1, thick, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, thick, thick, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(nodes[i], nodes[i + 1] + 1):
                blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color, alpha)


def face(cx, cy, scale=1.0, look=14):
    """Wide caught eyes looking right (at the door) + small O mouth."""
    for dx in (-34, 34):
        ellipse(cx + int(dx * scale), cy, int(21 * scale), int(26 * scale), (250, 248, 240))
        circle(cx + int(dx * scale) + look, cy + 2, int(9 * scale), (24, 24, 32))
        circle(cx + int(dx * scale) + look + 3, cy - 3, int(3 * scale), (255, 255, 255))
    ellipse(cx + look, cy + int(52 * scale), int(13 * scale), int(17 * scale), (70, 30, 30))
    # raised brows
    line(cx - int(52 * scale), cy - int(40 * scale), cx - int(18 * scale), cy - int(50 * scale), int(5 * scale), (40, 40, 48))
    line(cx + int(18 * scale), cy - int(50 * scale), cx + int(52 * scale), cy - int(40 * scale), int(5 * scale), (40, 40, 48))


def draw():
    # fridge interior: cold dark teal, lighter toward the door (right)
    for y in range(H):
        for x in range(W):
            t = x / W
            blend(x, y, (int(14 + 26 * t), int(38 + 34 * t), int(54 + 36 * t)))
    # back wall panels + top shelf silhouettes (dim)
    for x in (170, 512, 854):
        rect(x, 60, x + 6, 900, (10, 30, 44), 0.55)
    rect(40, 238, 984, 252, (120, 170, 185))
    rect(40, 252, 984, 262, (16, 42, 58))
    for bx, bw, bh, col in ((90, 60, 130, (52, 92, 96)), (180, 84, 96, (64, 84, 110)),
                            (760, 70, 118, (58, 96, 84)), (862, 58, 142, (74, 88, 104))):
        rrect(bx, 238 - bh, bx + bw, 238, 14, col, 0.8)
    # clock, big, top-left: hands at 3:00
    circle(150, 128, 84, (238, 240, 232))
    ring(150, 128, 84, 9, (196, 60, 52))
    for a in range(12):
        ang = a * math.pi / 6
        circle(150 + int(66 * math.sin(ang)), 128 - int(66 * math.cos(ang)), 5, (50, 56, 66))
    line(150, 128, 150, 74, 8, (30, 34, 44))    # minute hand up
    line(150, 128, 196, 128, 10, (30, 34, 44))  # hour hand at 3
    circle(150, 128, 10, (196, 60, 52))

    # main shelf the meeting stands on
    rect(30, 842, 994, 862, (150, 200, 212))
    rect(30, 862, 994, 880, (18, 48, 66))
    ellipse(512, 856, 400, 26, (6, 20, 30), 0.45)

    # --- left hero: leftover tub (orange) ---
    rrect(150, 560, 392, 842, 36, (232, 122, 44))
    rrect(138, 528, 404, 580, 22, (250, 176, 84))
    rrect(186, 640, 356, 800, 24, (246, 158, 76))
    face(271, 692, 1.05)
    line(168, 760, 104, 700, 15, (232, 122, 44))   # arm raised, caught
    circle(100, 694, 20, (250, 176, 84))
    line(378, 770, 438, 816, 15, (232, 122, 44))

    # --- right hero: ketchup bottle (red) ---
    polygon([(648, 842), (648, 640), (690, 540), (716, 470), (716, 430),
             (764, 430), (764, 470), (790, 540), (832, 640), (832, 842)], (206, 44, 44))
    rrect(706, 392, 774, 438, 10, (250, 240, 220))
    rrect(676, 656, 804, 812, 20, (244, 238, 224))
    face(740, 706, 0.92)
    line(656, 770, 596, 716, 14, (206, 44, 44))
    circle(592, 710, 19, (244, 238, 224))
    line(826, 760, 884, 700, 14, (206, 44, 44))   # arm up toward door
    circle(888, 694, 19, (244, 238, 224))

    # --- centre hero, tallest: pickle jar, the chair of the meeting ---
    rrect(408, 392, 616, 842, 40, (66, 150, 74))
    rrect(396, 340, 628, 404, 20, (206, 60, 52))          # red lid
    for x in range(420, 620, 28):
        rect(x, 348, x + 9, 396, (168, 42, 38))
    # pickles inside
    for cx, cy, ang in ((462, 560, 0.4), (540, 600, -0.3), (486, 716, 0.2), (560, 770, 0.5)):
        for t in range(-70, 71, 6):
            ellipse(cx + int(t * math.sin(ang)), cy + int(t * math.cos(ang)), 30, 30, (96, 182, 92))
    rrect(438, 470, 586, 640, 24, (122, 200, 116))        # label patch for the face
    face(512, 528, 1.18)
    # spoon gavel raised high in the right hand
    line(604, 640, 688, 470, 16, (66, 150, 74))
    circle(692, 462, 22, (122, 200, 116))
    line(692, 462, 742, 330, 9, (214, 220, 226))
    ellipse(754, 300, 30, 46, (226, 232, 238))
    ellipse(754, 300, 19, 34, (196, 206, 214))
    line(420, 680, 352, 612, 16, (66, 150, 74))
    circle(348, 606, 21, (122, 200, 116))

    # meeting table: a cracker with the agenda (tiny paper) in front
    polygon([(392, 842), (632, 842), (592, 776), (432, 776)], (222, 178, 104))
    polygon([(432, 776), (592, 776), (632, 842), (392, 842)], (198, 152, 80))
    polygon([(474, 792), (552, 792), (566, 824), (460, 824)], (248, 246, 238))
    for i, yy in enumerate((800, 808, 816)):
        line(478 + i * 3, yy, 548 - i * 3, yy, 2, (120, 130, 140))

    # small dim bystanders: milk (far left) and cake (far right)
    rrect(48, 660, 128, 842, 12, (196, 208, 216), 0.85)
    polygon([(48, 660), (88, 616), (128, 660)], (170, 186, 198), 0.85)
    circle(74, 730, 7, (40, 46, 56)); circle(102, 730, 7, (40, 46, 56))
    rrect(884, 724, 984, 842, 14, (214, 170, 178), 0.85)
    rrect(884, 724, 984, 764, 14, (240, 220, 226), 0.85)
    circle(922, 712, 15, (206, 60, 70), 0.9)
    circle(916, 792, 6, (40, 46, 56)); circle(946, 792, 6, (40, 46, 56))

    # door light wedge from the right: they have been caught
    polygon([(1024, 120), (1024, 1024), (560, 1024), (820, 300)], (255, 236, 170), 0.20)
    polygon([(1024, 300), (1024, 1024), (760, 1024), (920, 420)], (255, 242, 190), 0.18)
    rect(1002, 0, 1024, 1024, (255, 246, 210), 0.85)
    # cold mist at the shelf
    for cx in range(90, 980, 130):
        ellipse(cx, 902, 110, 20, (190, 224, 232), 0.07)


def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return struct.pack('>I', len(data)) + body + struct.pack('>I', zlib.crc32(body) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    Path(path).write_bytes(png)
    return len(png)


def output_dir():
    env = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if env:
        return Path(env)
    if Path('/output').is_dir():
        return Path('/output')
    return Path('output')


def main():
    draw()
    target = output_dir()
    target.mkdir(parents=True, exist_ok=True)
    size = write_png(target / 'fridge-at-3am.png')
    print(f'fridge-at-3am.png written ({size} bytes, {W}x{H})')


if __name__ == '__main__':
    main()
