#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 399: device-agent-tools caption: orbyn_device_open is built service-side (app #2476). Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 399 (app origin/main e52eba28a).'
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
def fail(m): print('Pass 399: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'device-agent-tools'
OLD = 'until the agent-device CLI is integrated (H42).'
NEW = ('until the agent-device CLI is integrated (H42). Service side, built (app #2476, e52eba28a): the tool orbyn_device_open is registered with the agent tools; it boots a shut-down device once and answers the row read back, answers ok on a booted device without a second boot, does not boot a device that is already booting, passes the rate limit through when it is called twice inside the cap, and answers not found (running nothing) for a path-like or unknown id; it needs a device id, and it asks a person to boot that device. A 409 device_not_shutdown reaches the agent as a tool error, not a thread row; no web frame changes. Service tests (crates/orbyn-core/src/tools/mcp/tools/tests/device_open.rs): open_boots_a_shutdown_device_once_and_answers_the_row_read_back, open_on_a_booted_device_answers_ok_without_a_second_boot, open_twice_inside_the_cap_passes_the_rate_limit_through, open_with_a_path_like_or_unknown_id_is_not_found_and_runs_nothing, open_on_a_booting_device_is_not_booted_again, the_open_tool_asks_a_person_to_boot_that_device, open_needs_a_device_id. The frame stays Planned: no web test draws the thread rows.')
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 399: already applied'); return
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
