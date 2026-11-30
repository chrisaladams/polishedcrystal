"""The Goldenrod trophy case uses existing cup wins to unlock finite stock."""
from pathlib import Path

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, mash, new_game, setflag

PROVENANCE = ('New Game and the trophy case played by input; map position, earlier cup wins, '
              'currency and Bag capacity injected')
CASE = 'GOLDENROD_DEPT_STORE_6F'
ORDERS = (
    ('CUP_RISING_STAR', 'ZOOM_LENS', 'ADVF_CUP_ZOOM_LENS_BOUGHT', 4000),
    ('CUP_KIMONO', 'WHITE_HERB', 'ADVF_CUP_WHITE_HERB_BOUGHT', 4000),
    ('CUP_RENTAL', 'MACHO_BRACE', 'ADVF_CUP_MACHO_BRACE_BOUGHT', 3000),
    ('CUP_DRAGON', 'POWER_HERB', 'ADVF_CUP_POWER_HERB_BOUGHT', 4000),
    ('CUP_WHIRL', 'EJECT_BUTTON', 'ADVF_CUP_EJECT_BUTTON_BOUGHT', 4000),
    ('CUP_WORLD', 'COVERT_CLOAK', 'ADVF_CUP_CLOAK_BOUGHT', 4000),
)


def clean(g):
    return not g.rd('wScriptRunning')


def money(g):
    return int.from_bytes(g.rd_bytes('wMoney', 3), 'big')


def set_money(g, amount):
    for i, value in enumerate(amount.to_bytes(3, 'big')):
        g.wr('wMoney', value, i)


def count_item(g, item):
    return sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems')) if g.rd('wItems', 2 * i) == C[item])


def record_win(g, cup):
    if cup == 'CUP_WHIRL':
        saves.set_event(g, 'EVENT_WON_WHIRL_CUP')
    else:
        g.wr('wCupId', C[cup])
        g.wr('wCupFoeType', C['WATER'])
        g.call('CupWin')


class TrophyCase:
    def __init__(self, g):
        self.g = g
        self.menu = False
        self.offer = False
        self.pages = []
        g.hook('VerticalMenu', lambda _: setattr(self, 'menu', True))
        g.hook('Script_yesorno', lambda _: setattr(self, 'offer', True))
        g.hook('Script_promptbutton', lambda _: self.pages.append(g.rd_bytes('wTilemap', 20 * 18)))

    def select(self, choice):
        g = self.g
        F.teleport(g, *map_ids(CASE), 14, 1, settle=90)
        set_facing(g, 'up')
        self.menu = self.offer = False
        self.pages.clear()
        g.press('a', 4, 20)
        if not mash(g, 900, until=lambda g: self.menu):
            raise AssertionError('The Goldenrod directory did not open the trophy case')
        g.tick(35)
        for _ in range(choice - 1):
            g.press('down', 4, 16)
        g.press('a', 4, 20)
        mash(g, 1200, until=lambda g: self.offer or clean(g))
        return self.offer

    def answer(self, button='a'):
        g = self.g
        g.tick(35)
        g.press(button, 4, 20)
        mash(g, 1200, until=clean, button='b')

    def showed(self, title):
        tiles = bytes(0x7f if c == ' ' else ord(c) + 0x3f for c in title)
        return any(tiles in page for page in self.pages)


@qa_test(suites=('general', 'regression', 'full'), covers=('tournament.rewards',), backends=('pyboy',),
         provenance=PROVENANCE, timeout=1800)
def trophy_case_wins_unlock_distinct_orders(ctx):
    g = new_game(ctx)
    case = TrophyCase(g)
    set_money(g, 30000)
    for choice, (cup, item, bought, price) in enumerate(ORDERS, start=1):
        before = money(g)
        ctx.expect(not case.select(choice) and not flag(g, C[bought]), f'{cup} should have an empty stand before the win')
        record_win(g, cup)
        ctx.expect(case.select(choice), f'an existing {cup} win should unlock its stock')
        case.answer()
        ctx.expect(money(g) == before - price and count_item(g, item) == 1 and flag(g, C[bought]),
                   f'{cup} should sell exactly one {item} for {price}')
    ctx.expect(not case.select(7), 'Orange League recognition should have no purchase')


@qa_test(suites=('general', 'regression', 'full'), covers=('tournament.rewards',), backends=('pyboy',),
         provenance=PROVENANCE + '; native Save and Continue', timeout=1800)
def trophy_case_retries_and_remembers_a_purchase(ctx):
    g = new_game(ctx)
    case = TrophyCase(g)
    cup, item, bought, price = ORDERS[0]
    record_win(g, cup)
    for funds, full, button in ((price, False, 'b'), (price - 1, False, 'a'), (price, True, 'a')):
        F.fill_item_pocket(g, slots_available=0 if full else 1)
        set_money(g, funds)
        ctx.expect(case.select(1), 'a failed or canceled order should remain available')
        case.answer(button)
        ctx.expect(money(g) == funds and not flag(g, C[bought]) and not count_item(g, item),
                   f'failed order must preserve funds and stock (funds={funds}, full={full}, answer={button})')
    F.fill_item_pocket(g, slots_available=1)
    ctx.expect(case.select(1), 'an order should still be available after freeing a slot')
    case.answer()
    ctx.expect(money(g) == 0 and flag(g, C[bought]) and count_item(g, item) == 1, 'a retry should buy the order once')
    where = F.where(g)
    path = Path(ctx.out) / 'trophy-order.sav'
    path.write_bytes(saves.save_game(g))
    g = ctx.game(sav=str(path))
    saves.boot_continue(g, where)
    case = TrophyCase(g)
    ctx.expect(not case.select(1) and flag(g, C[bought]) and count_item(g, item) == 1,
               'Continue should retain the purchased item and its sold-out order')


@qa_test(suites=('general', 'regression', 'full'), covers=('tournament.rewards',), backends=('pyboy',),
         provenance=PROVENANCE + '; separate World victory and legacy receipt evidence injected', timeout=1800)
def trophy_case_distinguishes_world_history(ctx):
    g = new_game(ctx)
    case = TrophyCase(g)
    record_win(g, 'CUP_WORLD')

    def world_pages():
        ctx.expect(case.select(6), 'World victory stock should be available for every Championship format')
        case.answer('b')
        return tuple(case.showed(name) for name in ('Format unrecorded', 'Solo Champion', 'Linked Champion'))

    ctx.expect(world_pages() == (True, False, False), 'an ambiguous older World win should be recognized without a format')
    setflag(g, C['ADVF_WORLD_SOLO_WIN'])
    ctx.expect(world_pages() == (False, True, False), 'solo wins should have their own plaque')
    g.wr('wWorldLinkReceipt', C['WORLD_LINK_RECEIPT_MARK'])
    ctx.expect(world_pages() == (False, True, True), 'an old linked prize receipt should also show a linked plaque')
    g.wr('wWorldLinkReceipt', 0)
    setflag(g, C['ADVF_WORLD_LINK_WIN'])
    ctx.expect(world_pages() == (False, True, True), 'the newer linked win flag should retain the plaque alongside solo')
