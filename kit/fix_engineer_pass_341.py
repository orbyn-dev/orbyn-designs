#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 341: Eng 1 #2360 (phone issue frames), #2361 (block-narrow, textgen-project-own-narrow), #2338 (attention answer controls) -> Beta. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 341 (app origin/main 1f7a0d0e6).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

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
def fail(m): print('Pass 341: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)







PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
RO = 'real browser (Chromium on the box), run by Engineering 1/4; not run by the designer, not Windows, not hardware. '
E = {}
E['t3gap-issue-detail-phone'] = [
 ('Planned. The issue page on a phone, one column:',
  'Beta (real browser at 390 px against a real orbynd with a stand-in gh, app pull request #2360, web/e2e/real/issues-phone.spec.ts ‘the issue page is one column at 390 px and does not scroll sideways’: one grid track, both columns at the same x with the side column below the main one, 16 px page padding, the Facts group visible, no back link of the page’s own, no sideways scroll on the page, the main area or the issue page; the card texts are jsdom-tested as listed below). The issue page on a phone, one column:'),
 ('This frame stays Planned because the single column and the phone bar are not checked by any web test on the issue page: the column is a CSS rule (issues.css, the max-width 760px @media: .iss-cols becomes one column and the page padding 16 px), the bar’s back arrow and the missing inline “Back to Issues” link come from the phone layout (under 600 px), and issues-page.spec.ts lists phone width as not covered; the one phone-width check in thread-issue-links.spec.ts opens the thread page’s Issues chip.',
  'The single column (issues.css, the max-width 760px @media: .iss-cols becomes one column and the page padding 16 px) and the missing inline “Back to Issues” link are now measured by that spec; issues-page.spec.ts lists phone width as not covered, and the phone spec fills the gap. The bar’s own layout is not measured.')]
E['t3gap-issue-linked-phone'] = [
 ('Planned. One column: Linked pull requests, then Linked threads, each its own card.',
  'Beta (real browser at 390 px against a real orbynd with a stand-in gh, app pull request #2360, web/e2e/real/issues-phone.spec.ts ‘the linked pull requests and linked threads cards are stacked and stay inside the screen’: the two cards are stacked, each full width inside the 16 px gutters and inside the screen, the long pull request title wraps inside its card, the number comes first in the second line, and the thread row and its two buttons stay inside the thread card; the spec’s linked pull requests carry no checks, so none is drawn). One column: Linked pull requests, then Linked threads, each its own card.'),
 ('This frame stays Planned because the single column itself is a CSS rule (issues.css, the narrow @media: .iss-cols becomes one column and the page padding 16 px) that no web test checks on the issue page at phone width; the web tests that open a phone width cover the header chip as a sheet (thread-issue-links.spec.ts), not this page.',
  'The single column itself (issues.css, the narrow @media: .iss-cols becomes one column and the page padding 16 px) is measured at phone width by that spec. The second phone (the thread links could not be read, Retry) is jsdom-tested only.')]
E['textgen-project-own-narrow'] = [
 ('Planned for the layout; the Text generators group', 'Beta (real layout in Chromium at 640 px, app pull request #2361, web/e2e/narrow-panels.spec.ts ‘textgen-project-own-narrow: a project’s own text generator row keeps its text, layer icon and model button inside a 640 px window’: the row keeps its text column of at least 120 px, the “Set for this project” icon and the model button share one line inside the control, nothing is cut, the control sits beside or under the text and never across it, the page does not scroll sideways, and the model menu opens inside the window with Automatic and GPT-5.2 Codex Max). It runs on the mock API scenario, not a real orbynd, at 640 px while this frame draws 560 px, so 560 px is not measured. The Text generators group'),
 ('A project’s own trigger was not reproduced in the live copy; the rule is read from the stylesheet by settings/narrowFrames.test.tsx (app pull request #2134), so it stays Planned.',
  'The rule is also read from the stylesheet by settings/narrowFrames.test.tsx (jsdom, app pull request #2134).')]
E['block-narrow'] = [
 ('Planned for the layout: the rule is built but no web test measures a width, so this stays Planned until one does.',
  'Beta (real layout in Chromium, app pull request #2361, web/e2e/narrow-panels.spec.ts ‘block-narrow: a command block list under 480 px shows its actions, drops Collapse and cuts the command, in a 640 px window’: the list is under 480 px inside a 640 px window, every block shows its actions at full opacity with no hover, the Collapse chevron has no box, Copy output, Run again, Filter output, Find in output and More are buttons inside the card, the header is one line with the command cut by an ellipsis and the meta keeps the exit code and the time, and a list of 480 px or more keeps the hover rule and the Collapse chevron). It runs on the dev-only page #/preview/command-blocks, which draws the real CommandBlocks over the mock blocks client because the mock service keeps no shell, not on a real terminal. Send to agent under a finished block is not asserted by that spec.')]
ANS_RULING = 'Lead ruling, pass 331: the route is built; the frame stays Planned until the web field exists. '
E['attention-answer'] = [
 ('Planned (W10): Service ready; the web field is not built yet (app pull request #2323:',
  'Beta (W10; jsdom-tested, app pull request #2338, AnswerControls.test.tsx: ‘draws Answer here, not Yes or No, and Answer here opens a one-line field with the frame’s labels’, ‘sends {item_id, text} as typed, trailing space kept, with the button and with Enter’, ‘sends nothing for empty or blank text’, ‘keeps what was typed when the service refuses it, and shows the service’s words’, the client checks (more than 4096 bytes, counted as bytes, and control characters are refused with the service’s sentences and nothing is sent) and ‘has no field, no Answer here, no Yes or No: Open terminal and Dismiss as before’ for a secret; no real-browser run yet). The service route is app pull request #2323:'),
 ('Answer here is not built: it would write to the terminal’s own connection, which is a Person-class action, so it stays Planned until the field and its rule are built and reviewed. When the question is not yes/no, Answer here would open a one-line field',
  'Answer here is built: it writes to the terminal’s own connection, which is a Person-class action. When the question is not yes/no, Answer here opens a one-line field'),
 (ANS_RULING, 'The web field is built since app pull request #2338. '),
 (' The web field is not built.', '')]
E['attention-answer-yesno'] = [
 ('Planned (W10): Service ready; the web buttons is not built yet (app pull request #2323:',
  'Beta (W10; jsdom-tested, app pull request #2338, AnswerControls.test.tsx: ‘draws Yes and No beside Open terminal and Dismiss, and no field’ with “Sent to the terminal as y or n”, ‘sends {item_id, yes_no} for Yes and for No, and the item closes when the service lists it no more’ and ‘sends once for a second press while the first is in flight, and shows the busy state’; no real-browser run yet). The service route is app pull request #2323:'),
 ('Yes and No are not built (the built item has Open terminal and Dismiss only, attention-thread). When the prompt looks like a yes/no question ([y/N] and similar) the item would offer Yes and No as buttons. Choosing one would send that letter',
  'Yes and No are built. When the prompt looks like a yes/no question ([y/N] and similar) the item offers Yes and No as buttons beside Open terminal and Dismiss. Choosing one sends that letter'),
 (ANS_RULING, 'The web buttons are built since app pull request #2338. '),
 (' The web Yes and No buttons are not built.', '')]
DRIFT = (' Since app pull request #2338 an item that waits on a question also draws Answer here, and one that waits on a yes or no draws Yes and No, before Open terminal (attention-answer, attention-answer-yesno); a secret keeps Open terminal and Dismiss only. This frame has not been redrawn for that.')
def edit(sec, fid):
    for o, n in E.get(fid, []): sec = rep(sec, o, n, fid)
    if fid in E:
        sec = sec.replace(' (Planned)' + PL, PL)
        sec = rep(sec, PL, BE, fid)
    if fid in ('attention-thread', 'attention-many', 'attention-many-narrow', 'attention-narrow'):
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + DRIFT + sec[pe:]
    return sec
IDS = list(E) + ['attention-thread', 'attention-many', 'attention-many-narrow', 'attention-narrow']

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 341: already applied'); return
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
