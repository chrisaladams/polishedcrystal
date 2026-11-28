#!/usr/bin/env python3
"""Draws Elm's Research Wall (two lab-tileset metatiles, 64x32 pixels, four shades) and appends it to the Lab tileset:
 gfx/tilesets/lab.png (32 new tiles, ids 192 to 223), data/tilesets/lab_metatiles.bin / lab_attributes.bin (metatiles $3e, $3f)
and data/tilesets/lab_collision.asm. Run once from the repository root; it refuses to run twice."""
import sys
from PIL import Image, ImageDraw

SHADE = {0: 255, 1: 170, 2: 85, 3: 0}     # 0 lightest, 3 darkest (a PNG tile's own gray levels)
PAL = 5 | 8                                # the bookshelf's palette (brown) in VRAM bank 1, where tiles 128 and up are
W, H = 64, 32


def draw():
    im = Image.new('L', (W, H), SHADE[0])
    d = ImageDraw.Draw(im)
    c = lambda v: SHADE[v]
    # frame (dark) and cork (mid-light)
    d.rectangle([0, 0, W - 1, H - 1], fill=c(3))
    d.rectangle([2, 2, W - 3, H - 3], fill=c(1))
    # a stylised Johto on the left: a coast, with a lake and four pins
    coast = [(5, 24), (6, 19), (9, 17), (10, 12), (14, 9), (19, 8), (23, 11), (25, 16), (23, 21), (19, 26), (11, 27)]
    d.polygon(coast, fill=c(0), outline=c(2))
    d.ellipse([15, 14, 18, 17], fill=c(1), outline=c(2))
    pins = [(11, 21), (14, 12), (21, 14), (19, 22)]
    for x, y in pins:
        d.rectangle([x, y, x + 1, y + 1], fill=c(3))
    # string from the pins to the cards
    cards = [(30, 4, 40, 12), (43, 5, 53, 13), (31, 17, 41, 25), (45, 18, 56, 27)]
    d.line([pins[0], (35, 21)], fill=c(2))
    d.line([pins[1], (35, 8)], fill=c(2))
    d.line([pins[2], (48, 9)], fill=c(2))
    d.line([pins[3], (50, 22)], fill=c(2))
    for i, (x0, y0, x1, y1) in enumerate(cards):
        d.rectangle([x0, y0, x1, y1], fill=c(0), outline=c(2))
        for k in range(3):                         # lines of writing
            yy = y0 + 2 + 2 * k
            d.line([(x0 + 2, yy), (x1 - 2 - (k % 2) * 2, yy)], fill=c(2))
        d.rectangle([(x0 + x1) // 2, y0 - 1, (x0 + x1) // 2 + 1, y0], fill=c(3))   # its pin
    # a feather pinned at the right edge
    for k in range(7):
        d.point((58 + k // 2, 11 - k), fill=c(3))
        d.point((59 + k // 2, 11 - k), fill=c(0))
    return im


def main():
    tiles_png = 'gfx/tilesets/lab.png'
    base = Image.open(tiles_png).convert('L')
    if base.size != (128, 96):
        sys.exit('lab.png is %s: already extended?' % (base.size,))
    art = draw()
    out = Image.new('L', (128, 96 + 16), 255)
    out.paste(base, (0, 0))
    # 32 tiles in two rows of 16: tile t (0..31) of the board is column t % 8, row t // 8 (8 x 4 tiles)
    for t in range(32):
        bx, by = (t % 8) * 8, (t // 8) * 8
        tile = art.crop((bx, by, bx + 8, by + 8))
        out.paste(tile, ((t % 16) * 8, 96 + (t // 16) * 8))
    out.save(tiles_png)
    first = 64                                     # VRAM bank 1 slot of the first new tile: png tiles 128 and up load into bank 1 (GFX1) from slot 0
    meta = bytearray(open('data/tilesets/lab_metatiles.bin', 'rb').read())
    attr = bytearray(open('data/tilesets/lab_attributes.bin', 'rb').read())
    assert len(meta) == 62 * 16
    for half in (0, 1):                             # left and right metatile: 4 x 4 tiles of the board's 8 x 4
        for row in range(4):
            for col in range(4):
                meta.append(first + row * 8 + half * 4 + col)
                attr.append(PAL)
    open('data/tilesets/lab_metatiles.bin', 'wb').write(meta)
    open('data/tilesets/lab_attributes.bin', 'wb').write(attr)
    with open('data/tilesets/lab_collision.asm', 'a') as f:
        f.write('\ttilecoll WALL, WALL, WALL, WALL ; 3e\n\ttilecoll WALL, WALL, WALL, WALL ; 3f\n')
    art.convert('RGB').resize((W * 8, H * 8), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/research_wall.png')


if __name__ == '__main__':
    main()
