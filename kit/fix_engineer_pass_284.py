#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 284: Issue trackers, a Repository row on a connected tracker (Planned).

Adds FOUR frames to artifacts/engineer-designs-2.html (page 2 only), in this order,
right after t3gap-thread-link-issue-partial, each with page2.insert_section (section
and table-of-contents link): issue-tracker-repository-empty, -set, -choose, -refused.
The stage is the Settings page of t3gap-tracker-token-enter-forgejo on page 1 without
its token dialog; the GitLab row is the connected row of t3gap-tracker-token-saved, and
a "Repository" sub-row sits under it in the same grid.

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
AFTER = 't3gap-thread-link-issue-partial'
SRC = 't3gap-tracker-token-enter-forgejo'
SAVED = 't3gap-tracker-token-saved'
PIN = 'Pass 284 (app origin/main 72f1cf5a1)'
PIN_SENTENCE = ' ' + PIN + '.'
SIZE_ROOM = 80 * 1024

INTRO = (
    "Planned. Not built: Settings \u203a Source control \u203a Issue trackers shows no repository today. "
    "Lead ruling: a connected tracker gets one Repository row, so a person can say which repository or "
    "project New issue files into. The service exists: POST /api/projects/{id}/issue-tracker binds a "
    "project to one connected tracker and one scope, or unbinds it ({ tracker: null }); the scope must be "
    "one of the connection\u2019s own (project remotes on the connection\u2019s host, or the teams a Linear key "
    "can see), is at most 200 bytes, and anything else is refused 400 with \u201cThat scope is not part of "
    "this connection.\u201d The binding belongs to a project, not to the tracker: which project this row "
    "speaks for (the one open, or a project picker) is for Engineering 1 and the Lead to settle; the "
    "frame draws one project\u2019s row. Until a repository is chosen on GitLab, Forgejo, Azure DevOps and "
    "Linear, New issue is off (issue-write-new-no-scope). ")
OUTRO = " Every name, number and label in the frame is a sample. Nothing was run on a real tracker."

TRK = 'style="grid-template-columns:28px minmax(0,1fr) auto auto"'
SUB_OPEN = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto;border-top:0;'
            'min-height:34px;padding-top:0"><span></span><span><small class="t3" style="font-size:12px">'
            'Repository</small></span>')
GHOST = '<span class="ghost sm" role="button">%s</span>'
QUIET = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr);border-top:0;min-height:0;'
         'padding-top:0"><span></span><span><small class="t3" style="font-size:12px">'
         'New issue stays off until a repository is chosen.</small></span></div>')
VAL_NONE = '<span class="t3" style="font-size:12.5px">None chosen</span>'
VAL_SET = '<span class="mono" style="color:var(--t1)">group/app</span>'
RED = '<span style="color:var(--red);font-size:12px">That scope is not part of this connection. Nothing changed.</span>'


def radio_row(name, on):
    return ('<div class="mi%s" role="radio" aria-checked="%s"><span class="radio%s"></span>'
            '<span class="mono" style="color:var(--t1)">%s</span></div>'
            % (' on' if on else '', 'true' if on else 'false', ' on' if on else '', name))


def menu(pick, save_on, refused):
    rows = ''.join(radio_row(n, n == pick) for n in ('group/app', 'group/web', 'group/infra'))
    foot = ('<div style="display:flex;gap:6px;justify-content:flex-end;padding:6px 4px 2px">'
            + GHOST % 'Cancel' + ('<span class="btn sm" role="button">Save</span>' if save_on
                                  else '<span class="btn sm dis" role="button" aria-disabled="true">Save</span>')
            + '</div>')
    return ('<div class="menu" role="radiogroup" aria-label="Repositories" style="position:static;'
            'margin:2px 0 10px 40px;width:360px;padding:8px">'
            '<div class="fld sr" style="padding:0 0 6px"><div class="inp"><svg class="ic sm" aria-hidden="true">'
            '<use href="#i-search"/></svg><span class="fph">Filter repositories</span></div></div>'
            + rows + foot + (('<div style="padding:2px 6px 4px">' + RED + '</div>') if refused else '') + '</div>')


def sub_row(kind):
    if kind == 'empty':
        return SUB_OPEN + VAL_NONE + '<span style="display:flex;gap:6px">' + GHOST % 'Choose\u2026' + '</span></div>' + QUIET
    return (SUB_OPEN + VAL_SET + '<span style="display:flex;gap:6px">' + GHOST % 'Change\u2026'
            + GHOST % 'Remove' + '</span></div>')


FRAMES = (
    ('issue-tracker-repository-empty', 'Issue trackers: Repository, nothing chosen', 'empty',
     'This frame: nothing chosen yet; Choose\u2026 opens the list.'),
    ('issue-tracker-repository-set', 'Issue trackers: Repository, chosen', 'set',
     'This frame: group/app chosen; Change\u2026 reopens the list and Remove unbinds (the service answers 204 '
     'and an unbind with nothing bound is the same).'),
    ('issue-tracker-repository-choose', 'Issue trackers: choose a repository', 'choose',
     'This frame: the list is the connection\u2019s repositories, one pick, Save off until the pick changes.'),
    ('issue-tracker-repository-refused', 'Issue trackers: repository refused', 'refused',
     'This frame: the service refused the pick; the list stays open on the pick and says nothing changed.'),
)
SIDS = [f[0] for f in FRAMES]
OLD_SCRIM_START = '<div class="scrim"><div class="dlg" style="width:480px"><h4>Forgejo address and token</h4>'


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


def gl_row(sec):
    """The GitLab row of a page-1 section: from its GL badge to the next row."""
    a = sec.index('<div class="tr" %s><span><span class="pl" style="background:var(--sel);color:var(--t1)">GL</span>' % TRK)
    b = sec.index('<div class="tr" ', a + 10)
    return a, b


def build(page1):
    src = section_of(page1, SRC)
    saved = section_of(page1, SAVED)
    a, b = gl_row(src)
    sa, sb = gl_row(saved)
    gl_new = saved[sa:sb]
    if gl_new.count('Saved in your keychain \u00b7 gitlab.com') != 1 or gl_new.count('Replace\u2026') != 1 or gl_new.count('Remove\u2026') != 1:
        missing('connected GitLab row in %s' % SAVED, 'Saved in your keychain \u00b7 gitlab.com, Replace\u2026, Remove\u2026', gl_new[:200])
    if src.count(OLD_SCRIM_START) != 1:
        missing('token dialog in %s' % SRC, OLD_SCRIM_START, src.count(OLD_SCRIM_START))
    tail = '</div></div></div></div></div></section>'
    if not src.endswith(tail):
        missing('end of %s' % SRC, tail, src[-60:])
    base = src[:src.index(OLD_SCRIM_START)] + '</div></div></section>'
    a, b = gl_row(base)
    # the saved frame's GitLab row, tightened so the sub-row reads as part of it
    gl_new = gl_new.replace('<div class="tr" %s>' % TRK, '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto;padding-bottom:2px">', 1)
    if gl_new.count('padding-bottom:2px') != 1:
        missing('GitLab row open tag', TRK, gl_new[:120])
    base = base[:a] + gl_new + '@@SUB@@' + base[b:]
    if base.count('Not connected') != 3 or base.count('@@SUB@@') != 1 or base.count('class="scrim"') != 0:
        missing('stage base', '3 not connected rows, one slot, no dialog', (base.count('Not connected'), base.count('class="scrim"')))
    if base.count('<h2>Source control: enter a Forgejo address and token<span class="sbb-label">Beta</span></h2>') != 1:
        missing('h2 in %s' % SRC, 'Beta h2', None)
    cap_old = base[base.index('</h2><p>') + 8:base.index('</p><div class="stage">')]
    out = []
    for sid, title, kind, sentence in FRAMES:
        sub = sub_row('empty' if kind == 'empty' else 'set')
        if kind == 'choose':
            sub += menu('group/app', False, False)
        elif kind == 'refused':
            sub += menu('group/web', True, True)
        s = base.replace('<h2>Source control: enter a Forgejo address and token<span class="sbb-label">Beta</span></h2>',
                         '<h2>%s<span class="sbb-label">Planned</span></h2>' % title, 1)
        s = s.replace('<p>%s</p>' % cap_old, '<p>%s</p>' % (INTRO + sentence + OUTRO + PIN_SENTENCE), 1)
        s = s.replace('@@SUB@@', sub, 1)
        s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % sid, 1)
        assert s.count(' id="') == 1 and s.count(PIN) == 1 and s.count('@@') == 0, sid
        assert s.count('Repository</small>') == 1 and s.count('>Not connected<') == 3, sid
        assert s.count('>Saved<') == 1 and s.count('>Signed in<') == 1 and 'scrim' not in s, sid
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
        print('Pass 284: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    assert have == [0] * len(SIDS), 'partly applied: %s' % have
    for s in SIDS:
        assert s not in page1 and s not in crew, s
    if page2.count('<section id="%s">' % AFTER) != 1:
        missing('section %s on page 2' % AFTER, 'exactly once', page2.count('<section id="%s">' % AFTER))
    frames = build(page1)
    ids_before = re.findall(r'<section id="([^"]+)">', page2)
    out, prev = page2, AFTER
    for sid, title, sec in frames:
        out = p2mod.insert_section(out, sec, after_id=prev, toc_title=title)
        prev = sid
    ids_after = re.findall(r'<section id="([^"]+)">', out)
    k = ids_before.index(AFTER) + 1
    assert ids_after == ids_before[:k] + SIDS + ids_before[k:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == dup_ids(page2) == set()
    assert out.count('<section') == out.count('</section>') == page2.count('<section') + 4
    assert out.count(PIN) == page2.count(PIN) + 4
    for sid, title, sec in frames:
        assert out.count('<section id="%s">' % sid) == 1 and out.count('<a href="#%s">' % sid) == 1, sid
    n2a = blen(out)
    assert n2a < n2 + SIZE_ROOM, (n2, n2a)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 284: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame ids: %s (after %s)' % (', '.join(SIDS), AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
