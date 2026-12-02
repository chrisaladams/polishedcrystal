"""Lugia in flight, seen from the front with its wings spread, for The Power of One (make_flybys.py): 48x32 pixels, two wing poses (raised and lowered), three shades plus
transparency (1 white, 2 slate blue, 3 black) in Lugia's own colors and the same oversampled-shapes-then-outline method as ho_oh_flight_art.py. The follower's 16x16 front
frame, stretched, read as a cloud with a face, so this is drawn instead: a long neck with a crested head, a white body with the blue belly marks, two broad wings of long
feathers with slate tips, and the tail fins below."""
import math
from PIL import Image, ImageDraw

S = 8
W, H = 48, 32
POSES = [2, 15]   # the wing tip's height: raised, lowered


def P(pts):
    return [(x * S, y * S) for x, y in pts]


def wing(d, side, wt):
    """One wing as a broad fan: leading edge out and up to the tip, scalloped feathers along its trailing edge; white with slate feather tips. side -1 left, +1 right."""
    def X(x):
        return 24 + side * (24 - x) if side > 0 else x
    sx = lambda x: 24 + side * (24 - x)   # mirror helper: x given for the LEFT wing
    pts = [(19, 14), (14, wt + 8), (8, wt + 3), (1, wt), (2, wt + 7), (1, wt + 11), (5, wt + 10), (4, wt + 15), (9, wt + 13), (9, wt + 18), (14, wt + 15), (17, 24)]
    pts = [(sx(x) if side > 0 else x, y) for x, y in pts]
    d.polygon(P(pts), fill=1)
    # the slate tips of the long feathers
    tips = [[(1, wt), (2, wt + 7), (4, wt + 6), (4, wt + 2)], [(1, wt + 11), (5, wt + 10), (6, wt + 8), (3, wt + 8)], [(4, wt + 15), (9, wt + 13), (9, wt + 11), (6, wt + 12)],
            [(9, wt + 18), (14, wt + 15), (13, wt + 13), (10, wt + 14)]]
    for t in tips:
        d.polygon(P([(sx(x) if side > 0 else x, y) for x, y in t]), fill=2)


def render(pose):
    wt = POSES[pose]
    lay = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(lay)
    wing(d, -1, wt)
    wing(d, 1, wt)
    d.polygon(P([(21, 27), (24, 31.5), (27, 27)]), fill=2)                      # the tail fins
    d.polygon(P([(18.5, 26), (21, 31), (22.5, 26.5)]), fill=2)
    d.polygon(P([(29.5, 26), (27, 31), (25.5, 26.5)]), fill=2)
    d.ellipse(P([(19, 11), (29, 28)]), fill=1)                                  # the body
    d.ellipse(P([(22, 17), (26, 26)]), fill=2)                                  # the blue belly marks
    d.rectangle(P([(22, 6), (26, 14)]), fill=1)                                 # the neck
    d.ellipse(P([(20.5, 1.5), (27.5, 8.5)]), fill=1)                            # the head
    d.polygon(P([(21.5, 3), (22.5, -0.5), (23.5, 2.5)]), fill=2)                # the crest's spikes
    d.polygon(P([(23, 2.5), (24, -1), (25, 2.5)]), fill=2)
    d.polygon(P([(24.5, 2.5), (25.5, -0.5), (26.5, 3)]), fill=2)
    d.polygon(P([(22.5, 6), (24, 9.5), (25.5, 6)]), fill=2)                     # the beak
    return lay


def shades(pose):
    lay = render(pose)
    out = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            cnt = {0: 0, 1: 0, 2: 0}
            for yy in range(S):
                for xx in range(S):
                    cnt[lay.getpixel((x * S + xx, y * S + yy))] += 1
            if (cnt[1] + cnt[2]) * 2 < S * S:
                continue
            out[y][x] = 1 if cnt[1] >= cnt[2] else 2
    for ey, ex in ((4, 22), (4, 26)):
        out[ey][ex] = 3
    res = [row[:] for row in out]
    for y in range(H):
        for x in range(W):
            if out[y][x] == 0:
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and out[yy][xx]:
                        res[y][x] = 3
    return res


if __name__ == '__main__':
    import sys
    cols = {0: None, 1: (250, 250, 255), 2: (110, 105, 215), 3: (0, 0, 0)}
    im = Image.new('RGB', (W * 7 * 2 + 20, H * 7), (40, 90, 200))
    for p in range(2):
        g = shades(p)
        for y in range(H):
            for x in range(W):
                if g[y][x]:
                    for yy in range(7):
                        for xx in range(7):
                            im.putpixel((p * (W * 7 + 20) + x * 7 + xx, y * 7 + yy), cols[g[y][x]])
    im.save(sys.argv[1])
