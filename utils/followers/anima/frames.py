"""Frames of a parsed block: (down, up, left) lists of cell coordinates (row, col)."""


def frames(kind, r, c):
    if kind == 2:   # down x4 | left x4 over up x4 | right x4
        return {'down': [(r, c + i) for i in range(4)], 'up': [(r + 1, c + i) for i in range(4)],
                'left': [(r, c + 4 + i) for i in range(4)], 'right': [(r + 1, c + 4 + i) for i in range(4)]}
    return {'down': [(r, c), (r, c + 1)], 'up': [(r, c + 2), (r, c + 3)],
            'left': [(r, c + 4), (r, c + 5)], 'right': [(r, c + 6), (r, c + 7)]}
