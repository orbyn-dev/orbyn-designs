#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 403: runpage-published and runpage-publish-error are Beta (app #2523); Show in folder; Save as file stays after a save. Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 403 (app origin/main ba7d2aac1).'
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
def fail(m): print('Pass 403: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FILE = 'web/src/features/crew/runpage/RunPage.published.test.tsx'
TESTS = {
 'runpage-published': [
  'runpage-published: the header says Saved, shows where the file is and offers Show in folder and Copy the path',
  'runpage-published: Copy the path writes the path to the clipboard and makes no host call',
  'runpage-published: Show in folder asks the host to reveal the path it returned, and says nothing when it works',
  'runpage-published: a file that was moved says so and offers saving again; any other refusal says it could not show it',
  'runpage-published: the path stays out of the PR comment, which only says a file was saved',
  'runpage-published: a cancelled dialog draws nothing: no notice, no error, no Saved mark',
  'runpage-published: in a browser the download works as before and the host-only buttons are absent',
  'runpage-published: a late Show in folder answer for the first file does not write a note for the second',
  'runpage-published: a late Show in folder answer for the first save does not write a note after the same path is saved again',
  'runpage-published: Copy the path starts uncopied again when a different file is saved'],
 'runpage-publish-error': [
  "runpage-publish-error: write_failed says nothing was written and gives the system's reason and a way forward",
  "runpage-publish-error: %s shows the shell's own reason verbatim with no wording of its own (once per code: forbidden, unavailable, too_large, write_failed)",
  'runpage-publish-error: %s without a reason falls back to one shared sentence (once per code)',
  'runpage-publish-error: a rejection with no known shape still says nothing was written',
  'runpage-publish-error: Copy the error copies the sentence and Choose another place opens the system dialog again',
  'runpage-publish-error: a failed save never marks the page saved in the PR comment']}
def tests(fid):
    return ' Tests (vitest, jsdom only; no layout or colour is measured): RunPage.published.test.tsx ' + '; '.join('“%s”' % t for t in TESTS[fid]) + '.'
E1 = [('<h2>Run page: saved</h2>', '<h2>Run page: saved<span class="sbb-label">Beta</span></h2>'),
 ('<p>After saving, the header says so and shows where the file is, with Show in Finder and Copy the path.', '<p>Beta. After saving, the header says so and shows where the file is, with Show in folder and Copy the path.'),
 (' Save as file opens the system file dialog, which remembers the last folder; nothing is pre-filled.', ' Save as file opens the system file dialog, which remembers the last folder; nothing is pre-filled, and the button stays visible after a save so the page can be saved again. The button reads Show in folder on every system (macOS also says Finder in its own menus; the page does not). Show in folder says nothing when it works; a file that was moved says so and offers saving again; any other refusal says it could not show it. Cancelling the dialog draws nothing. In a browser tab the download works as before and the host-only buttons (Show in folder, Copy the path) are absent.'),
 ('<span class="ghost">Show in Finder</span>', '<span class="ghost">Save as file</span><span class="ghost">Show in folder</span>')]
E2 = [('The folder you chose isn’t writable (permission denied).', 'Permission denied (os error 13).'),
 ('<h2>Run page: saving failed</h2>', '<h2>Run page: saving failed<span class="sbb-label">Beta</span></h2>'),
 ('<p>When the file can’t be written', '<p>Beta. When the file can’t be written'),
 (' The page stays on this device.', ' Every failure uses one frame: “Couldn’t save the file. Nothing was written.”, then the reason, then the way forward. The reasons, verbatim from the shell: too large “The run page is larger than 8 MiB.”; forbidden “Only the app window can save a run page.”; unavailable “The save dialog could not open.”; and a failed write gives the operating system’s reason with no path, printed as is (the stage draws “Permission denied (os error 13).”). The reason is printed verbatim with no “The system said:” before it. The way forward is “Choose another place, or copy the PR comment instead.”, except for forbidden and too large, where Choose another place is hidden and it reads “Copy the PR comment instead.”; too large also keeps a Choose what to save button (not drawn here). The shell redacts folder and file names from write errors on purpose, so no reason names a folder. A full stop is added to the reason if it has none. With no reason every code falls back to one shared sentence, “The system couldn’t write there.” A rejection with no known shape reads “Couldn’t save the file. Nothing was written. Try again, or copy the PR comment instead.” Choose another place opens the system dialog again; Copy the error copies the sentence; a failed save never marks the page saved in the PR comment. The page stays on this device.')]
CAVEAT = ' Not asserted by these titles: the exact wording of the Saved line and the failure sentence in the stage, the example path, and the position of the buttons in the header.'
def apply(sec, fid, edits):
    for o, n_ in edits:
        c = sec.count(o)
        if c < 1: fail('%s: %r not found' % (fid, o[:60]))
        sec = sec.replace(o, n_)
    a_ = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a_)
    return sec[:pe].rstrip() + tests(fid) + CAVEAT + ' ' + PIN + sec[pe:]
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid, edits in (('runpage-published', E1), ('runpage-publish-error', E2)):
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = apply(sec, fid, edits)
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == 2: print('Pass 403: already applied'); return
    if done: fail('partly applied')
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
