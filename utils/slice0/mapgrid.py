#!/usr/bin/env python3
"""Print a map's walkable grid ('.' floor, '~' water, '#' blocked) from its blocks and tileset collision, to choose where to place events.
Usage: python3 utils/slice0/mapgrid.py MapName [MAP_CONST|-] [X Y]   (X Y: mark with 'o' the squares reachable on foot from there)   (run from the repository root)"""
import re
import sys

name = sys.argv[1]
src = open('data/maps/maps.asm').read()
m = re.search(r'\tmap %s, TILESET_(\w+),' % name, src)
tileset = m.group(1).lower()
mc = open('constants/map_constants.asm').read()
const = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else next(c for c in re.findall(r'map_const (\w+),', mc) if c.replace('_', '').lower() == name.lower())
mm = re.search(r'map_const %s,\s*(\d+),\s*(\d+)' % const, mc)
W, H = int(mm.group(1)), int(mm.group(2))
coll = []
for l in open('data/tilesets/%s_collision.asm' % tileset):
    t = re.match(r'\s*tilecoll (\w+), (\w+), (\w+), (\w+)', l)
    if t:
        coll.append(t.groups())
b = open('maps/%s.ablk' % name, 'rb').read()
grid = []
y0 = 0
for by in range(H):
    for sy in range(2):
        row = []
        for bx in range(W):
            c = coll[b[by * W + bx]]
            for sx in range(2):
                row.append(c[sy * 2 + sx] in ('FLOOR', 'LADDER'))
        grid.append(row)
reach = set()
if len(sys.argv) > 4:
    sx0, sy0 = int(sys.argv[3]), int(sys.argv[4])
    todo = [(sx0, sy0)]
    while todo:
        x, y = todo.pop()
        if (x, y) in reach or not (0 <= y < len(grid) and 0 <= x < len(grid[0])) or not grid[y][x]:
            continue
        reach.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
print(name, tileset, W, 'x', H, 'blocks')
print('   ' + ''.join(str(i % 10) for i in range(2 * W)))
y = 0
for by in range(H):
    for sy in range(2):
        row = ''
        for bx in range(W):
            c = coll[b[by * W + bx]]
            for sx in range(2):
                t = c[sy * 2 + sx]
                row += ('o' if (len(row), y) in reach else '.') if t in ('FLOOR', 'LADDER') else ('~' if t == 'WATER' else '#')
        print('%2d %s' % (y, row))
        y += 1
