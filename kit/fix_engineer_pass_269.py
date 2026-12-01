#!/usr/bin/env python3
"""Engineer page 2, pass 269: Settings > Keybindings, Remove shortcut (Planned).

The lead approved "Remove shortcut" for the beta (R8 removeKeybinding). This
pass draws it as five new Planned frames on page 2, in one new group titled
"Settings . Keybindings: Remove shortcut (Planned)", each with its TOC link:

  s-x-keys-remove-menu           the row menu on a default row (Toggle terminal,
                                 on its built-in key): Copy id, Remove shortcut,
                                 Reset to default (off, "Already the default")
  s-x-keys-remove-done           the row now "Not set", "Default: <keys>" as its
                                 help line, and the toast with Undo
  s-x-keys-remove-unbound-menu   the unbound row's menu: Copy id and Reset to
                                 default (enabled, built-in key at the right);
                                 no Remove shortcut item
  s-x-keys-remove-refused        the service's refusal sentence under the row
  s-x-keys-remove-narrow         the toast and the "Not set" row in a 640 px
                                 window

The stages are copied from page 1's s-x-keys-reset-menu-default (rows, sidebar,
menu, tip) and s-x-keys-reset-narrow, the toast from s-x-keys-reset-done, and
only the row, the menu and the toast change; no new class or token is used.
The service evidence in the captions was read at app origin/main 41f0a5b5f
(crates/orbyn-core/src/settings/keybindings.rs, crates/orbynd/src/routes/
settings.rs, web/src/features/settings/pages/Keybindings.tsx). Each caption
ends with the pin "Pass 269 (design; app origin/main 41f0a5b5f)".

Only artifacts/engineer-designs-2.html changes. Page 1 and the crew page are
read, never written, and their bytes and sha256 are asserted unchanged.

  --out-page1 PATH, --out-page2 PATH, --out-crew PATH
      read these copies instead of the artifacts (page 2 is also the file that
      is written); the three paths must differ.
  --dry-run
      run every assertion and write nothing.

A second run prints "already applied" and writes nothing. A missing anchor (a
template frame, a row, a menu or an exact string) prints what was not found and
exits 1 without writing.

Checks: page 1, page 2 and the new sections are balanced (the crew page has a
pre-existing imbalance, asserted unchanged); the five new section ids are
unique across page 1, page 2 and the crew page, and no new id attribute is
introduced anywhere; page 1 and crew stay byte-identical; page 2 keeps the
platform skeleton and stays under 16,777,216 bytes.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

sys.path.insert(0, HERE)
import page2  # noqa: E402

PIN = 'Pass 269 (design; app origin/main 41f0a5b5f)'
PIN_SENTENCE = ' ' + PIN + '.'
MID = '·'
GROUP_TITLE = 'Settings ' + MID + ' Keybindings: Remove shortcut (Planned)'
PAGE_LIMIT = 16_777_216

EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 661

ID_MENU = 's-x-keys-remove-menu'
ID_DONE = 's-x-keys-remove-done'
ID_UNBOUND = 's-x-keys-remove-unbound-menu'
ID_REFUSED = 's-x-keys-remove-refused'
ID_NARROW = 's-x-keys-remove-narrow'
NEW_IDS = (ID_MENU, ID_DONE, ID_UNBOUND, ID_REFUSED, ID_NARROW)
TPL_MENU = 's-x-keys-reset-menu-default'
TPL_NARROW = 's-x-keys-reset-narrow'
TPL_DONE = 's-x-keys-reset-done'

REFUSAL = 'Fix the keybindings file before changing it here.'
TOAST_TEXT = 'Removed the shortcut for Toggle terminal'
ISSUES_TEXT = '1 problem in keybindings.json. The other shortcuts still work.'

# --- captions ----------------------------------------------------------------
APPROVED = ('the lead approved Remove shortcut for the beta (R8 '
            'removeKeybinding)')
SERVICE = (
    'The service already supports it: POST /api/keybindings, the route the '
    'page saves a shortcut with (saveKeybinding in web/src/features/settings/'
    'api.ts), takes {key, command, when, remove: true} and answers the whole '
    'keybindings view; the core tests '
    'saving_equivalent_chord_in_another_context_replaces_and_stages_the_old_rule '
    'and the_file_rebinds_removes_and_reports_conflicts '
    '(crates/orbyn-core/src/settings/keybindings.rs) cover a removal rule, and '
    'no route test in crates/orbynd/tests/settings.rs posts remove: true. '
)
NO_ITEM = (
    'The web page has no such item yet: Keybindings.tsx offers Copy id and '
    'Reset to default only, and it filters out any rule with remove set. '
)
SAMPLE = 'Command names, keys and conditions are sample data.'

CAP_MENU = (
    'Planned, not built; ' + APPROVED + '. The More menu on a keybinding row '
    'gets a new item, Remove shortcut, between Copy id and Reset to default; '
    'it is hidden when the row has no shortcut (s-x-keys-remove-unbound-menu). '
    'Drawn on Toggle terminal, a row on its built-in ⌘J: Copy id, Remove '
    'shortcut, and Reset to default shown off, not hidden, with its tip '
    '“Already the default”, as in s-x-keys-reset-menu-default. '
    'Choosing Remove shortcut saves at once with no confirm dialog: the toast '
    'with Undo is s-x-keys-remove-done. ' + SERVICE + NO_ITEM +
    'The service unbinds a command by removing its keys one rule at a time (a '
    'removal matches key and command), so on a row the person has moved the '
    'page removes the person’s own key and each built-in key; that is '
    'Eng 1’s to settle. ' + SAMPLE
)
CAP_DONE = (
    'Planned, not built; ' + APPROVED + '. After Remove shortcut on Toggle '
    'terminal: there is no confirm dialog; the row stays in the list and '
    'reads “Not set” in muted text where the key caps were, with '
    '“Default: ⌘J” as its help line under the name, shown only '
    'while the row is unbound and has a built-in key; the pencil still '
    'assigns a new key. The toast reads “' + TOAST_TEXT + '” with '
    'Undo: an ordinary toast that stays 4 s (TOAST_MS 4000 in the toast '
    'store) and closes when its action is used, like the Reset toast. Undo is '
    'drawn because the same route restores the previous keys exactly: one '
    'POST /api/keybindings with {key: mod+j, command: terminal.toggle, when: '
    'null, remove: false} drops the removal rule and writes the rule back, as '
    'the Reset Undo does with its previous key. The service then lists the '
    'restored rule as the person’s own (custom: true), so Eng 1 decides '
    'whether the Custom marker shows on a row that is back on its built-in '
    'key. ' + SERVICE + NO_ITEM +
    'Open: the service view does not list a removed default (the '
    'KeybindingViewRule comment “a removed default is not listed”), '
    'so keeping a Not set row, and its Default line, needs the page to keep '
    'the row it just removed or the service to list it; Eng 1 settles which. '
    + SAMPLE
)
CAP_UNBOUND = (
    'Planned, not built; ' + APPROVED + '. The More menu on the unbound '
    'Toggle terminal row has two items: Copy id, and Reset to default, '
    'enabled, with the built-in key, ⌘J, at the right as on a changed row '
    '(s-x-keys-reset-menu). Remove shortcut is not in the menu: there is '
    'nothing to remove. The Reset rule stays the one of '
    's-x-keys-reset-menu-default: off with “Already the default” '
    'when the row is on its built-in key, on when it has a built-in key it is '
    'not on, and an unbound row counts as not on it; a command with no '
    'built-in key keeps it off. Open: the reset route does not do this today. '
    'reset_keybinding drops only the person’s own rules and a removed '
    'default stays removed (core test reset_keeps_a_hidden_default_hidden), '
    'and the page enables Reset only on a rule whose custom is true. So Reset '
    'on an unbound row needs the page to save the built-in key back through '
    'POST /api/keybindings, as Undo does, or the service’s reset to clear '
    'the removal; Eng 1 settles which. ' + SERVICE + NO_ITEM + SAMPLE
)
CAP_REFUSED = (
    'Planned, not built; ' + APPROVED + '. When the service refuses the '
    'removal, its sentence shows under the row, in the red line of the '
    'explorer’s row errors, and nothing else changes: the row keeps its '
    'key, there is no toast. The sentence is the service’s own, '
    'verbatim: “' + REFUSAL + '”. The core refuses any save, '
    'removal included, while keybindings.json has a rule it could not read '
    '(save_keybinding in crates/orbyn-core/src/settings/keybindings.rs, an '
    'invalid-input error), so the page also draws its usual red banner '
    'above the table, “' + ISSUES_TEXT + '”, with the '
    'skipped rule. The other sentence the route can answer, “A rule needs '
    'a key and a command.”, cannot come from a row (it always has both) '
    'and is not drawn. Today a failed save writes its text in the field error '
    'under the search line (setError in Keybindings.tsx); Remove shortcut '
    'shows it under the row instead, as approved. ' + NO_ITEM + SAMPLE
)
CAP_NARROW = (
    'Planned, not built; ' + APPROVED + '. The result of Remove shortcut in a '
    '640 px window, as s-x-keys-reset-narrow draws the menu: the left bar is '
    'folded and the settings list is the row of names under the search field. '
    'Toggle terminal reads “Not set” with “Default: '
    '⌘J” under its name, and the toast “' + TOAST_TEXT +
    '” with Undo sits 18 px from the right and bottom edges; the toast '
    'is 300 px wide at least and does not wrap here. The table keeps the '
    'page’s own track widths, so it fits at this width; narrower than '
    'about 590 px it scrolls sideways inside the page (kb-scroll), which is '
    'built and not drawn. ' + SERVICE + NO_ITEM + SAMPLE
)

TITLES = {
    ID_MENU: 'Settings ' + MID + ' Keybindings: Remove shortcut in the row menu (Planned)',
    ID_DONE: 'Settings ' + MID + ' Keybindings: after Remove shortcut (Planned)',
    ID_UNBOUND: 'Settings ' + MID + ' Keybindings: the menu on an unbound row (Planned)',
    ID_REFUSED: 'Settings ' + MID + ' Keybindings: Remove shortcut refused (Planned)',
    ID_NARROW: 'Settings ' + MID + ' Keybindings: Remove shortcut in a narrow window (Planned)',
}
CAPTIONS = {ID_MENU: CAP_MENU, ID_DONE: CAP_DONE, ID_UNBOUND: CAP_UNBOUND,
            ID_REFUSED: CAP_REFUSED, ID_NARROW: CAP_NARROW}

# --- markup pieces ------------------------------------------------------------
ROW_START = '<div class="tr" role="row" style="'
TERMINAL_NAME = '<span>Toggle terminal</span>'
UNBOUND_NAME = ('<span>Toggle terminal<span class="t3" style="display:block;'
                'font-size:11.5px;margin-top:1px">Default: ⌘J</span></span>')
KEYS_CELL = ('<span><span style="display:inline-flex;align-items:center;gap:8px;'
             'flex-wrap:wrap"><span class="kc">⌘</span> <span class="kc">J'
             '</span></span></span>')
NOT_SET_CELL = '<span><span class="t3">Not set</span></span>'
MORE_OPEN = ('<span class="icb on" role="button" aria-label="More for Toggle '
             'terminal" aria-haspopup="menu" aria-expanded="true">')
MORE_CLOSED = ('<span class="icb" role="button" aria-label="More for Toggle '
               'terminal" aria-haspopup="menu">')
MORE_PALETTE_OPEN = ('<span class="icb on" role="button" aria-label="More for '
                     'Command palette" aria-haspopup="menu" aria-expanded="true">')
MORE_PALETTE_CLOSED = ('<span class="icb" role="button" aria-label="More for '
                       'Command palette" aria-haspopup="menu">')
MENU_OPEN = '<div class="menu" role="menu" aria-label="Keybinding actions"'
MENU_STYLE = ' style="right:8px;top:217px;min-width:200px">'
ITEM_COPY = '<div class="mi" role="menuitem" tabindex="0">Copy id</div>'
ITEM_REMOVE = '<div class="mi" role="menuitem" tabindex="0">Remove shortcut</div>'
ITEM_RESET_OFF = ('<div class="mi" role="menuitem" aria-disabled="true" '
                  'title="Already the default" style="opacity:.45">Reset to '
                  'default</div>')
ITEM_RESET_ON = ('<div class="mi" role="menuitem" tabindex="0">Reset to '
                 'default<span class="k">⌘J</span></div>')
TOAST = ('<div class="toast" role="status"><span>' + TOAST_TEXT + '</span>'
         '<span class="ta"><span class="ghost sm" role="button">Undo</span>'
         '</span></div>')
REFUSAL_LINE = ('<div class="x2banner err" role="alert" style="margin:2px 4px '
                '6px;padding:6px 8px 7px;font-size:12px"><span class="berr">'
                + REFUSAL + '</span></div>')
ISSUES_BANNER = ('<div class="banner err" role="alert" style="margin:6px 0">'
                 '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/>'
                 '</svg><div>' + ISSUES_TEXT + '</div></div>'
                 '<div class="t3" style="font-size:12px;margin:0 0 6px">Rule 2 '
                 'was skipped.</div>')

# sanity checks on the constants
assert PIN == 'Pass 269 (design; app origin/main 41f0a5b5f)'
assert PIN_SENTENCE == ' ' + PIN + '.' and PIN.count('41f0a5b5f') == 1
assert len(NEW_IDS) == 5 and len(set(NEW_IDS)) == 5
assert set(CAPTIONS) == set(NEW_IDS) == set(TITLES)
for _sid, _cap in CAPTIONS.items():
    assert _cap.startswith('Planned'), _sid
    assert '<' not in _cap and '&' not in _cap, _sid
assert REFUSAL == 'Fix the keybindings file before changing it here.'
assert 'Planned' in GROUP_TITLE and GROUP_TITLE.startswith('Settings ')


class Missing(Exception):
    pass


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)


def sha256(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what):
    n = s.count(old)
    if n != 1:
        raise Missing('%s: expected exactly 1 occurrence, found %d: %s'
                      % (what, n, old[:160]))
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    if text.count(marker) != 1:
        raise Missing('anchor section %s not found exactly once (%d)'
                      % (sid, text.count(marker)))
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.count('<section') == 1 and sec.count('</section>') == 1, sid
    return sec


def stage_of(sec, sid):
    marker = '<div class="stage">'
    if sec.count(marker) != 1 or not sec.endswith('</div></section>'):
        raise Missing('stage of %s not found' % sid)
    return sec[sec.index(marker):-len('</section>')]


def row_of(stage, name, what):
    """The whole row of one action: from its row marker to the next row/end."""
    start_re = re.compile(re.escape(ROW_START) + r'[^"]*"><span>'
                          + re.escape(name) + r'</span>')
    found = list(start_re.finditer(stage))
    if len(found) != 1:
        raise Missing('%s: row %s found %d times' % (what, name, len(found)))
    start = found[0].start()
    nxt = stage.find(ROW_START, start + 10)
    end_tbl = stage.index('</div></div><div style="display:flex', start)
    end = nxt if 0 < nxt < end_tbl else end_tbl + len('</div>')
    row = stage[start:end]
    assert row.startswith(ROW_START) and row.endswith('</div>'), what
    return start, end, row


def add_pin(cap):
    assert cap.count(PIN) == 0 and not cap.endswith(' ')
    return cap + PIN_SENTENCE


def strip_menu_and_tip(stage, what):
    """Cut the open menu and any tip off the end of the main column."""
    at = stage.find(MENU_OPEN)
    if stage.count(MENU_OPEN) != 1:
        raise Missing('%s: menu found %d times' % (what, stage.count(MENU_OPEN)))
    tail = '</main></div></div></div>'
    if not stage.endswith(tail):
        raise Missing('%s: stage does not end with the main column close' % what)
    return stage[:at], tail


def close_more(stage, what, palette=False):
    old, new = ((MORE_PALETTE_OPEN, MORE_PALETTE_CLOSED) if palette
                else (MORE_OPEN, MORE_CLOSED))
    return sub1(stage, old, new, what + ' More button')


def unbind_row(stage, what, expanded):
    start, end, row = row_of(stage, 'Toggle terminal', what)
    new = sub1(row, TERMINAL_NAME, UNBOUND_NAME, what + ' name')
    new = sub1(new, KEYS_CELL, NOT_SET_CELL, what + ' key caps')
    if not expanded:
        new = sub1(new, MORE_OPEN, MORE_CLOSED, what + ' More button') \
            if MORE_OPEN in new else new
    assert 'Not set' in new and 'Default: ⌘J' in new
    return stage[:start] + new + stage[end:]


def build_frames(p1):
    tpl_menu = stage_of(read_section(p1, TPL_MENU), TPL_MENU)
    tpl_narrow = stage_of(read_section(p1, TPL_NARROW), TPL_NARROW)
    tpl_done = stage_of(read_section(p1, TPL_DONE), TPL_DONE)
    # The toast is copied from the Reset toast, only its words change.
    old_toast = ('<div class="toast" role="status"><span>Reset to default'
                 '</span><span class="ta"><span class="ghost sm" '
                 'role="button">Undo</span></span></div>')
    sub1(tpl_done, old_toast, TOAST, 'reset toast')
    frames = {}

    # 1. the row menu on a default row
    head, tail = strip_menu_and_tip(tpl_menu, TPL_MENU)
    assert MORE_OPEN in head
    frames[ID_MENU] = (head + MENU_OPEN + MENU_STYLE + ITEM_COPY + ITEM_REMOVE
                       + ITEM_RESET_OFF + '</div>' + tail)

    # 2. after Remove shortcut: Not set, the toast
    s = unbind_row(head, ID_DONE, expanded=False)
    s = close_more(s, ID_DONE) if MORE_OPEN in s else s
    frames[ID_DONE] = s + TOAST + tail

    # 3. the unbound row's menu
    s = unbind_row(head, ID_UNBOUND, expanded=True)
    frames[ID_UNBOUND] = (s + MENU_OPEN + MENU_STYLE + ITEM_COPY
                          + ITEM_RESET_ON + '</div>' + tail)

    # 4. the refusal, under the row
    s = close_more(head, ID_REFUSED)
    start, end, row = row_of(s, 'Toggle terminal', ID_REFUSED)
    s = s[:end] + REFUSAL_LINE + s[end:]
    s = sub1(s, '<div class="tbl" role="table"', ISSUES_BANNER
             + '<div class="tbl" role="table"', ID_REFUSED + ' table')
    frames[ID_REFUSED] = s + tail

    # 5. narrow window
    head_n, tail_n = strip_menu_and_tip(tpl_narrow, TPL_NARROW)
    head_n = close_more(head_n, ID_NARROW, palette=True)
    head_n = unbind_row(head_n, ID_NARROW, expanded=False)
    frames[ID_NARROW] = head_n + TOAST + tail_n

    sections = {}
    for sid in NEW_IDS:
        stage = frames[sid]
        assert stage.startswith('<div class="stage">') and stage.endswith('</div>')
        assert not re.search(r'\bid="', stage), (sid, 'stage carries an id')
        assert imbalance(stage) == (0, 0), (sid, imbalance(stage))
        cap = add_pin(CAPTIONS[sid])
        sec = ('<section id="%s"><h2>%s<span class="sbb-label">Planned</span>'
               '</h2><p>%s</p>%s</section>' % (sid, TITLES[sid], cap, stage))
        assert sec.count(' id="') == 1 and sec.count('<section') == 1
        assert imbalance(sec) == (0, 0), (sid, imbalance(sec))
        sections[sid] = sec
    return sections


def stripped(stage):
    text = re.sub(r'<svg.*?</svg>', ' ', stage, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def run():
    out1, out2, outc = arg('--out-page1'), arg('--out-page2'), arg('--out-crew')
    dry = '--dry-run' in sys.argv
    read1 = os.path.abspath(out1) if out1 else PAGE1
    read2 = os.path.abspath(out2) if out2 else PAGE2
    readc = os.path.abspath(outc) if outc else CREW
    reals = {os.path.realpath(p) for p in (read1, read2, readc)}
    assert len(reals) == 3, 'page 1, page 2 and crew must be three files'
    for p in (read1, read2, readc):
        assert os.path.exists(p), p

    p1 = read_text(read1)
    p2 = read_text(read2)
    cr = read_text(readc)
    p1_bytes, p2_bytes, cr_bytes = blen(p1), blen(p2), blen(cr)
    p1_sha, cr_sha = sha256(p1), sha256(cr)
    assert p1.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
    assert p2.startswith(page2.SKELETON_HEAD) and p2.endswith(page2.SKELETON_TAIL)

    ids1, ids2, idsc = section_ids(p1), section_ids(p2), section_ids(cr)
    for what, ids, want in (('page 1', ids1, EXPECTED_P1_SECTIONS),
                            ('crew', idsc, EXPECTED_CREW_SECTIONS)):
        assert len(ids) == want and len(set(ids)) == want, (what, len(ids))
    assert len(set(ids2)) == len(ids2), 'page 2 section ids are not unique'
    assert p1.count('<section id=') == p1.count('</section>') == len(ids1)
    assert imbalance(p1) == (0, 0), 'page 1 unbalanced'
    assert imbalance(p2) == (0, 0), 'page 2 unbalanced'
    cr_imb = imbalance(cr)
    assert p1_bytes < PAGE_LIMIT and p2_bytes < PAGE_LIMIT

    present = [sid for sid in NEW_IDS if sid in ids2]
    for sid in NEW_IDS:
        assert sid not in ids1 and sid not in idsc, (sid, 'id exists on page 1 or crew')
    attrs_all = id_attributes(p1) + id_attributes(cr)
    for sid in NEW_IDS:
        assert sid not in attrs_all, (sid, 'id attribute exists on page 1 or crew')

    sections = build_frames(p1)

    if present:
        # Idempotent re-run: the five sections must be exactly what this script builds.
        assert present == list(NEW_IDS), ('partly applied', present)
        for sid in NEW_IDS:
            assert read_section(p2, sid) == sections[sid], (sid, 'differs from the build')
            assert p2.count('href="#%s"' % sid) == 1, (sid, 'TOC link')
            assert p2.count('id="%s"' % sid) == 1, (sid, 'id')
        assert p2.count('<p class="group-h">%s</p>' % GROUP_TITLE) == 1
        assert len(ids2) == EXPECTED_P2_SECTIONS + 5, len(ids2)
        print('already applied: all five frames are on page 2; nothing written')
        print('page 1 bytes: %d (limit %d), sha256 %s' % (p1_bytes, PAGE_LIMIT, p1_sha))
        print('page 2 bytes: %d' % p2_bytes)
        return 0

    assert len(ids2) == EXPECTED_P2_SECTIONS, len(ids2)
    work = page2.add_group(GROUP_TITLE, p2)
    assert work.count('<p class="group-h">%s</p>' % GROUP_TITLE) == 1
    after = work
    prev = None
    for sid in NEW_IDS:
        after = page2.insert_section(after, sections[sid], after_id=prev)
        prev = sid

    ids2_after = section_ids(after)
    assert len(ids2_after) == EXPECTED_P2_SECTIONS + 5
    assert len(set(ids2_after)) == len(ids2_after)
    assert [s for s in ids2_after if s in set(ids2)] == ids2, 'order changed'
    assert ids2_after[-5:] == list(NEW_IDS), ids2_after[-5:]
    assert after.count('<section id=') == after.count('</section>') == len(ids2_after)
    assert after.count(PIN) == 5 and after.count(PIN_SENTENCE) == 5
    nav = re.search(r'<nav class="toc".*?</nav>', after, re.S).group(0)
    assert [i for i in re.findall(r'<a href="#([^"]+)">', nav) if i in NEW_IDS] \
        == list(NEW_IDS)
    attrs_before, attrs_after = id_attributes(p2), id_attributes(after)
    assert len(attrs_after) == len(attrs_before) + 5
    assert len(set(attrs_after)) == len(attrs_after), 'duplicate id on page 2'
    assert not (set(NEW_IDS) & set(attrs_all)), 'new id also on page 1 or crew'
    assert imbalance(after) == (0, 0), ('page 2 unbalanced', imbalance(after))
    assert after.startswith(page2.SKELETON_HEAD) and after.endswith(page2.SKELETON_TAIL)
    # nothing outside the group heading, the sections and their TOC links moved
    undo = after
    for sid in reversed(NEW_IDS):
        link = '<a href="#%s">%s</a>' % (sid, TITLES[sid])
        undo = sub1(undo, link, '', 'reverse TOC ' + sid)
        undo = sub1(undo, sections[sid], '', 'reverse section ' + sid)
    assert undo == work, 'page 2 changed outside the new frames'
    undo2 = sub1(work, '<p class="group-h">%s</p>\n  ' % GROUP_TITLE, '',
                 'reverse group')
    assert undo2 == p2, 'page 2 changed outside the new group'
    after_bytes = blen(after)
    assert after_bytes < PAGE_LIMIT
    assert p1_sha == sha256(read_text(read1)) and cr_sha == sha256(read_text(readc))

    print('anchors found: %s, %s, %s' % (TPL_MENU, TPL_NARROW, TPL_DONE))
    print('new group: %s' % GROUP_TITLE)
    for sid in NEW_IDS:
        sec = sections[sid]
        print('frame %s: %d bytes' % (sid, blen(sec)))
        print('  stage text: %s' % stripped(stage_of(sec, sid)))
    print('counts: page 1 sections %d, page 2 sections %d -> %d, crew sections %d'
          % (len(ids1), len(ids2), len(ids2_after), len(idsc)))
    print('page 2 id attributes: %d -> %d, no duplicates; new ids unique across '
          'page 1, page 2, crew' % (len(attrs_before), len(attrs_after)))
    print('crew pre-existing imbalance %r (unchanged, crew not written)' % (cr_imb,))
    print('page 1 bytes: %d (limit %d, headroom %d), unchanged, sha256 %s'
          % (p1_bytes, PAGE_LIMIT, PAGE_LIMIT - p1_bytes, p1_sha))
    print('crew bytes: %d, unchanged, sha256 %s' % (cr_bytes, cr_sha))
    print('page 2 bytes: %d -> %d (%+d), limit %d'
          % (p2_bytes, after_bytes, after_bytes - p2_bytes, PAGE_LIMIT))
    if dry:
        print('dry run: nothing written')
        assert read_text(read2) == p2
        return 0
    write_text(read2, after)
    assert read_text(read1) == p1 and read_text(readc) == cr
    print('page 2 updated: %s' % read2)
    print('second run: prints "already applied" and writes nothing')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(run())
    except Missing as exc:
        print('missing anchor: %s' % exc)
        sys.exit(1)
