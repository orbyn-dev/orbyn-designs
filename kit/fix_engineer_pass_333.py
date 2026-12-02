#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 333: Eng 1's merged #2327 (browser toasts), #2328 (Linear team key), #2329 (add-project line). Flips six frames to Beta, redraws the Linear Team key field and the add-project strips to the build.
--out-page1/--out-page2; --dry-run; rerun says "already applied"; a missing exact string exits 1 with nothing written."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 333 (app origin/main a2bc39d7a).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
T27 = 'app pull request #2327, jsdom'
NOT_BACK = 'Not asserted by a test: that the line goes away on the next successful action.'
EDITS = {
 'pb-h16-error-back': [
  ('Planned: the same red line', 'Beta (' + T27 + ', web/src/features/panels/browser/BrowserPanel.control.test.tsx: ‘shows a red line when giving control back is refused, and the button stays pressed’, which asserts the alert “Couldn’t give control back. The service did not answer.”). The same red line'),
  ('The web has this path (BrowserPanel.tsx handOver) but web/src/features/panels/browser/BrowserPanel.control.test.tsx covers only the take-control refusal, so this frame stays Planned until a test names it.', 'The web path is BrowserPanel.tsx handOver; the take-control refusal has its own test in the same file. ' + NOT_BACK)],
 'pb-h16-refused-input': [
  ('Planned: this window still shows', 'Beta (' + T27 + ', web/src/features/panels/browser/PageFailures.test.tsx: ‘a key refused because the page is no longer yours toasts the app\'s line and the service\'s sentence’ asserts “Couldn’t reach the page. Take control of this page first.”; ‘a watcher who never took control sends nothing and sees no message’). This window still shows'),
  ('No web test covers this toast, so it is Planned.', 'Not asserted by a test: that the next tab list read unpresses the Hand button.')],
 'browser-float-connecting': [
  ('Planned: built in the web, no test asserts it, so it is labelled Planned until one does.', 'Beta (' + T27 + ', web/src/features/panels/browser/PageFailures.test.tsx: ‘says Connecting... until the first picture, then Browser connection was refused. when the socket closes, and the picture takes both away’; ‘a page that keeps crashing says to close the tab and open it again, as an alert’). The test renders PageView; the title bar and its two buttons and the same notes in the Browser panel are not asserted.')],
 'x-browser-bridge-failed': [
  ('Planned: built in the web, no test names these lines, so they are labelled Planned until one does.', 'Beta (' + T27 + ', web/src/features/panels/browser/PageFailures.test.tsx: ‘copying from a held page that cannot be read toasts Couldn\'t copy from the page. and the reason’; ‘copying in a window with no clipboard toasts the reason, This window has no clipboard.’; ‘a file the service refuses toasts Couldn\'t give the page that file. and the reason’; ‘a download that cannot be saved toasts Couldn\'t save the download. and the reason’). The reasons the tests use are their own (for example “The download is gone.”); “The server answered 500.” and the four-second dismissal are not asserted.'),
  ('Tests (the working path only):', 'Tests for the working path:')],
 'issues-linear-connect-team-key': [
  ('Planned. Linear has no git remote', 'Beta (jsdom; app pull request #2328, web/src/features/issues/TrackerTokens.test.tsx: ‘Linear\'s dialog takes a team key after the token: saved with the token as the scope, uppercased, and a bad key stops Save’, which asserts the hint line, the ORB placeholder and that the connection is written with scope ORB; ‘only Linear\'s dialog has a Team key field’). Linear has no git remote'),
  (' The app’s dialog takes the token alone today.', ''),
  (' Reading Linear issues is not merged.', ' The bad-key sentence “A team key is letters and digits only, like ORB.” is built and not drawn here.'),
  ('<label>Team key <span class="st planned"><i class="sd"></i>Planned</span></label>', '<label>Team key</label>')],
 'issues-list-add-project': [
  ('Planned. The scope a tracker', 'Beta (jsdom; app pull request #2329, web/src/features/issues/TrackerList.test.tsx: ‘says Add the project to read its issues. on the strip of a connected tracker that has no stored scope and nothing in the list, and on no other’, asserted for GitLab; the Linear strip follows the same rule and is not asserted separately). The line is built on the tracker rows, not on a per-project binding: a connected tracker other than GitHub with no scope and no rows in the list draws “GitLab: Add the project to read its issues.” with its own name before the colon. The scope a tracker'),
  ('(Planned, issues-linear-connect-team-key)', '(issues-linear-connect-team-key)'),
  (' The app has only GitHub’s remote scope today and draws nothing for this case.', ''),
  ('<h3>Issues</h3><span class="sub"><span class="st planned"><i class="sd"></i>Planned</span></span>', '<h3>Issues</h3><span class="sub"><span class="st beta"><i class="sd"></i>Beta</span></span>'),
  ('Sort: Updated<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span><span class="st planned"><i class="sd"></i>Planned</span>', 'Sort: Updated<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'),
  ('</div><span class="st planned" style="margin-left:0"><i class="sd"></i>Planned</span></div>', '</div></div>', 2)],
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
def fail(m): print('Pass 333: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def main():
    pages={P1:rd(P1),P2:rd(P2)}; orig=dict(pages)
    flags=[PIN in find(pages,i)[1].group(0) for i in EDITS]
    if all(flags): print('Pass 333: already applied'); return
    if any(flags): fail('partly applied')
    for i,edits in EDITS.items():
        p,m=find(pages,i); sec=m.group(0)
        for e in edits:
            old,new=e[0],e[1]; n=e[2] if len(e)>2 else 1
            if sec.count(old)!=n: fail('%s: %r expected %d, found %d'%(i,old[:60],n,sec.count(old)))
            sec=sec.replace(old,new)
        if sec.count(PL)!=1: fail(i+': label')
        sec=sec.replace(PL,BE)
        a=sec.index('<p>',sec.index('</h2>'))+3; pe=sec.index('</p>',a)
        sec=sec[:pe].rstrip()+' '+PIN+sec[pe:]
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
