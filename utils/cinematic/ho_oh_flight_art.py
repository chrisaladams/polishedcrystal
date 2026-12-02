"""Ho-Oh in side-facing flight, drawn for the in-world flight (make_ho_oh_flight.py): 40x32 pixels, facing left, four wing poses (upstroke, mid, downstroke, mid),
three shades plus transparency (1 gold, 2 red, 3 black) in the follower's own colors (gfx/followers/ho_oh.png: tan (31,19,10), red (31,7,1), black).
Anatomy follows the Pokemon: a crested head with a long beak, a long neck, the big red body with a gold belly, broad wings of long feathers with gold tips,
and three long tail plumes. Each part is drawn as a filled shape at 8x oversampling and thresholded, then outlined in black (Generation II's way)."""
import math
from PIL import Image, ImageDraw, ImageChops, ImageFilter

S = 8
W, H = 40, 32
POSES = [78, 42, -2, 42]          # the wing's base angle in degrees (up, mid, down, mid)
BOB = [1, 0, -1, 0]               # the body's rise and fall with the stroke, in pixels


def poly_pts(pts):
    return [(x * S, y * S) for x, y in pts]


def feather(d, root, angle, length, w0, w1, fill_inner, fill_tip, tipfrac=0.38):
    rx, ry = root
    a = math.radians(angle)
    ux, uy = math.cos(a), -math.sin(a)
    px, py = -uy, ux

    def quad(t0, t1, wa, wb, fill):
        p = [(rx + ux * length * t0 + px * wa / 2, ry + uy * length * t0 + py * wa / 2), (rx + ux * length * t1 + px * wb / 2, ry + uy * length * t1 + py * wb / 2),
             (rx + ux * length * t1 - px * wb / 2, ry + uy * length * t1 - py * wb / 2), (rx + ux * length * t0 - px * wa / 2, ry + uy * length * t0 - py * wa / 2)]
        d.polygon(poly_pts(p), fill=fill)

    wmid = w0 + (w1 - w0) * (1 - tipfrac)
    quad(0, 1 - tipfrac, w0, wmid, fill_inner)
    quad(1 - tipfrac, 1, wmid, w1, fill_tip)


def render(pose):
    ang = POSES[pose]
    bob = BOB[pose]
    layers = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(layers)
    R, G, K = 2, 1, 3
    bx, by = 18.0, 17.0 + bob * 0.8
    # tail plumes, behind everything: three long streamers with a gentle wave
    ph = [0.0, 1.1, 2.2][0]
    for k, (oy, col, ln) in enumerate(((-1.5, G, 15), (1.2, R, 17), (3.6, G, 14))):
        pts_u, pts_l = [], []
        for i in range(0, 17):
            x = 24 + i * ln / 16.0
            y = by + 1.5 + oy + 1.6 * math.sin(i * 0.42 + pose * 1.1 + k * 1.3) + i * 0.12 * (k - 0.5)
            w = 2.6 * (1 - i / 17.0) + 0.5
            pts_u.append((x, y - w / 2))
            pts_l.append((x, y + w / 2))
        d.polygon(poly_pts(pts_u + pts_l[::-1]), fill=col)
    # the far wing, a little higher and darker (red), behind the body
    for i, (da, ln) in enumerate(((0, 14), (-17, 15), (-34, 13), (-50, 10))):
        feather(d, (16.5, by - 4), ang + 12 + da * 0.8, ln * 0.85, 4.2, 1.8, R, R)
    # the neck and head
    d.polygon(poly_pts([(10, by - 3), (13.5, by - 4.5), (11.5, by + 2), (8.5, by - 1)]), fill=R)
    d.line(poly_pts([(12, by - 1), (8.5, by - 6.5), (7, by - 9)]), fill=R, width=int(3.6 * S))
    # the body
    d.ellipse(poly_pts([(11, by - 4.6), (25, by + 4.8)]), fill=R)
    d.pieslice(poly_pts([(12.5, by - 1.4), (23.5, by + 5.6)]), 0, 180, fill=G)  # the gold belly
    d.ellipse(poly_pts([(3.5, by - 12.5), (10.5, by - 5.5)]), fill=R)           # the head
    d.polygon(poly_pts([(4.8, by - 10.0), (0.2, by - 7.6), (4.6, by - 7.6)]), fill=G)   # the beak
    # the crest: three gold plumes sweeping back from the head
    for (x1, y1, x2, y2) in ((8.5, by - 12.0, 14.5, by - 15.5), (9.5, by - 10.8, 16.0, by - 12.4), (9.6, by - 9.5, 15.5, by - 9.2)):
        d.line(poly_pts([(x1, y1), (x2, y2)]), fill=G, width=int(1.7 * S))
    # the near wing: six feathers fanning from the shoulder, gold-tipped
    for i, (da, ln) in enumerate(((0, 19), (-15, 21), (-30, 20), (-45, 17), (-60, 13), (-74, 9))):
        feather(d, (17.0, by - 2.5), ang + da * 0.82, ln, 5.0, 2.4, R, G, 0.30)
    d.ellipse(poly_pts([(13.5, by - 6.0), (21.5, by - 0.2)]), fill=R)           # the wing's root, over the feathers
    # the legs, tucked
    d.line(poly_pts([(17, by + 4), (16, by + 7.5)]), fill=G, width=int(1.1 * S))
    d.line(poly_pts([(20, by + 4), (21, by + 7)]), fill=G, width=int(1.1 * S))
    # threshold: the shade with the most coverage in each pixel (anything under half is clear)
    small = layers.resize((W, H), Image.BOX)
    return layers, small


def shades(pose):
    layers, _ = render(pose)
    out = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            cnt = {1: 0, 2: 0, 3: 0, 0: 0}
            for yy in range(S):
                for xx in range(S):
                    cnt[layers.getpixel((x * S + xx, y * S + yy))] += 1
            filled = S * S - cnt[0]
            if filled * 2 < S * S:
                continue
            out[y][x] = 1 if cnt[1] > cnt[2] else 2
    ey = int(round(17 + BOB[pose] * 0.8 - 9.6))
    out[ey][6] = 3
    # a 1-pixel black outline around the whole figure
    res = [row[:] for row in out]
    for y in range(H):
        for x in range(W):
            if out[y][x] == 0:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < H and 0 <= xx < W and out[yy][xx] and (dx == 0 or dy == 0):
                            res[y][x] = 3
    # the eye
    return res


def shadow(pose, width=32):
    """A projected shadow: a long soft ellipse with the wing span's notches; checkerboard edge, dark core; 1 = core, 2 = dither."""
    span = [1.0, 0.86, 0.72, 0.86][pose]
    h = 8
    out = [[0] * width for _ in range(h)]
    for y in range(h):
        for x in range(width):
            dx = (x + 0.5 - width / 2) / (width / 2 * span)
            dy = (y + 0.5 - h / 2) / (h / 2)
            ax = min(abs(dx), 1.0)
            v = dx * dx * 0.9 + (dy / (0.45 + 0.55 * (1 - ax) ** 0.8)) ** 2 * 0.9
            if v < 0.35:
                out[y][x] = 1
            elif v < 1.0 and (x + y) % 2 == 0:
                out[y][x] = 2
    return out


def preview(path):
    sheet = Image.new('RGB', (W * 4 * 6 + 20, H * 6 + 60), (150, 205, 90))
    cols = {0: None, 1: (255, 156, 82), 2: (255, 58, 8), 3: (0, 0, 0)}
    for p in range(4):
        g = shades(p)
        for y in range(H):
            for x in range(W):
                if g[y][x]:
                    for yy in range(6):
                        for xx in range(6):
                            sheet.putpixel((p * W * 6 + 5 * p + x * 6 + xx, y * 6 + yy), cols[g[y][x]])
        s = shadow(p)
        for y in range(8):
            for x in range(32):
                if s[y][x]:
                    c = (40, 70, 40) if s[y][x] == 1 else (90, 140, 70)
                    for yy in range(6):
                        for xx in range(6):
                            sheet.putpixel((p * W * 6 + 5 * p + x * 6 + xx, H * 6 + 10 + y * 6 + yy), c)
    sheet.save(path)


if __name__ == '__main__':
    import sys
    preview(sys.argv[1])
