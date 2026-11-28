#!/usr/bin/env python3
"""Engineer, pass 196: the five sibling frames of the linked frames redrawn to the built page, as pass 193 did for -items, -many and -phone.

Read against the app (origin/main 7ee25e61f, 29 Nov 2026), via git fetch and git show only:
  web/src/features/issues/IssueDetail.tsx (LinkedThreads, PullRow, LinkedPullRequests, Facts, the page actions, the PageBar chip),
  LinkedThreadsChip.tsx, links.ts, issues.css (.iss-card, .iss-threads, .iss-thread-acts, .iss-prs, .iss-pr-line, .iss-pr-sub, .iss-pr-checks, .iss-start-fail),
  IssueDetail.test.tsx (the tests named in the captions).

Frames (artifacts/engineer-designs.html): issue-linked-pr-checks, issues-detail-built, t3gap-issue-detail-no-thread, t3gap-issue-linked-empty,
t3gap-issue-linked-error; and, for one Facts row only, t3gap-issue-linked-items and -many (Tracker and Host are two rows in the app, drawn as one).
Differences fixed, each against the app:
  - pull request rows (pr-checks): number first on the second line, state a quiet word (no pill), no dividers, no dots, titles wrap, the checks end the line;
  - the header carries only the chip "Linked from N threads" (drawn when the issue's own read carries a thread link), never "Linked from 0 threads", a refresh or link button, or Open on GitHub;
    Open on GitHub and the primary Start a thread sit in the left column;
  - Linked threads: three-line rows, the empty text "No thread is linked to this issue yet.", the plain Retry card, and always both buttons (Start a thread from this issue, Link to a thread...);
  - Facts: no Repository row; Tracker and Host are two rows;
  - the error frame keeps the Linked pull requests card and the header chip (IssueDetail.test.tsx says the facts, the pull requests and the count stay);
  - the no-thread frame is the built page (issues-detail-built) with nothing linked: its Activity list and Planned comment box are gone (the app has neither; the comment box is built).
Every other frame that draws the Linked threads card (CARD_ONLY below) gets the card as built, both buttons, nothing else changed.
Honest status: all five stay Beta; each caption names the web test that covers what it draws.

Idempotent: does nothing once the pin "Pass 196 (app origin/main 7ee25e61f)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections are asserted identical (the TOC is untouched); ids and their order are asserted stable."""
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
PIN = 'Pass 196 (app origin/main 7ee25e61f)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main 7ee25e61f'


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


# ---------------------------------------------------------------- the built pieces (as pass 193 drew them)
SM = 'font-size:12px'  # --text-meta
SVG_PR = '<svg class="ic sm" aria-hidden="true" style="flex:none"><use href="#i-pr"/></svg>'
SVG_PLUS = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
SVG_LINK = '<svg class="ic sm" aria-hidden="true"><use href="#i-link"/></svg>'
CARD_H = '<div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">%s</b></div>'
SR = ('<span style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0">Checks </span>')
TONE = {'pass': 'var(--t3)', 'fail': 'var(--red)', 'running': 'var(--blue)', 'none': 'var(--t3)', 'neutral': 'var(--t2)'}


def pr_row(title, number, repo, word=None, closes=False, checks=None):
    """One PullRow: icon, title, the state word of a merged, closed or draft pull request; then number, repository, Closes this issue, checks."""
    line1 = ('<span style="display:flex;align-items:center;gap:6px;min-width:0">' + SVG_PR +
             '<b style="font-weight:500;min-width:0;overflow-wrap:anywhere;color:var(--t1)">%s</b>' % title +
             ('<span class="t3" style="%s">%s</span>' % (SM, word) if word else '') + '</span>')
    ck = ''
    if checks:
        tone, label = checks
        ck = '<span data-tone="%s" style="position:relative;color:%s">%s%s</span>' % (tone, TONE[tone], SR, label)
    line2 = ('<span class="t3" style="display:flex;flex-wrap:wrap;gap:6px;%s;overflow-wrap:anywhere"><span>#%d</span><span>%s</span>%s%s</span>'
             % (SM, number, repo, '<span>Closes this issue</span>' if closes else '', ck))
    return '<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 4px;%s">%s%s</div>' % (SM, line1, line2)


def pr_card(rows):
    return ('<div class="card" style="gap:2px" role="group" aria-label="Linked pull requests">' + CARD_H % ('Linked pull requests · %d' % len(rows)) +
            '<div style="display:flex;flex-direction:column;gap:2px">' + ''.join(pr_row(*r[:3], **(r[3] if len(r) > 3 else {})) for r in rows) + '</div></div>')


def thread_row(title, age, sub):
    return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;%s"><b style="font-weight:500;color:var(--t1)">%s</b>'
            '<span class="t3">%s</span><span class="t3">%s</span></div>' % (SM, title, age, sub))


ACTS = ('<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:4px"><span class="ghost sm" role="button">' + SVG_PLUS +
        'Start a thread from this issue</span><span class="ghost sm" role="button">Link to a thread…</span></div>')
ALERT = ('<div role="alert" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span class="t3" style="%s">Couldn’t read the linked threads. Nothing changed.</span>'
         '<span class="ghost sm" role="button">Retry</span></div>' % SM)
EMPTY_TXT = '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span>'


def thread_card(rows=(), alert=False, empty=False):
    if alert:
        body = ALERT
    elif empty:
        body = EMPTY_TXT
    else:
        body = '<div style="display:flex;flex-direction:column;gap:6px">' + ''.join(thread_row(*r) for r in rows) + '</div>'
    return ('<div class="card" style="gap:8px" role="group" aria-label="Linked threads"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
            + body + ACTS + '</div>')


def chip(n):
    label = 'Linked from 1 thread' if n == 1 else 'Linked from %d threads' % n
    return '<span class="ghost sm" role="button" aria-label="Linked threads" aria-haspopup="dialog">' + SVG_LINK + label + '</span>'


def header(n):
    """The page bar: title, number, tracker and scope; the chip only when the issue's own read carries a thread link."""
    return ('<div class="ph bar"><h3>Login sends people back to /home</h3><span class="sub">#412 · GitHub · orbyn-dev/orbyn-engineering</span>'
            '<div class="acts">' + (chip(n) if n else '') + '</div></div>')


def set_header(block, n):
    s = block.index('<div class="ph bar">')
    e = block.index('<div class="cols">')
    return block[:s] + header(n) + block[e:]


# Open on GitHub and the primary Start a thread, as issue-linked-pr-checks draws them (taken from the frame before it is edited).
BETA_ACTIONS = re.search(r'<div class="blk" style="gap:12px">(<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">.*?Start a thread</span></div>)',
                         sec(eng, 'issue-linked-pr-checks').group(0), re.S).group(1)
assert BETA_ACTIONS.count('Open on GitHub') == 1 and BETA_ACTIONS.count('>Start a thread<') == 1


def add_actions(block):
    return once(block, '<div class="cols"><div class="blk" style="gap:12px">', '<div class="cols"><div class="blk" style="gap:12px">' + BETA_ACTIONS)


OLD_TRACKER = '<div class="kv"><span>Tracker</span><b>GitHub · github.com</b></div>'
NEW_TRACKER = '<div class="kv"><span>Tracker</span><b>GitHub</b></div><div class="kv"><span>Host</span><b>github.com</b></div>'


def facts(block, repository=True):
    """Facts as built: no Repository row; Tracker and Host (when the tracker reports one) are two rows."""
    if repository:
        block = once(block, '<div class="kv"><span>Repository</span><b>orbyn-dev/orbyn-engineering</b></div>', '')
    return once(block, OLD_TRACKER, NEW_TRACKER)


# ---------------------------------------------------------------- captions
TEST_EMPTY = 'IssueDetail.test.tsx, “says nothing is linked yet, draws no header chip and offers the two actions” and “draws no Linked pull requests card when the tracker reports none”'
FACTS_NOTE = ('The State row says Planned beside Open because no state write is offered; the app also draws the description pencil and the label and assignee controls as '
              'Planned, off, in that case (IssueDetail.test.tsx, “shows the description, labels and assignees controls as Planned while the service does not offer the writes”), and '
              'this frame does not draw those three.')
GLYPH = 'The app draws a different glyph for an open, draft, merged and closed pull request; the design sprite has one pull request icon, so every row here draws it.'
SRC = ('Source: ' + APP + ' (web/src/features/issues/IssueDetail.tsx, LinkedThreadsChip.tsx, links.ts, issues.css, IssueDetail.test.tsx). ' + PIN + '.')

CAP_EMPTY = (
    'Beta. Neither a pull request nor a thread is linked, as built. The header has no chip (it is drawn only when the issue’s own read carries a thread link), and there is no '
    'Linked pull requests card (the app hides it unless the tracker reports a pull request, orbyn-engineering #1186). The Linked threads card says “No thread is linked to this '
    'issue yet.” above its two buttons, Start a thread from this issue and Link to a thread…; Open on GitHub and the primary Start a thread sit in the left column. Facts has no '
    'Repository row; Tracker and Host are two rows. ' + FACTS_NOTE + ' Tests: ' + TEST_EMPTY + '. Not observed against a real tracker. Every name, number and label in the frame is a sample. ' + SRC)

CAP_NO_THREAD = (
    'Beta. The built issue page with nothing linked: the same page as issues-detail-built (the description with its edit pencil, the comments, the comment box, the state, label and '
    'assignee writers once the service offers them) with no Linked pull requests card (hidden unless the tracker reports a pull request, orbyn-engineering #1186), no header chip '
    '(drawn only when the issue’s own read carries a thread link) and the Linked threads card saying “No thread is linked to this issue yet.” above Start a thread from this issue '
    'and Link to a thread…, which opens the picker. The page has no Activity events; the comment box is built (#1633) and sends nothing until Comment is pressed. Tests: ' + TEST_EMPTY +
    '; the rest of the page as issues-detail-built names. Not observed against a real tracker. Every name, number and label in the frame is a sample. ' + SRC)

CAP_ERROR = (
    'Beta. The issue and its pull requests arrive together, so they fail together (see Issue: can’t load). The thread links are a separate read. When only that fails, the Facts and '
    'the Linked pull requests card stay (this sample has one pull request), the header chip still says “Linked from 1 thread” because its count is the issue’s own read, and the Linked '
    'threads card says “Couldn’t read the linked threads. Nothing changed.” with a plain Retry, above its two buttons. Retry reads the links again and the card then lists the threads. '
    'When the card already lists threads and only the read after a link fails, it says “Couldn’t refresh the linked threads. The list may be out of date.” and keeps its rows; that '
    'case is not drawn. ' + FACTS_NOTE + ' Tests: IssueDetail.test.tsx, “says the thread links could not be read, offers Retry, and keeps the facts and the pull requests”, and, for the case '
    'not drawn, “keeps the listed threads visible and retries only the links read when the read after a link fails”. Not observed against a real tracker. Every name, number and '
    'label in the frame is a sample. ' + SRC)

ENG_MARK = '<!-- pass 196: the five linked sibling frames redrawn to the built page; ' + PIN + ' -->'

PRS_CHECKS = [('Return to the page people came from', 142, 'orbyn-engineering', {'closes': True, 'checks': ('pass', 'Passing')}),
              ('Keep the next parameter when signing in', 131, 'orbyn-engineering', {'word': 'Merged', 'checks': ('pass', 'Passing · 1 skipped')}),
              ('Send people back after a cookie sign-in', 151, 'orbyn-engineering', {'closes': True, 'checks': ('fail', 'Failing · e2e (macOS) +2')}),
              ('Read next from the sign-in link', 149, 'orbyn-engineering', {'checks': ('running', 'Running · 2 of 3')}),
              ('Add a regression test for next', 148, 'orbyn-engineering', {'checks': ('none', 'No checks')}),
              ('Try cookies', 150, 'orbyn-planner', {'word': 'Draft', 'checks': ('neutral', 'No checks ran')}),
              ('Old attempt', 90, 'orbyn-engineering', {'word': 'Closed'})]
PRS_ERROR = [('Return to the page people came from', 142, 'orbyn-engineering', {'closes': True})]
THREAD_ONE = [('Fix login redirect', 'Running', 'Claude Code · fix/login')]

EDITED = []


def edit(sid):
    def deco(fn):
        EDITED.append((sid, fn))
        return fn
    return deco


@edit('issue-linked-pr-checks')
def _(b):
    # The rows keep their data: every title, number and repository is checked against the old card before it is replaced.
    s, e = card_at(b, 'Linked pull requests · 7</b>')
    old = strip_tags(b[s:e])
    for t, n, r, _x in PRS_CHECKS:
        assert t in old and '#%d' % n in old, (t, n)
    b = b[:s] + pr_card(PRS_CHECKS) + b[e:]
    b = replace_card(b, 'Linked threads</b>', thread_card(THREAD_ONE))
    b = set_header(b, 1)
    b = facts(b, repository=False)
    b = once(b, 'This frame draws the number in the second line, as the app does;',
             'This frame draws the page as the app does: the number first in the second line, the state of a merged, closed or draft pull request as a quiet word (no pill), no row dividers '
             'or dots, titles that wrap, the header chip “Linked from 1 thread”, the Linked threads card in three-line rows above Start a thread from this issue and Link to a thread…, and Tracker '
             'and Host as two Facts rows (IssueDetail.test.tsx, “lists the linked threads, counts them in the header and offers to start or link another”);')
    return once(b, 'Source: app origin/main e64426a59 (web/src/features/issues/IssueDetail.tsx, model.ts, issues.css).',
                'Source: app origin/main e64426a59 (web/src/features/issues/IssueDetail.tsx, model.ts, issues.css); page re-read at ' + APP + '. ' + PIN + '.')


@edit('issues-detail-built')
def _(b):
    b = replace_card(b, 'Linked threads</b>', thread_card(THREAD_ONE))
    b = set_header(b, 1)
    b = once(b, 'Linked threads lists them and offers Start a thread from this issue.',
             'The header carries only the chip “Linked from 1 thread” (drawn when the issue’s own read carries a thread link); Linked threads lists them, three lines a row, and offers '
             'Start a thread from this issue and Link to a thread….')
    return once(b, 'is withdrawn.</p>', 'is withdrawn. Pass 196 (app origin/main 7ee25e61f): the header chip and the Linked threads card redrawn to the built page.</p>')


@edit('t3gap-issue-detail-no-thread')
def _(b):
    built = sec(eng, 'issues-detail-built').group(0)
    bs = built.index('<div class="cols">')
    cols = built[bs:balanced_div(built, bs)]
    cols = replace_card(cols, 'Linked threads</b>', thread_card(empty=True))
    s = b.index('<div class="ph bar">')
    cs = b.index('<div class="cols">')
    ce = balanced_div(b, cs)
    b = b[:s] + header(0) + cols + b[ce:]
    return set_caption(b, CAP_NO_THREAD)


@edit('t3gap-issue-linked-empty')
def _(b):
    b = set_header(b, 0)
    b = add_actions(b)
    b = facts(b)
    b = replace_card(b, 'Linked threads</b>', thread_card(empty=True))
    return set_caption(b, CAP_EMPTY)


@edit('t3gap-issue-linked-error')
def _(b):
    b = set_header(b, 1)
    b = add_actions(b)
    b = facts(b)
    s, e = card_at(b, 'opened 2 weeks ago</span>')  # the description card; the pull requests follow it
    b = b[:e] + pr_card(PRS_ERROR) + b[e:]
    b = replace_card(b, 'Linked threads</b>', thread_card(alert=True))
    return set_caption(b, CAP_ERROR)


@edit('t3gap-issue-linked-items')
def _(b):
    return once(b, OLD_TRACKER, NEW_TRACKER)


@edit('t3gap-issue-linked-many')
def _(b):
    return once(b, OLD_TRACKER, NEW_TRACKER)




# The Linked threads card in every other frame that draws it (the write frames, the four other trackers, closed-date): both buttons, three-line rows,
# the built empty text. Only the card changes; each frame keeps its own caption and status. t3gap-issue-detail-phone (a separate phone page) is left.
CARD_ONLY = {'issue-write-comment': 'one', 'issue-write-comment-refused': 'one', 'issue-write-comment-planned': 'one', 'issue-write-description': 'one',
             'issue-write-description-refused': 'one', 'issue-write-labels': 'one', 'issue-write-assignees': 'one', 'issue-write-not-offered': 'one',
             'issue-write-tracker-not-supported': 'one', 'issue-write-title': 'one', 'issue-write-reactions': 'one',
             'issues-gitlab-detail': 'empty', 'issues-azure-detail': 'empty', 'issues-forgejo-detail': 'empty', 'issues-linear-detail': 'empty',
             't3gap-issue-closed-date-not-planned': 'empty'}


def card_only(kind):
    def fn(b):
        s, e = card_at(b, 'Linked threads</b>')
        old = b[s:e]
        assert ('Fix login redirect' in old) == (kind == 'one') and ('No thread is linked' in old) == (kind == 'empty'), kind
        new = thread_card(THREAD_ONE) if kind == 'one' else thread_card(empty=True)
        return b[:s] + new + b[e:]
    return fn


for _sid, _kind in CARD_ONLY.items():
    EDITED.append((_sid, card_only(_kind)))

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
first = sec(out, 'issues-detail-built')
out = out[:first.start()] + ENG_MARK + '\n' + out[first.start():]

check_balance(out)
b0, b1 = sections(eng), sections(out)
assert list(b0) == list(b1), 'section ids or order changed'
changed = sorted(i for i in b1 if b1[i] != b0[i])
assert changed == sorted(sid for sid, _ in EDITED), (changed,)
assert len(changed) == 7 + len(CARD_ONLY), len(changed)
assert outside(eng) == outside(out, (ENG_MARK,)), 'bytes outside the changed sections changed'
toc0 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', eng, re.S).group(0)
toc1 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', out, re.S).group(0)
assert toc0 == toc1, 'the TOC changed'
FIVE = ('issue-linked-pr-checks', 'issues-detail-built', 't3gap-issue-detail-no-thread', 't3gap-issue-linked-empty', 't3gap-issue-linked-error')
for sid in FIVE:
    s = b1[sid]
    assert s.count('>Linked threads</b>') == 1, sid
    assert 'Start a thread from this issue</span>' in s and 'Link to a thread…</span>' in s, sid
    assert '#i-chat' not in s and 'Refresh issue' not in s and 'aria-label="Link to thread"' not in s and 'Linked from 0 threads' not in s, sid
    assert '<span>Repository</span>' not in s, sid
    assert 'Beta</span>' in s, sid
    assert s.count('<span class="ghost" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-share"/></svg> Open on GitHub</span>') == 1, sid
assert 'class="pillx" style="height:18px' not in b1['issue-linked-pr-checks'] and 'border-top:1px solid var(--line)' not in b1['issue-linked-pr-checks']
assert b1['issue-linked-pr-checks'].count('<span>#') == 7 and b1['issue-linked-pr-checks'].count('data-tone=') == 6
assert 'Activity' not in re.sub(r'<p>.*?</p>', '', b1['t3gap-issue-detail-no-thread'], flags=re.S)
assert b1['t3gap-issue-linked-error'].count('<span>#') == 1 and 'Retry</span>' in b1['t3gap-issue-linked-error'] and '#i-x' not in b1['t3gap-issue-linked-error']
assert b1['t3gap-issue-linked-empty'].count('No thread is linked to this issue yet.') == 2 and 'aria-label="Linked threads"' in b1['t3gap-issue-linked-error']
for sid in ('t3gap-issue-linked-items', 't3gap-issue-linked-many'):
    assert 'GitHub · github.com' not in b1[sid]
for sid in CARD_ONLY:
    assert b1[sid].count('Start a thread from this issue</span>') == 1 and b1[sid].count('Link to a thread…</span>') == 1, sid

open(OUT or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer-designs -> %s (%d bytes) | changed: %s' % (OUT or P_ENG, len(out), ', '.join(changed)))
