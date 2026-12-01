#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 285: Issue trackers, type the repository on a tracker that cannot list (Planned).

Adds THREE frames to artifacts/engineer-designs-2.html (page 2 only), in this order,
right after issue-tracker-repository-refused, each with page2.insert_section (section
and table-of-contents link): issue-tracker-repository-type-empty, -typed, -refused.
The stage is that of issue-tracker-repository-choose with Forgejo (git.orbyn.dev) as the
connected tracker and GitLab not connected; the Repository sub-row stays and an inline
text field replaces the list popover.

Page 1 and the crew page are read only. --out-page1 PATH, --out-page2 PATH and
--out-crew PATH use those working copies (page 2 is also written there).
--dry-run writes nothing. A second run prints "already applied". A missing
anchor prints what is missing and exits 1 with nothing written.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import page2 as p2mod  # noqa: E402

ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
AFTER = 'issue-tracker-repository-refused'
SRC = 'issue-tracker-repository-choose'
PIN = 'Pass 285 (app origin/main 01225fd51)'
PIN_SENTENCE = ' ' + PIN + '.'
SIZE_ROOM = 80 * 1024

CAP = (
    "Planned. Not built. A tracker whose service answers can_list:false cannot offer its repositories as a "
    "list, so the Repository row of issue-tracker-repository-choose becomes a text field where the person "
    "types the scope (owner/repo on Forgejo). Same service and rule as the choose frame: POST "
    "/api/projects/{id}/issue-tracker, one scope of the connection, at most 200 bytes, no control "
    "characters; a scope outside the connection is refused 400 with \u201cThat scope is not part of this "
    "connection.\u201d and the field keeps what was typed. The project is the open project; there is no "
    "project picker. Save is off while the field is empty. %s Every name, number and label in the frame is "
    "a sample. Nothing was run on a real tracker.")

TRK = 'grid-template-columns:28px minmax(0,1fr) auto auto'
GHOST = '<span class="ghost sm" role="button">%s</span>'
VAL_NONE = '<span class="t3" style="font-size:12.5px">None chosen</span>'
RED = '<span style="color:var(--red);font-size:12px">That scope is not part of this connection. Nothing changed.</span>'
HELPER = 'Forgejo cannot list its repositories, so type it as owner/repo.'
SUB = ('<div class="tr" style="' + TRK + ';border-top:0;min-height:34px;padding-top:0"><span></span><span>'
       '<small class="t3" style="font-size:12px">Repository</small></span>' + VAL_NONE
       + '<span style="display:flex;gap:6px"></span></div>')


def editor(text, save_on, refused):
    if text:
        field = '<span class="v mono">%s</span>' % text
    else:
        field = '<span class="ph">owner/repo</span>'
    foot = ('<div style="display:flex;gap:6px;justify-content:flex-end;padding:8px 0 0">' + GHOST % 'Cancel'
            + ('<span class="btn sm" role="button">Save</span>' if save_on
               else '<span class="btn sm dis" role="button" aria-disabled="true">Save</span>') + '</div>')
    return ('<div role="group" aria-label="Repository" style="margin:2px 0 10px 40px;width:360px">'
            '<div class="fld focus"><div class="inp">' + field + '</div></div>'
            '<div style="padding:4px 0 0"><small class="t3" style="font-size:12px">' + HELPER + '</small></div>'
            + (('<div style="padding:4px 0 0">' + RED + '</div>') if refused else '') + foot + '</div>')


FRAMES = (
    ('issue-tracker-repository-type-empty', 'Issue trackers: type the repository, nothing typed', '', False, False,
     'This frame: nothing typed; the field shows the owner/repo hint.'),
    ('issue-tracker-repository-type-typed', 'Issue trackers: type the repository, typed',
     'orbyn-dev/orbyn-engineering', True, False,
     'This frame: a repository typed; Save is on.'),
    ('issue-tracker-repository-type-refused', 'Issue trackers: type the repository, refused',
     'orbyn-dev/orbyn-enginering', True, True,
     'This frame: the service refused the typed scope (a misspelled name); the field keeps the text and says '
     'nothing changed.'),
)
SIDS = [f[0] for f in FRAMES]


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else os.path.join(ARTIFACTS, 'engineer-designs.html')
READ2 = os.path.abspath(arg('--out-page2')) if arg('--out-page2') else os.path.join(ARTIFACTS, 'engineer-designs-2.html')
READC = os.path.abspath(arg('--out-crew')) if arg('--out-crew') else os.path.join(ARTIFACTS, 'crew-designs.html')


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def blen(t):
    return len(t.encode('utf-8'))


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


def dup_ids(text):
    seen, dups = set(), set()
    for v in re.findall(r'\bid="([^"]+)"', text):
        (dups if v in seen else seen).add(v)
    return dups


def missing(what, wanted, found):
    print('missing anchor: %s' % what)
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    sys.exit(1)


def section_of(text, sid):
    m = '<section id="%s">' % sid
    if text.count(m) != 1:
        missing('section %s' % sid, 'exactly once', text.count(m))
    a = text.index(m)
    return text[a:text.index('</section>', a) + len('</section>')]


def missing(what, wanted, found):
    print('missing anchor: %s' % what)
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    sys.exit(1)


def section_of(text, sid):
    m = '<section id="%s">' % sid
    if text.count(m) != 1:
        missing('section %s' % sid, 'exactly once', text.count(m))
    a = text.index(m)
    return text[a:text.index('</section>', a) + len('</section>')]


def row_bounds(sec, badge):
    """A tracker row: from its opening tag (with its badge) to the next top-level row start."""
    mark = '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % badge
    if sec.count(mark) != 1:
        missing('row badge %s' % badge, 'exactly once', sec.count(mark))
    i = sec.index(mark)
    a = sec.rindex('<div class="tr" ', 0, i)
    b = sec.index('<div class="tr" ', i)
    return a, b


def build(page2):
    sec = section_of(page2, SRC)
    # the connected GitLab row, and its sub-row plus list popover, up to the Azure DevOps row
    a, _ = row_bounds(sec, 'GL')
    az, _ = row_bounds(sec, 'AZ')
    fa, fb = row_bounds(sec, 'FJ')
    gl_block = sec[a:az]
    sub_at = gl_block.index('<div class="tr" ', 10)
    gl_conn = gl_block[:sub_at]
    for want in ('>GitLab</b>', 'Saved in your keychain \u00b7 gitlab.com', 'padding-bottom:2px'):
        if gl_conn.count(want) != 1:
            missing('connected row', want, gl_conn[:160])
    fj_conn = (gl_conn.replace('>GL</span>', '>FJ</span>', 1).replace('>GitLab</b>', '>Forgejo</b>', 1)
               .replace('gitlab.com', 'git.orbyn.dev', 1))
    fj_old, gl_old = sec[fa:fb], None
    if fj_old.count('>Forgejo</b>') != 1 or fj_old.count('Not connected') != 1:
        missing('Forgejo not-connected row', 'Forgejo, Not connected', fj_old[:160])
    # GitLab reads "Not connected" with Add token, as the Forgejo row did
    gl_old = fj_old.replace('>FJ</span>', '>GL</span>', 1).replace('>Forgejo</b>', '>GitLab</b>', 1)
    if gl_old.count('Add token\u2026') != 1:
        missing('Add token button', 'once', gl_old[:160])
    head = sec[:a]
    mid = sec[az:fa]
    rest = sec[fb:]
    base = head + gl_old + mid + fj_conn + '@@SUB@@' + rest
    if base.count('@@SUB@@') != 1 or base.count('Not connected') != 3 or base.count('role="radiogroup"') != 0:
        missing('stage base', 'one slot, 3 not-connected rows, no list', (base.count('Not connected'), base.count('radiogroup')))
    h2_old = '<h2>Issue trackers: choose a repository<span class="sbb-label">Planned</span></h2>'
    if base.count(h2_old) != 1:
        missing('h2 in %s' % SRC, h2_old, None)
    cap_a = base.index('</h2><p>') + 8
    cap_old = base[cap_a:base.index('</p><div class="stage">')]
    out = []
    for sid, title, text, save_on, refused, sentence in FRAMES:
        s = base.replace(h2_old, '<h2>%s<span class="sbb-label">Planned</span></h2>' % title, 1)
        s = s.replace('<p>%s</p>' % cap_old, '<p>%s</p>' % ((CAP % sentence) + PIN_SENTENCE), 1)
        s = s.replace('@@SUB@@', SUB + editor(text, save_on, refused), 1)
        s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % sid, 1)
        assert s.count(' id="') == 1 and s.count(PIN) == 1 and s.count('@@') == 0, sid
        assert s.count('Repository</small>') == 1 and s.count('>Not connected<') == 3, sid
        assert s.count('>Saved<') == 1 and s.count('>Signed in<') == 1 and 'git.orbyn.dev' in s, sid
        assert 'gitlab.com' not in s and 'GitLab</b>' in s and s.count('>Forgejo</b>') == 1, sid
        assert imbalance(s) == (0, 0), (sid, imbalance(s))
        out.append((sid, title, s))
    return out


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    assert imbalance(page2) == (0, 0) and dup_ids(page2) == set()
    have = [page2.count('<section id="%s">' % s) for s in SIDS]
    if have == [1] * len(SIDS):
        for s in SIDS:
            assert section_of(page2, s).count(PIN) == 1 and page2.count('<a href="#%s">' % s) == 1, s
        print('Pass 285: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    assert have == [0] * len(SIDS), 'partly applied: %s' % have
    for s in SIDS:
        assert s not in page1 and s not in crew, s
    if page2.count('<section id="%s">' % AFTER) != 1:
        missing('section %s on page 2' % AFTER, 'exactly once', page2.count('<section id="%s">' % AFTER))
    frames = build(page2)
    ids_before = re.findall(r'<section id="([^"]+)">', page2)
    out, prev = page2, AFTER
    for sid, title, sec in frames:
        out = p2mod.insert_section(out, sec, after_id=prev, toc_title=title)
        prev = sid
    ids_after = re.findall(r'<section id="([^"]+)">', out)
    k = ids_before.index(AFTER) + 1
    assert ids_after == ids_before[:k] + SIDS + ids_before[k:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == dup_ids(page2) == set()
    assert out.count('<section') == out.count('</section>') == page2.count('<section') + 3
    assert out.count(PIN) == page2.count(PIN) + 3
    for sid, title, sec in frames:
        assert out.count('<section id="%s">' % sid) == 1 and out.count('<a href="#%s">' % sid) == 1, sid
    n2a = blen(out)
    assert n2a < n2 + SIZE_ROOM, (n2, n2a)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 285: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame ids: %s (after %s)' % (', '.join(SIDS), AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
