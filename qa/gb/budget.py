"""Sprite occupancy: the Game Boy Color shows 40 sprites in all and 10 on any scanline (the 11th is dropped).
Read from the shadow OAM the game is about to copy, so it counts what a frame will really try to draw."""


def oam_budget(g, *, hardware=False):
    """(visible sprites, most on a scanline) for shadow or DMA-copied OAM."""
    base = 0xfe00 if hardware else g.sym['wShadowOAM'][1]
    tall = 16 if g.read(0xff40) & 4 else 8
    top = 16 - tall if hardware else 0
    lines = {}
    count = 0
    for i in range(40):
        y, x = g.read(base + 4 * i), g.read(base + 4 * i + 1)
        if not top < y < 160:
            continue
        visible_x = 0 < x < 168
        if visible_x:
            count += 1
        # The PPU selects objects by Y even when their entire width is hidden.
        if visible_x or hardware:
            for line in range(y - 16, y - 16 + tall):
                if 0 <= line < 144:
                    lines[line] = lines.get(line, 0) + 1
    return count, max(lines.values(), default=0)


class BudgetWatch:
    """Samples every `every` frames while a scene plays."""
    def __init__(self, g):
        self.g, self.max_sprites, self.max_line, self.samples = g, 0, 0, 0

    def sample(self):
        c, l = oam_budget(self.g)
        self.max_sprites, self.max_line = max(self.max_sprites, c), max(self.max_line, l)
        self.samples += 1


class LagMeter:
    """Frame pacing: counts the VBlanks that passed between calls to DelayFrame. One per call is a frame made in time;
    more is a frame the main loop missed (a visible hitch)."""
    def __init__(self, g):
        self.g, self.frames, self.lag = g, 0, 0
        self.prev = g.rd('hVBlankCounter')
        self.gaps = []
        g.hook('DelayFrame', self._on_call)

    def _on_call(self, _):
        now = self.g.rd('hVBlankCounter')
        delta = (now - self.prev) & 0xff
        self.prev = now
        if delta:
            self.frames += delta
            self.lag += delta - 1
            self.gaps.append(delta - 1)

    @property
    def percent(self):
        return 100.0 * self.lag / self.frames if self.frames else 0.0
