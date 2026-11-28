#!/usr/bin/env python3
"""Engineer, pass 193: the three t3gap linked frames redrawn to the built page.

Read against the app (origin/main f63ae575f, 29 Nov 2026), via git show only:
  web/src/features/issues/IssueDetail.tsx (LinkedThreads, PullRow, LinkedPullRequests, Facts, the page actions),
  LinkedThreadsChip.tsx, issues.css (.iss-card, .iss-threads, .iss-thread-acts, .iss-prs, .iss-pr-line, .iss-pr-sub, .iss-start-fail, .iss-chip-btn),
  IssueDetail.test.tsx (the tests named in the captions).

Frames (artifacts/engineer-designs.html): t3gap-issue-linked-items, t3gap-issue-linked-many, t3gap-issue-linked-phone.
Differences fixed, each against the app:
  - the thread card is titled "Linked threads" (it said "Linked from N threads"); the header chip, not the card, says "Linked from N threads", with the link icon
    (it drew a chat icon and the bare number), and the header carries nothing else (no "Link to thread" or "Refresh issue" button, no "Open on GitHub": that is in the
    left column beside the primary Start a thread, as issue-linked-pr-checks draws it);
  - the pull request number is the first item of the second line ("#142  orbyn-engineering  Closes this issue"), not at the right of the title; the state of a
    merged, closed or draft pull request is a quiet word, not a pill; rows have no dividers and no dots, as .iss-prs and .iss-pr-sub lay them out; titles wrap;
  - the thread rows are three lines (title, Running or the age, engine and branch), as the app lays them out, and the card ends with the app's two buttons,
    Start a thread from this issue and Link to a thread… (the frames drew neither Start button); the read-failure card keeps the two buttons under its message,
    with a plain Retry; the Facts card has no Repository row (the app has none).
Honest status (Beta only where web draws it and a named web test covers it):
  - -items and -many: Planned -> Beta; TOC suffix "(Planned)" dropped for both.
  - -phone: stays Planned; the single column is a CSS rule (issues.css @media) that no web test checks on this page.
  - issue-linked-pr-checks: one sentence about the earlier frames rewritten.

Idempotent: does nothing once the pin "Pass 193 (app origin/main f63ae575f)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections and the TOC are asserted identical; ids and their order are asserted stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT = arg('--out')
eng = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 193 (app origin/main f63ae575f)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main f63ae575f'


# ---------------------------------------------------------------- helpers
def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:150], text.count(old))
    return text.replace(old, new)


def set_caption(block, text):
    m = re.search(r'<p>.*?</p>', block, re.S)
    assert m
    return block[:m.start()] + '<p>' + text + '</p>' + block[m.end():]


def set_chip(block, old, new):
    return once(block, '<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


def balanced_div(text, start):
    """End index (exclusive) of the <div> that opens at text[start]."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', text[start:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced div')


def card_at(block, marker):
    """(start, end) of the .card whose heading text is marker (the marker occurs once)."""
    assert block.count(marker) == 1, (marker, block.count(marker))
    start = block.rfind('<div class="card"', 0, block.index(marker))
    assert start >= 0
    return start, balanced_div(block, start)


def replace_card(block, marker, html):
    s, e = card_at(block, marker)
    return block[:s] + html + block[e:]


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)


# ---------------------------------------------------------------- the built pieces
SM = 'font-size:12px'  # --text-meta
SVG_PR = '<svg class="ic sm" aria-hidden="true" style="flex:none"><use href="#i-pr"/></svg>'
SVG_PLUS = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
SVG_LINK = '<svg class="ic sm" aria-hidden="true"><use href="#i-link"/></svg>'
CARD_H = '<div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">%s</b></div>'


def pr_row(title, number, repo, word=None, closes=False):
    """One PullRow: icon, title, the state word of a merged, closed or draft pull request; then number, repository, Closes this issue."""
    line1 = ('<span style="display:flex;align-items:center;gap:6px;min-width:0">' + SVG_PR +
             '<b style="font-weight:500;min-width:0;overflow-wrap:anywhere;color:var(--t1)">%s</b>' % title +
             ('<span class="t3" style="%s">%s</span>' % (SM, word) if word else '') + '</span>')
    line2 = ('<span class="t3" style="display:flex;flex-wrap:wrap;gap:6px;%s;overflow-wrap:anywhere"><span>#%d</span><span>%s</span>%s</span>'
             % (SM, number, repo, '<span>Closes this issue</span>' if closes else ''))
    return '<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 4px;%s">%s%s</div>' % (SM, line1, line2)


def pr_card(rows):
    return ('<div class="card" style="gap:2px">' + CARD_H % ('Linked pull requests · %d' % len(rows)) +
            '<div style="display:flex;flex-direction:column;gap:2px">' + ''.join(pr_row(*r[:3], **(r[3] if len(r) > 3 else {})) for r in rows) + '</div></div>')


def thread_row(title, age, sub):
    return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;%s"><b style="font-weight:500;color:var(--t1)">%s</b>'
            '<span class="t3">%s</span><span class="t3">%s</span></div>' % (SM, title, age, sub))


ACTS = ('<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:4px"><span class="ghost sm" role="button">' + SVG_PLUS +
        'Start a thread from this issue</span><span class="ghost sm" role="button">Link to a thread…</span></div>')
ALERT = ('<div role="alert" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span class="t3" style="%s">Couldn’t read the linked threads. Nothing changed.</span>'
         '<span class="ghost sm" role="button">Retry</span></div>' % SM)


def thread_card(rows=(), alert=False):
    body = ALERT if alert else '<div style="display:flex;flex-direction:column;gap:6px">' + ''.join(thread_row(*r) for r in rows) + '</div>'
    return ('<div class="card" style="gap:8px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
            + body + ACTS + '</div>')


def chip(n):
    label = 'Linked from 1 thread' if n == 1 else 'Linked from %d threads' % n
    return '<span class="ghost sm" role="button" aria-label="Linked threads" aria-haspopup="dialog">' + SVG_LINK + label + '</span>'


def parse_threads(card_html):
    rows = re.findall(r'<div role="link" tabindex="0"[^>]*>(.*?)</div>', card_html, re.S)
    out = []
    for r in rows:
        title = re.search(r'<b[^>]*>(.*?)</b>', r).group(1)
        if 'Running' in r:
            age = 'Running'
        else:
            age = re.search(r'<span class="t3" style="font-size:12px">([0-9]+[a-z]+)</span>', r).group(1)
        sub = re.search(r'<span class="t3" style="font-size:12px">((?:[^<]|<span class="mono">[^<]*</span>)*)</span>$', r).group(1)
        out.append((title, age, strip_tags(sub)))
    return out


BETA_ACTIONS = re.search(r'<div class="blk" style="gap:12px">(<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">.*?Start a thread</span></div>)',
                         sec(eng, 'issue-linked-pr-checks').group(0), re.S).group(1)
assert BETA_ACTIONS.count('Open on GitHub') == 1 and BETA_ACTIONS.count('>Start a thread<') == 1


def desktop(block, pr_marker, th_marker, prs, n_threads):
    """Header, left-column actions, the two cards and the Facts card, as built."""
    s = block.index('<div class="ph bar">')
    e = block.index('<div class="cols">')
    header = ('<div class="ph bar"><h3>Login sends people back to /home</h3><span class="sub">#412 · GitHub · orbyn-dev/orbyn-engineering</span>'
              '<div class="acts">' + chip(n_threads) + '</div></div>')
    block = block[:s] + header + block[e:]
    block = once(block, '<div class="cols"><div class="blk" style="gap:12px">', '<div class="cols"><div class="blk" style="gap:12px">' + BETA_ACTIONS)
    block = replace_card(block, pr_marker, pr_card(prs))
    s, e = card_at(block, th_marker)
    threads = parse_threads(block[s:e])
    assert len(threads) == n_threads, (len(threads), n_threads)
    block = block[:s] + thread_card(threads) + block[e:]
    # Facts: the app has no Repository row (State, Tracker, Host when reported, Author, Assignees, Labels, Opened, Closed, Updated).
    block = once(block, '<div class="kv"><span>Repository</span><b>orbyn-dev/orbyn-engineering</b></div>', '')
    return block


# ---------------------------------------------------------------- captions
TESTS_ITEMS = ('IssueDetail.test.tsx, “lists the linked pull requests the tracker reports: state, title, number, repository and whether it closes the issue”, '
               '“lists the linked threads, counts them in the header and offers to start or link another” and “opens the served linked threads from the header chip, '
               'read only, and follows one to its thread”')
SRC = ('Source: ' + APP + ' (web/src/features/issues/IssueDetail.tsx, LinkedThreadsChip.tsx, issues.css, IssueDetail.test.tsx). ' + PIN + '.')
FACTS = ('The State row says Planned beside Open because no state write is offered; the app also draws the description pencil and the label and assignee controls as '
         'Planned, off, in that case (IssueDetail.test.tsx, “shows the description, labels and assignees controls as Planned while the service does not offer the writes”), and '
         'this frame does not draw those three.')
GLYPH = ('The app draws a different glyph for an open, draft, merged and closed pull request; the design sprite has one pull request icon, so every row here draws it.')

CAP_ITEMS = (
    'Beta. The issue page’s two linked lists as built. Linked pull requests are what the tracker itself reports, in its order, in the left column after the description: the '
    'card is titled “Linked pull requests · N”, each row is the state icon and the title, with the state as a quiet word for a merged, closed or draft pull request (an open '
    'one has none), and a second line that starts with the number, then the repository and “Closes this issue” when the tracker says it does. Checks end that line only when '
    'the tracker reported them; this sample’s tracker reported none, so nothing is drawn (absent is unknown, never “No checks”; issue-linked-pr-checks draws them). A row opens '
    'the pull request on its host, in its own tab. The card is not drawn at all when the tracker reports no pull request (orbyn-engineering #1186). Linked threads is the card at '
    'the foot of the right column, titled “Linked threads”: each row is the thread’s title, then Running or the time since its last change, then its engine and branch, one '
    'under the other, and a row opens the thread; below the list are two buttons, Start a thread from this issue and Link to a thread…. The only thing the header carries is '
    'the chip “Linked from N threads” (“Linked from 1 thread” for one), which opens the same list read only and is not drawn when nothing is linked; Open on GitHub and the '
    'primary Start a thread sit in the left column above the description. ' + GLYPH + ' ' + FACTS + ' Tests: ' + TESTS_ITEMS + '. Not observed against a real tracker. Every name, number and '
    'label in the frame is a sample. ' + SRC)

CAP_MANY = (
    'Beta. With many links, as built: each list keeps its order and every row stays; nothing is cut off. A pull request in another repository names it in its second line; a '
    'draft shows the quiet word Draft; one that does not close the issue has no “Closes this issue”. The tracker’s order is kept for pull requests; the thread rows follow the '
    'issue’s links read, and the header chip counts every linked thread the issue’s own read carries (“Linked from 6 threads”). The card lists only the threads the app has '
    'loaded; the chip’s list shows one it has not loaded by its id, so the count and the chip’s list always agree. Titles wrap rather than cut: the app caps a title at 200 '
    'characters and a repository at 80, and breaks one long word. The page scrolls as a whole. ' + GLYPH + ' ' + FACTS + ' Tests: IssueDetail.test.tsx, “keeps the tracker\'s order for linked '
    'pull requests”, “counts and lists every linked thread the issue\'s read carries, in its order”, “keeps a linked thread the app has not loaded in the count and opens it by '
    'its id” and “caps a pull request\'s title and repository so one long word cannot take the card over”. Not observed against a real tracker. Every name, number and label in '
    'the frame is a sample. ' + SRC)

CAP_PHONE = (
    'Planned. One column: Linked pull requests, then Linked threads, each its own card. The two cards are built and drawn as on the desktop page (the number first in the second '
    'line; the thread card titled “Linked threads”, three lines a row, then Start a thread from this issue and Link to a thread…): IssueDetail.test.tsx, “lists the linked pull '
    'requests the tracker reports: state, title, number, repository and whether it closes the issue”, “lists the linked threads, counts them in the header and offers to start or '
    'link another” and, for the second phone, “says the thread links could not be read, offers Retry, and keeps the facts and the pull requests” (the message, then Retry, then the '
    'two buttons; with no pull request reported there is no pull request card). This frame stays Planned because the single column itself is a CSS rule (issues.css, the narrow '
    '@media: .iss-cols becomes one column and the page padding 16 px) that no web test checks on the issue page at phone width; the web tests that open a phone width cover the '
    'header chip as a sheet (thread-issue-links.spec.ts), not this page. The picture shows only the two cards: the description, the comments, the Facts card, the header chip and '
    'the Open on GitHub and Start a thread row, which the app draws between and above them, are not drawn. Every name, number and label in the frame is a sample. ' + SRC)

ENG_MARK = '<!-- pass 193: the three linked frames redrawn to the built page; ' + PIN + ' -->'

PRS_ITEMS = [('Return to the page people came from', 142, 'orbyn-engineering', {'closes': True}),
             ('Keep the next parameter when signing in', 131, 'orbyn-engineering', {'word': 'Merged'})]
PRS_MANY = [('Return to the page people came from', 142, 'orbyn-engineering', {'closes': True}),
            ('Draft: read next in the router', 150, 'orbyn-engineering', {'word': 'Draft', 'closes': True}),
            ('Keep the next parameter when signing in', 131, 'orbyn-engineering', {'word': 'Merged'}),
            ('Try cookies for the return page', 127, 'orbyn-engineering', {'word': 'Closed'}),
            ('Docs: how sign-in returns people', 58, 'orbyn-docs')]

EDITED = []


def edit(sid):
    def deco(fn):
        EDITED.append((sid, fn))
        return fn
    return deco


@edit('t3gap-issue-linked-items')
def _(b):
    b = set_chip(b, 'Planned', 'Beta')
    b = set_caption(b, CAP_ITEMS)
    return desktop(b, 'Linked pull requests · 2</b>', 'Linked from 2 threads</b>', PRS_ITEMS, 2)


@edit('t3gap-issue-linked-many')
def _(b):
    b = set_chip(b, 'Planned', 'Beta')
    b = set_caption(b, CAP_MANY)
    return desktop(b, 'Linked pull requests · 5</b>', 'Linked from 6 threads</b>', PRS_MANY, 6)


@edit('t3gap-issue-linked-phone')
def _(b):
    b = set_caption(b, CAP_PHONE)
    s, e = card_at(b, 'Linked threads</b>')  # the second phone: the read failed (done first: the first phone's new card has the same title)
    assert 'Couldn’t read the linked threads' in b[s:e]
    b = b[:s] + thread_card(alert=True) + b[e:]
    b = replace_card(b, 'Linked pull requests · 2</b>', pr_card(PRS_ITEMS))
    s, e = card_at(b[:b.index('Couldn’t read')], 'Linked from 2 threads</b>')
    threads = parse_threads(b[s:e])
    assert len(threads) == 2
    return b[:s] + thread_card(threads) + b[e:]


@edit('issue-linked-pr-checks')
def _(b):
    return once(b, 'the earlier linked-items frames draw it at the right of the title, and their sentence “There is no CI or checks status, because the contract carries none” '
                   'predates the contract’s checks field (#1628) and this change.',
                'the linked-items, linked-many and linked-phone frames draw it so too since pass 193; their old sentence “There is no CI or checks status, because the contract '
                'carries none” predated the contract’s checks field (#1628) and this change.')


# ---------------------------------------------------------------- assemble
class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.bad = []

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
            self.bad.append(('mismatch', tag, self.stack[-1], self.getpos()))
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
        else:
            self.stack.pop()


def check_balance(text):
    p = Balance()
    p.feed(text)
    p.close()
    assert not p.bad, p.bad[:5]
    assert not p.stack, p.stack[-10:]


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text, marks=()):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = re.sub(r'<nav class="toc"[^>]*>.*?</nav>', '', t, flags=re.S)
    for m in marks:
        t = t.replace(m, '')
    return re.sub(r'\s+', '', t)


out = eng
for sid, fn in EDITED:
    m = sec(out, sid)
    block = fn(m.group(0))
    assert block != m.group(0), sid
    out = out[:m.start()] + block + out[m.end():]
first = sec(out, 't3gap-issue-linked-items')
out = out[:first.start()] + ENG_MARK + '\n' + out[first.start():]

# TOC: items and many are Beta now and lose the suffix; phone keeps it.
out = once(out, '<a href="#t3gap-issue-linked-items">Issue: linked pull requests and threads (Planned)</a>', '<a href="#t3gap-issue-linked-items">Issue: linked pull requests and threads</a>')
out = once(out, '<a href="#t3gap-issue-linked-many">Issue: many linked pull requests and threads (Planned)</a>', '<a href="#t3gap-issue-linked-many">Issue: many linked pull requests and threads</a>')

check_balance(out)
b0, b1 = sections(eng), sections(out)
assert list(b0) == list(b1), 'section ids or order changed'
changed = sorted(i for i in b1 if b1[i] != b0[i])
assert changed == sorted(sid for sid, _ in EDITED), (changed,)
assert len(changed) == 4
assert outside(eng) == outside(out, (ENG_MARK,)), 'bytes outside the sections and the TOC changed'
toc0 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', eng, re.S).group(0)
toc1 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', out, re.S).group(0)
assert re.findall(r'href="#([^"]+)"', toc0) == re.findall(r'href="#([^"]+)"', toc1), 'TOC links or their order changed'
assert len([1 for a, b in zip(re.findall(r'<a href[^>]*>[^<]*</a>', toc0), re.findall(r'<a href[^>]*>[^<]*</a>', toc1)) if a != b]) == 2
# what the three frames now say and no longer say
for sid in ('t3gap-issue-linked-items', 't3gap-issue-linked-many', 't3gap-issue-linked-phone'):
    s = b1[sid]
    assert s.count('>Linked threads</b>') == (2 if sid == 't3gap-issue-linked-phone' else 1), sid
    assert 'Start a thread from this issue</span>' in s and 'Link to a thread…</span>' in s
    assert 'class="icb" role="button" aria-label="Link to thread"' not in s and 'Refresh issue' not in s and 'Repository</span>' not in s
    assert 'margin-left:auto;font-size:12px;font-variant-numeric' not in s, 'a number is still at the right of a title'
assert b1['t3gap-issue-linked-items'].count('<span>#') == 2 and b1['t3gap-issue-linked-many'].count('<span>#') == 5 and b1['t3gap-issue-linked-phone'].count('<span>#') == 2
assert b1['t3gap-issue-linked-items'].count('Start a thread</span>') == 1 and b1['t3gap-issue-linked-phone'].count('>Start a thread<') == 0
assert 'Beta</span>' in b1['t3gap-issue-linked-items'] and 'Beta</span>' in b1['t3gap-issue-linked-many'] and '>Planned</span>' in b1['t3gap-issue-linked-phone']

open(OUT or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer-designs -> %s (%d bytes) | changed: %s' % (OUT or P_ENG, len(out), ', '.join(changed)))
