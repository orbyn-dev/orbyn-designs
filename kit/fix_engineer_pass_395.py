#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 395: six worktree cleanup frames: the web form (#2457) and the delete row (#2481) are built, so Planned becomes Beta with the test titles. Idempotent; --dry-run; --out-page1/--out-page2."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 395 (app origin/main 018ab5eb0).'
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
def fail(m): print('Pass 395: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
DATA = json.loads(r'''{"s-x-worktrees-cleanup-rules": {"tests": [["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "shows three rules under Custom, each with its own Off or On select"], ["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "gives each project in All projects its own Off, Custom or Inherit and its own rules"], ["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "shows the environment's three values read-only under Inherit"], ["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "resolves Inherit's Settled from the older global age, and keeps Merged and Unchanged Off"], ["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "hides the rules under Off and saves Inherit as inherit"], ["web/src/features/settings/maintenance/DeleteWorktreesRow.test.tsx", "words the row from a worktree-only preview"]], "caveat": "Not asserted: the table column headers; the rule text of every project row in the All projects table (one select is checked); an Off project row there. Differences: the stage reads \\u201cInherit from This Mac\\u201d; the app writes the environment\\u2019s own label (fallback \\u201cthis device\\u201d), so that word is runtime data."}, "s-x-worktrees-cleanup-rules-narrow": {"tests": [["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "lets each rule row wrap its controls under its name in a narrow window without a container query"]], "caveat": "This test reads settingsDesign.css as source and matches the wrap, flex-basis and no-container-type rules; nothing is rendered or measured at 640 px, so the stacking in this stage is not verified by a test. Not asserted: the hidden app bar, the title-bar buttons, the settings list staying left."}, "s-x-worktrees-cleanup-rules-days-error": {"tests": [["web/src/features/settings/maintenance/WorktreeCleanup.test.tsx", "shows the error and saves nothing for a day count outside 0 to 3650 or not whole, then saves a good one"]], "caveat": "Not asserted: the red border colour, and that other projects stay as they were (the test uses one project)."}, "s-x-worktrees-delete-reasons": {"tests": [["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "counts the worktrees in the title and on the red button, with Cancel focused"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "names the rule that matched beside each worktree"], ["web/src/features/settings/maintenance/DeleteWorktreesRow.test.tsx", "opens the dialog with the worktrees grouped under their project, each with its reason"], ["web/src/features/settings/maintenance/DeleteWorktreesRow.test.tsx", "words the row from a worktree-only preview"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "names why worktrees are kept in one Kept row"]], "caveat": "Not asserted: the reason wording is passed in by the test, so no test shows the service producing \\u201cSettled over 7 days ago\\u201d, \\u201cMerged into main\\u201d or \\u201cUnchanged since it was made\\u201d; muted styling; the literal count 4 (the tests use 3 and 5)."}, "s-x-worktrees-delete-reasons-partial": {"tests": [["web/src/features/settings/maintenance/DeleteWorktreesRow.test.tsx", "adds the preview's partial notice inline on the row"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "words the row with the count and size, and what is kept"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "keeps the partial notice as part of the reason"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "names why worktrees are kept in one Kept row"]], "caveat": "Not asserted: no test sets a partial size and a kept worktree in one preview, so the stage line with both is the formula applied, not a tested case; the literal \\u201cDelete 4 worktrees?\\u201d."}, "s-x-worktrees-delete-reasons-kept-split": {"tests": [["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "says why held=%i in_use=%i are kept"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "names why worktrees are kept in one Kept row"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "names only the group that applies in the Kept row"], ["web/src/features/settings/maintenance/DeleteWorktrees.test.tsx", "words the row with the count and size, and what is kept"]], "caveat": "Not asserted: this exact case, 1 uncommitted and 1 in use, is not a row of the table test (it covers 3 and 2, 5 and 2 and the one-kind forms); the same code builds every case. The single-worktree sentence is quoted here without the app\\u2019s size suffix."}}''')
import html as _h
for _d in DATA.values(): _d['caveat'] = _d['caveat'].replace('\\u201c','\u201c').replace('\\u201d','\u201d').replace('\\u2019','\u2019')
def esc(x): return _h.escape(x, quote=False)
IDS = list(DATA)
OPEN1 = 'Waits on an app PR: orbyn-engineering #2457 is the service side, the web form is not built. '
OPEN2 = 'Waits on an app PR: orbyn-engineering #2481 builds the delete row. '
def edit(sec, fid, ):
    if fid == 's-x-worktrees-delete-reasons':
        sec = rep(sec, OPEN1, 'Beta. The delete row and dialog are built (app #2481). ', fid)
    elif fid.endswith(('cleanup-rules','cleanup-rules-narrow','cleanup-rules-days-error')):
        sec = rep(sec, OPEN1, 'Beta. The web form is built (app #2457). ', fid)
    else:
        sec = rep(sec, OPEN2, 'Beta. The delete row and dialog are built (app #2481). ', fid)
    if 'delete-reasons' in fid:
        sec = rep(sec, '<div class="kv"><span>Kept</span>', '<div class="kv"><span>Kept:</span>', fid)
    sec = rep(sec, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>', fid)
    by = {}
    for f, t in DATA[fid]['tests']: by.setdefault(f.split('/')[-1], []).append(t)
    ts = '; '.join('%s %s' % (f, ' and '.join('\u201c%s\u201d' % esc(t) for t in ts)) for f, ts in by.items())
    txt = ' Tests (vitest, React Testing Library; no layout or colour is measured): ' + ts + '. ' + esc(DATA[fid]['caveat'])
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    return sec[:pe].rstrip() + txt + sec[pe:]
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
    if done == len(IDS): print('Pass 395: already applied'); return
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
