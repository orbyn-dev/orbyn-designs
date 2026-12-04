#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 378: issues-forgejo-detail caption: Forgejo activity rows are built service-side now (app #2465). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 378 (app origin/main 1cefde94c).'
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
def fail(m): print('Pass 378: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
IDS = ['issues-forgejo-detail']
OLD = 'Not for the beta: the Linked pull requests card and activity rows, which Forgejo does not report here (docs/issues.md, \u201cForgejo as built\u201d); the app hides the card when there is none.'
NEW = ('Activity rows: Forgejo now reports an issue\u2019s close and reopen events (app #2465, merge 1cefde94c, service side): the newest 50, oldest first, only the close and reopen events, best effort, so a timeline Forgejo will not answer leaves the issue shown with no event and a timeline read only in part is unknown rather than shown without its end. This frame shows an Open issue with no event, so it draws no activity row. Service tests (crates/orbyn-core/src/issues/forgejo_activity_tests.rs): a_close_and_a_reopen_are_the_activity_oldest_first_and_nothing_else, the_timeline_is_read_at_forgejos_page_size, more_than_fifty_events_keep_the_newest_fifty_oldest_first, a_timeline_past_the_pages_read_is_unknown_not_shown_without_its_end, a_timeline_forgejo_will_not_answer_leaves_the_issue_shown_with_no_event, a_250_entry_timeline_is_read_from_its_end_by_the_total, a_server_that_pages_below_fifty_still_gives_the_newest_events, a_server_cap_below_fifty_is_not_read_as_the_end_without_a_total, the_newest_events_are_found_among_comments_from_the_end, a_total_equal_to_the_page_length_is_not_trusted, a_page_budget_that_stops_short_of_the_start_is_unknown_not_a_partial_tail, an_empty_first_page_with_a_total_is_no_activity_not_a_panic. No web test or real run draws a Forgejo activity row. '
       'Not for the beta: the Linked pull requests card, which Forgejo does not report here; the app hides the card when there is none.')
def edit(sec, fid): return rep(sec, OLD, NEW, fid)
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 378: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
