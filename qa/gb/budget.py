"""Sprite occupancy: the Game Boy Color shows 40 sprites in all and 10 on any scanline (the 11th is dropped).
Read from the shadow OAM the game is about to copy, so it counts what a frame will really try to draw."""


def oam_budget(g):
    """(visible sprites, the most on one scanline) from wShadowOAM."""
    base = g.sym['wShadowOAM'][1]
    tall = 16 if g.mem[0xff40] & 4 else 8        # LCDC bit 2: 8x16 sprites
    lines = {}
    count = 0
    for i in range(40):
        y, x = g.read(base + 4 * i), g.read(base + 4 * i + 1)
        if 0 < y < 160 and 0 < x < 168:
            count += 1
            for line in range(y - 16, y - 16 + tall):
                if 0 <= line < 144:
                    lines[line] = lines.get(line, 0) + 1
    return count, (max(lines.values()) if lines else 0)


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
        g.hook('DelayFrame', self._on_call)

    def _on_call(self, _):
        now = self.g.rd('hVBlankCounter')
        delta = (now - self.prev) & 0xff
        self.prev = now
        if delta:
            self.frames += delta
            self.lag += delta - 1

    @property
    def percent(self):
        return 100.0 * self.lag / self.frames if self.frames else 0.0
