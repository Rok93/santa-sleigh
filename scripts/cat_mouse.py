#!/usr/bin/env python3
"""Draws the `cat-mouse` character: a cat chasing a mouse, 34 cells x 6 rows of braille, 40 frames.

One loop: the cat chases, pounces and lands flat, seeing stars; the mouse hops clear with the
cheese, turns round and holds it overhead to gloat, then both run on.

Prints the frames as JSON rows of [color, text] segments (null color = blank cells), the shape
hooks/sleigh.tsx expects. `--preview` prints the frames as plain braille instead, and
`--png <file>` saves a contact sheet (needs Pillow).

    python3 scripts/cat_mouse.py > /tmp/cat_mouse.json
"""
import json
import math
import sys

W, H = 68, 24  # pixels: 2 x 4 per braille cell
FRAMES = 40
CAT_STRIDE = 10  # frames per gallop stride; must divide FRAMES
MOUSE_STRIDE = 5
CAT, WHITE, MOUSE, CHEESE, STAR = '#90A4AE', '#ECEFF1', '#B07B4F', '#FFC107', '#FFEB3B'
# Braille dot bit for pixel (dx, dy) inside a cell.
BITS = [[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]]


class Canvas:
    def __init__(self):
        self.px = [[None] * W for _ in range(H)]

    def dot(self, x, y, color):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            self.px[y][x] = color

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(H):
            for x in range(W):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.px[y][x] = color

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(steps + 1):
            t = i / steps
            for w in range(width):
                self.dot(x0 + (x1 - x0) * t + w, y0 + (y1 - y0) * t, color)

    def triangle(self, a, b, c, color):
        def side(p, q, r):
            return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
        for y in range(H):
            for x in range(W):
                d = [side((x, y), a, b), side((x, y), b, c), side((x, y), c, a)]
                if not (min(d) < 0 and max(d) > 0):
                    self.px[y][x] = color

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
                            colors[c] = colors.get(c, 0) + 1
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


def cat_leg(c, hx, hy, length, angle):
    """A leg with a white sock on the last third."""
    kx, ky = hx + length * 0.62 * math.sin(angle), hy + length * 0.62 * math.cos(angle)
    c.line(hx, hy, kx, ky, CAT, 2)
    c.line(kx, ky, hx + length * math.sin(angle), hy + length * math.cos(angle), WHITE, 2)


def draw_cat(c, f):
    # 0-17 chase, 18-20 crouch, 21-24 pounce, 25-30 flat on the ground (missed), 31-39 back up.
    t = 2 * math.pi * f / CAT_STRIDE
    run = kf(f, [(17, 1), (20, 0), (31, 0), (34, 1)])
    ox = kf(f, [(17, 0), (20, 1), (24, 4), (26, 5), (30, 5), (39, 1)])
    oy = kf(f, [(17, 0), (19, 1), (22, -1), (24, 0), (26, 4), (30, 4), (33, 0)])
    oy += run * 0.8 * math.sin(t + 1.2)
    front = kf(f, [(18, 0.3), (21, 1.35), (24, 1.35), (26, 1.5), (30, 1.5), (33, 0.3)])
    hind = kf(f, [(18, 0.6), (21, -1.2), (24, -1.2), (26, -1.5), (30, -1.5), (33, 0)])
    reach = kf(f, [(17, 7), (21, 13), (30, 13), (33, 7)])
    ry = kf(f, [(24, 4.5), (26, 3.5), (30, 3.5), (33, 4.5)])
    wave = 1.5 * math.sin(t + 0.5) * run
    ox, oy = round(ox), round(oy)

    # Tail: a long S held high, white at the tip.
    c.line(4 + ox, 13 + oy, 1 + ox, 9 + oy, CAT, 2)
    c.line(1 + ox, 9 + oy, 2 + ox + wave, 4 + oy, CAT, 2)
    c.line(2 + ox + wave, 4 + oy, 5 + ox + wave, 2 + oy, WHITE, 2)
    for phase in (0.0, 0.7):
        cat_leg(c, 8 + ox, 16 + oy, 7, run * 0.95 * math.sin(t + math.pi + phase) + (1 - run) * hind)
        cat_leg(c, 20 + ox, 16 + oy, reach, run * 0.95 * math.sin(t + phase) + (1 - run) * front)
    c.ellipse(13 + ox, 14 + oy, 9, ry, CAT)
    # Head: big and round, two tall pointed ears, white muzzle, whiskers.
    hx, hy = 27 + ox, 9 + oy
    c.triangle((hx - 5, hy - 3), (hx - 1, hy - 4), (hx - 4, hy - 9), CAT)
    c.triangle((hx + 1, hy - 4), (hx + 5, hy - 3), (hx + 4, hy - 9), CAT)
    c.ellipse(hx, hy, 5.5, 5.2, CAT)
    c.ellipse(hx + 3, hy + 2.6, 2.6, 2.0, WHITE)
    c.line(hx + 6, hy + 2, hx + 9, hy + 1, WHITE)
    c.line(hx + 6, hy + 4, hx + 9, hy + 5, WHITE)
    for ex in (hx - 1, hx + 3):  # eyes
        c.dot(ex, hy - 2, None)
        c.dot(ex, hy - 1, None)

    if 26 <= f <= 30:  # seeing stars
        for k in range(3):
            a = 2 * math.pi * (k / 3 + (f - 26) / 5)
            c.dot(hx + 6 * math.cos(a), 1.5 + 1.4 * math.sin(a), STAR)


def draw_mouse(c, f):
    # Runs with the cheese held out in front; hops clear of the pounce (22-26), then turns
    # round, lifts the cheese overhead and bounces on the spot to gloat (27-32) before running on.
    t = 2 * math.pi * f / MOUSE_STRIDE
    run = kf(f, [(26, 1), (27, 0), (32, 0), (34, 1)])
    looking_back = 27 <= f <= 32
    oy = kf(f, [(22, 0), (24, -2), (26, 0)]) + run * 0.6 * math.sin(t)
    if looking_back:
        oy = -1.5 * abs(math.sin(math.pi * (f - 27) / 2))
    oy = round(oy)
    wave = 1.5 * math.sin(t + 1) * run + (1.5 if looking_back and f % 2 else 0)

    # Tail: long and thin.
    c.line(50, 19 + oy, 47, 17 + oy + wave, MOUSE)
    c.line(47, 17 + oy + wave, 45, 18 + oy - wave, MOUSE)
    c.line(45, 18 + oy - wave, 43, 16 + oy - wave, MOUSE)
    for hx, phase in ((52.5, 0.0), (56, math.pi)):
        a = run * 0.9 * math.sin(t + phase)
        c.line(hx, 21 + oy, hx + 2.5 * math.sin(a), 21 + oy + 2.5 * math.cos(a), MOUSE)
    c.ellipse(54, 19 + oy, 3.8, 2.6, MOUSE)
    # Head with two big round ears and a pointed snout.
    if looking_back:
        hx, hy, d = 56.5, 15.5 + oy, -1
    else:
        hx, hy, d = 58.5, 16.5 + oy, 1
    c.ellipse(hx - 3 * d, hy - 3.8, 2.3, 2.3, MOUSE)
    c.ellipse(hx + 2.6 * d, hy - 4.2, 2.3, 2.3, MOUSE)
    c.ellipse(hx, hy, 3.0, 2.7, MOUSE)
    c.triangle((hx + d * 2, hy - 1.5), (hx + d * 2, hy + 2.2), (hx + d * 5, hy + 1), MOUSE)
    c.dot(hx + d, hy - 1, None)  # eye

    # Cheese wedge with a hole. It only ever shares a cell with thin mouse lines, so it stays yellow.
    if looking_back:  # held overhead on one arm
        c.line(hx, hy - 3, hx, 8, MOUSE)
        right, top, step = round(hx) + 3, 4, 2
    else:  # held out in front of the snout
        right, top, step = 67, 15 + oy, 1
    for y in range(4):
        for x in range(step * (y + 1)):
            c.dot(right - x, top + y, CHEESE)


def draw(f):
    c = Canvas()
    draw_cat(c, f)
    draw_mouse(c, f)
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
        save_png(frames, sys.argv[sys.argv.index('--png') + 1], [0, 5, 20, 22, 24, 28, 29, 36])
    elif '--preview' in sys.argv:
        for n, f in enumerate(frames):
            print(n)
            print('\n'.join(''.join(t for _, t in row) for row in f))
    else:
        print(json.dumps(frames, ensure_ascii=False, separators=(',', ':')))
