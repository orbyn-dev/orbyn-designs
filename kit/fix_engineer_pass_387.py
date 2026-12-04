#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 387: flip runpage-publish-menu and runpage-publish-preview to Beta (app #2512, merge 764a21c03) (app origin/main 764a21c03). Idempotent; --dry-run; --out-page1/--out-page2."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 387 (app origin/main 764a21c03).'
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
def fail(m): print('Pass 387: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
import html as _h
DATA = json.loads(r'''{"runpage-publish-menu": {"tests": [["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: both actions open the panel, and nothing is written or copied until a choice is made"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: the result and the hidden secrets are locked on, the checks, route and findings start on, the prompt starts off"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: the plan, the diff and a shared link are named Planned and cannot be turned on"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: Copy PR comment copies only the chosen sections, and the Prompt switch adds the prompt"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: Save as file leaves the prompt out of the saved page unless chosen"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: with no prompt saved the Prompt row says so and cannot be turned on"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: in the desktop shell Save as file opens the system dialog through save_run_page, keeps no path and says so in the comment"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: a cancelled system dialog saves nothing and says nothing; a failed one says so"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-menu: a browser download that throws says the file could not be saved and does not mark it saved"]], "caveat": "The app does not draw the Plan and Diff sections (the run page has no data for them; they appear only as Planned rows that cannot be turned on), and it has no per-task route table. A route row exists but the table this stage draws is not on the run page read."}, "runpage-publish-preview": {"tests": [["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-preview: Preview lists each section with a size, what is left out, the hidden values and the Markdown of the comment"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-preview: a section turned off moves to Not included, and Back returns to the choices with them kept"], ["web/src/features/crew/runpage/RunPage.publish.test.tsx", "runpage-publish-preview: Copy PR comment and Save as file work from the preview"]], "caveat": "The mini page this stage draws under the Markdown is not drawn by the app, and the Plan and Diff sections have no data. The tests do not measure layout or colour."}}''')
def esc(s): return _h.escape(s, quote=False)
def tests_sentence(fid):
    d = DATA[fid]; by = {}
    for f, t in d['tests']: by.setdefault(os.path.basename(f), []).append(t)
    parts = ['%s %s' % (f, ' and '.join('\u201c%s\u201d' % esc(t) for t in ts)) for f, ts in by.items()]
    s = ' Tests (vitest, jsdom only; no layout or colour is measured): ' + '; '.join(parts) + '.'
    s += ' Caveats: ' + esc(d['caveat'].strip())
    return s
IDS = list(DATA)
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        if fid == 'runpage-publish-menu':
            sec = rep(sec, '<div class="pf-opt"><span class="pf-cb on"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></span><div>Plan<small>6 steps with their owners.</small></div><span class="pf-sz">2 KB</span></div>', '<div class="pf-opt pf-dis"><span class="pf-cb"></span><div>Plan<span class="st planned">Planned</span><small>Not on the run page yet.</small></div><span class="pf-sz"></span></div>', fid)
            sec = rep(sec, '<div class="pf-opt"><span class="pf-cb"></span><div>Diff<small>Off. It is already in the pull request.</small></div><span class="pf-sz">9 KB</span></div>', '<div class="pf-opt pf-dis"><span class="pf-cb"></span><div>Diff<span class="st planned">Planned</span><small>Not on the run page yet.</small></div><span class="pf-sz"></span></div>', fid)
            sec = rep(sec, ' The plan, route, checks and findings are on; the diff (already in the pull request) and the prompt (it can hold private context) are off.', ' The checks, route and findings are on; the prompt (it can hold private context) is off. The plan and the diff are drawn as Planned rows that cannot be turned on.', fid)
        h = re.match(r'<section id="%s"><h2>([^<]*)</h2><p>' % re.escape(fid), sec)
        if not h: fail(fid + ': h2 is not chip-less plain text')
        sec = rep(sec, h.group(0), '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2><p>Beta. ' % (fid, h.group(1)), fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + tests_sentence(fid) + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 387: already applied'); return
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
