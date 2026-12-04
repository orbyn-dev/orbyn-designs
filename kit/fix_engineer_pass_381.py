#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 381: issues-azure-detail caption: Azure DevOps activity rows are built service-side now (app #2496). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 381 (app origin/main 27648d41b).'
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
def fail(m): print('Pass 381: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
IDS = ['issues-azure-detail']
OLD = 'Not for the beta: the Linked pull requests card and activity rows, which Azure DevOps does not report here (docs/issues.md, \u201cAzure DevOps as built\u201d); the app hides the card when there is none.'
NEW = ('Activity rows: Azure DevOps now reports a work item\u2019s close and reopen events (app #2496, merge 27648d41b, service side): they are read from the work item\u2019s revisions, the state category first and then the state name, with no close reason; the newest 50 are kept, oldest first; a history longer than 2000 revisions or a page that cannot be read leaves the activity empty, and a work item Azure DevOps will not answer for is shown with no event. This frame shows an Open item with no event, so it draws no activity row. Service tests (crates/orbyn-core/src/issues/azure_activity_tests.rs): a_close_and_a_reopen_are_the_activity_oldest_first, a_custom_closed_state_is_closed_by_its_category, a_long_history_is_paged_and_the_newest_fifty_events_are_kept_oldest_first, a_history_past_the_page_bound_is_unknown_not_cut, revisions_azure_devops_will_not_answer_leave_the_item_shown_with_no_event, a_server_that_caps_a_page_below_top_still_gives_the_whole_history. No web test or real run draws an Azure DevOps activity row. '
       'Not for the beta: the Linked pull requests card, which Azure DevOps does not report here; the app hides the card when there is none.')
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
    if done == len(IDS): print('Pass 381: already applied'); return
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
