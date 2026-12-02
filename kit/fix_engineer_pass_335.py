#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 335: Eng 2's merged Crew/ACP web work (app #2324, #2325, #2331, #2326).
Beta: acp-status-crew-writer-picker(+narrow), acp-status-crew-start-refused(+narrow), acp-status-picker-states(+narrow).
Stages redrawn to the build; reviewer-picker frames stay Planned (one stale sentence fixed).
Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 335 (app origin/main 235a62bf0).'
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
def fail(m): print('Pass 335: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

OPEN = 'Not built: the service is ready, the web does not draw it yet (Lead ruling, pass 326; Engineering 2 builds it). '
PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
PILL = '<span class="st planned">Planned</span>'
CHIP_UN = '<span class="st "><i class="sd"></i>Unmanaged</span>'
CHIP_NV = '<span class="st "><i class="sd"></i>Not verified</span>'

# ---- writer picker -------------------------------------------------------
W_MID_OLD = ('Planned. Nothing on this frame is built: “Reassign engine” and “Add reviewer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), '
             'and no Crew picker lists engines with a reason. What is built is the rule:')
W_WIDE_NEW = ('Built (app #2324). “Reassign engine” in the menu of a card whose task could not start opens this picker (board/CardMenu.tsx, ReassignPicker.tsx); '
              '“Add reviewer lane” is still inert. Test (jsdom, ReassignPicker.test.tsx): “lists each engine as Can take this brief or Not offered with the service\'s reason '
              '(frame acp-status-crew-writer-picker)”, “starts on the engine the task has, keeps Reassign off until another engine is picked, then hands that engine on”, '
              '“cannot pick a reviewer-only engine, by pointer or by keyboard”, “filters the rows by the search, and says so when none match” (“No engine matches.”) and “takes Enter from the search '
              'to reassign once another engine is chosen, and Escape or Cancel close it”. Each row is the name, the engine id under it and, for an engine that is not offered, the line “Reviewer only.” followed by the service\'s reason (Crew\'s own “Orbyn cannot ask before it acts” when the service sends none); the picker draws no Unmanaged or Not verified chips and no Ready line, and the chosen '
              'row carries a check. Picking sends nothing: Reassign hands the engine to the existing confirm, and the service still decides (409 for an engine that cannot be gated). The rule behind it:')
W_NARROW_NEW = ('Built (app #2324). Same picker as acp-status-crew-writer-picker. Test (jsdom, ReassignPicker.test.tsx): “puts focus in the search first, and keeps long names and reasons whole, '
                'which the narrow window wraps (frame acp-status-crew-writer-picker-narrow)”; the jsdom test keeps the text whole and does not measure the wrapping at 360 px. Each row is the name, the engine id under it and, '
                'for an engine that is not offered, “Reviewer only. the service\'s reason; no Unmanaged or Not verified chips and no Ready line. The rule behind it:')
W_LABELS_OLD = 'each with its labels and the Reviewer only reason (crew_role_reason, “Orbyn cannot ask before it acts”) as a visible line'
W_LABELS_NEW = 'each with the Reviewer only reason (crew_role_reason, “Orbyn cannot ask before it acts”) as a visible line'
# real engine ids as the picker draws them
W_IDS = [('<small>Ready · Opus 5.5 · Medium</small>', '<small>claude</small>'),
         ('<small>Ready · GPT-5.5 · Medium</small>', '<small>codex</small>'),
         ('<small>kiro-cli</small>', '<small>kiro</small>'),
         ('<small>vibe-acp</small>', '<small>mistral-vibe</small>'),
         ('<small>glm-acp-agent</small>', '<small>glm</small>')]

# ---- reviewer picker (stays Planned) -------------------------------------
R_OLD = '“Reassign engine” and “Add reviewer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), and no Crew picker lists engines with a reason.'
R_NEW = '“Add reviewer lane” is inert in the beta (“Planned”: board/CardMenu.tsx) and no reviewer picker exists; the writer picker behind Reassign engine is built (acp-status-crew-writer-picker, app #2324).'

# ---- Route card ----------------------------------------------------------
S_OPEN_NEW = ('Built (app #2325 and #2331). The Route card for a task whose pinned engine cannot write, and the way to it: in the zoomed task page of a task that could not start, the card is drawn from the service\'s route read; '
              '“Choose another engine” opens the writer picker (acp-status-crew-writer-picker), then the existing confirm, and sends the picked engine. Tests (jsdom): RoutePinnedRefused.test.tsx “draws the refusal reason, '
              'that nothing was started and Choose another engine for a pinned unmanaged engine”, “draws the reviewer only sentence of the service for a pinned reviewer-only engine”, “lists every engine the service considered with its own words, '
              'and names no swapped-in engine”, “does not draw Choose another engine when the screen has no way to pick one”; RouteChoose.test.tsx “draws the refusal and Choose another engine for a task that could not start”, '
              '“opens the Reassign picker, then the confirm, and sends the picked engine”, “does not draw the button when no other installed engine is listed”, “draws no Route card for a task that did not fail to start”. '
              'The engine names in the list are the ids the service sends (kiro), not display names. Not built: the second card, “The service’s sentence for each engine that cannot be gated”, and the Kimi Code line under it; '
              'they need a service read that lists the unmanaged engines (Engineering 2 builds it next), so this frame no longer draws them. The page title and the “Route” sub-heading around the card are not asserted by a test. ')
S_WIDE_ROUTE_OLD = ('Planned for the screen; built in the service. A Crew task that pins an engine')
S_WIDE_ROUTE_NEW = 'The service refuses it: a Crew task that pins an engine'
S_CARD_OLD = ('The Route card (RouteCard.tsx) draws a refusal’s message and the engines considered with the service’s own words, but only when a path class took part; '
              'the card for a pinned engine, its title and “Choose another engine” are Planned (the beta has no pick or reassign).')
S_CARD_NEW = ('The Route card (RoutePinnedRefused.tsx) draws the refusal’s message, “Nothing was started. The task keeps its place in Needs you, and Crew does not swap in another engine.”, '
              'the engines considered with the service’s own words and, only where the screen can pick one, “Choose another engine”. A refusal that is not a pinned engine that cannot write (a path class, or no pin) draws nothing here.')
S_NARROW_OPEN_NEW = ('Built (app #2325). Same card as acp-status-crew-start-refused. Test (jsdom, RoutePinnedRefused.test.tsx): “draws one column that wraps in a narrow window with nothing cut: no two-column grid, '
                     'the action after the list (frame acp-status-crew-start-refused-narrow)”; the jsdom test asserts the single column and its order (header, box, list, action, note), not the wrapping at 560 px. '
                     'Not built here either: the second card and the Kimi Code line. ')

# ---- ACP picker rows -----------------------------------------------------
P_OPEN_NEW = 'Built (app #2326). '
P_STATE_OLD = 'Planned: Signed out, Start failed and Not verified beside the name; EngineStatus has start_issue (merged, orbyn-engineering #1187) but the picker does not read it, and the sentences are Orbyn’s own, never the agent’s output.'
P_STATE_NEW = ('Built since #2326: Signed out, Start failed and Not verified beside the name; the picker reads start_issue (merged, orbyn-engineering #1187) and the sentences are Orbyn’s own, never the agent’s output. '
               'Test (jsdom, ModelPickerAcpStates.test.tsx): “draws Signed out, Start failed and Not verified rows for ACP engines (frame acp-status-picker-states)”: Signed out and Start failed each appear twice (state word and chip), '
               'a Start failed row reads “Couldn\'t run the engine. The agent did not open a session. Open Settings > Providers to start it.”, no state row has a button, Not installed keeps “Not found” and its sentence, Not verified waits for the service’s provider list and is announced to a screen reader through the group description '
               '(the heading is hidden from it), and no state engine lists a model. Without that list (unreadable) Unmanaged shows and Not verified does not.')
P_LIVE_OLD = 'Nothing on a state row can be picked; Check again is the only live part.'
P_LIVE_NEW = 'Nothing on a state row can be picked; on a Not installed row Check again is the only live part, and Signed out and Start failed rows have no button because the service has no engine start route.'
P_WELCOME_OLD = 'Planned: the Version row note and any start state in the picker or on the Welcome row (neither reads start_issue).'
P_WELCOME_NEW = 'Planned: the Version row note and any start state on the Welcome row (neither reads start_issue; the picker does since #2326).'
P_NARROW_OLD = 'Built: Not installed and the Unmanaged word. Planned: Signed out, Start failed, Not verified beside the name and the lines under “Default”.'
P_NARROW_NEW = ('Built: Not installed, the Unmanaged word, and Signed out, Start failed and Not verified beside the name. Test (jsdom, ModelPickerAcpStates.test.tsx): “draws the same rows at 640 px, with a mix of states (frame acp-status-picker-states-narrow)”: '
                'Kiro Not installed, Oh My Pi Signed out, Mistral Vibe Start failed with “Open Settings > Providers to start it.”, and Factory Droid, GLM and Kimi Code ready with their model; the jsdom test sets the viewport width but does not measure the wrapping. '
                'No test asserts the line under “Default” (the engine id) on a ready row.')

def stage_edit_picker(sec, fid, narrow):
    sec = sec.replace(PILL, '')
    # Start failed rows: no Check again, and the Settings pointer after the sentence.
    n_chk = sec.count('Start failed</span><span class="ghost sm" role="button">Check again</span>')
    sec = sec.replace('Start failed</span><span class="ghost sm" role="button">Check again</span>', 'Start failed</span>')
    n_sen = 0
    for s in ["Couldn't run Factory Droid. The agent did not open a session.", "Couldn't run Oh My Pi. The agent did not answer its handshake.",
              "Couldn't run Kimi Code. The agent did not open a session.", "Couldn't run Mistral Vibe. The agent did not open a session."]:
        o = '>%s</small>' % s
        if o in sec:
            sec = sec.replace(o, '>%s Open Settings > Providers to start it.</small>' % s.replace('&', '&amp;')); n_sen += 1
    if n_sen != (3 if not narrow else 1): fail('%s: start-failed sentences %d' % (fid, n_sen))
    if n_chk != (3 if not narrow else 1): fail('%s: check-again count %d' % (fid, n_chk))
    return sec

def edit(sec, fid):
    cap_start = sec.index('<p>', sec.index('</h2>')) + 3
    if fid in ('acp-status-crew-writer-picker', 'acp-status-crew-writer-picker-narrow'):
        sec = rep(sec, PL, BE, fid)
        sec = rep(sec, OPEN + W_MID_OLD, W_WIDE_NEW if not fid.endswith('narrow') else W_NARROW_NEW, fid)
        if not fid.endswith('narrow'): sec = rep(sec, W_LABELS_OLD, W_LABELS_NEW, fid)
        # stage: ids, no chips
        for o, n in W_IDS: sec = rep(sec, o, n, fid)
        sec = sec.replace(CHIP_UN, '').replace(CHIP_NV, '')
    elif fid in ('acp-status-crew-reviewer-picker', 'acp-status-crew-reviewer-picker-narrow'):
        sec = rep(sec, R_OLD, R_NEW, fid)
    elif fid in ('acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow'):
        narrow = fid.endswith('narrow')
        sec = rep(sec, PL, BE, fid)
        sec = rep(sec, OPEN, S_NARROW_OPEN_NEW if narrow else S_OPEN_NEW, fid)
        sec = rep(sec, S_WIDE_ROUTE_OLD, S_WIDE_ROUTE_NEW, fid)
        sec = rep(sec, S_CARD_OLD, S_CARD_NEW, fid)
        sec = sec.replace(PILL, '')
        # engines considered: the ids the service sends; the second card is not built.
        sec = rep(sec, '<div class="acs-cl"><div><b>Kiro</b><small>Kiro can’t be gated by Orbyn, so it can’t write.</small></div></div></div>',
                       '<div class="acs-cl"><div><b>kiro</b><small>Kiro can’t be gated by Orbyn, so it can’t write.</small></div></div></div>', fid)
        a = sec.index('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">The service’s sentence for each engine that cannot be gated</b>')
        e = sec.index('Kimi Code asks before it acts, so it is not refused for a brief that writes.</p></div>', a) + len('Kimi Code asks before it acts, so it is not refused for a brief that writes.</p></div>')
        sec = sec[:a] + sec[e:]
    elif fid in ('acp-status-picker-states', 'acp-status-picker-states-narrow'):
        narrow = fid.endswith('narrow')
        sec = sec.replace(' (Planned)' + PL, PL)
        sec = rep(sec, PL, BE, fid)
        sec = rep(sec, OPEN + 'Planned. ', P_OPEN_NEW, fid)
        sec = rep(sec, P_WELCOME_OLD, P_WELCOME_NEW, fid)
        if narrow: sec = rep(sec, P_NARROW_OLD, P_NARROW_NEW, fid)
        else:
            sec = rep(sec, P_STATE_OLD, P_STATE_NEW, fid)
            sec = rep(sec, P_LIVE_OLD, P_LIVE_NEW, fid)
        sec = stage_edit_picker(sec, fid, narrow)
    return sec

IDS = ['acp-status-crew-writer-picker', 'acp-status-crew-writer-picker-narrow', 'acp-status-crew-reviewer-picker',
       'acp-status-crew-reviewer-picker-narrow', 'acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow',
       'acp-status-picker-states', 'acp-status-picker-states-narrow']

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
    if done == len(IDS): print('Pass 335: already applied'); return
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
