#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 404: editor-large is Beta (app #2534): cite the seven web test titles, draw the held states as built (status bar CSV · UTF-8 only, failure banner with the service reason). Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 404 (app origin/main deec0ceed).'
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
def fail(m): print('Pass 404: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'editor-large'
TITLES = ['writes sizes in MiB with one decimal only when it has one',
 'a file over 4 MiB opens nothing, says so and offers Open anyway',
 'Open anyway reads the whole file, says it may be slow and leaves it editable',
 'a file opened in full is read-only only when the service says read_only',
 'a CSV opened in full keeps its preview and wears the same notice',
 'a file over 32 MiB is refused with file_too_large and offers nothing more',
 'an open in full that fails is shown with the reason and can be tried again']
TESTS = (' Tests (vitest, jsdom only; no layout or colour is measured), web/src/features/panels/editor/LargeFile.test.tsx: ' + '; '.join('“editor-large: %s”' % t for t in TITLES) +
 '. The same file also covers a CSV saved after opening in full (read in full again; a failed re-read says so and reads again on Try again), a read_only CSV (keeps Preview and Source, no Edit) and a locked worktree (no Edit or Save). Not drawn: the “Could not read the whole file again” banner after a save, with its may-be-out-of-date note. Not asserted: the exact banner layout, the colours, the disabled breadcrumb buttons, and the stage’s sample file names.')
EDITS = [
 ('<h2>Editor: a large file<span class="sbb-label">Planned</span></h2>', '<h2>Editor: a large file<span class="sbb-label">Beta</span></h2>'),
 ('<p>Waits on an app PR: the service side is built (app #2495); no web page reads it yet.', '<p>Beta. The service side (app #2495) and the web page (app #2534) are built.'),
 ('Pass 402 rulings for the web build (Eng 1, app PR #2534): a failed open shows', 'In the web build a failed open shows'),
 ('The 32 MiB figure is a constant in the page because the 413 carries no limit field.', 'The 32 MiB figure is a constant in the page today; the service is adding limit_bytes to the 413, after which the page shows the service’s own figure.'),
 ('The banner text, the Open anyway button and the slow-file warning are the design’s own wording (Planned); the', 'The banner text, the Open anyway button and the slow-file warning are the build’s own wording; the'),
 (' No web test draws any of the three states.', TESTS),
]
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 404: already applied'); return
    for o, n in EDITS: sec = rep(sec, o, n, FID)
    # held states draw only "CSV · UTF-8" in the status bar (EditorHeld), no cursor position
    es = '<div class="pd-es"><span>Ln 1, Col 1</span><span>CSV · UTF-8</span></div>'
    sec = rep(sec, es, '<div class="pd-es"><span>CSV · UTF-8</span></div>', FID, 3)
    # failed open: the build prints "Could not open the whole file" then the service's reason, no size
    sec = rep(sec, '<b style="font-weight:500">Could not open the whole file · 14.2 MiB.</b> The service could not read it just now. Sample reason.', '<b style="font-weight:500">Could not open the whole file</b> The disk did not answer.', FID)
    # the failed state keeps the paused body line
    k = sec.index('Could not open the whole file</b>')
    old = '<div class="pd-code" style="color:var(--t3);padding:14px">No content.</div>'
    j = sec.index(old, k)
    sec = sec[:j] + '<div class="pd-code" style="color:var(--t3);padding:14px">No content: the service answered truncated.</div>' + sec[j + len(old):]
    a_ = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a_)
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
