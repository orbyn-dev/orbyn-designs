#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 398: issues-linear-detail caption: the close/reopen activity is built on the Linear reader (app #2525). Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 398 (app origin/main 9226dc944).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
P3 = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 398: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'issues-linear-detail'
OLD = 'No activity events: the app draws none.'
NEW = ('Activity: built on the service (app #2525, merge 9226dc944). Linear now reads the close and reopen events like the other trackers: only a move across the closed line is shown, oldest first, at most fifty; a long history is followed page by page, and a history Linear will not answer, one longer than the bound, a cursor that does not advance, or a close whose previous state is unavailable leaves the issue shown with no event, never a partial or wrong timeline. Service tests (crates/orbyn-core/src/issues/linear_activity_tests.rs): a_close_and_a_reopen_are_the_activity_oldest_first, only_a_move_across_the_closed_line_is_shown, at_most_fifty_events_are_kept_oldest_first, a_history_linear_will_not_answer_leaves_the_issue_shown_with_no_event, a_long_history_is_followed_page_by_page_so_the_newest_close_is_found, a_history_longer_than_the_bound_leaves_the_activity_unknown, a_close_whose_previous_state_is_unavailable_is_not_shown, a_cursor_that_does_not_advance_leaves_the_activity_unknown. The stage is an open issue whose history has no close or reopen, so it draws no Activity list; no web test opens a Linear issue with events (the Activity list itself is asserted for the GitHub page in IssueDetail.test.tsx), and nothing has run against the real Linear.')
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 398: already applied'); return
    sec = rep(sec, OLD, NEW, FID)
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
    pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) > 16600000: fail('page 1 too large')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
