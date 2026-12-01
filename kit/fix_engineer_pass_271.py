#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 271: the Path classes read-only frames and four Remove shortcut frames
go to Beta, the fifth stays Planned.

Every changed caption takes the pin "Pass 271 (app origin/main c16b7a584)",
appended once at the end. Every target frame is read before it is touched; a
missing exact string prints the caption and exits 1, and nothing is written.
artifacts/crew-designs.html and artifacts/engineer-designs-2.html are written;
artifacts/engineer-designs.html (page 1) is only read and stays byte-identical.

A. crew page, classes-readonly and classes-readonly-checkout: Planned -> Beta.
   App pull request #2181 (merged) made the service and the web use the
   checkout's folder name as the label (ClassesReadOnly.tsx compares
   threadCheckout(thread), the folder name of the thread's worktree or of its
   own working folder, with view.worktree, and finds the owner thread by the
   folder name of its worktree). PathClassesReadOnly.test.tsx uses the label
   feat-crew-map, a folder name, and a11yReassign.test.tsx (#2179) audits the
   banner. The captions open "Beta (jsdom-tested; app pull requests #2172,
   #2177 and #2181, ...)"; the label-bug, "reported to Engineering 1", "may show
   wrongly", "mock label" and "Not settled" sentences go; the checkout's folder
   name is the label on both sides. The stages already draw the built banner
   (role note, label Read-only, title, sentence, "Start a thread here", no icon
   and no pill) and are not changed. The two h2 and the two table-of-contents
   links lose "(Planned)".

B. page 2, the five Remove shortcut frames (app pull request #2180,
   Keybindings.tsx, Keybindings.test.tsx, keybindings.css). Read against the
   built page:
   - menu: Copy id, Remove shortcut, Reset to default, in that order; Remove
     shortcut only on a built-in key (a custom row keeps Reset to default
     only); the "moved row: removes the person's own key and each built-in key"
     sentence goes. Beta (first test).
   - done: the row stays in place; "Not set" and "Default: <keys>" are in the
     Shortcut cell (a .kb-shortcut flex box, the Default line a muted small
     text), not under the name: the stage moves the line. The toast text,
     Undo and 4 s match; the Custom marker follows the service's custom flag
     (the mock restores a non-custom rule; the real service's flag is
     unconfirmed). The page remembers the rows it unbound itself and loses
     them when it is left. Beta (second and fifth tests).
   - unbound-menu: Copy id and an enabled Reset to default with the built-in
     key at the right; Reset saves the built-in key back through POST
     /api/keybindings with remove false (the service's reset is not used);
     the stage moves the Default line. Beta (fifth test).
   - refused: the built page draws the refusal in its page-level red error line
     (field-error, role alert) under the search field, above the problems
     banner, not under the row: the stage moves it. Beta (fourth test).
   - narrow: no test, and nothing in #2180 touches the 640 px layout (folded
     left bar, list of names, table fit, toast placement); stays Planned, with
     the reason in the caption and the Default line moved in the stage.
   The group title "Settings · Keybindings: Remove shortcut (Planned)" loses
   "(Planned)": four of five are Beta and no other group title carries a
   label. TOC links of the four flipped frames lose "(Planned)".

--out-crew PATH, --out-page1 PATH and --out-page2 PATH read (and, for crew and
page 2, write) those working copies instead of the artifacts; page 1 is never
written. --dry-run exercises every assertion and writes nothing. A second run
prints "already applied" and writes nothing. If an exact string is missing, the
caption is printed and the exit status is 1.

Checks: page 1 and page 2 are balanced; duplicate ids stay the pre-existing
ones; the crew page's whole-document imbalance is unchanged; section ids keep
their order; bytes outside the edited sections, the group title and the toc
links are proved unchanged by reverting the replacements in memory. Page 1
size guard: fail at >= 16,600,000 bytes, warn above 16,500,000.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
PAGE1 = os.path.join(ARTIFACTS, 'engineer-designs.html')
PAGE2 = os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.join(ARTIFACTS, 'crew-designs.html')

PIN = 'Pass 271 (app origin/main c16b7a584)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ, RSQ, LDQ, RDQ = '‘', '’', '“', '”'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 39
EXPECTED_CREW_SECTIONS = 663
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

assert PIN == 'Pass 271 (app origin/main c16b7a584)' and PIN.endswith(')')

# --------------------------------------------------------------------------
# Job A: crew page.
CK = 'classes-readonly-checkout'
RO = 'classes-readonly'
H2_RO_OLD = 'Path classes: read-only in another worktree (Planned)'
H2_RO = 'Path classes: read-only in another worktree'
H2_CK_OLD = 'Path classes: read-only in the checkout (Planned)'
H2_CK = 'Path classes: read-only in the checkout'

OPEN_RO_OLD = ('Planned: built and tested with a mock label (app pull requests '
               '#2172 and #2177, PathClassesReadOnly.test.tsx ' + LSQ + 'says the file is in')
OPEN_RO_NEW = ('Beta (jsdom-tested; app pull requests #2172, #2177 and #2181, '
               'PathClassesReadOnly.test.tsx ' + LSQ + 'says the file is in')
CLOSE_OLD = (', but the label the service sends (a folder name) is compared with '
             'the thread' + RSQ + 's branch, so the linked case may not show or '
             'offer its button for real data; reported to Engineering 1. This draws')
CLOSE_NEW = ('; the audit of the banner is a11yReassign.test.tsx ' + LSQ
             + 'passes the audit, as a named note' + RSQ + ', app pull request '
             '#2179). This draws')
FOLDER_OLD = ('and `linked_worktree`. When the person last had a thread of this '
              'project open and that thread' + RSQ + 's checkout (its worktree '
              'branch, else its folder name) is not that label,')
FOLDER_NEW = ('and `linked_worktree`. The page reads by project, so the label is '
              'the checkout' + RSQ + 's folder name, and the web compares it by '
              'folder name too: a branch name is no longer compared (app pull '
              'request #2181). When the person last had a thread of this project '
              'open and that thread' + RSQ + 's checkout (the folder name of its '
              'worktree, else of its own working folder) is not that label,')
OWNER_OLD = ('(it looks for a thread of the project whose worktree branch is the '
             'label)')
OWNER_NEW = ('(it looks for a thread of the project whose worktree' + RSQ
             + 's folder name is the label)')
SAMPLE_OLD = (
    'the label feat-crew-map is the folder name the service test gives a linked '
    'worktree (a folder name has no ' + LDQ + '/' + RDQ + '), while the web test '
    'uses feat/crew-map. Not settled from the source: the web compares the '
    'service' + RSQ + 's label with the thread' + RSQ + 's worktree branch by '
    'name and finds the owner thread by branch, so a branch such as '
    'feat/crew-map can never equal a folder name, and no test mounts a real '
    'folder-name label beside a thread of that branch.')
SAMPLE_NEW = (
    'the label feat-crew-map is the folder name the service test gives a linked '
    'worktree, and the web tests use the same folder-name label (their thread in '
    'the file' + RSQ + 's own worktree sits in /wt/feat-crew-map, whatever its '
    'branch).')

OPEN_CK_OLD = ('Planned: built and tested with a mock label (jsdom; app pull '
               'requests #2172 and #2177, PathClassesReadOnly.test.tsx ')
OPEN_CK_NEW = ('Beta (jsdom-tested; app pull requests #2172, #2177 and #2181, '
               'PathClassesReadOnly.test.tsx ')
CLOSE_CK_OLD = (
    'which assert that the repository' + RSQ + 's own checkout is not linked), '
    'but the label the service sends (a folder name) is compared with the '
    'thread' + RSQ + 's branch, and the owner thread is found by branch === '
    'label, so the banner may show wrongly for real data; the tests use a '
    'label the service never sends; reported to Engineering 1; flips when '
    'that is fixed.')
CLOSE_CK_NEW = (
    'which assert that the repository' + RSQ + 's own checkout is not linked; '
    'the audit of the banner is a11yReassign.test.tsx ' + LSQ + 'passes the '
    'audit, as a named note' + RSQ + ', app pull request #2179).')
SHOWS_CK_OLD = ('(its worktree branch, feat/other in the test, else its folder '
                'name) is not the label,')
SHOWS_CK_NEW = ('(the folder name of its worktree, feat-other in the test, else '
                'of its own working folder) is not the label, and the label is '
                'the checkout' + RSQ + 's folder name, so the comparison is by '
                'folder name on both sides (a branch name is no longer '
                'compared),')
SAMPLE_CK_OLD = 'Sample: the label is the test' + RSQ + 's; names and patterns are examples.'
SAMPLE_CK_NEW = ('Sample: the label orbyn-app is the checkout' + RSQ + 's folder '
                 'name, as in the test; names and patterns are examples.')

# --------------------------------------------------------------------------
# Job B: page 2, the Remove shortcut frames.
KEYS = ['s-x-keys-remove-menu', 's-x-keys-remove-done',
        's-x-keys-remove-unbound-menu', 's-x-keys-remove-refused',
        's-x-keys-remove-narrow']
FLIPPED = KEYS[:4]
NARROW = KEYS[4]
H2_BASE = {
    'Settings · Keybindings: Remove shortcut in the row menu': KEYS[0],
    'Settings · Keybindings: after Remove shortcut': KEYS[1],
    'Settings · Keybindings: the menu on an unbound row': KEYS[2],
    'Settings · Keybindings: Remove shortcut refused': KEYS[3],
    'Settings · Keybindings: Remove shortcut in a narrow window': KEYS[4],
}
H2_TEXT = {sid: base for base, sid in H2_BASE.items()}
GROUP_OLD = '<p class="group-h">Settings · Keybindings: Remove shortcut (Planned)</p>'
GROUP_NEW = '<p class="group-h">Settings · Keybindings: Remove shortcut</p>'

APPROVED = 'The lead approved Remove shortcut for the beta (R8 removeKeybinding).'
OPEN_B_OLD = ('Planned, not built; the lead approved Remove shortcut for the '
              'beta (R8 removeKeybinding).')


def beta_open(tests):
    return ('Beta (jsdom-tested; app pull request #2180, Keybindings.test.tsx '
            + tests + '). ' + APPROVED)


T_MENU = (LSQ + 'offers Remove shortcut on a built-in key, between Copy id and '
          'Reset to default, and not on the person' + RSQ + 's own rule' + RSQ)
T_REMOVE = (LSQ + 'removes a built-in key with one save, no confirm, and a toast '
            'with Undo' + RSQ)
T_UNDO = LSQ + 'puts the key back with one save when the removal is undone' + RSQ
T_REFUSED = (LSQ + 'shows the service' + RSQ + 's refusal and keeps the row when '
             'the removal is refused' + RSQ)
T_NOTSET = (LSQ + 'keeps a removed built-in key as a Not set row with its '
            'default, enables Reset to default to put it back, and offers no '
            'second Remove' + RSQ)

NO_ITEM = (' The web page has no such item yet: Keybindings.tsx offers Copy id '
           'and Reset to default only, and it filters out any rule with remove '
           'set.')
SAMPLE_B = 'Command names, keys and conditions are sample data. Pass 269'
RESERVED = (
    'The note under the table about ' + '⌘Q, ⌘H and ⌘Tab is the older '
    'design' + RSQ + 's: the page draws one line under the search field ('
    + LDQ + '⌘W is reserved: it never closes the window.' + RDQ + ' in the '
    'desktop app) and none under the table; that note is not changed here. ')
SAMPLE_B_NEW = RESERVED + SAMPLE_B

DEFAULT_OLD_NAME = ('<span>Toggle terminal<span class="t3" style="display:block;'
                    'font-size:11.5px;margin-top:1px">Default: ⌘J</span></span>')
DEFAULT_NEW_NAME = '<span>Toggle terminal</span>'
NOTSET_OLD = '<span><span class="t3">Not set</span></span>'
NOTSET_NEW = ('<span><span style="display:inline-flex;align-items:center;gap:8px;'
              'flex-wrap:wrap"><span class="t3">Not set</span><span class="t3" '
              'style="font-size:11.5px">Default: ⌘J</span></span></span>')
DEFAULT_STAGE = [('stage: Default line moves into the Shortcut cell, name '
                  'column plain', DEFAULT_OLD_NAME, DEFAULT_NEW_NAME),
                 ('stage: Not set and Default: ⌘J in one Shortcut cell',
                  NOTSET_OLD, NOTSET_NEW)]

REFUSED_ROW_OLD = ('<div class="x2banner err" role="alert" style="margin:2px 4px '
                   '6px;padding:6px 8px 7px;font-size:12px"><span class="berr">'
                   'Fix the keybindings file before changing it here.</span></div>')
REFUSED_LINE_OLD = ('Find a shortcut</div><div class="banner err" role="alert" '
                    'style="margin:6px 0">')
REFUSED_LINE_NEW = ('Find a shortcut</div><div role="alert" style="color:var(--red);'
                    'font-size:11.5px;margin:0 0 6px">Fix the keybindings file '
                    'before changing it here.</div><div class="banner err" '
                    'role="alert" style="margin:6px 0">')

# (page, id) -> caption edits [(what, old, new)]; STAGE: [(what, old, new)]
EDITS = {
    ('crew', RO): [
        ('opening', OPEN_RO_OLD, OPEN_RO_NEW),
        ('label-bug close', CLOSE_OLD, CLOSE_NEW),
        ('folder-name label', FOLDER_OLD, FOLDER_NEW),
        ('owner thread by folder name', OWNER_OLD, OWNER_NEW),
        ('sample and not settled', SAMPLE_OLD, SAMPLE_NEW),
    ],
    ('crew', CK): [
        ('opening', OPEN_CK_OLD, OPEN_CK_NEW),
        ('label-bug close', CLOSE_CK_OLD, CLOSE_CK_NEW),
        ('shows whenever', SHOWS_CK_OLD, SHOWS_CK_NEW),
        ('sample', SAMPLE_CK_OLD, SAMPLE_CK_NEW),
    ],
    ('p2', KEYS[0]): [
        ('opening', OPEN_B_OLD, beta_open(T_MENU)),
        ('hidden rule',
         'it is hidden when the row has no shortcut (s-x-keys-remove-unbound-menu).',
         'it is offered on a built-in key only: a row the person moved or '
         'added (custom) keeps Reset to default only, and a row with no '
         'shortcut has no Remove shortcut either (s-x-keys-remove-unbound-menu).'),
        ('moved row',
         ' The service unbinds a command by removing its keys one rule at a '
         'time (a removal matches key and command), so on a row the person has '
         'moved the page removes the person' + RSQ + 's own key and each '
         'built-in key; that is Eng 1' + RSQ + 's to settle.',
         ' A moved row gets no Remove shortcut item, so the page sends one '
         'removal, for the built-in key of the row it was opened on (the second '
         'test asserts that single save).'),
        ('no item yet', NO_ITEM, ''),
        ('reserved note', SAMPLE_B, SAMPLE_B_NEW),
    ],
    ('p2', KEYS[1]): [
        ('opening', OPEN_B_OLD, beta_open(T_REMOVE + ' and ' + T_NOTSET)),
        ('not set line',
         'with ' + LDQ + 'Default: ⌘J' + RDQ + ' as its help line under the '
         'name, shown only while the row is unbound and has a built-in key; '
         'the pencil still assigns a new key.',
         'with ' + LDQ + 'Default: ⌘J' + RDQ + ' beside it in the same '
         'Shortcut cell (a small muted line that wraps under ' + LDQ + 'Not '
         'set' + RDQ + ' when the cell is narrow), not under the name, shown '
         'while the row is unbound; the pencil still assigns a new key. The '
         'row stays where it was in the list.'),
        ('toast position',
         'and closes when its action is used, like the Reset toast.',
         'and closes when its action is used, like the Reset toast. The toast '
         'stack sits 16 px from the window' + RSQ + 's right and bottom edges '
         '(.toasts in base.css); the frame draws it 18 px from both.'),
        ('custom marker',
         ' The service then lists the restored rule as the person' + RSQ
         + 's own (custom: true), so Eng 1 decides whether the Custom marker '
         'shows on a row that is back on its built-in key.',
         ' The test ' + T_UNDO + ' asserts those two saves. The Custom marker '
         'follows the service' + RSQ + 's custom flag: the mock restores the '
         'default key as a non-custom rule, so no marker shows there; whether '
         'the real service flags the restored rule custom is unconfirmed (not '
         'drawn).'),
        ('no item yet', NO_ITEM, ''),
        ('open question answered',
         ' Open: the service view does not list a removed default (the '
         'KeybindingViewRule comment ' + LDQ + 'a removed default is not '
         'listed' + RDQ + '), so keeping a Not set row, and its Default line, '
         'needs the page to keep the row it just removed or the service to '
         'list it; Eng 1 settles which.',
         ' The service view does not list a removed default (the '
         'KeybindingViewRule comment ' + LDQ + 'a removed default is not '
         'listed' + RDQ + '), so the page remembers the rows it unbound itself '
         'and draws them as Not set with their default; that memory is lost '
         'when the page is left, and the row is then not listed until its key '
         'is saved back.'),
        ('reserved note', SAMPLE_B, SAMPLE_B_NEW),
    ],
    ('p2', KEYS[2]): [
        ('opening', OPEN_B_OLD, beta_open(T_NOTSET)),
        ('reset route',
         ' Open: the reset route does not do this today. reset_keybinding '
         'drops only the person' + RSQ + 's own rules and a removed default '
         'stays removed (core test reset_keeps_a_hidden_default_hidden), and '
         'the page enables Reset only on a rule whose custom is true. So Reset '
         'on an unbound row needs the page to save the built-in key back '
         'through POST /api/keybindings, as Undo does, or the service' + RSQ
         + 's reset to clear the removal; Eng 1 settles which.',
         ' Reset on an unbound row does not use the reset route '
         '(reset_keybinding drops only the person' + RSQ + 's own rules and a '
         'removed default stays removed: core test '
         'reset_keeps_a_hidden_default_hidden): the page enables Reset to '
         'default on a row it unbound itself and saves the built-in key back '
         'through POST /api/keybindings with remove: false, as Undo does; the '
         'test asserts that save and no call to /api/keybindings/reset. The '
         'row is the page' + RSQ + 's own memory: once the page is left, the '
         'service does not list it.'),
        ('no item yet', NO_ITEM, ''),
        ('reserved note', SAMPLE_B, SAMPLE_B_NEW),
    ],
    ('p2', KEYS[3]): [
        ('opening', OPEN_B_OLD, beta_open(T_REFUSED)),
        ('where it shows',
         'its sentence shows under the row, in the red line of the explorer'
         + RSQ + 's row errors, and nothing else changes: the row keeps its '
         'key, there is no toast.',
         'its sentence shows in the page' + RSQ + 's red error line (field-error, '
         'role alert) under the search field and above the problems banner, '
         'not under the row, and nothing else changes: the row keeps its key, '
         'there is no toast, and the page remembers no removal (no Not set '
         'row).'),
        ('today a failed save',
         ' Today a failed save writes its text in the field error under the '
         'search line (setError in Keybindings.tsx); Remove shortcut shows it '
         'under the row instead, as approved.',
         ' Every failed save writes its text there (setError in '
         'Keybindings.tsx), Remove shortcut included; the earlier design drew '
         'it under the row, and the frame now follows the built page.'),
        ('no item yet', NO_ITEM, ''),
        ('reserved note', SAMPLE_B, SAMPLE_B_NEW),
    ],
    ('p2', KEYS[4]): [
        ('opening', OPEN_B_OLD,
         'Planned, kept Planned after app pull request #2180: the row, the Not '
         'set line, the Undo toast and the menu are built and jsdom-tested at '
         'the default width (s-x-keys-remove-done, s-x-keys-remove-menu), but '
         'no test covers this 640 px window, and nothing in #2180 touches its '
         'layout (the folded left bar, the settings list as a row of names, the '
         'table fitting, the toast placement), so it is not confirmed from the '
         'source. ' + APPROVED),
        ('not set under name',
         'reads ' + LDQ + 'Not set' + RDQ + ' with ' + LDQ + 'Default: ⌘J' + RDQ
         + ' under its name, and the toast',
         'reads ' + LDQ + 'Not set' + RDQ + ' with ' + LDQ + 'Default: ⌘J' + RDQ
         + ' beside it in the Shortcut cell, and the toast'),
        ('toast edges',
         'sits 18 px from the right and bottom edges; the toast is 300 px wide',
         'sits 18 px from the right and bottom edges in the frame (the app' + RSQ
         + 's toast stack is 16 px from both: .toasts in base.css); the toast is '
         '300 px wide'),
        ('no item yet', NO_ITEM, ''),
        ('reserved note', SAMPLE_B, SAMPLE_B_NEW),
    ],
}
STAGE = {
    ('p2', KEYS[1]): DEFAULT_STAGE,
    ('p2', KEYS[2]): DEFAULT_STAGE,
    ('p2', KEYS[3]): [
        ('stage: refusal leaves the row', REFUSED_ROW_OLD, ''),
        ('stage: refusal in the page error line', REFUSED_LINE_OLD, REFUSED_LINE_NEW),
    ],
    ('p2', KEYS[4]): DEFAULT_STAGE,
}
# h2 edits: (old inner html, new inner html); None = unchanged
H2 = {('crew', RO): (H2_RO_OLD, H2_RO), ('crew', CK): (H2_CK_OLD, H2_CK)}
for _sid in FLIPPED:
    H2[('p2', _sid)] = (H2_TEXT[_sid] + ' (Planned)' + LABEL_PLANNED,
                        H2_TEXT[_sid] + LABEL_BETA)
TOC_OLD, TOC_NEW = {}, {}
TOC_OLD[('crew', RO)] = '<a href="#%s">%s</a>' % (RO, H2_RO_OLD)
TOC_NEW[('crew', RO)] = '<a href="#%s">%s</a>' % (RO, H2_RO)
TOC_OLD[('crew', CK)] = '<a href="#%s">%s</a>' % (CK, H2_CK_OLD)
TOC_NEW[('crew', CK)] = '<a href="#%s">%s</a>' % (CK, H2_CK)
for _sid in FLIPPED:
    TOC_OLD[('p2', _sid)] = '<a href="#%s">%s (Planned)</a>' % (_sid, H2_TEXT[_sid])
    TOC_NEW[('p2', _sid)] = '<a href="#%s">%s</a>' % (_sid, H2_TEXT[_sid])

TARGETS = list(EDITS)
CREW_IDS = [s for p, s in TARGETS if p == 'crew']
P2_IDS = [s for p, s in TARGETS if p == 'p2']
N_PINS_CREW, N_PINS_P2 = len(CREW_IDS), len(P2_IDS)
assert (N_PINS_CREW, N_PINS_P2) == (2, 5), (N_PINS_CREW, N_PINS_P2)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW, OUT1, OUT2 = arg('--out-crew'), arg('--out-page1'), arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
for _a, _b in ((READ_CREW, READ1), (READ_CREW, READ2), (READ1, READ2)):
    assert os.path.realpath(_a) != os.path.realpath(_b), 'two pages share a path'
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path
WRITE_CREW = None if DRY else READ_CREW
WRITE2 = None if DRY else READ2


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    assert read_bytes(path) == data, ('write did not round-trip', path)


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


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


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            sec = text[start:start + m.end()]
            assert sec.startswith(marker) and sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def h2_of(sec):
    return re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    if sec[h2_end:h2_end + 1] == '\n':
        h2_end += 1
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + 3:p_end]
    assert cap, (sid, 'empty caption')
    return cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1 and out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def stage_text(sec):
    p = PadText()
    p.feed(sec[sec.index('<div class="stage">'):sec.rindex('</section>')])
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line'
              % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


# --------------------------------------------------------------------------
# Read the three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
page2_sha, page2_len = sha256(page2_bytes), len(page2_bytes)
crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>') or (
    crew_before.startswith('<!doctype html>')), 'not the crew page'

ids1 = section_ids(page1_before)
ids2 = section_ids(page2_before)
ids_crew = section_ids(crew_before)
assert len(ids1) == len(set(ids1)) == EXPECTED_P1_SECTIONS, len(ids1)
assert len(ids2) == len(set(ids2)) == EXPECTED_P2_SECTIONS, len(ids2)
assert len(ids_crew) == len(set(ids_crew)) == EXPECTED_CREW_SECTIONS, len(ids_crew)
assert page1_before.count('<section id=') == page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance: %r (the edited sections are checked '
      'against their own balance)' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == PAGE1_DUP_IDS, dups1_before
assert duplicate_ids(page2_before) == {} and duplicate_ids(crew_before) == {}
p2_planned_before = page2_before.count(LABEL_PLANNED)
p2_beta_before = page2_before.count(LABEL_BETA)
print('page 2 labels before: Planned %d, Beta %d' % (p2_planned_before, p2_beta_before))

TEXT = {'crew': crew_before, 'p2': page2_before}
IDS = {'crew': ids_crew, 'p2': ids2}
for _page, _sid in TARGETS:
    assert IDS[_page].count(_sid) == 1, (_page, _sid)
    _other = ids2 if _page == 'crew' else ids_crew
    assert _other.count(_sid) == 0 and ids1.count(_sid) == 0, _sid


def toc_of(text):
    start = text.index('<nav class="toc"')
    return text[start:text.index('</nav>', start)]


TOCS = {'crew': toc_of(crew_before), 'p2': toc_of(page2_before)}
assert TOCS['crew'].count('<a ') == EXPECTED_CREW_SECTIONS
assert re.findall(r'<a href="#([^"]+)">', TOCS['crew']) == ids_crew, 'crew toc order'
_p2_links = re.findall(r'<a href="#([^"]+)">', TOCS['p2'])
assert _p2_links == ids2, 'page 2 toc order'
assert TOCS['p2'].count('<a href="engineer-designs.html">') == 1

old_sec = {t: read_section(TEXT[t[0]], t[1]) for t in TARGETS}
old_cap = {t: caption_of(old_sec[t], t[1]) for t in TARGETS}


def is_applied(t):
    return PIN in old_cap[t]


def expected(t):
    """The frame as it must read after the pass (a function of the old frame)."""
    sec, cap = old_sec[t], old_cap[t]
    if is_applied(t):
        return sec
    if first_word(cap) != 'Planned':
        missing(t[1], cap, 'caption first word', 'Planned', first_word(cap))
    new_cap = cap
    for what, old, new in EDITS[t]:
        if new_cap.count(old) != 1:
            missing(t[1], cap, what, old, new_cap.count(old))
        new_cap = new_cap.replace(old, new, 1)
    if t in H2:
        h_old, h_new = H2[t]
        if sec.count('<h2>%s</h2>' % h_old) != 1:
            missing(t[1], cap, 'old h2', h_old, sec.count('<h2>%s</h2>' % h_old))
        sec = sub1(sec, '<h2>%s</h2>' % h_old, '<h2>%s</h2>' % h_new, 'h2')
    # stage edits, on the stage only
    cut = sec.index('<div class="stage">')
    head, stage = sec[:cut], sec[cut:]
    for what, old, new in STAGE.get(t, []):
        if stage.count(old) != 1:
            missing(t[1], cap, what, old, stage.count(old))
        stage = stage.replace(old, new, 1)
    sec = head + stage
    out = set_caption(sec, t[1], cap, add_pin(new_cap, t[1]))
    assert imbalance(out) == imbalance(old_sec[t]), t
    return out


EXPECTED = {t: expected(t) for t in TARGETS}
applied = {t: is_applied(t) for t in TARGETS}
TOC_DONE = {t: TOCS[t[0]].count(TOC_NEW[t]) == 1 and TOCS[t[0]].count(TOC_OLD[t]) == 0
            for t in TOC_OLD}
group_applied = page2_before.count(GROUP_NEW) == 1 and page2_before.count(GROUP_OLD) == 0
print('Pass 271 state: frames applied %d/%d; toc links applied %d/%d; group '
      'title %s' % (sum(applied.values()), len(TARGETS), sum(TOC_DONE.values()),
                    len(TOC_OLD), 'applied' if group_applied else 'old'))
ALL = all(applied.values()) and all(TOC_DONE.values()) and group_applied
if any(applied.values()) and not ALL:
    _t = next(t for t in TARGETS if not applied[t])
    missing(_t[1], old_cap[_t], 'all frames old or all already applied',
            'fully old or fully applied', 0)
if (any(TOC_DONE.values()) or group_applied) and not ALL:
    _t = TARGETS[0]
    missing(_t[1], old_cap[_t], 'toc or group applied but frames old',
            'fully old or fully applied', 0)
if not ALL:
    for _t, _old in TOC_OLD.items():
        if TOCS[_t[0]].count(_old) != 1:
            missing(_t[1], old_cap[_t], 'old toc link', _old, TOCS[_t[0]].count(_old))
    if page2_before.count(GROUP_OLD) != 1:
        missing(KEYS[0], old_cap[('p2', KEYS[0])], 'old group title', GROUP_OLD,
                page2_before.count(GROUP_OLD))


def final_checks(crew, page2):
    assert crew.count(PIN) == N_PINS_CREW, crew.count(PIN)
    assert crew.count(PIN_SENTENCE) == N_PINS_CREW
    assert page2.count(PIN) == N_PINS_P2 and page2.count(PIN_SENTENCE) == N_PINS_P2
    assert page1_before.count(PIN) == 0
    assert section_ids(crew) == ids_crew and section_ids(page2) == ids2
    assert crew.count('<section id=') == EXPECTED_CREW_SECTIONS
    assert crew.count('<section') == crew.count('</section>')
    assert page2.count('<section id=') == page2.count('</section>') == EXPECTED_P2_SECTIONS
    assert duplicate_ids(crew) == {}, duplicate_ids(crew)
    assert duplicate_ids(page2) == {}, duplicate_ids(page2)
    assert imbalance(crew) == crew_imbalance_before
    assert imbalance(page2) == (0, 0)
    assert page2.count(LABEL_BETA) == p2_beta_before + (0 if ALL else 4)
    assert page2.count(LABEL_PLANNED) == p2_planned_before - (0 if ALL else 4)
    assert len(page2.encode('utf-8')) < PAGE2_LIMIT
    for t in TARGETS:
        text = crew if t[0] == 'crew' else page2
        sec = read_section(text, t[1])
        cap = caption_of(sec, t[1])
        assert sec == EXPECTED[t], t
        assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), t
        assert cap.count(LDQ) == cap.count(RDQ), t
        assert cap.count(LSQ) <= cap.count(RSQ), t
        assert 'Engineering 1' not in cap or t[0] == 'p2', t
        assert 'mock label' not in cap and 'Not settled' not in cap, t
    for sid in (RO, CK):
        sec = read_section(crew, sid)
        cap = caption_of(sec, sid)
        assert first_word(cap) == 'Beta' and cap.startswith(
            'Beta (jsdom-tested; app pull requests #2172, #2177 and #2181, '), sid
        assert '(Planned)' not in h2_of(sec), sid
        for bad in ('reported to Engineering 1', 'may show wrongly',
                    'label bug', 'flips when that is fixed', 'a mock label'):
            assert bad not in cap, (sid, bad)
        assert stage_text(sec) == stage_text(old_sec[('crew', sid)]), sid
    for sid in FLIPPED:
        sec = read_section(page2, sid)
        cap = caption_of(sec, sid)
        assert cap.startswith('Beta (jsdom-tested; app pull request #2180, Keybindings.test.tsx '), sid
        assert h2_of(sec) == H2_TEXT[sid] + LABEL_BETA, sid
        assert LABEL_PLANNED not in sec and sec.count(LABEL_BETA) == 1, sid
        assert 'The web page has no such item yet' not in cap, sid
        assert 'Eng 1' + RSQ + 's to settle' not in cap and 'Eng 1 settles' not in cap, sid
    narrow = read_section(page2, NARROW)
    assert first_word(caption_of(narrow, NARROW)) == 'Planned'
    assert h2_of(narrow) == H2_TEXT[NARROW] + ' (Planned)' + LABEL_PLANNED
    assert 'The web page has no such item yet' not in caption_of(narrow, NARROW)
    # the stage details
    for sid in (KEYS[1], KEYS[2], KEYS[4]):
        st = read_section(page2, sid)
        assert 'display:block;font-size:11.5px;margin-top:1px' not in st, sid
        assert st.count('<span class="t3">Not set</span><span class="t3" style="font-size:11.5px">Default: ⌘J</span>') == 1, sid
    ref = read_section(page2, KEYS[3])
    assert 'x2banner' not in ref
    assert ref.count('Fix the keybindings file before changing it here.') == 2  # caption + stage line
    assert page2.count(GROUP_NEW) == 1 and page2.count(GROUP_OLD) == 0
    assert page2.count('Remove shortcut (Planned)') == 0
    for t, new in TOC_NEW.items():
        assert TOCS_AFTER[t[0]].count(new) == 1 and TOCS_AFTER[t[0]].count(TOC_OLD[t]) == 0, t
    assert re.findall(r'<a href="#([^"]+)">', TOCS_AFTER['crew']) == ids_crew
    assert re.findall(r'<a href="#([^"]+)">', TOCS_AFTER['p2']) == ids2
    # untouched neighbours
    for sid in ('crew-board-reassign-menu', 'crew-board-drag', 'crew-map-list'):
        assert PIN not in read_section(crew, sid), sid
    assert read_bytes(READ1) == page1_bytes, 'page 1 changed'
    assert sha256(page1_bytes) == page1_sha
    page1_size_guard(len(page1_bytes), 'final check')


def print_report(crew, page2):
    for t in TARGETS:
        sec = read_section(crew if t[0] == 'crew' else page2, t[1])
        print('%s final h2: %s' % (t[1], strip_tags(h2_of(sec))))
        print('%s final label: %s' % (t[1], 'Beta' if t[0] == 'crew' and
              first_word(caption_of(sec, t[1])) == 'Beta' else (
              'Beta' if LABEL_BETA in sec else 'Planned')))
        print('%s final caption: %s' % (t[1], strip_tags(caption_of(sec, t[1]))))


TOCS_AFTER = {'crew': TOCS['crew'], 'p2': TOCS['p2']}
if ALL:
    final_checks(crew_before, page2_before)
    print('already applied: the crew page and page 2 carry the pass-271 edits; '
          'nothing written')
    print('changed ids already present: crew %s; page 2 %s'
          % (', '.join(CREW_IDS), ', '.join(P2_IDS)))
    print('pins already present: crew %d, page 2 %d, page 1 0'
          % (N_PINS_CREW, N_PINS_P2))
    print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
    print('page 2 bytes: %d (unchanged)' % page2_len)
    print('crew bytes: %d (unchanged)' % crew_len)
    print('page 2 labels: Planned %d, Beta %d' % (p2_planned_before, p2_beta_before))
    print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
          'sections %d; changed crew ids %d; changed page 2 ids %d; duplicate '
          'ids page 1 %s, page 2 {}, crew {}'
          % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
             N_PINS_CREW, N_PINS_P2, dups1_before))
    page1_size_guard(page1_len, 'already applied')
    print_report(crew_before, page2_before)
    sys.exit(0)

# --------------------------------------------------------------------------
# Old state: every target was read and matched above (a miss exited 1).
assert crew_before.count(PIN) == 0 and page2_before.count(PIN) == 0
assert page1_before.count(PIN) == 0

print()
print('--- before (captions, stripped) ---')
for t in TARGETS:
    print('%s before: %s' % (t[1], strip_tags(old_cap[t])))

crew_after, page2_after = crew_before, page2_before
for t in TARGETS:
    if t[0] == 'crew':
        crew_after = sub1(crew_after, old_sec[t], EXPECTED[t], 'crew ' + t[1])
    else:
        page2_after = sub1(page2_after, old_sec[t], EXPECTED[t], 'page 2 ' + t[1])
for t in TOC_OLD:
    if t[0] == 'crew':
        crew_after = sub1(crew_after, TOC_OLD[t], TOC_NEW[t], 'toc ' + t[1])
    else:
        page2_after = sub1(page2_after, TOC_OLD[t], TOC_NEW[t], 'toc ' + t[1])
page2_after = sub1(page2_after, GROUP_OLD, GROUP_NEW, 'group title')
assert crew_after != crew_before and page2_after != page2_before
TOCS_AFTER = {'crew': toc_of(crew_after), 'p2': toc_of(page2_after)}

# Revert in memory: only the target sections, toc links and group title differ.
_rev = crew_after
for t in TOC_OLD:
    if t[0] == 'crew':
        _rev = sub1(_rev, TOC_NEW[t], TOC_OLD[t], 'reverse toc ' + t[1])
for t in TARGETS:
    if t[0] == 'crew':
        _rev = sub1(_rev, EXPECTED[t], old_sec[t], 'reverse crew ' + t[1])
assert _rev == crew_before, 'crew changed outside the target sections'
_rev2 = page2_after
_rev2 = sub1(_rev2, GROUP_NEW, GROUP_OLD, 'reverse group title')
for t in TOC_OLD:
    if t[0] == 'p2':
        _rev2 = sub1(_rev2, TOC_NEW[t], TOC_OLD[t], 'reverse toc ' + t[1])
for t in TARGETS:
    if t[0] == 'p2':
        _rev2 = sub1(_rev2, EXPECTED[t], old_sec[t], 'reverse page 2 ' + t[1])
assert _rev2 == page2_before, 'page 2 changed outside the target sections'
assert crew_before.count('\r') == crew_after.count('\r')
assert crew_before.endswith('\n') == crew_after.endswith('\n')
assert page2_before.endswith('\n') == page2_after.endswith('\n')
assert id_attributes(crew_after) == id_attributes(crew_before)
assert id_attributes(page2_after) == id_attributes(page2_before)
assert sha256(page1_bytes) == page1_sha
final_checks(crew_after, page2_after)

crew_after_bytes = crew_after.encode('utf-8')
page2_after_bytes = page2_after.encode('utf-8')
crew_after_len, page2_after_len = len(crew_after_bytes), len(page2_after_bytes)
crew_delta, page2_delta = crew_after_len - crew_len, page2_after_len - page2_len
assert crew_delta == sum(blen(EXPECTED[t]) - blen(old_sec[t]) for t in TARGETS
                         if t[0] == 'crew') + sum(
    blen(TOC_NEW[t]) - blen(TOC_OLD[t]) for t in TOC_OLD if t[0] == 'crew')
assert page2_delta == sum(blen(EXPECTED[t]) - blen(old_sec[t]) for t in TARGETS
                          if t[0] == 'p2') + sum(
    blen(TOC_NEW[t]) - blen(TOC_OLD[t]) for t in TOC_OLD if t[0] == 'p2') + (
    blen(GROUP_NEW) - blen(GROUP_OLD))

print()
print('--- after ---')
print('changed crew ids: %s' % ', '.join(CREW_IDS))
print('changed page 2 ids: %s' % ', '.join(P2_IDS))
print('toc edits: %s' % ', '.join(t[1] for t in TOC_OLD))
print('group title: %s -> %s' % (strip_tags(GROUP_OLD), strip_tags(GROUP_NEW)))
for t in TARGETS:
    print('%s: %d -> %d bytes' % (t[1], blen(old_sec[t]), blen(EXPECTED[t])))
print('pins: crew %d, page 2 %d, page 1 0' % (N_PINS_CREW, N_PINS_P2))
print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('crew sha256: %s -> %s' % (crew_sha, sha256(crew_after_bytes)))
print('page 2 bytes: %d -> %d (%+d)' % (page2_len, page2_after_len, page2_delta))
print('page 2 sha256: %s -> %s' % (page2_sha, sha256(page2_after_bytes)))
print('page 2 labels: Planned %d -> %d, Beta %d -> %d'
      % (p2_planned_before, page2_after.count(LABEL_PLANNED), p2_beta_before,
         page2_after.count(LABEL_BETA)))
print('label changes: %s Planned -> Beta (page 2 sbb-label); %s and %s '
      'Planned -> Beta (caption opening, no sbb-label on the crew page); %s '
      'stays Planned' % (', '.join(FLIPPED), RO, CK, NARROW))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; changed crew ids %d; changed page 2 ids %d; pins %d (crew %d, page '
      '2 %d); toc links changed %d; duplicate ids page 1 %s, page 2 {}, crew {}'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         N_PINS_CREW, N_PINS_P2, N_PINS_CREW + N_PINS_P2, N_PINS_CREW,
         N_PINS_P2, len(TOC_OLD), dups1_before))
print('unmatched exact strings: none')
print()
print_report(crew_after, page2_after)

if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes and read_bytes(READ2) == page2_bytes
    assert read_bytes(READ1) == page1_bytes
    page1_size_guard(page1_len, 'dry run (not written)')
else:
    page1_size_guard(page1_len, 'before write')
    write_text(WRITE_CREW, crew_after)
    write_text(WRITE2, page2_after)
    assert sha256(read_bytes(READ1)) == page1_sha
    print('crew page updated: %s' % WRITE_CREW)
    print('page 2 updated: %s' % WRITE2)
    print('page 1 not written: %s' % READ1)
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE_CREW))
    print('page 2 size on disk: %d bytes' % os.path.getsize(WRITE2))
    print('page 1 size on disk: %d bytes (unchanged)' % os.path.getsize(READ1))
    page1_size_guard(os.path.getsize(READ1), 'after write')
    print('second run: prints "already applied" and writes nothing')
