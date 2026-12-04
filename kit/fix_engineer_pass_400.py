#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 400: editor-large redrawn to the built read contract (app #2495): paused over 4 MiB, opened in full, refused over 32 MiB. Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 400 (app origin/main 9226dc944).'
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
def fail(m): print('Pass 400: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'editor-large'
H_OLD = '<section id="editor-large"><h2>Editor: a large file</h2>\n</h2><p>'
CAP_START = 'Files over 5 MB (proposed limit) open read-only and show their first 5,000 lines (also proposed), with the size in the banner. Open anyway loads the whole file for editing and warns that it may be slow. Syntax colour is off for lines the file is too long for.</p>'
CAP_NEW = ('Waits on an app PR: the service side is built (app #2495); no web page reads it yet. A read of a file over 4 MiB (max_bytes) answers truncated with no content and no revision, so the editor opens nothing and says so; asking again with full=true opens the whole file with its revision, up to 32 MiB; a file over 32 MiB is refused with 413 file_too_large. Three states are drawn, top to bottom in the order the person meets them: paused over the limit (Open anyway), opened in full, and too large to open here. A file is read-only only when its permissions forbid writing (read_only on the read), not because it is large. The banner text, the Open anyway button and the slow-file warning are the design’s own wording (Planned); the “first 5,000 lines” of the earlier drawing is dropped because a paused read returns no lines. Service tests (crates/orbynd/tests/files.rs): a_read_states_its_cap_and_whether_the_file_can_be_written, a_read_stops_at_the_cap_exactly_and_full_opens_what_it_stopped, a_full_read_has_a_hard_cap_and_refuses_above_it, a_full_read_keeps_every_scope_check. No web test draws any of the three states. Syntax colour is off for lines the file is too long for (not asserted).</p>')
BAN_OLD = '<div class="banner " style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div><b style="font-weight:500">Large file · 14.2 MB.</b> Over the 5 MB limit (proposed). Showing the first 5,000 lines (proposed) read-only so the app stays responsive.</div><div class="end"><span class="ghost sm">Open anyway</span></div></div>'
def banner(msg, btn=''):
    return '<div class="banner " style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div>%s</div>%s</div>' % (msg, ('<div class="end"><span class="ghost sm">%s</span></div>' % btn) if btn else '')
RO_CHIP = '<span class="st" style="margin-left:8px;height:20px"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg>Read-only</span>'
RO_FOOT = '<span class="end"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg>Read-only</span>'
def variant(stage, kind):
    st = stage
    if kind == 'paused':
        st = st.replace(BAN_OLD, banner('<b style="font-weight:500">Not opened · 14.2 MiB.</b> Over the 4 MiB limit, so nothing was read. Open anyway loads the whole file.', 'Open anyway'))
        st = st.replace(RO_CHIP, '')
        i = st.index('<div class="pd-code">'); j = st.index('<div class="pd-es">')
        st = st[:i] + '<div class="pd-code" style="color:var(--t3);padding:14px">No content: the service answered truncated.</div>' + st[j:]
        st = st.replace(RO_FOOT, '')
    elif kind == 'full':
        st = st.replace(BAN_OLD, banner('<b style="font-weight:500">Opened in full · 14.2 MiB.</b> It may be slow to edit.'))
        st = st.replace(RO_CHIP, '').replace(RO_FOOT, '')
    else:
        st = st.replace(BAN_OLD, banner('<b style="font-weight:500">Too large to open here · 48 MiB.</b> Over the 32 MiB limit (413 file_too_large).'))
        st = st.replace(RO_CHIP, '')
        i = st.index('<div class="pd-code">'); j = st.index('<div class="pd-es">')
        st = st[:i] + '<div class="pd-code" style="color:var(--t3);padding:14px">No content.</div>' + st[j:]
        st = st.replace(RO_FOOT, '')
    st = st.replace('aria-label="export.csv"', 'aria-label="export.csv"')
    return st
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 400: already applied'); return
    sec = rep(sec, '<h2>Editor: a large file</h2>', '<h2>Editor: a large file<span class="sbb-label">Planned</span></h2>', FID)
    sec = rep(sec, CAP_START, CAP_NEW, FID)
    k = sec.index('<div class="stage">'); end = sec.rindex('</div></section>')
    stage_inner = sec[k + len('<div class="stage">'):end + len('</div>') - len('</div>')]
    one = sec[k:sec.rindex('</section>')]
    # one is '<div class="stage">...</div>'
    inner = one[len('<div class="stage">'):-len('</div>')]
    if BAN_OLD not in inner: fail('banner not found')
    new_stage = '<div class="stage">' + variant(inner, 'paused') + variant(inner, 'full') + variant(inner, 'toolarge') + '</div>'
    sec = sec[:k] + new_stage + '</section>'
    a_ = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a_)
    sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
    pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids: %s' % sorted(dups(pages[q]) - dups(orig[q]))[:5])
    if len(pages[P1].encode()) > 16600000: fail('page 1 too large')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
