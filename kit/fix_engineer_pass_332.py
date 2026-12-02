#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 332: attention-answer and attention-answer-yesno cite Eng 2's service tests for #2323.
--out-page1/--out-page2; --dry-run; rerun says "already applied"; a missing exact string exits 1 with nothing written."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 332 (app origin/main 4e5c72a2e).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
COMMON = (' Service tests (core agents/attention/answer_tests.rs; the real service in crates/orbynd/tests/terminal_answer.rs; they assert the route, not the web draw): ‘a_secret_is_refused_before_anything_is_written_and_stays_open’ keeps “Open the terminal to answer this one.”; ‘a_bad_answer_is_refused_with_its_own_sentence_and_the_item_stays’; ‘the_eleventh_answer_in_a_minute_is_rate_limited_per_thread’;')
IDS = {
 'attention-answer': COMMON + ' ‘text_is_typed_as_given_and_kept_nowhere’ and ‘an_answer_with_trailing_whitespace_is_written_as_given_plus_one_enter’. The web field is not built.',
 'attention-answer-yesno': COMMON + ' ‘yes_is_typed_as_y_and_enter_the_item_clears_as_input_and_the_audit_row_names_ids_only’. The web Yes and No buttons are not built.',
}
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
def fail(m): print('Pass 332: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def main():
    pages={P1:rd(P1),P2:rd(P2)}; orig=dict(pages)
    flags=[PIN in find(pages,i)[1].group(0) for i in IDS]
    if all(flags): print('Pass 332: already applied'); return
    if any(flags): fail('partly applied')
    for i,add in IDS.items():
        p,m=find(pages,i); sec=m.group(0)
        a=sec.index('<p>',sec.index('</h2>'))+3; pe=sec.index('</p>',a)
        sec=sec[:pe].rstrip()+add+' '+PIN+sec[pe:]
        pages[p]=pages[p][:m.start()]+sec+pages[p][m.end():]
    for p in pages:
        if bad(pages[p])!=bad(orig[p]): fail('HTML balance changed')
        if dups(pages[p])-dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode())>=16600000: fail('size guard')
    for p in pages: print(os.path.basename(p),len(orig[p].encode()),'->',len(pages[p].encode()))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p]!=orig[p]:
            with open(p,'w',encoding='utf-8',newline='') as fh: fh.write(pages[p])
main()
