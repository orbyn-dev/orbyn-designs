#!/usr/bin/env python3
"""Engineer, pass 244: three host-picker frames to the built rows, one Planned page-2 frame.

Page 1 (artifacts/engineer-designs.html), inside three sections:

  host-picker-off     the row cleanup of the built host list. The h2 gets its
                      Planned label (these three sections carried no label). The
                      GitHub row keeps only its "More for GitHub" button: the
                      Sign out ghost and its Planned chip go. The GitLab Off row
                      keeps Off and Turn on: its Planned chip goes. Both domain
                      sub-lines go; GitHub keeps "sam-arden", GitLab has no second
                      line. Caption replaced.

  host-picker-menu    the same row cleanup. GitHub keeps only "More for GitHub";
                      GitLab is Not signed in with only a "More for GitLab" button.
                      The open menu is Turn off and Rescan only: Sign out is
                      removed, "Rescan this host" becomes "Rescan", and every
                      Planned chip in the menu goes. Caption replaced.

  host-picker-narrow  the same row cleanup in both rows. Its caption keeps its
                      text and gains the pin; it no longer mentions Sign out.

The app behaviour drawn is pull request #2056 (app origin/main 75707ed0c): a host
row is 28px | name | 150px status | 200px actions (the narrow frame keeps 150px
last), column 2 is the name and only account or problem text, the status is the
same pill, the actions are only the More button, and an Off row has only Turn on.
The menu is Turn off and Rescan, and Rescan scans every host. No confirm, toast or
failure banner is drawn.

Page 2 (artifacts/engineer-designs-2.html), one new Planned section:

  host-picker-sign-out  built from the ORIGINAL (pre-edit) stage of the page-1
                      host-picker-menu. It keeps that stage's Sign out and Sign in
                      buttons, its three-item menu (Turn off, Rescan this host,
                      Sign out), its Planned chips and its domain sub-lines. It is
                      the frame for what PR #2056 does not build: signing in or
                      out of one host and scanning one host. It goes in a new group
                      "Settings" (no existing page-2 group heading fits Source
                      control) with one new TOC link. The page-2 section count goes
                      from 19 to 20.

The pin "Pass 244 (app origin/main 75707ed0c)" ends the three page-1 captions and
the new page-2 caption. A second run prints "already applied" and writes nothing.
Every change is an exact string replacement inside the edited sections, plus the
one new page-2 group heading and TOC link: all other bytes and newlines are
unchanged, the three page-1 TOC links are printed and left untouched, and page 1
shrinks. Page 1 stays under 16,777,216 bytes; page 2 grows by less than 16,000
bytes and stays under 1,000,000 bytes.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. If an
exact string is missing, the caption is printed and the script exits 1 without
writing; a missing page-2 icon symbol is printed and exits 1.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')

PIN = 'Pass 244 (app origin/main 75707ed0c)'
P1_OFF = 'host-picker-off'
P1_MENU = 'host-picker-menu'
P1_NARROW = 'host-picker-narrow'
P1_SIDS = (P1_OFF, P1_MENU, P1_NARROW)
P2_SID = 'host-picker-sign-out'
P2_TITLE = 'Settings · Source control: sign in and sign out per host'
P2_GROUP = 'Settings'

EXPECTED_P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 19
P2_SECTIONS_AFTER = 20
P2_GROWTH_LIMIT = 16_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
LABEL_RE = re.compile(r'<span class="sbb-label">([^<]*)</span>')

FORBIDDEN_P1 = ('Sign out', 'Sign in', 'Rescan this host', 'gitlab.com', 'github.com')

# --------------------------------------------------------------------------- captions
P1_OFF_CAP_OLD = (
    'In the app today a host row shows its name, its accounts and one status pill '
    '(Signed in, Not signed in, Not installed or Can’t reach), with Rescan above the '
    'list (SourceControlSection.tsx); the on switch, the Off state, Turn on and Sign '
    'out are Planned. Each host Orbyn found has an on switch. Turning a host off stops '
    'Orbyn using it: its pull requests and checks leave the lists and a repository on '
    'it opens without them. Orbyn keeps no account for it and nothing is deleted. The '
    'row shows Off and a Turn on button, in quieter ink. What it does not do is choose '
    'between accounts: that is Planned (next frames).'
)
P1_OFF_CAP_NEW = (
    'Planned until pull request #2056 merges. Each host Orbyn found has a ⋯ menu with '
    'Turn off. Turning a host off stops Orbyn using it: its pull requests and checks '
    'leave the lists and a repository on it opens without them. Nothing is deleted '
    'and nothing is asked. The row turns quieter, shows Off and a Turn on button, and '
    'has no ⋯. A host row shows its name, its account or problem, and one status '
    '(Signed in, Not signed in, Not installed or Can’t reach). Signing in or out per '
    'host is a separate frame (host-picker-sign-out). ' + PIN + '.'
)
P1_MENU_CAP_OLD = (
    'In the app today a host row shows its name, its accounts and one status pill '
    '(Signed in, Not signed in, Not installed or Can’t reach), with Rescan above the '
    'list (SourceControlSection.tsx); the per-host menu and the Sign out and Sign in '
    'buttons are Planned. The ⋯ on a host opens Turn off, Rescan this host and Sign '
    'out. Turning a host off asks nothing; signing out says that nothing is deleted. '
    'Both are undone in the same row.'
)
P1_MENU_CAP_NEW = (
    'Planned until pull request #2056 merges. The ⋯ on a host opens Turn off and '
    'Rescan. Turning a host off asks nothing and is undone with Turn on in the same '
    'row. Rescan runs the scan of every host; there is no scan for one host. '
    + PIN + '.'
)
P1_NARROW_CAP_OLD = (
    'In a 560 px window the left bar is folded and the page uses the full width. The '
    'layout is the same as the wide frame: rows stay on one line, longer text wraps '
    'inside its column. No text is cut off and the page does not scroll sideways. '
    'Below 600 px the app puts the search field and the section list above the '
    'section: the list is one row that scrolls sideways, with no group labels.'
)
P1_NARROW_CAP_NEW = P1_NARROW_CAP_OLD + ' ' + PIN + '.'
P2_CAP = (
    'Planned. A host row with a Sign out button, a Sign in button and a menu with '
    'Rescan this host and Sign out. The service has no route for signing in or out of '
    'one host or for scanning one host, so none of this is built; the built rows are '
    'in host-picker-off and host-picker-menu. Signing out would say that nothing is '
    'deleted. ' + PIN + '.'
)

# --------------------------------------------------------------------------- h2 headings
H2_OFF_OLD = '<h2>Settings · Source control: a host turned off</h2>'
H2_OFF_NEW = ('<h2>Settings · Source control: a host turned off'
              + LABEL_PLANNED + '</h2>')
H2_MENU_OLD = '<h2>Settings · Source control: the host menu</h2>'
H2_MENU_NEW = ('<h2>Settings · Source control: the host menu'
               + LABEL_PLANNED + '</h2>')
H2_NARROW_OLD = '<h2>Settings · Source control: hosts, narrow window</h2>'
H2_NARROW_NEW = ('<h2>Settings · Source control: hosts, narrow window'
                 + LABEL_PLANNED + '</h2>')

# --------------------------------------------------------------------------- exact row pieces
GH_SUB_OLD = ('<br><span class="t3" style="font-size:12px">'
              'github.com · sam-arden</span>')
GH_SUB_NEW = '<br><span class="t3" style="font-size:12px">sam-arden</span>'
GL_SUB_OLD = '<br><span class="t3" style="font-size:12px">gitlab.com</span>'
GL_COL_OFF_OLD = ('<span><b style="font-weight:500;color:var(--t2)">GitLab</b>'
                  + GL_SUB_OLD + '</span>')
GL_COL_OFF_NEW = ('<span><b style="font-weight:500;color:var(--t2)">GitLab</b>'
                  '</span>')
GL_COL_OLD = '<span><b style="font-weight:500">GitLab</b>' + GL_SUB_OLD + '</span>'
GL_COL_NEW = '<span><b style="font-weight:500">GitLab</b></span>'

MORE_OLD = ('<span class="icb" role="button" aria-haspopup="menu" '
            'aria-label="More" title="More"><svg class="ic sm" aria-hidden="true">'
            '<use href="#i-more"/></svg></span>')
MORE_GH = ('<span class="icb" role="button" aria-haspopup="menu" '
           'aria-label="More for GitHub" title="More for GitHub">'
           '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>')
MORE_GL = ('<span class="icb" role="button" aria-haspopup="menu" '
           'aria-label="More for GitLab" title="More for GitLab">'
           '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>')

GH_ACTIONS_OLD = ('<span><span class="ghost sm">Sign out</span>' + MORE_OLD
                  + '<span class="st planned" style="margin-left:6px">'
                    '<i class="sd"></i>Planned</span></span>')
GH_ACTIONS_NARROW_OLD = ('<span><span class="ghost sm">Sign out</span>' + MORE_OLD
                         + '</span>')
GH_ACTIONS_NEW = '<span>' + MORE_GH + '</span>'
GL_ACTIONS_OFF_OLD = ('<span><span class="ghost sm">Turn on</span>'
                      '<span class="st planned" style="margin-left:6px">'
                      '<i class="sd"></i>Planned</span></span>')
GL_ACTIONS_OFF_NEW = '<span><span class="ghost sm">Turn on</span></span>'
GL_ACTIONS_MENU_OLD = ('<span><span class="btn sm">Sign in</span>'
                       '<span class="st planned" style="margin-left:6px">'
                       '<i class="sd"></i>Planned</span></span>')
GL_ACTIONS_MENU_NEW = '<span>' + MORE_GL + '</span>'

MENU_ITEMS_OLD = (
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-stop"/></svg>Turn off'
    '<span class="st planned" style="margin-left:auto"><i class="sd"></i>'
    'Planned</span></div>'
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-refresh"/></svg>Rescan this host'
    '<span class="st planned" style="margin-left:auto"><i class="sd"></i>'
    'Planned</span></div>'
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-lock"/></svg>Sign out'
    '<span class="st planned" style="margin-left:auto"><i class="sd"></i>'
    'Planned</span></div>'
)
MENU_ITEMS_NEW = (
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-stop"/></svg>Turn off</div>'
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-refresh"/></svg>Rescan</div>'
)

# Each pair is (description, old, new): one exact replacement inside one section.
PAIRS_OFF = (
    ('h2 Planned label', H2_OFF_OLD, H2_OFF_NEW),
    ('GitHub sub-line', GH_SUB_OLD, GH_SUB_NEW),
    ('GitLab sub-line', GL_COL_OFF_OLD, GL_COL_OFF_NEW),
    ('GitHub actions', GH_ACTIONS_OLD, GH_ACTIONS_NEW),
    ('GitLab actions', GL_ACTIONS_OFF_OLD, GL_ACTIONS_OFF_NEW),
)
PAIRS_MENU = (
    ('h2 Planned label', H2_MENU_OLD, H2_MENU_NEW),
    ('GitHub sub-line', GH_SUB_OLD, GH_SUB_NEW),
    ('GitLab sub-line', GL_COL_OLD, GL_COL_NEW),
    ('GitHub actions', GH_ACTIONS_OLD, GH_ACTIONS_NEW),
    ('GitLab actions', GL_ACTIONS_MENU_OLD, GL_ACTIONS_MENU_NEW),
    ('host menu items', MENU_ITEMS_OLD, MENU_ITEMS_NEW),
)
PAIRS_NARROW = (
    ('h2 Planned label', H2_NARROW_OLD, H2_NARROW_NEW),
    ('GitHub sub-line', GH_SUB_OLD, GH_SUB_NEW),
    ('GitLab sub-line', GL_COL_OLD, GL_COL_NEW),
    ('GitHub actions', GH_ACTIONS_NARROW_OLD, GH_ACTIONS_NEW),
)

# --------------------------------------------------------------------------- page-2 existing shape
EXISTING_P2_IDS = [
    's-x-maint-requests',
    's-x-maint-requests-empty',
    's-x-maint-requests-error',
    's-x-maint-process-paused',
    's-x-maint-pause-failed',
    'editor-comment-peek',
    'editor-comment-peek-stale',
    'editor-comment-peek-flip',
    'editor-comment-peek-narrow',
    'add-project-new-options',
    'add-project-new-publish',
    'add-project-new-no-host',
    't3gap-issue-detail-reopened',
    'device-input-android-touch',
    'device-input-android-type',
    'device-input-android-type-refused',
    'device-setup-node-missing',
    'new-thread-naming-branch',
    'multirepo-pr-watch-read-failed',
]
EXISTING_P2_GROUPS = [
    'Settings · Maintenance (continued)',
    'Editor: the comment peek card',
    'Add a project: icon and publish at creation',
    'Issues (continued)',
    'Devices (continued)',
    'New thread (continued)',
    'Multiple repositories',
]
GROUP_H = '<p class="group-h">%s</p>' % P2_GROUP
GROUP_ADD = GROUP_H + '\n  '
LINK = '<a href="#%s">%s</a>' % (P2_SID, P2_TITLE)
NOTE_OPEN = '<p class="note">'
REQUIRED_ICONS = ('i-lock', 'i-stop', 'i-more', 'i-refresh', 'i-check', 'i-x')


def blen(s):
    return len(s.encode('utf-8'))


# --------------------------------------------------------------------------- sanity checks
assert PIN == 'Pass 244 (app origin/main 75707ed0c)'
assert PIN.count('75707ed0c') == 1 and PIN.endswith(')') and not PIN.endswith('.')

assert P2_TITLE == ('Settings · Source control: sign in and sign out per host')
assert '<' not in P2_TITLE and '>' not in P2_TITLE
assert P2_GROUP == 'Settings'

assert P1_OFF_CAP_OLD.startswith('In the app today ')
assert P1_OFF_CAP_OLD.endswith('that is Planned (next frames).')
assert P1_OFF_CAP_NEW.startswith('Planned until pull request #2056 merges. ')
assert P1_OFF_CAP_NEW.endswith(PIN + '.')
assert P1_OFF_CAP_NEW.count(PIN) == 1
assert P1_OFF_CAP_NEW.count('Planned') == 1
assert 'Sign out' not in P1_OFF_CAP_NEW
assert 'Sign in' not in P1_OFF_CAP_NEW
assert 'Rescan this host' not in P1_OFF_CAP_NEW
assert 'github.com' not in P1_OFF_CAP_NEW and 'gitlab.com' not in P1_OFF_CAP_NEW
assert '<' not in P1_OFF_CAP_NEW and '>' not in P1_OFF_CAP_NEW

assert P1_MENU_CAP_OLD.startswith('In the app today ')
assert P1_MENU_CAP_OLD.endswith('Both are undone in the same row.')
assert P1_MENU_CAP_NEW.startswith('Planned until pull request #2056 merges. ')
assert P1_MENU_CAP_NEW.endswith(PIN + '.')
assert P1_MENU_CAP_NEW.count(PIN) == 1
assert P1_MENU_CAP_NEW.count('Planned') == 1
assert 'Sign out' not in P1_MENU_CAP_NEW
assert 'Sign in' not in P1_MENU_CAP_NEW
assert 'Rescan this host' not in P1_MENU_CAP_NEW
assert 'github.com' not in P1_MENU_CAP_NEW and 'gitlab.com' not in P1_MENU_CAP_NEW
assert '<' not in P1_MENU_CAP_NEW and '>' not in P1_MENU_CAP_NEW

assert P1_NARROW_CAP_OLD.startswith('In a 560 px window ')
assert P1_NARROW_CAP_NEW == P1_NARROW_CAP_OLD + ' ' + PIN + '.'
assert P1_NARROW_CAP_NEW.count(PIN) == 1
assert 'Sign out' not in P1_NARROW_CAP_NEW
assert 'Sign in' not in P1_NARROW_CAP_NEW
assert 'Rescan this host' not in P1_NARROW_CAP_NEW
assert 'github.com' not in P1_NARROW_CAP_NEW and 'gitlab.com' not in P1_NARROW_CAP_NEW
assert '<' not in P1_NARROW_CAP_NEW and '>' not in P1_NARROW_CAP_NEW

assert P2_CAP.startswith('Planned. ')
assert P2_CAP.endswith(PIN + '.')
assert P2_CAP.count(PIN) == 1
assert P2_CAP.count('Sign out') == 2
assert P2_CAP.count('Sign in') == 1
assert P2_CAP.count('Rescan this host') == 1
assert '<' not in P2_CAP and '>' not in P2_CAP

for old, new, title in (
        (H2_OFF_OLD, H2_OFF_NEW, 'a host turned off'),
        (H2_MENU_OLD, H2_MENU_NEW, 'the host menu'),
        (H2_NARROW_OLD, H2_NARROW_NEW, 'hosts, narrow window')):
    assert old == '<h2>Settings · Source control: %s</h2>' % title
    assert new == old[:-len('</h2>')] + LABEL_PLANNED + '</h2>'
    assert new.count(LABEL_PLANNED) == 1 and new.count('Planned') == 1
    assert old.count('sbb-label') == 0 and new.count('sbb-label') == 1
assert H2_MENU_NEW.count(LABEL_BETA) == 0

assert GH_ACTIONS_OLD.count('Sign out') == 1 and GH_ACTIONS_OLD.count(MORE_OLD) == 1
assert GH_ACTIONS_OLD.count('class="st planned"') == 1
assert GH_ACTIONS_NARROW_OLD.count('Sign out') == 1
assert GH_ACTIONS_NARROW_OLD.count('class="st planned"') == 0
assert GH_ACTIONS_NEW.count('More for GitHub') == 2
assert 'Sign out' not in GH_ACTIONS_NEW and 'st planned' not in GH_ACTIONS_NEW
assert GL_ACTIONS_OFF_OLD.count('Turn on') == 1
assert GL_ACTIONS_OFF_OLD.count('class="st planned"') == 1
assert GL_ACTIONS_OFF_NEW == '<span><span class="ghost sm">Turn on</span></span>'
assert GL_ACTIONS_MENU_OLD.count('Sign in') == 1
assert GL_ACTIONS_MENU_OLD.count('class="st planned"') == 1
assert GL_ACTIONS_MENU_NEW.count('More for GitLab') == 2
assert 'Sign in' not in GL_ACTIONS_MENU_NEW and 'st planned' not in GL_ACTIONS_MENU_NEW

assert MENU_ITEMS_OLD.count('role="menuitem"') == 3
assert MENU_ITEMS_OLD.count('Rescan this host') == 1
assert MENU_ITEMS_OLD.count('Sign out') == 1
assert MENU_ITEMS_OLD.count('class="st planned"') == 3
assert MENU_ITEMS_NEW.count('role="menuitem"') == 2
assert MENU_ITEMS_NEW.count('Turn off') == 1
assert MENU_ITEMS_NEW.count('Rescan') == 1
assert 'Rescan this host' not in MENU_ITEMS_NEW
assert 'Sign out' not in MENU_ITEMS_NEW and 'st planned' not in MENU_ITEMS_NEW

assert len(EXISTING_P2_IDS) == P2_SECTIONS_BEFORE
assert len(set(EXISTING_P2_IDS)) == P2_SECTIONS_BEFORE
assert len(EXISTING_P2_GROUPS) == 7
assert P2_SID not in EXISTING_P2_IDS
assert P2_GROUP not in EXISTING_P2_GROUPS
assert not any('source control' in g.lower() for g in EXISTING_P2_GROUPS), (
    'an existing page-2 group heading already fits Source control')
assert GROUP_ADD == '<p class="group-h">Settings</p>\n  '
assert LINK.count('<a href="#') == 1 and LINK.count('</a>') == 1

# Exact net byte changes from the exact replacements.
P1_NET = {
    P1_OFF: (sum(blen(new) - blen(old) for _, old, new in PAIRS_OFF)
             + blen(P1_OFF_CAP_NEW) - blen(P1_OFF_CAP_OLD)),
    P1_MENU: (sum(blen(new) - blen(old) for _, old, new in PAIRS_MENU)
              + blen(P1_MENU_CAP_NEW) - blen(P1_MENU_CAP_OLD)),
    P1_NARROW: (sum(blen(new) - blen(old) for _, old, new in PAIRS_NARROW)
                + blen(P1_NARROW_CAP_NEW) - blen(P1_NARROW_CAP_OLD)),
}
assert P1_NET[P1_OFF] == -260, P1_NET[P1_OFF]
assert P1_NET[P1_MENU] == -618, P1_NET[P1_MENU]
assert P1_NET[P1_NARROW] == -15, P1_NET[P1_NARROW]
assert -260 - 618 - 15 == -893


def arg(name):
    if name not in sys.argv:
        return None
    at = sys.argv.index(name)
    assert at + 1 < len(sys.argv), name
    return sys.argv[at + 1]


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert READ1 != READ2, 'page 1 and page 2 are the same path'
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
    assert WRITE1 != WRITE2, 'page 1 and page 2 are the same output path'


# --------------------------------------------------------------------------- helpers
def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what or old[:120], n)
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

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


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def labels_of(sec):
    return LABEL_RE.findall(sec)


def outside_chunks(text, sections):
    spans = []
    for sid, sec in sections.items():
        assert text.count(sec) == 1, (sid, 'outside check section count', text.count(sec))
        start = text.index(sec)
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def toc_check(text, sid, page):
    """The TOC link for the id must exist, carry no Planned marker, and stay put."""
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    print('%s TOC link for %s: %s' % (page, sid, link))
    print('%s TOC Planned marker for %s: %s'
          % (page, sid, 'yes' if 'Planned' in link else 'no'))
    assert 'Planned' not in link, (page, sid, 'TOC link carries Planned', link)
    assert 'Planned' not in link.replace(sid, ''), (page, sid, 'TOC marker elsewhere')
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def reverse_pairs(sec, pairs):
    out = sec
    for what, old, new in reversed(pairs):
        assert new, what
        out = sub1(out, new, old, 'reverse %s' % what)
    return out


def preflight_p1(sid, sec, cap, pairs, cap_old):
    for what, old, new in pairs:
        n = sec.count(old)
        if n != 1:
            missing('page 1', sid, cap, what, old, n)
    wanted = '<p>%s</p>' % cap
    n = sec.count(wanted)
    if n != 1:
        missing('page 1', sid, cap, 'caption', wanted, n)
    if cap != cap_old:
        missing('page 1', sid, cap, 'caption text', cap_old, 0)
    if PIN in sec:
        print('page 1: section %s already carries the pin' % sid)
        print('caption: %s' % cap)
        sys.exit(1)


# --------------------------------------------------------------------------- page-1 edits
def edit_off(sec):
    assert sec.startswith('<section id="%s">' % P1_OFF), P1_OFF
    assert sec.endswith('</section>'), P1_OFF
    cap = caption_of(sec, P1_OFF)[2]
    preflight_p1(P1_OFF, sec, cap, PAIRS_OFF, P1_OFF_CAP_OLD)
    out = sec
    for what, old, new in PAIRS_OFF:
        out = sub1(out, old, new, 'page 1 %s %s' % (P1_OFF, what))
    out = set_caption(out, P1_OFF, cap, P1_OFF_CAP_NEW)
    verify_off(out)
    return out


def edit_menu(sec):
    assert sec.startswith('<section id="%s">' % P1_MENU), P1_MENU
    assert sec.endswith('</section>'), P1_MENU
    cap = caption_of(sec, P1_MENU)[2]
    preflight_p1(P1_MENU, sec, cap, PAIRS_MENU, P1_MENU_CAP_OLD)
    out = sec
    for what, old, new in PAIRS_MENU:
        out = sub1(out, old, new, 'page 1 %s %s' % (P1_MENU, what))
    out = set_caption(out, P1_MENU, cap, P1_MENU_CAP_NEW)
    verify_menu(out)
    return out


def edit_narrow(sec):
    assert sec.startswith('<section id="%s">' % P1_NARROW), P1_NARROW
    assert sec.endswith('</section>'), P1_NARROW
    cap = caption_of(sec, P1_NARROW)[2]
    preflight_p1(P1_NARROW, sec, cap, PAIRS_NARROW, P1_NARROW_CAP_OLD)
    out = sec
    for what, old, new in PAIRS_NARROW:
        out = sub1(out, old, new, 'page 1 %s %s' % (P1_NARROW, what))
    out = set_caption(out, P1_NARROW, cap, P1_NARROW_CAP_NEW)
    verify_narrow(out)
    return out


def reverse_off(sec):
    out = set_caption(sec, P1_OFF, P1_OFF_CAP_NEW, P1_OFF_CAP_OLD)
    return reverse_pairs(out, PAIRS_OFF)


def reverse_menu(sec):
    out = set_caption(sec, P1_MENU, P1_MENU_CAP_NEW, P1_MENU_CAP_OLD)
    return reverse_pairs(out, PAIRS_MENU)


def reverse_narrow(sec):
    out = set_caption(sec, P1_NARROW, P1_NARROW_CAP_NEW, P1_NARROW_CAP_OLD)
    return reverse_pairs(out, PAIRS_NARROW)


def verify_redrawn(sid, sec, cap_new):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1 and sec.count('</section>') == 1, sid
    assert labels_of(sec) == ['Planned'], (sid, labels_of(sec))
    assert sec.count(LABEL_PLANNED) == 1, (sid, 'Planned label count')
    assert LABEL_BETA not in sec, (sid, 'Beta label')
    assert 'Beta' not in sec, (sid, 'Beta word')
    assert sec.count(PIN) == 1, (sid, 'pin count', sec.count(PIN))
    _, _, cap = caption_of(sec, sid)
    assert cap == cap_new, (sid, 'caption')
    for word in FORBIDDEN_P1:
        assert word not in sec, (sid, 'forbidden string remains', word)
    assert 'class="st planned"' not in sec, (sid, 'Planned chip remains')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def verify_off(sec):
    verify_redrawn(P1_OFF, sec, P1_OFF_CAP_NEW)
    assert sec.count('grid-template-columns:28px minmax(0,1fr) 150px 200px') == 2
    assert 'grid-template-columns:28px minmax(0,1fr) 150px 150px' not in sec
    assert sec.count(GH_ACTIONS_NEW) == 1, (P1_OFF, 'GitHub actions')
    assert sec.count(GL_ACTIONS_OFF_NEW) == 1, (P1_OFF, 'GitLab actions')
    assert sec.count('More for GitHub') == 2
    assert 'More for GitLab' not in sec
    assert 'aria-label="More"' not in sec
    assert 'Turn on' in sec and 'Off' in sec


def verify_menu(sec):
    verify_redrawn(P1_MENU, sec, P1_MENU_CAP_NEW)
    assert sec.count('grid-template-columns:28px minmax(0,1fr) 150px 200px') == 2
    assert 'grid-template-columns:28px minmax(0,1fr) 150px 150px' not in sec
    assert sec.count(GH_ACTIONS_NEW) == 1, (P1_MENU, 'GitHub actions')
    assert sec.count(GL_ACTIONS_MENU_NEW) == 1, (P1_MENU, 'GitLab actions')
    assert sec.count('More for GitHub') == 2
    assert sec.count('More for GitLab') == 2
    assert sec.count(MENU_ITEMS_NEW) == 1, (P1_MENU, 'two-item menu')
    assert MENU_ITEMS_OLD not in sec
    assert sec.count('role="menuitem"') == 2
    assert 'aria-label="More"' not in sec


def verify_narrow(sec):
    verify_redrawn(P1_NARROW, sec, P1_NARROW_CAP_NEW)
    assert sec.count('grid-template-columns:28px minmax(0,1fr) 150px 150px') == 2
    assert 'grid-template-columns:28px minmax(0,1fr) 150px 200px' not in sec
    assert sec.count(GH_ACTIONS_NEW) == 1, (P1_NARROW, 'GitHub actions')
    assert sec.count(GL_ACTIONS_OFF_NEW) == 1, (P1_NARROW, 'GitLab actions')
    assert sec.count('More for GitHub') == 2
    assert 'More for GitLab' not in sec
    assert 'aria-label="More"' not in sec


# --------------------------------------------------------------------------- page-2 stage checks
def source_stage(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    at = sec.index('<div class="stage">')
    stage = sec[at:sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, (sid, 'stage has an id')
    assert stage.count('<section') == 0, (sid, 'stage has a section')
    assert imbalance(stage) == (0, 0), (sid, 'stage is unbalanced', imbalance(stage))
    return stage


def element_classes(html):
    return sorted({c for attr in re.findall(r'class="([^"]*)"', html)
                   for c in attr.split()})


def page2_styles(html):
    out = []
    at = 0
    while True:
        try:
            start = html.index('<style>', at)
        except ValueError:
            break
        end = html.index('</style>', start)
        out.append(html[start:end])
        at = end + len('</style>')
    return ''.join(out)


def check_stage_assets(stage, p2_before):
    refs = sorted(set(re.findall(r'href="#(i-[^"]+)"', stage)))
    missing_required = [ref for ref in REQUIRED_ICONS if ref not in refs]
    if missing_required:
        for ref in missing_required:
            print('the host-picker-sign-out stage does not use required icon #%s' % ref)
        sys.exit(1)
    defs = set(re.findall(r'id="(i-[^"]+)"', p2_before))
    missing_icons = [ref for ref in refs if ref not in defs]
    if missing_icons:
        for ref in missing_icons:
            print('page 2 is missing icon symbol #%s' % ref)
        sys.exit(1)
    styles = page2_styles(p2_before)
    missing_css = [c for c in element_classes(stage)
                   if not re.search(r'\.' + re.escape(c) + r'(?![\w-])', styles)]
    if missing_css:
        for c in missing_css:
            print('page 2 is missing the CSS class .%s used by the new stage' % c)
        sys.exit(1)
    print('page 2 icons used by the new stage: %d, all present (%s)'
          % (len(refs), ', '.join('#' + r for r in REQUIRED_ICONS)))
    print('page 2 CSS classes used by the new stage: %d, all present'
          % len(element_classes(stage)))
    return refs


def build_p2_section(menu_sec):
    """The new page-2 frame: the original page-1 menu stage with a new head."""
    assert menu_sec.startswith('<section id="%s">' % P1_MENU), P1_MENU
    assert menu_sec.endswith('</section>'), P1_MENU
    cap = caption_of(menu_sec, P1_MENU)[2]
    if cap != P1_MENU_CAP_OLD:
        missing('page 1', P1_MENU, cap, 'original caption text', P1_MENU_CAP_OLD, 0)
    stage = source_stage(menu_sec, P1_MENU)

    # The new page-2 frame deliberately keeps the unbuilt page-1 controls.
    required = (
        ('Sign out button', '<span class="ghost sm">Sign out</span>', 1),
        ('Sign in button', '<span class="btn sm">Sign in</span>', 1),
        ('Rescan this host item', 'Rescan this host', 1),
        ('Sign out menu item', 'Sign out', 2),
        ('Sign in text', 'Sign in', 1),
        ('GitHub domain sub-line', 'github.com · sam-arden', 1),
        ('GitLab domain sub-line', 'gitlab.com', 1),
        ('three-item menu', '<div class="mi" role="menuitem"', 3),
        ('menu Planned chips', 'class="st planned"', 5),
    )
    for what, old, want in required:
        n = stage.count(old)
        if n != want:
            missing('page 1', P1_MENU, cap, 'original stage ' + what, old, n)
    assert stage.count('aria-label="More"') == 1
    assert 'More for GitHub' not in stage and 'More for GitLab' not in stage

    check_stage_assets(stage, page2_before)

    new = ('<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>'
           % (P2_SID, P2_TITLE, LABEL_PLANNED, P2_CAP, stage))
    assert new.startswith('<section id="%s"><h2>%s%s</h2><p>'
                          % (P2_SID, P2_TITLE, LABEL_PLANNED))
    assert new.endswith('</section>')
    assert new.count(' id="') == 1 and new.count('<section') == 1
    assert new.count('</section>') == 1
    assert new.count(PIN) == 1, new.count(PIN)
    assert labels_of(new) == ['Planned'], labels_of(new)
    _, _, new_cap = caption_of(new, P2_SID)
    assert new_cap == P2_CAP, (P2_SID, 'caption')
    assert new.index(stage) == new.index('</p>') + len('</p>')
    assert imbalance(new) == (0, 0), (P2_SID, 'section is unbalanced', imbalance(new))
    assert new.count('Sign out') == 4 and new.count('Sign in') == 2
    assert new.count('Rescan this host') == 2
    assert 'github.com' in new and 'gitlab.com' in new
    return new


# --------------------------------------------------------------------------- read both pages
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha_before = sha256(page2_bytes)
page2_len = len(page2_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert page2_before.startswith(page2.SKELETON_HEAD), 'page 2 does not start with the skeleton'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 does not end with the skeleton'
assert not page2_before.endswith('\n'), 'page 2 has a trailing newline after </html>'
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('</body></html>') == 1
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)

ids1_before = section_ids(page1_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
for sid in P1_SIDS:
    assert ids1_before.count(sid) == 1, sid
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)

ids2_before = section_ids(page2_before)
P2_APPLIED = P2_SID in ids2_before
assert len(ids2_before) == (P2_SECTIONS_AFTER if P2_APPLIED
                            else P2_SECTIONS_BEFORE), len(ids2_before)
if P2_APPLIED:
    assert ids2_before == EXISTING_P2_IDS + [P2_SID], ids2_before
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
else:
    assert ids2_before == EXISTING_P2_IDS, ids2_before
    assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert len(set(ids2_before)) == len(ids2_before), 'page 2 section ids are not unique'
assert page2_before.count('<section id=') == len(ids2_before)
assert page2_before.count('</section>') == len(ids2_before)
assert page2_before.count('<a href="#') == len(ids2_before), page2_before.count('<a href="#')
assert page2_before.count('<p class="note">') == 1
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

groups_before = re.findall(r'<p class="group-h">(.*?)</p>', page2_before)
if P2_APPLIED:
    assert groups_before == EXISTING_P2_GROUPS + [P2_GROUP], groups_before
    assert page2_before.count(GROUP_H) == 1
    assert page2_before.count(GROUP_ADD) == 1
    assert page2_before.count(LINK) == 1
else:
    assert groups_before == EXISTING_P2_GROUPS, groups_before
    assert page2_before.count(GROUP_H) == 0
    assert page2_before.count(GROUP_ADD) == 0
    assert page2_before.count(LINK) == 0
print('page 2 existing group headings: %s' % '; '.join(groups_before))
if P2_APPLIED:
    print('page 2 group for the new frame: %s (already present)' % P2_GROUP)
else:
    print('page 2 fitting group for %s: none (the only Settings heading is '
          'Maintenance-specific)' % P2_TITLE)

# The page-1 TOC links carry no Planned marker; print exactly what was found.
TOC_LINKS_BEFORE = {}
for sid in P1_SIDS:
    TOC_LINKS_BEFORE[sid] = toc_check(page1_before, sid, 'page 1')

old_secs = {sid: read_section(page1_before, sid) for sid in P1_SIDS}
P1_APPLIED = {sid: PIN in old_secs[sid] for sid in P1_SIDS}
assert page1_before.count(PIN) == sum(P1_APPLIED.values()), (
    'page 1 pin count does not match applied sections', page1_before.count(PIN), P1_APPLIED)
for sid in P1_SIDS:
    if P1_APPLIED[sid]:
        assert old_secs[sid].count(PIN) == 1, (sid, 'pin count', old_secs[sid].count(PIN))

# Recover the original pre-edit menu section: the page-2 frame is built from it.
if P1_APPLIED[P1_MENU]:
    menu_original = reverse_menu(old_secs[P1_MENU])
    assert edit_menu(menu_original) == old_secs[P1_MENU], (
        'the applied host-picker-menu is not the exact edit of the original')
else:
    menu_original = old_secs[P1_MENU]
NEW_SECTION = build_p2_section(menu_original)
assert 'id="%s"' % P2_SID not in page1_before
assert page1_before.count('href="#%s"' % P2_SID) == 0

# Verify the applied page-1 sections are exactly the edits of their originals.
if P1_APPLIED[P1_OFF]:
    assert edit_off(reverse_off(old_secs[P1_OFF])) == old_secs[P1_OFF], (
        'the applied host-picker-off is not the exact edit of the original')
if P1_APPLIED[P1_NARROW]:
    assert edit_narrow(reverse_narrow(old_secs[P1_NARROW])) == old_secs[P1_NARROW], (
        'the applied host-picker-narrow is not the exact edit of the original')

# --------------------------------------------------------------------------- already applied
P1_ALL_APPLIED = all(P1_APPLIED.values())
if P1_ALL_APPLIED and P2_APPLIED:
    P2_BEFORE_SECS = page2.read_sections(page2_before)
    assert list(P2_BEFORE_SECS) == EXISTING_P2_IDS + [P2_SID], list(P2_BEFORE_SECS)
    assert P2_BEFORE_SECS[P2_SID] == NEW_SECTION, (
        'the applied page-2 section is not the built section')
    for sid in EXISTING_P2_IDS:
        assert P2_BEFORE_SECS[sid].count(PIN) == 0, sid
    for sid, verify in ((P1_OFF, verify_off), (P1_MENU, verify_menu),
                        (P1_NARROW, verify_narrow)):
        verify(old_secs[sid])
    assert page1_before.count(PIN) == 3, page1_before.count(PIN)
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    print('already applied')
    report_already = True
else:
    report_already = False

if report_already:
    def report_p1_repeat():
        print('page 1 sections: %d (unchanged)' % len(ids1_before))
        print('page 1 redrawn sections (3): %s' % ', '.join(P1_SIDS))
        print('page 1 h2 labels: one Planned each; Beta %d (unchanged)'
              % page1_before.count(LABEL_BETA))
        print('page 1 TOC links for the three ids: unchanged, no Planned marker')
        print('page 1 bytes: %d (unchanged)' % page1_len)
        print('page 1 sha256 before/after: %s / %s'
              % (page1_sha, sha256(open(READ1, 'rb').read())))
        print('page 2 existing sections: %d (byte-identical)' % len(EXISTING_P2_IDS))
        print('page 2 sections: %d (unchanged)' % len(ids2_before))
        print('page 2 group headings: %d (unchanged; %s)' % (len(groups_before), P2_GROUP))
        print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
        print('page 2 pin count: %d (unchanged)' % page2_before.count(PIN))
        print('page 2 new frame: %s (Planned)' % P2_SID)
        print('page 2 bytes: %d (unchanged)' % page2_len)
        print('page 2 sha256 before/after: %s / %s'
              % (page2_sha_before, sha256(open(READ2, 'rb').read())))
    report_p1_repeat()
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)

# --------------------------------------------------------------------------- page 1 edit
page1_after = page1_before
changed_secs = {}
for sid, edit in ((P1_OFF, edit_off), (P1_MENU, edit_menu), (P1_NARROW, edit_narrow)):
    sec = read_section(page1_after, sid)
    if P1_APPLIED[sid]:
        assert PIN in sec
        continue
    new = edit(sec)
    changed_secs[sid] = (sec, new)
    page1_after = sub1(page1_after, sec, new, 'page 1 %s' % sid)

assert page1_after != page1_before
assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert page1_after.count(PIN) == 3, page1_after.count(PIN)
assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) + len(changed_secs)
assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA)
assert page1_after.count('Beta') == page1_before.count('Beta')
for sid in P1_SIDS:
    sec_now = read_section(page1_after, sid)
    assert PIN in sec_now, sid
    assert labels_of(sec_now) == ['Planned'], (sid, labels_of(sec_now))
    for word in FORBIDDEN_P1:
        assert word not in sec_now, (sid, word)
    assert sec_now.count('class="st planned"') == 0, (sid, 'Planned chip remains')

new_secs = {sid: read_section(page1_after, sid) for sid in P1_SIDS}

# Nothing outside the three sections moved: outside chunks are equal and reversing
# the section replacements restores the input byte for byte.
assert outside_chunks(page1_after, new_secs) == outside_chunks(page1_before, old_secs), (
    'page 1 bytes outside the three target sections changed')
reverted = page1_after
for sid, (old_sec, new_sec) in changed_secs.items():
    reverted = sub1(reverted, new_sec, old_sec, 'reverse page 1 ' + sid)
assert reverted == page1_before, 'page 1 changed outside the three target sections'
assert page1_before.count('\n') == page1_after.count('\n'), 'page 1 newline count changed'
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')

for sid in P1_SIDS:
    assert page1_after.count('href="#%s"' % sid) == 1, sid
    assert page1_after.count(TOC_LINKS_BEFORE[sid]) == 1, (sid, 'TOC link changed')

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
expected_p1_delta = sum(P1_NET[sid] for sid in changed_secs)
assert page1_delta == expected_p1_delta, (page1_delta, expected_p1_delta)
if changed_secs:
    assert page1_delta < 0, (page1_delta, 'page 1 did not shrink')
assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
page1_after_sha = sha256(page1_after_bytes)

# --------------------------------------------------------------------------- page 2 edit
P2_BEFORE_SECS = page2.read_sections(page2_before)
if P2_APPLIED:
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_delta = 0
    p2_changed = False
    assert P2_BEFORE_SECS[P2_SID] == NEW_SECTION, (
        'the applied page-2 section is not the built section')
else:
    page2_after = page2.add_group(P2_GROUP, page2_before)
    page2_after = page2.insert_section(page2_after, NEW_SECTION, None, P2_TITLE)
    p2_changed = True

assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
P2_AFTER_SECS = page2.read_sections(page2_after)
assert len(P2_AFTER_SECS) == P2_SECTIONS_AFTER, len(P2_AFTER_SECS)
assert list(P2_AFTER_SECS) == EXISTING_P2_IDS + [P2_SID], list(P2_AFTER_SECS)
assert len(set(P2_AFTER_SECS)) == P2_SECTIONS_AFTER
assert set(P2_AFTER_SECS) - set(P2_BEFORE_SECS) == {P2_SID}
assert not set(P2_AFTER_SECS) & set(ids1_before), 'an id is on both pages'
assert P2_AFTER_SECS[P2_SID] == NEW_SECTION
assert P2_AFTER_SECS[P2_SID].count(PIN) == 1
assert labels_of(P2_AFTER_SECS[P2_SID]) == ['Planned']
for sid in EXISTING_P2_IDS:
    assert P2_AFTER_SECS[sid] == P2_BEFORE_SECS[sid], sid
    assert P2_AFTER_SECS[sid].count(PIN) == 0, sid
assert page2_after.count(GROUP_ADD) == 1, page2_after.count(GROUP_ADD)
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count(LINK) == 1, page2_after.count(LINK)
assert page2_after.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count('<section id=') == P2_SECTIONS_AFTER
assert page2_after.count('</section>') == P2_SECTIONS_AFTER
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count('<p class="note">') == 1

GROUPS_AFTER = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
assert GROUPS_AFTER == EXISTING_P2_GROUPS + [P2_GROUP], GROUPS_AFTER
assert page2_after.count('<p class="group-h">') == len(EXISTING_P2_GROUPS) + 1

if p2_changed:
    NAV_BEFORE = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
    NAV_AFTER = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
    assert NAV_BEFORE[:NAV_BEFORE.rindex('</nav>')] + LINK + '</nav>' == NAV_AFTER, (
        'the page-2 TOC changed beyond the one new link')
    assert page2_after.count(P2_BEFORE_SECS[EXISTING_P2_IDS[-1]] + GROUP_ADD
                             + NEW_SECTION) == 1
    assert (page2_after.index(P2_BEFORE_SECS[EXISTING_P2_IDS[-1]])
            < page2_after.index(GROUP_H) < page2_after.index(NEW_SECTION)
            < page2_after.index(NOTE_OPEN))
    stripped = page2_after
    for piece in (NEW_SECTION, GROUP_ADD, LINK):
        assert stripped.count(piece) == 1, piece[:80]
        stripped = stripped.replace(piece, '', 1)
    assert stripped == page2_before, (
        'page 2 changed beyond the new group, section and link')
    assert page2_after.startswith(
        page2_before[:page2_before.index('<nav class="toc"')]), 'page 2 head changed'
    assert page2_after.endswith(
        page2_before[page2_before.index(NOTE_OPEN):]), 'page 2 footer changed'
    expected_p2_delta = blen(NEW_SECTION) + blen(GROUP_ADD) + blen(LINK)
    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    assert page2_delta == expected_p2_delta, (page2_delta, expected_p2_delta)
    assert 0 < page2_delta < P2_GROWTH_LIMIT, page2_delta
else:
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_delta = 0
    assert page2_after == page2_before

assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
page2_after_sha = sha256(page2_after_bytes)

# --------------------------------------------------------------------------- write
if DRY:
    print('dry run: nothing written')
else:
    if changed_secs:
        write_text(WRITE1, page1_after)
        print('page 1 updated: %s' % WRITE1)
    else:
        print('page 1 already applied: nothing written')
    if p2_changed:
        write_text(WRITE2, page2_after)
        print('page 2 updated: %s' % WRITE2)
    else:
        print('page 2 already applied: nothing written')

# The bytes on disk are the ones just computed, and nothing else moved.
if DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len


# --------------------------------------------------------------------------- report
def report():
    p1_now = page1_after
    p2_now = page2_after
    p1_now_len = len(p1_now.encode('utf-8'))
    p2_now_len = len(p2_now.encode('utf-8'))
    print('page 1 sections: %d (unchanged)' % len(ids1_before))
    print('page 1 redrawn sections (3): %s' % ', '.join(P1_SIDS))
    print('page 1 h2 labels: Planned one each (added where absent); Beta %d -> %d'
          % (page1_before.count(LABEL_BETA), p1_now.count(LABEL_BETA)))
    print('page 1 redrawn sections contain none of: %s'
          % ', '.join(repr(w) for w in FORBIDDEN_P1))
    print('page 1 TOC links for the three ids: unchanged, no Planned marker')
    print('page 1 bytes before: %d' % page1_len)
    print('page 1 bytes after: %d%s' % (p1_now_len, ' (unchanged)' if not changed_secs else ''))
    print('page 1 bytes delta: %+d%s'
          % (p1_now_len - page1_len, ' (shrinks)' if changed_secs else ' (unchanged)'))
    print('page 1 shrinks: after < before: %s (headroom %+d)'
          % (p1_now_len < page1_len, page1_len - p1_now_len))
    print('page 1 hard limit: after < %d: %s' % (PAGE1_LIMIT, p1_now_len < PAGE1_LIMIT))
    print('page 1 sha256 before: %s' % page1_sha)
    print('page 1 sha256 after: %s%s'
          % (page1_after_sha, '' if changed_secs else ' (unchanged)'))
    print('page 2 existing sections: %d (byte-identical)' % len(EXISTING_P2_IDS))
    print('page 2 sections: %d -> %d (added 1: %s)'
          % (len(P2_BEFORE_SECS), len(P2_AFTER_SECS), P2_SID))
    print('page 2 toc links: %d -> %d (added 1)'
          % (page2_before.count('<a href="#'), p2_now.count('<a href="#')))
    print('page 2 group headings: %d -> %d (added 1: %s; no existing page-2 '
          'heading fits Source control)'
          % (len(groups_before), len(GROUPS_AFTER), P2_GROUP))
    print('page 2 new frame: %s' % P2_SID)
    print('page 2 new frame title: %s' % P2_TITLE)
    print('page 2 new frame label: Planned')
    print('page 2 pin count: %d -> %d'
          % (page2_before.count(PIN), p2_now.count(PIN)))
    print('page 2 bytes before: %d' % page2_len)
    print('page 2 bytes after: %d%s' % (p2_now_len, ' (unchanged)' if not p2_changed else ''))
    print('page 2 bytes delta: %+d' % (p2_now_len - page2_len))
    print('page 2 growth cap: after < before + %d: %s (headroom %+d)'
          % (P2_GROWTH_LIMIT, p2_now_len < page2_len + P2_GROWTH_LIMIT,
             page2_len + P2_GROWTH_LIMIT - p2_now_len))
    print('page 2 hard limit: after < %d: %s' % (PAGE2_LIMIT, p2_now_len < PAGE2_LIMIT))
    print('page 2 sha256 before: %s' % page2_sha_before)
    print('page 2 sha256 after: %s%s'
          % (page2_after_sha, '' if p2_changed else ' (unchanged)'))
    print('outside the three page-1 sections and the new page-2 group, section and '
          'link: byte-identical%s' % ('' if changed_secs or p2_changed else ' (unchanged)'))


report()
print('page 1 sha256 after: %s' % page1_after_sha)
print('page 2 sha256 after: %s' % page2_after_sha)
