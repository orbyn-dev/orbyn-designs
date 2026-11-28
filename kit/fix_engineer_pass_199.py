#!/usr/bin/env python3
"""Engineer, pass 199: t3gap-issue-detail-phone redrawn to the built page, as passes 193 and 196 did for the desktop siblings.

Read against the app (origin/main d912c99c5, 29 Nov 2026), via git fetch and git show only:
  web/src/features/issues/IssueDetail.tsx (IssueDetail, LinkedThreads, Facts, Body, the page actions, the PageBar chip), LinkedThreadsChip.tsx,
  issues.css (.iss-detail, .iss-cols and its max-width 760px rule, .iss-card, .iss-threads, .iss-thread-acts), PageBar.tsx, NarrowBack (states.tsx),
  thread.css (.topbar, .crumbs, .page-sub), IssueDetail.test.tsx, web/e2e/real/issues-page.spec.ts, thread-issue-links.spec.ts.
The frame (artifacts/engineer-designs.html, section t3gap-issue-detail-phone) is rebuilt as the phone page:
  - the page bar: back arrow (NarrowBack, "Back to Issues"), title, "#412 · GitHub · scope" and the state; the chip "Linked from N threads" only when the issue's own read carries a link;
  - one column: Open on GitHub and Start a thread, the description (with its edit pencil), then Facts, then Linked threads (the .iss-cols rule makes the aside follow the left column);
  - Facts: no Repository row; Tracker and Host are two rows; State, Author, Assignees, Labels, Opened, Updated as built;
  - Linked threads: three-line rows, the built empty text, and both buttons (Start a thread from this issue, Link to a thread...).
No failure is drawn, so there is no Retry to redraw; no pull request is linked, so there is no pull request row to redraw.
Honest status: Planned. IssueDetail.tsx draws the same cards on every width and the Facts and Linked threads cases are named web tests, but no web test opens the issue
page at phone width (issues-page.spec.ts lists phone width as not covered; the one phone-width check in thread-issue-links.spec.ts opens the thread page's Issues chip).

Idempotent: does nothing once the pin "Pass 199 (app origin/main d912c99c5)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed section are asserted identical (the TOC is untouched); ids and their order are asserted stable."""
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
PIN = 'Pass 199 (app origin/main d912c99c5)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main d912c99c5'
SID = 't3gap-issue-detail-phone'


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


# ---------------------------------------------------------------- pieces
SM = 'font-size:12px'
SVG_PLUS = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
SVG_LINK = '<svg class="ic sm" aria-hidden="true"><use href="#i-link"/></svg>'
SVG_REC = '<svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg>'

ACTS = ('<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:4px"><span class="ghost sm" role="button">' + SVG_PLUS +
        'Start a thread from this issue</span><span class="ghost sm" role="button">Link to a thread…</span></div>')
EMPTY_TXT = '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span>'


def thread_row(title, age, sub):
    return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;%s"><b style="font-weight:500;color:var(--t1)">%s</b>'
            '<span class="t3">%s</span><span class="t3">%s</span></div>' % (SM, title, age, sub))


def thread_card(rows=()):
    body = EMPTY_TXT if not rows else '<div style="display:flex;flex-direction:column;gap:6px">' + ''.join(thread_row(*r) for r in rows) + '</div>'
    return ('<div class="card" style="gap:8px" role="group" aria-label="Linked threads"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
            + body + ACTS + '</div>')


def chip(n):
    return ('<span class="ghost sm" role="button" aria-label="Linked threads" aria-haspopup="dialog" style="flex:none">' + SVG_LINK +
            ('Linked from 1 thread' if n == 1 else 'Linked from %d threads' % n) + '</span>')


def bar(n):
    """PageBar on a phone: NarrowBack, the crumbs (title, then the sub line with the state; each ellipsizes) and the chip when the issue's own read carries a thread link."""
    return ('<div style="display:flex;align-items:center;gap:8px;padding:0 12px 8px 8px">'
            '<span class="icb" role="link" tabindex="0" aria-label="Back to Issues" title="Back to Issues"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
            '<div style="flex:1 1 160px;min-width:0;display:flex;flex-direction:column">'
            '<span role="heading" aria-level="1" style="font-size:19px;font-weight:500;letter-spacing:-.02em;line-height:1.25;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Login sends people back to /home</span>'
            '<span class="t3" style="display:flex;align-items:center;gap:12px;font-size:12px;overflow:hidden;white-space:nowrap">'
            '<span style="min-width:0;max-width:24ch;overflow:hidden;text-overflow:ellipsis">#412 · GitHub · orbyn-dev/orbyn-engineering</span>'
            '<span style="display:inline-flex;align-items:center;gap:6px;flex:none">' + SVG_REC + 'Open</span></span></div>'
            + (chip(n) if n else '') + '</div>')


# Open on GitHub and the primary Start a thread, as issues-detail-built draws them.
BUILT = sec(eng, 'issues-detail-built').group(0)
ACTIONS = re.search(r'(<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">.*?Start a thread</span></div>)', BUILT, re.S).group(1)
assert ACTIONS.count('Open on GitHub') == 1 and ACTIONS.count('>Start a thread<') == 1

DESC = ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--c1)">RC</span><b style="font-weight:500">riley</b>'
        '<span class="t3" style="font-size:12px">opened 2 days ago</span><span style="margin-left:auto"><span class="icb" role="button" aria-label="Edit description" title="Edit description">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg></span></span></div>'
        '<span class="t2">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page.</span></div>')

FACTS = ('<div class="card" style="gap:2px" role="group" aria-label="Facts">'
         '<div class="kv"><span>State</span><b><span style="display:inline-flex;align-items:center"><span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: Open">' + SVG_REC +
         '&nbsp;Open<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span></span></b></div>'
         '<div class="kv"><span>Tracker</span><b>GitHub</b></div><div class="kv"><span>Host</span><b>github.com</b></div><div class="kv"><span>Author</span><b>riley</b></div>'
         '<div class="kv"><span>Assignees</span><b style="display:flex;gap:6px;align-items:center"><span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
         '<span class="icb" role="button" aria-label="Change assignees" style="width:20px;height:20px"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></b></div>'
         '<div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center"><span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%;background:var(--c4);flex:none"></i>bug</span>'
         '<span class="icb" role="button" aria-label="Change labels" style="width:20px;height:20px"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></b></div>'
         '<div class="kv"><span>Opened</span><b>2 days ago</b></div><div class="kv"><span>Updated</span><b>4 min ago</b></div></div>')


def phone(n, rows):
    return ('<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div>' + bar(n) +
            '<div class="list" style="gap:12px;padding-top:6px">' + ACTIONS + DESC + FACTS + thread_card(rows) + '</div></div>')


ROWS = [('Fix login redirect', 'Running', 'Claude Code · fix/login'), ('Try cookie-based redirect', '1d', 'Codex · fix/login-cookie')]

SRC = ('Source: ' + APP + ' (web/src/features/issues/IssueDetail.tsx, LinkedThreadsChip.tsx, issues.css, IssueDetail.test.tsx; web/src/product/ui/PageBar.tsx; web/e2e/real/issues-page.spec.ts, '
       'thread-issue-links.spec.ts). ' + PIN + '.')
CAP = (
    'Planned. The issue page on a phone, one column: the bar (the back arrow, the title, “#412 · GitHub · scope” and the state; the chip “Linked from N threads” beside them, drawn only when the '
    'issue’s own read carries a thread link), Open on GitHub and Start a thread, the description with its edit pencil, Facts, then Linked threads. The first phone has nothing linked: no chip, and the '
    'card says “No thread is linked to this issue yet.” above Start a thread from this issue and Link to a thread…. The second phone is the same page with two threads linked: the chip says '
    '“Linked from 2 threads” and the card lists them, three lines a row, above the same two buttons. Facts has no Repository row; Tracker and Host are two rows (Host only when the tracker reports one), '
    'and the State, assignee and label controls are drawn as when the service offers the writes (IssueDetail.test.tsx, “shows the description, labels and assignees controls as Planned while the service does '
    'not offer the writes”, covers the other case). The cards are built and named by IssueDetail.test.tsx: “lists the linked threads, counts them in the header and offers to start or link another”, '
    '“says nothing is linked yet, draws no header chip and offers the two actions”, “shows the host the tracker reports in the Facts, as text”. This frame stays Planned because the single column '
    'and the phone bar are not checked by any web test on the issue page: the column is a CSS rule (issues.css, the max-width 760px @media: .iss-cols becomes one column and the page padding 16 px), the '
    'bar’s back arrow and the missing inline “Back to Issues” link come from the phone layout (under 600 px), and issues-page.spec.ts lists phone width as not covered; the one phone-width check '
    'in thread-issue-links.spec.ts opens the thread page’s Issues chip. Not drawn: the comments and the comment box (the app draws them between the description and Facts), the Linked pull requests card '
    '(only when the tracker reports one; the card is drawn as t3gap-issue-linked-phone shows it), and the chip’s bottom sheet. The app lays the title and the sub line in one row that ellipsizes both and wraps '
    'the chip under them only if it must; this frame stacks them on two lines and was not measured against a 390 px window. Not observed against a real tracker. Every name, number and label in the frame is a sample. ' + SRC)

NEW = ('<section id="%s"><h2>Phone: Issue detail<span class="sbb-label">Planned</span></h2><p>' % SID + CAP +
       '</p><div class="stage"><div class="phonepair">' + phone(0, ()) + phone(2, ROWS) + '</div></div></section>')
MARK = '<!-- pass 199: t3gap-issue-detail-phone redrawn to the built page; ' + PIN + ' -->'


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


old = sec(eng, SID)
# the old frame's data survives: title, number, thread titles
for s in ('Login sends people back to /home', '#412', 'Fix login redirect', 'Try cookie-based redirect', 'Claude Code', 'Codex'):
    assert s in old.group(0), s
out = eng[:old.start()] + MARK + '\n' + NEW + eng[old.end():]

check_balance(out)
b0, b1 = sections(eng), sections(out)
assert list(b0) == list(b1), 'section ids or order changed'
changed = [i for i in b1 if b1[i] != b0[i]]
assert changed == [SID], changed
assert outside(eng) == outside(out, (MARK,)), 'bytes outside the changed section changed'
assert re.search(r'<nav class="toc"[^>]*>.*?</nav>', eng, re.S).group(0) == re.search(r'<nav class="toc"[^>]*>.*?</nav>', out, re.S).group(0), 'the TOC changed'
s = b1[SID]
assert s.count('>Linked threads</b>') == 2 and s.count('Start a thread from this issue</span>') == 2 and s.count('Link to a thread…</span>') == 2
assert s.count('Linked from 2 threads</span>') == 1 and 'Linked from 0' not in s
assert s.count('aria-haspopup="dialog"') == 1 and s.count('<span>Host</span>') == 2 and s.count('<span>Tracker</span>') == 2 and '<span>Repository</span>' not in s
assert s.count('No thread is linked to this issue yet.') == 2  # the caption and the first phone
assert 'Retry' not in s.split('</p>', 1)[1] and 'border-top:1px solid var(--line)' not in s
assert 'Planned</span>' in s and 'Beta</span>' not in s

open(OUT or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer-designs -> %s (%d bytes) | changed: %s' % (OUT or P_ENG, len(out), ', '.join(changed)))
