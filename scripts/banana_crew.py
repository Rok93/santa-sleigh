#!/usr/bin/env python3
"""Draws the `banana-crew` character: three little yellow fellows chasing a banana,
34 cells x 6 rows of braille, 40 frames.

One loop: the three run in a line after a bouncing banana; the leader leaps and grabs it and
stops dead, the two behind run into him and all three topple like dominoes, seeing stars, while
the banana flies off; then they get up and run on.

Prints the frames as JSON rows of [color, text] segments (null color = blank cells), the shape
hooks/sleigh.tsx expects. `--preview` prints the frames as plain braille instead, and
`--png <file>` saves a contact sheet (needs Pillow).

    python3 scripts/banana_crew.py > /tmp/banana_crew.json
"""
import json
import math
import sys

W, H = 68, 24  # pixels: 2 x 4 per braille cell
FRAMES = 40
STRIDE = 5  # frames per running stride; must divide FRAMES
GROUND = 23
BODY, SCARF, SPROUT, BANANA, STAR = '#FFC107', '#E53935', '#66BB6A', '#FFF176', '#FFFFFF'
# A cell takes the color with the most weighted pixels, so thin details survive next to the body.
WEIGHT = {SCARF: 2, SPROUT: 3, STAR: 3}
# Braille dot bit for pixel (dx, dy) inside a cell.
BITS = [[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]]
RX = 4.5  # body half-width


class Canvas:
    def __init__(self):
        self.px = [[None] * W for _ in range(H)]

    def dot(self, x, y, color):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            self.px[y][x] = color

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(steps + 1):
            t = i / steps
            for w in range(width):
                self.dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + w, color)

    def rows(self):
        out = []
        for cy in range(H // 4):
            segs = []
            for cx in range(W // 2):
                bits, colors = 0, {}
                for dy in range(4):
                    for dx in range(2):
                        c = self.px[cy * 4 + dy][cx * 2 + dx]
                        if c:
                            bits |= BITS[dy][dx]
                            colors[c] = colors.get(c, 0) + WEIGHT.get(c, 1)
                color = max(colors, key=colors.get) if colors else None
                ch = chr(0x2800 + bits)
                if segs and segs[-1][0] == color:
                    segs[-1][1] += ch
                else:
                    segs.append([color, ch])
            out.append(segs)
        return out


def kf(f, keys):
    """Piecewise-linear value at frame f from (frame, value) keys, held flat outside them."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]


def draw_fellow(c, fx, oy, angle, ry, run, t):
    """One fellow standing on (fx, GROUND + oy), tipped forward (to the right) by `angle` radians.

    Drawn in local coordinates with the feet at the origin and up as negative y, so the same
    drawing serves upright, tipping and flat on the ground.
    """
    sin, cos = math.sin(angle), math.cos(angle)
    px, py = fx, GROUND + oy - RX * abs(sin)  # lift the pivot so a tipped body stays above ground

    def world(lx, ly):
        return px + lx * cos - ly * sin, py + lx * sin + ly * cos

    def limb(x0, y0, x1, y1, color, width=1):
        a, b = world(x0, y0), world(x1, y1)
        c.line(a[0], a[1], b[0], b[1], color, width)

    bottom = -2.5
    cy = bottom - ry
    top = cy - ry

    # Legs and arms: short, swinging while running.
    for lx, phase in ((-1.5, 0.0), (1.5, math.pi)):
        a = run * 0.9 * math.sin(t + phase)
        limb(lx, -3, lx + 3.5 * math.sin(a), -3 + 3.5 * math.cos(a), BODY, 2)
    swing = run * 1.5 * math.sin(t)
    limb(-4, cy + 1, -6.5, cy + 3 - swing, BODY)
    limb(4, cy + 1, 7, cy - 0.5 + swing, BODY)
    # Scarf tail flapping behind, and a sprout on top of the head.
    flap = run * 1.2 * math.sin(t + 1)
    limb(-4, -6, -8, -6.5 + flap, SCARF, 2)
    limb(0, top, 1, top - 2.5, SPROUT)
    limb(1, top - 2.5, 3.5, top - 3, SPROUT)

    # Body: a pill with two dot eyes, a wide grin and a scarf. A one-pixel gap is cleared round
    # it so overlapping fellows stay apart.
    for y in range(H):
        for x in range(W):
            dx, dy = x - px, y - py
            lx, ly = dx * cos + dy * sin, -dx * sin + dy * cos
            d = (lx / RX) ** 2 + ((ly - cy) / ry) ** 2
            if d > ((RX + 1.2) / RX) ** 2:
                continue
            if d > 1:
                c.px[y][x] = None
            elif top + 3.5 <= ly < top + 5.5 and (abs(lx - 0.5) <= 0.5 or abs(lx - 3) <= 0.5):
                c.px[y][x] = None  # eyes
            elif top + 7 <= ly < top + 8 and -1 <= lx <= 3.5:
                c.px[y][x] = None  # grin
            elif -7 <= ly < -4:
                c.px[y][x] = SCARF
            else:
                c.px[y][x] = BODY


def draw_banana(c, f):
    # Bounces along ahead; slows into the leader's hands (18-21), then flies off when he is hit.
    x = kf(f, [(11, 60), (18, 45), (21, 45), (23, 52), (26, 61), (39, 60)])
    y = kf(f, [(14, 19), (18, 12), (21, 12), (23, 4), (26, 19)])
    amp = kf(f, [(13, 1), (17, 0), (26, 0), (28, 1)])
    y -= amp * 4 * abs(math.sin(math.pi * f / STRIDE))
    spin = kf(f, [(21, 0), (26, 2 * math.pi)]) + amp * 0.5 * math.sin(2 * math.pi * f / STRIDE)
    for i in range(13):  # a crescent, thicker in the middle
        a = spin + math.radians(20 + 140 * i / 12)
        for r in ((3.6,) if i in (0, 12) else (3.0, 3.8)):
            c.dot(x + r * math.cos(a), y + r * math.sin(a) * 0.8, BANANA)


def draw(f):
    c = Canvas()
    t = 2 * math.pi * f / STRIDE
    # (start x, body half-height, x offset, y offset, tip angle in degrees, run 0..1, stride phase)
    leader = (31, 7.0,
              kf(f, [(15, 0), (18, 6), (32, 6), (39, 0)]),
              kf(f, [(15, 0), (16, -2), (17, -3), (18, 0)]),
              kf(f, [(21, 0), (25, 90), (31, 90), (35, 0)]),
              kf(f, [(16, 1), (18, 0), (33, 0), (35, 1)]), 0.0)
    second = (19, 7.5,
              kf(f, [(17, 0), (21, 9), (33, 9), (39, 0)]), 0,
              kf(f, [(22, 0), (26, 62), (31, 62), (34, 0)]),
              kf(f, [(21, 1), (22, 0), (32, 0), (34, 1)]), 2.1)
    third = (7, 6.5,
             kf(f, [(18, 0), (23, 12), (33, 12), (39, 0)]), 0,
             kf(f, [(24, 0), (27, 35), (31, 35), (34, 0)]),
             kf(f, [(23, 1), (24, 0), (32, 0), (34, 1)]), 4.2)
    for fx, ry, ox, oy, deg, run, phase in (leader, second, third):  # back ones lean on top
        bob = run * 0.6 * math.sin(t + phase)
        draw_fellow(c, round(fx + ox), round(oy + bob), math.radians(deg), ry, run, t + phase)
    draw_banana(c, f)
    if 26 <= f <= 31:  # seeing stars
        for k in range(3):
            a = 2 * math.pi * (k / 3 + (f - 26) / 6)
            c.dot(50 + 6 * math.cos(a), 8 + 2 * math.sin(a), STAR)
    return c.rows()


def save_png(frames, path, pick):
    from PIL import Image
    scale, pad = 6, 8
    img = Image.new('RGB', (W * scale + 2 * pad, (H * scale + pad) * len(pick) + pad), '#1E1E1E')
    for n, i in enumerate(pick):
        for cy, row in enumerate(frames[i]):
            cx = 0
            for color, text in row:
                for ch in text:
                    bits = ord(ch) - 0x2800
                    for dy in range(4):
                        for dx in range(2):
                            if bits & BITS[dy][dx]:
                                x0 = pad + (cx * 2 + dx) * scale
                                y0 = pad + n * (H * scale + pad) + (cy * 4 + dy) * scale
                                img.paste(color, (x0, y0, x0 + scale - 1, y0 + scale - 1))
                    cx += 1
    img.save(path)


if __name__ == '__main__':
    frames = [draw(i) for i in range(FRAMES)]
    if '--png' in sys.argv:
        save_png(frames, sys.argv[sys.argv.index('--png') + 1], [0, 3, 17, 19, 22, 24, 27, 30, 33, 37])
    elif '--preview' in sys.argv:
        for n, f in enumerate(frames):
            print(n)
            print('\n'.join(''.join(t for _, t in row) for row in f))
    else:
        print(json.dumps(frames, ensure_ascii=False, separators=(',', ':')))
