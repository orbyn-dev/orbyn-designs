#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 305: the Issues list frames drawn as the built flat list (Lead ruling: no sections per tracker, no comment-count column).

Edits ONLY artifacts/engineer-designs.html (page 1):
- 11 t3gap Issues frames: the stage is transformed deterministically from the 7-column target grid to the built 5-column grid
  (Title and tracker | Labels | State | Assignees | Updated): the leading icon cell moves into the State cell (glyph + word, plus the tracker's own
  state name for Linear and Azure DevOps rows, as the built rows draw it), the key moves to the second line (key · tracker · opened by author,
  plus closed N days ago on a closed row), the comment-count column and the per-tracker section headers go, and the rows of all sections merge
  into one list, newest update first, under one header row. A tracker that failed becomes a strip above the rows; one Load more follows the last
  row. The empty and no-match frames draw the built block (No open issues / No issue matches) instead of one line per tracker.
- Captions: Beta with a named jsdom test where one covers the state, otherwise Planned with the reason; h2 label and TOC link follow.
- t3gap-issues-phone and t3gap-issues-paging-phone (Beta): the comment-count element leaves the rows.
--out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 305 (app origin/main e5f0fb883).'
IP = 'IssuesPage.test.tsx'
TR = 'TrackerRows.test.tsx'

LEAD = 'Planned in part (the app draws the target shape; sections per tracker, the comment count and the other trackers are Planned).'
APPCHECK = (' App check (app f8ca450e4): the app draws one flat list with the tracker in the row’s second line, no section per tracker and no comment-count '
            'column; both are kept here as the target and marked Planned. See issues-list-built.')
RULING = 'Sections per tracker and the comment count are not for the beta (Lead ruling, pass 305).'
APPCHECK_NEW = ' ' + RULING + ' See issues-list-built.'
PHONE_CHECK = ' App check (app f8ca450e4, re-read at b253ab1e7: unchanged): the service carries the comment count but the page draws none in a row; the count here is Planned.'
PAGING_PHONE_CHECK = ' App check (app f8ca450e4): the service carries the comment count but the page draws none in a row; the count here is Planned.'


def ev(*pairs):
    return 'Beta (jsdom-tested; ' + '; '.join('app pull request %s, %s: ‘%s’' % p for p in pairs) + ').'


T_LIST = ('#910', IP, 'lists the open issues of every connected tracker, with the tabs counted before any filter')
T_LINEAR = ('#2298', TR, "draws Linear rows on a phone: the state word, Linear's own state name and the label")
T_MORE = ('#947', IP, 'shows a Load more row only while the answer has next_cursors, and appends the next page with the same filters')
T_BUSY = ('#947', IP, 'one click is one request while a page is loading, and the row says it is busy')
T_NONE = ('#947', IP, 'has no Load more row when the answer has no next_cursors')
T_END = ('#965', IP, 'draws no Previous page, no page number and no second Load more')
T_LINE = ('#965', IP, 'keeps a line in place that says what failed, the rows and the one Load more row, and pressing it again is the retry')
T_STRIP = ('#2300', IP, 'a page the service answers with the tracker in failed keeps the rows, says why, and Load more is the retry with the same cursor')
T_CHIPS = ('#910', IP, 'turns the search box and the label word into removable chips with a count and Clear filters')
T_EMPTY = ('#910', IP, 'says which tracker is empty and where to make an issue, with no create button')
T_NOMATCH = ('#910', IP, 'says nothing matches and keeps the one way out')

# id -> (flip to Beta, lead sentence, [(old, new) caption edits besides LEAD and APPCHECK])
F = {
    't3gap-issues-list': (True, ev(T_LIST, T_LINEAR), [
        ('One page for the issues of every connected tracker, merged into one list: a section per tracker (its name, host and project count) and, inside it, the rows newest first. '
         'A row has the state as a shape (an open ring) and a word, the key and title, the author, labels, assignees, the comment count and the last update.',
         'One page for the issues of every connected tracker, merged into one flat list, newest update first. A row has the title, with the key, the tracker and the author on its '
         'second line, the labels, the state as a shape and a word (Open, and for Linear its own state name after it), the assignees and the last update.')]),
    't3gap-issues-list-all': (False,
        'Planned (not covered by one test: no test merges GitHub, Azure DevOps, Forgejo and Linear rows with a GitLab token that was turned down in one list; '
        'each tracker’s rows are tested alone in ' + TR + ', app pull request #2298).', [
        ('Every connected tracker has its own section in the one list, and a section that cannot be read says why in its place (here GitLab: the saved token was rejected) while the others still load.',
         'Every connected tracker’s issues are in the one flat list, newest update first, and a tracker that cannot be read says why in a strip above the rows (here GitLab: the saved token '
         'was rejected) while the others still load.'),
        ('plain Closed with a tick (Linear ORB-70, Forgejo #18). A section that has more shows Load more.',
         'plain Closed with a tick (Linear ORB-70, Forgejo #18); a closed row adds when it was closed to its second line. When any tracker has more, one Load more follows the last row.')]),
    't3gap-issues-paging-more': (True, ev(T_MORE), [
        ('The frame stays Planned in part for the sections and the comment count.Pass 302', 'Pass 302')]),
    't3gap-issues-paging-loading': (True, ev(T_BUSY), []),
    't3gap-issues-paging-last': (True, ev(T_NONE, T_END), []),
    't3gap-issues-paging-error': (True, ev(T_LINE, T_STRIP), []),
    't3gap-issues-list-tracker-menu': (False,
        'Planned (the menu is not as the app draws it: the app’s picker says “3 connected” and lists each tracker with its scope and Connected, or a Connect button, '
        'where this frame draws five trackers with host, project count and Unavailable; ' + IP + ', app pull request #910: ‘scopes the list to one tracker from the picker and says which are not connected’; '
        'the list behind the menu is the built flat list).', []),
    't3gap-issues-list-filters': (False,
        'Planned (the panel is not as the app draws it: the app’s Filters panel has State, Labels and Assignee as groups with Clear and Apply, and nothing is applied until Apply, '
        'where this frame draws checkboxes that apply at once with Clear filters; ' + IP + ', app pull request #910: ‘filters by label and assignee from the panel, and offers only state, labels and assignee’; '
        'the list behind the panel is the built flat list).', [
        ('Each choice applies at once, and Clear filters goes back to Open, every label, anyone.',
         'Each choice applies at once, and Clear filters goes back to Open, every label, anyone (the target; the app applies on Apply).')]),
    't3gap-issues-list-filtered': (True, ev(T_CHIPS), []),
    't3gap-issues-empty': (True, ev(T_EMPTY), [
        ('Connected trackers with nothing to list: each section says so in one line.',
         'Connected trackers with nothing to list: one block says so (No open issues) and where issues are made.')]),
    't3gap-issues-no-match': (True, ev(T_NOMATCH), [
        ('A search that matches nothing says so under each tracker, and Clear filters stays one click away.',
         'A search that matches nothing says so in one block (No issue matches, with the words that found nothing), and Clear filters stays one click away.')]),
}
LIST_FRAMES = [i for i in F]
PHONES = {
    't3gap-issues-phone': [
        ('then the state, one label, the comment count and the time.', 'then the state, one label and the time.'),
        (PHONE_CHECK, ' ' + RULING)],
    't3gap-issues-paging-phone': [(PAGING_PHONE_CHECK, ' ' + RULING)],
}
CHAT_RE = re.compile(r'<span class="t3" style="display:inline-flex;align-items:center;gap:3px;font-size:12px" role="img" aria-label="\d+ comments">'
                     r'<svg class="ic sm" aria-hidden="true" style="width:12px;height:12px"><use href="#i-chat"/></svg>\d+</span>')

G5 = 'grid-template-columns:minmax(0,1fr) 150px 190px 72px 48px'
HEADER = ('<div class="tr h" style="%s"><span>Title and tracker</span><span>Labels</span><span>State</span><span>Assignees</span><span>Updated</span></div>' % G5)
G7 = 'grid-template-columns:22px minmax(0,1fr) 128px 140px 56px 76px 40px'
KEY_RE = re.compile(r'<span class="t3" style="font-weight:400;margin-right:6px;font-variant-numeric:tabular-nums">([^<]+)</span>')
SEC2_RE = re.compile(r'(<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">)([^<]*)(</span>)')
NAME_RE = re.compile(r'<b style="font-weight:500;color:var\(--t1\)">([^<]+)</b>')
SEC_OPEN = '<div style="display:flex;align-items:center;gap:8px;padding:16px 4px 6px;font-size:12px;color:var(--t2)">'
STATE_NAME = {'ORB-87': 'In Progress', 'ORB-91': 'Todo', 'ORB-70': 'Done', '#220': 'Active'}  # the tracker's own state name, as issues-linear-list / issues-azure-list draw it
OPEN_CELL = ('<span><span style="display:inline-flex;align-items:center;gap:6px;white-space:nowrap"><svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg> Open%s</span></span>')
CLOSED_CELL = ('<span><span style="display:inline-flex;align-items:center;gap:6px;color:var(--t2);white-space:nowrap"><svg class="ic sm" aria-hidden="true" style="color:var(--t3)"><use href="#i-ok"/></svg> Closed%s</span></span>')
NP_CELL = ('<span><span style="display:inline-flex;align-items:center;gap:6px;color:var(--t2);white-space:nowrap"><svg class="ic sm" aria-hidden="true" style="color:var(--t3)" viewBox="0 0 24 24">'
           '<circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg> Closed as not planned</span></span>')
STRIP = ('<div class="banner" style="display:flex;justify-content:space-between;margin:10px 0 4px;border-radius:10px" role="alert">'
         '<svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-alert"/></svg><div style="flex:1;min-width:0">'
         '<b style="font-weight:500">%s can’t be reached:</b> %s</div><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></div>')
BLOCK_OPEN = '<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px">'
BLOCK_EMPTY = (BLOCK_OPEN + '<span style="color:var(--t3)"><svg class="ic" aria-hidden="true"><use href="#i-rec"/></svg></span>'
               '<b style="font-weight:500;font-size:15px;color:var(--t1)">No open issues</b><span class="t3" style="max-width:460px">'
               'Open issues from your trackers show up here. Issues are created in the tracker itself.</span></div>')
BLOCK_NOMATCH = (BLOCK_OPEN + '<span style="color:var(--t3)"><svg class="ic" aria-hidden="true"><use href="#i-search"/></svg></span>'
                 '<b style="font-weight:500;font-size:15px;color:var(--t1)">No issue matches</b><span class="t3" style="max-width:460px">'
                 'Nothing in open issues matches “keyboard” with the label perf.</span><div style="display:flex;gap:6px;margin-top:6px">'
                 '<span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Clear filters</span></div></div>')
# toolbar facts the build draws and the frame drew differently (counts before any filter, the box keeps the words, the count line)
TOOLBAR = {
    't3gap-issues-list-filtered': [('<span class="pill on">Open · 1</span><span class="pill">Closed · 0</span>', '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span>'),
                                   ('<span class="t3" style="font-size:12px">1 issue</span>', '<span class="t3" style="font-size:12px">1 of 6 open issues</span>')],
    't3gap-issues-no-match': [('<span class="pill on">Open · 0</span><span class="pill">Closed · 0</span>', '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span>'),
                              ('<span class="v">keyboard label:perf</span>', '<span class="v">keyboard</span>'),
                              ('<span class="t3" style="font-size:12px">0 issues</span>', '<span class="t3" style="font-size:12px">0 of 6 open issues</span>')],
}
EMPTY_P = ('No issues yet.', 'Nothing matches that.', 'No issues under these filters.')


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PC = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Bal(HTMLParser):
    V = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.bad = [], []

    def handle_starttag(self, t, a):
        if t not in self.V: self.st.append(t)

    def handle_endtag(self, t):
        if t in self.V: return
        if self.st and self.st[-1] == t: self.st.pop()
        else: self.bad.append(t)


def bad(text):
    b = Bal(); b.feed(text)
    return len(b.bad) + len(b.st)


def dups(text):
    ids = re.findall(r'\sid="([^"]+)"', text)
    return {i for i in ids if ids.count(i) > 1}


def fail(msg):
    print('Pass 305: ' + msg); sys.exit(1)


def once(sec, old, new, i):
    if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
    return sec.replace(old, new)


def close_of(h, pos, tag):
    depth = 0
    for m in re.finditer(r'<%s\b|</%s>' % (tag, tag), h[pos:]):
        depth += 1 if m.group(0)[1] != '/' else -1
        if depth == 0: return pos + m.end()
    fail('unbalanced <%s>' % tag)


def kids(h, i):
    out, pos = [], 0
    while pos < len(h):
        m = re.compile(r'<(div|p)\b').match(h, pos)
        if not m: fail('%s: unexpected content at %r' % (i, h[pos:pos + 60]))
        end = h.index('</p>', pos) + 4 if m.group(1) == 'p' else close_of(h, pos, 'div')
        out.append(h[pos:end]); pos = end
    return out


def cells(row, i):
    inner = row[row.index('>') + 1:-len('</div>')]
    out, pos = [], 0
    while pos < len(inner):
        if not inner.startswith('<span', pos): fail('%s: row cell expected at %r' % (i, inner[pos:pos + 60]))
        end = close_of(inner, pos, 'span'); out.append(inner[pos:end]); pos = end
    return out


def age(txt):
    m = re.fullmatch(r'(\d+)([mhdw])', txt)
    if not m: fail('age %r' % txt)
    return int(m.group(1)) * {'m': 1, 'h': 60, 'd': 1440, 'w': 10080}[m.group(2)]


def closed_ago(txt):
    m = re.fullmatch(r'(\d+)([dw])', txt)
    if not m: fail('closed age %r' % txt)
    n = int(m.group(1)) * (7 if m.group(2) == 'w' else 1)
    return '%d day%s ago' % (n, '' if n == 1 else 's')


def new_row(row, tracker, i):
    c = cells(row, i)
    if len(c) != 7: fail('%s: row has %d cells' % (i, len(c)))
    word = re.search(r'aria-label="(Open|Closed|Closed as not planned)"', c[0])
    if not word or '#i-chat' in c[0] or (c[5] != '<span></span>' and '#i-chat' not in c[5]): fail('%s: unexpected icon or comment cell' % i)
    km = KEY_RE.search(c[1])
    if not km: fail('%s: key not found' % i)
    key = km.group(1)
    upd = re.search(r'<span class="t3">([^<]+)</span>', c[6]).group(1)
    sm = SEC2_RE.search(c[1])
    if not sm or not sm.group(2).startswith('opened by '): fail('%s: second line of %s' % (i, key))
    line = '%s · %s · %s' % (key, tracker, sm.group(2))
    nm = ''
    if tracker in ('Linear', 'Azure DevOps'):
        if key not in STATE_NAME: fail('%s: no tracker state name for %s' % (i, key))
        nm = ' <span class="t3">· %s</span>' % STATE_NAME[key]
    if word.group(1) == 'Open': state = OPEN_CELL % nm
    elif word.group(1) == 'Closed':
        state = CLOSED_CELL % nm
        line += ' · closed ' + closed_ago(upd)
    else:
        state = NP_CELL
        line += ' · closed ' + closed_ago(upd)
    title = KEY_RE.sub('', c[1], count=1)
    title = SEC2_RE.sub(lambda m: m.group(1) + line + m.group(3), title, count=1)
    return age(upd), '<div class="tr" style="%s">%s%s%s%s%s</div>' % (G5, title, c[2], state, c[4], c[6])


def flatten(sec, i):
    if sec.count('<div class="pad" style="padding-top:0">') != 1: fail(i + ': pad expected once')
    ps = sec.index('<div class="pad" style="padding-top:0">')
    pe = close_of(sec, ps, 'div')
    inner = sec[ps + len('<div class="pad" style="padding-top:0">'):pe - len('</div>')]
    rows, strips, tail, empties, cur = [], [], [], [], None
    for k in kids(inner, i):
        if k.startswith('<div class="tbl">'):
            body = k[len('<div class="tbl">'):-len('</div>')]
            for r in kids(body, i):
                if 'class="tr h"' in r:
                    if r != re.search(r'<div class="tr h".*?</div>', r, re.S).group(0) or G7 not in r: fail(i + ': header row')
                    continue
                if cur is None: fail(i + ': row before a section header')
                rows.append(new_row(r, cur, i))
        elif k.startswith(SEC_OPEN):
            if 'Section per tracker' not in k: fail(i + ': section header')
            cur = NAME_RE.search(k).group(1)
        elif k.startswith('<p class="t3"'):
            text = re.sub(r'<[^>]+>', '', k)
            if text.startswith('GitLab didn’t accept the saved token.'):
                strips.append(STRIP % ('GitLab', 'GitLab didn’t accept the saved token.'))
            elif text in EMPTY_P: empties.append((cur, text))
            else: fail('%s: unexpected paragraph %r' % (i, text))
        else:
            tail.append(k)
    if rows:
        rows = [r for _, r in sorted(enumerate(rows), key=lambda t: (t[1][0], t[0]))]
        body = ''.join(strips) + '<div class="tbl">' + HEADER + ''.join(r for _, r in rows) + '</div>' + ''.join(tail)
        return sec[:ps] + '<div class="pad" style="padding-top:0">' + body + '</div>' + sec[pe:], len(rows)
    if i == 't3gap-issues-empty': block = BLOCK_EMPTY
    elif i == 't3gap-issues-no-match': block = BLOCK_NOMATCH
    else: fail(i + ': no rows')
    if strips or tail or len(empties) != 2: fail(i + ': unexpected empty-frame content')
    return sec[:ps] + block + sec[pe:], 0


def check(sec, i, rows):
    n = {'chat': sec.count('#i-chat'), 'g7': sec.count('22px minmax(0,1fr) 128px'), 'sec': sec.count('Section per tracker'),
         'cmt': sec.count('Comment count, Planned'), 'tbl': sec.count('class="tbl"'), 'rows': sec.count('<div class="tr" '), 'planned': len(re.findall(r'Planned</span>', sec))}
    want_tbl = 1 if rows else 0
    if n['chat'] or n['g7'] or n['sec'] or n['cmt'] or n['tbl'] != want_tbl or n['rows'] != rows: fail('%s: check failed %r' % (i, n))
    return n


def main():
    page = rd(P1)
    ids = list(F) + list(PHONES)
    spans = {}
    for i in ids:
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all(PIN in spans[i].group(0) for i in ids):
        print('Pass 305: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    out, report = page, []
    for i in sorted(ids, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        cm = re.search(r'</h2>\s*<p>', sec)
        if not cm: fail(i + ': caption paragraph')
        pe = sec.find('</p>', cm.end())
        cap = sec[cm.end():pe]
        if i in F:
            flip, lead, edits = F[i]
            if not cap.startswith(LEAD): fail(i + ': caption does not start with the Planned in part sentence')
            cap = lead + cap[len(LEAD):]
            for a, b in edits:
                if cap.count(a) != 1: fail('%s: %r expected once in the caption, found %d' % (i, a[:70], cap.count(a)))
                cap = cap.replace(a, b)
            if cap.count(APPCHECK) != 1: fail(i + ': App check sentence expected once')
            cap = cap.replace(APPCHECK, APPCHECK_NEW)
            sec = sec[:cm.end()] + cap + ' ' + PIN + sec[pe:]
            for a, b in TOOLBAR.get(i, []): sec = once(sec, a, b, i)
            sec, rows = flatten(sec, i)
            n = check(sec, i, rows)
            if flip:
                sec = once(sec, '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>', i)
            report.append((i, 'Beta' if flip else 'Planned', n))
        else:
            for a, b in PHONES[i]:
                if cap.count(a) != 1: fail('%s: %r expected once in the caption, found %d' % (i, a[:70], cap.count(a)))
                cap = cap.replace(a, b)
            sec = sec[:cm.end()] + cap + ' ' + PIN + sec[pe:]
            want = len(CHAT_RE.findall(sec))
            if want != sec.count('#i-chat'): fail(i + ': a chat icon outside the comment element')
            sec = CHAT_RE.sub('', sec)
            if sec.count('#i-chat') or sec.count('comments"'): fail(i + ': comment count left')
            report.append((i, 'Beta (kept)', {'removed': want}))
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    for i in F:
        if F[i][0]:
            out, k = re.subn(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', out)
            if k != 1: fail('%s: TOC link with (Planned) expected once, found %d' % (i, k))
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for r in sorted(report): print('  %-34s %-12s %s' % r)
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
