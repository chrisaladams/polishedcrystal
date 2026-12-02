"""Lugia in flight for The Power of One, drawn from Lugia's own battle artwork (gfx/pokemon/lugia/front.png) as the anatomical reference: a three-quarter view facing left, a
long S-curved neck with the crested head, a white body with the blue belly and dorsal spikes, a fanned tail, a broad near wing of long feathers and a shorter far wing behind it,
three wing poses (raised, mid, lowered). 48x32 pixels; shades 1 white plumage, 2 blue markings and feather tips, 3 black outline (Generation II's way). Oversampled shapes, thresholded, outlined."""
import math
from PIL import Image, ImageDraw

S = 8
W, H = 48, 32
POSES = [62, 22, -14]     # the near wing's base angle in degrees: raised, mid, lowered
BOB = [1, 0, -1]


def P(pts):
    return [(x * S, y * S) for x, y in pts]


def feather(d, root, angle, length, w0, w1, inner, tip, tipfrac=0.34):
    rx, ry = root
    a = math.radians(angle)
    ux, uy = math.cos(a), -math.sin(a)
    px, py = -uy, ux

    def quad(t0, t1, wa, wb, fill):
        p = [(rx + ux * length * t0 + px * wa / 2, ry + uy * length * t0 + py * wa / 2), (rx + ux * length * t1 + px * wb / 2, ry + uy * length * t1 + py * wb / 2),
             (rx + ux * length * t1 - px * wb / 2, ry + uy * length * t1 - py * wb / 2), (rx + ux * length * t0 - px * wa / 2, ry + uy * length * t0 - py * wa / 2)]
        d.polygon(P(p), fill=fill)

    wm = w0 + (w1 - w0) * (1 - tipfrac)
    quad(0, 1 - tipfrac, w0, wm, inner)
    quad(1 - tipfrac, 1, wm, w1, tip)


def render(pose):
    ang = POSES[pose]
    b = BOB[pose] * 0.8
    lay = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(lay)
    # the far wing: shorter, behind the body, its feathers slate at the base
    for i, (da, ln) in enumerate(((0, 15), (-13, 16), (-26, 15), (-39, 12), (-52, 9))):
        feather(d, (29, 12 + b), ang + 12 + da * 0.7, ln, 2.2, 1.0, 2, 2)
    # the tail: a long fan trailing to the lower right
    d.polygon(P([(30, 19.5 + b), (38, 21 + b), (47, 25.5 + b), (41.5, 26.5 + b), (36, 25 + b), (32, 24 + b)]), fill=1)
    d.polygon(P([(31, 22 + b), (39, 25.5 + b), (45.5, 30.5 + b), (38.5, 29.5 + b), (33, 26 + b)]), fill=1)
    d.polygon(P([(44, 26 + b), (47, 25.5 + b), (42.5, 26.8 + b)]), fill=2)
    d.polygon(P([(42, 30 + b), (45.5, 30.5 + b), (39.5, 29.6 + b)]), fill=2)
    # the body
    d.polygon(P([(19, 16 + b), (25, 12.5 + b), (33, 14.5 + b), (37, 20 + b), (32, 25.5 + b), (23, 25 + b), (18, 21 + b)]), fill=1)
    d.polygon(P([(21, 22.5 + b), (28, 24.2 + b), (34, 22.6 + b), (32, 25.5 + b), (23, 25 + b)]), fill=2)           # the blue belly
    # the neck: an S from the chest up to the head, thick at the base
    d.line(P([(21, 16.5 + b), (16.5, 13.5 + b), (13, 10 + b), (11, 7 + b)]), fill=1, width=int(4.4 * S))
    d.ellipse(P([(5.5, 2.5 + b), (12.5, 9.5 + b)]), fill=1)                                                       # the head
    d.polygon(P([(6.5, 4.5 + b), (1.2, 7.2 + b), (6.2, 8.8 + b)]), fill=1)                                       # the muzzle
    d.polygon(P([(9, 3 + b), (10.5, -0.4 + b), (11.4, 3.4 + b)]), fill=2)                                         # the crest's blue spikes
    d.polygon(P([(10.6, 3.6 + b), (13.2, 1 + b), (12.8, 4.6 + b)]), fill=2)
    # dorsal spikes along the neck and back (blue)
    for (x1, y1) in ((14.5, 9.5), (17.8, 11.5), (21.2, 13)):
        d.polygon(P([(x1, y1 + b), (x1 + 1.6, y1 - 2.4 + b), (x1 + 2.6, y1 + 0.8 + b)]), fill=2)
    # the near wing: five long feathers fanned from the shoulder, slate-tipped
    for i, (da, ln) in enumerate(((0, 22), (-12, 24), (-24, 24), (-36, 22), (-48, 19), (-60, 14))):
        feather(d, (24.5, 13.5 + b), ang + da * 0.8, ln, 2.9, 1.3, 2, 2, 0.5)
        feather(d, (24.5, 13.5 + b), ang + da * 0.8, ln * 0.62, 1.1, 0.5, 1, 1, 0.1)   # a white shaft down each feather
    d.ellipse(P([(20.5, 9.5 + b), (29, 17.5 + b)]), fill=1)                                                          # the wing's root over the feathers
    # the legs, tucked
    d.line(P([(24, 25 + b), (23, 28.5 + b)]), fill=1, width=int(1.4 * S))
    d.line(P([(28, 25 + b), (29.5, 28.2 + b)]), fill=1, width=int(1.4 * S))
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
    ey = int(round(5.6 + BOB[pose] * 0.8))
    out[ey][6] = 3                                                      # the eye
    res = [row[:] for row in out]
    for y in range(H):
        for x in range(W):
            if out[y][x] == 0:
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and out[yy][xx]:
                        res[y][x] = 3
    return res
