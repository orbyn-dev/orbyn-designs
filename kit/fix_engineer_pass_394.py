#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 394: crew-designs escape-dashboard caption: the escapes report is built service-side (app #2477). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 394 (app origin/main 018ab5eb0).'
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
def fail(m): print('Pass 394: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
IDS = ['escape-dashboard']
OLD = 'That comes from GET /api/crew/escapes/report, which is not built: every figure here reads Not measured'
NEW = ('That comes from GET /api/crew/escapes/report?project=&days=30|60|90, which is built on the service (app #2477, merge 018ab5eb0; wire shape in docs/crew/escapes.md, \u201cAs built: the report\u201d) but no web page reads it yet: every figure here reads Not measured')
OLD2 = ' Planned: the report (per week, engine, area and lane; rates; gap and check counts).'
NEW2 = (' Planned: the Dashboard page that reads the report; waits on an app PR. Service side, built: weeks start on a UTC Monday and every week of the window is present; a rate needs the sample and counts confirmed escapes only; model and lane rows carry escape counts only (merges and rate are null, and a missing lane is unknown); lists are busiest first and a cut list says so; gaps, reverts and checks are counted apart; low_sample is true under the stored min_merges. Service tests: crates/orbyn-core/src/crew/tests/escape_report.rs a_revert_is_possible_and_reverted_and_the_merge_is_counted_by_engine_and_area, an_unknown_project_or_any_other_window_is_refused, a_merge_stamped_after_the_report_clock_is_left_out_of_every_count; crates/orbyn-core/src/crew/escapes/report.rs weeks_start_on_a_utc_monday_and_every_week_of_the_window_is_present, a_rate_needs_the_sample_and_counts_confirmed_only, models_and_lanes_have_escape_counts_only_and_a_missing_lane_is_unknown, lists_are_busiest_first_and_a_cut_list_says_so, gaps_reverts_and_checks_are_counted_apart; crates/orbynd/src/routes/crew_escapes_tests.rs the_report_answers_one_projects_window_and_bad_input_is_refused. No web test draws the Dashboard.')
def edit(sec, fid):
    sec = rep(sec, OLD, NEW, fid)
    return rep(sec, OLD2, NEW2, fid)
def main():
    pages = {P: rd(P) for P in (P3,)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 394: already applied'); return
    if done: fail('partly applied')
    T = pages[P3]
    TIP_OLD = 'Planned: GET /api/crew/escapes/report (per week, engine, area and lane, rates, gap and check counts) is not built'
    TIP_NEW = 'Planned: the Dashboard page that reads GET /api/crew/escapes/report (the report is built on the service, app #2477) is not built'
    n = T.count(TIP_OLD)
    if n < 2: fail('tooltip count %d' % n)
    T = T.replace(TIP_OLD, TIP_NEW)
    H_OLD = '(the report is Planned)'; H_NEW = '(the Dashboard page is Planned)'
    if T.count(H_OLD) != 2: fail('heading count %d' % T.count(H_OLD))
    T = T.replace(H_OLD, H_NEW)

    R = [
     ('The rate, the gap counts, the check counts and the weekly bars come with the report, which is Planned (a pill on each).',
      'The rate, the gap counts, the check counts and the weekly bars come with the Dashboard page that reads the report: the report is built on the service, the Dashboard page is Planned (a pill on each), and until then every figure reads Not measured.'),
     ('(it comes with the report, Planned, on the log)',
      '(it comes with the Dashboard page that reads the report, which is Planned, on the log; the report itself is built on the service)'),
     ('Planned</span>. When it exists, a rate will show from 10 merges',
      'Planned</span>. The report is built on the service; once the Dashboard page reads it, a rate will show from 10 merges'),
    ]
    for o, n_ in R:
        if T.count(o) != 1: fail('text count %d for %r' % (T.count(o), o[:50]))
        T = T.replace(o, n_)
    SEL = '<span class="t10sel"><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>orbyn-engineering<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    LINK = lambda w: '<span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px"><span style="text-decoration:underline;text-underline-offset:2px">%s</span><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span>' % w
    OLDO = SEL + LINK('Coverage') + LINK('Settings')
    NEWO = LINK('Coverage') + LINK('Settings') + SEL
    if T.count(OLDO) != 1: fail('narrow header order count %d' % T.count(OLDO))
    T = T.replace(OLDO, NEWO)
    pages[P3] = T
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
