"""The Adventure Album (decision D3, roadmap R2): the Field Notes grouped one page per adventure, each page opened by a
header that gives a hint while the adventure is open and its conclusion once it is done, with a Next page choice.

The routines are called directly with flags injected (INJECTED): this checks the page logic, not the menus."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C

PROVENANCE = ('New Game by button input; the note flags are set directly (injected); the album routines are called '
              'directly and their results read from memory')


def setflag(g, n):
    g.call('AdventureFlagAction', bc=1 << 8, de=n)


def note(g, name):
    setflag(g, C['ADVF_NOTE_' + name])


def step(g):
    g.call('FieldNotesNext')
    return g.rd('hScriptVar'), g.rd('wAdvAlbumPage'), g.rd('wFieldNotesCursor')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.album',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def album_pages_group_notes_and_open_with_headers(ctx):
    """Notes group by page whatever order their flags were set in; the first known note of a page asks for its header;
    Next page moves to the next page and wraps; the header is the hint while open and the conclusion when done."""
    g = ctx.game()
    F.new_game_to_bedroom(g)
    # set in a scrambled order: a Kurt note, two Feather notes, a Bells note
    for n in ('KURT_OVEN', 'BELLS_SILENT', 'FIRST_LIGHT', 'FEATHER'):
        note(g, n)
    g.call('FieldNotesBegin')
    ctx.expect(g.rd('hScriptVar') == 4, 'four notes written, the album counts %d' % g.rd('hScriptVar'))
    seen = [step(g) for _ in range(4)]
    ctx.note('(header?, page, cursor) in reading order: %r' % (seen,))
    pages = [s[1] for s in seen]
    want = [C['ADVALBUM_FEATHER'], C['ADVALBUM_FEATHER'], C['ADVALBUM_BELLS'], C['ADVALBUM_KURT']]
    ctx.expect(pages == want, 'the notes are not grouped by page: %r, wanted %r' % (pages, want))
    ctx.expect([s[0] for s in seen] == [1, 0, 1, 1], 'a header should come before the first note of each page only: %r' % ([s[0] for s in seen],))
    # after the last, Next wraps to the first, with its header
    h, page, cur = step(g)
    ctx.expect((h, page, cur) == (1, C['ADVALBUM_FEATHER'], 0), 'Next after the last should wrap to the first page (%r)' % ((h, page, cur),))
    # Next page from the first page's first note lands on the Bells page; again on Kurt's; again wraps to the Feather page
    g.call('FieldNotesNextPage')
    h, page, cur = step(g)
    ctx.expect((h, page) == (1, C['ADVALBUM_BELLS']), 'Next page from the Feather page should reach the Bells page (%r)' % ((h, page),))
    g.call('FieldNotesNextPage')
    h, page, cur = step(g)
    ctx.expect((h, page) == (1, C['ADVALBUM_KURT']), 'Next page should reach the Kurt page (%r)' % ((h, page),))
    g.call('FieldNotesNextPage')
    h, page, cur = step(g)
    ctx.expect((h, page, cur) == (1, C['ADVALBUM_FEATHER'], 0), 'Next page after the last page should wrap to the first (%r)' % ((h, page, cur),))
    # headers: the hint while open, the conclusion once the page's flag is set
    g.call('FieldNotesNextPage')
    step(g)                                           # on the Bells page
    g.call('FieldNotesHeader')
    open_addr = g.rd16('wScriptTextAddr')
    open_addr = ((open_addr & 0xff) << 8) | (open_addr >> 8)
    ctx.expect(open_addr == g.sym['AlbumHeaderBellsOpen'][1], 'an open page should show its hint (%04x)' % open_addr)
    note(g, 'BELLS_RESTORED')
    g.call('FieldNotesHeader')
    done_addr = g.rd16('wScriptTextAddr')
    done_addr = ((done_addr & 0xff) << 8) | (done_addr >> 8)
    ctx.expect(done_addr == g.sym['AlbumHeaderBellsDone'][1], 'a finished page should show its conclusion (%04x)' % done_addr)
    # the note text comes back after the header
    g.call('FieldNotesNoteText')
    back = g.rd16('wScriptTextAddr')
    back = ((back & 0xff) << 8) | (back >> 8)
    ctx.expect(back == g.sym['FieldNoteBellsSilent'][1] or back in (g.sym[k][1] for k in ('FieldNoteBellsRestored', 'FieldNoteBellsOrder')),
               'the note text should be restored after the header (%04x)' % back)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.album',), backends=('pyboy',), provenance='static: reads the ROM tables and source', timeout=120)
def album_every_note_has_a_page_and_every_page_a_header(ctx):
    """Static: each of the Field Notes table's entries names a valid page, the pages table has one row per page, and no page is empty."""
    import re
    src = open('data/events/field_notes.asm', encoding='utf-8').read()
    rows = re.findall(r'^\tfield_note (\w+), (\w+), (ADVALBUM_\w+)', src, re.M)
    ctx.expect(len(rows) >= 62, 'the table lost notes: %d' % len(rows))
    pages = set(r[2] for r in rows)
    n_pages = C['NUM_ADVALBUM_PAGES']
    ctx.expect(len(pages) == n_pages, '%d pages used, %d defined' % (len(pages), n_pages))
    for p in pages:
        ctx.expect(C[p] < n_pages, '%s is out of range' % p)
    rows_pages = re.findall(r'^\tadv_album_page ', src, re.M)
    ctx.expect(len(rows_pages) == n_pages, 'AdvAlbumPages has %d rows for %d pages' % (len(rows_pages), n_pages))
    # the table is grouped: a page's notes are contiguous, in the page order
    order = [C[r[2]] for r in rows]
    ctx.expect(order == sorted(order), 'the notes are not grouped by page in page order')
