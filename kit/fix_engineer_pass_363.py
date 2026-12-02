#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 363: five frames redrawn to what the apps built (app #2368, #2377, #2378) and flipped to Beta where a test covers the stage:
tc-denied-resolved, tc-side-needs-you, engine-picker-welcome-agents, engine-picker-thread-header, engine-picker-thread-history.
Label-only: the two Crew reviewer-picker frames say Not for the beta (Eng 2: no add-lane route; parked, Lead ruling) and stay Planned.
Idempotent; --dry-run; --out-page1/--out-page2. Any mismatch exits 1 and writes nothing."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 363 (app origin/main bf968dfa1).'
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
def fail(m): print('Pass 363: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
def cut(sec, start, end, new, fid):
    if sec.count(start) != 1 or sec.count(end) != 1: fail('%s: markers %r / %r not unique' % (fid, start[:50], end[:50]))
    a = sec.index(start); b = sec.index(end)
    if b < a: fail('%s: markers out of order' % fid)
    return sec[:a] + new + sec[b:]
def sha(x): return hashlib.sha1(x.encode('utf-8')).hexdigest()

# ---- markup pieces (the design page's own vocabulary: .ask.apr, .apr-tg, .apr-res, .cm-done) ----
IC = lambda n: '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n
def tg(icon, text): return '<div class="apr-tg">%s<span class="apr-c">%s</span></div>' % (IC(icon), text)
def decided(label, summary, icon, cmd, glyph, word, when):
    t = ' <span class="t3">· %s</span>' % when if when else ''
    return ('<div class="ask apr" role="article" aria-label="%s">%s<p class="apr-res">%s%s%s</p></div>' % (summary, tg(icon, cmd), IC(glyph), word, t))
TRAIL = ('<div class="steps tc"><div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="Ran 1 command 0.2s"><span class="tic">%s</span><span class="lb"><span class="tla">Ran 1 command</span></span><span class="du">0.2s</span><span class="chev">%s</span></div></div></div>' % (IC('term'), IC('right')))
DENIED_NEW = (TRAIL
    + decided('', 'Push the fix so CI runs on it', 'term', 'git push origin fix/login', 'stop', 'Declined', '14:02:07')
    + decided('', 'Run the tests', 'term', 'cargo test', 'check', 'Approved', '14:03:41')
    + decided('', 'Remove the build folder', 'term', 'rm -rf build', 'clock', 'Expired', '')
    + '<div class="approval-done cm-done"><div class="apr-tg">%s<span class="apr-c">Use orbyn_thread_send</span><span class="cm-callno">call 5</span></div><p class="apr-res">%sDeclined <span class="t3">· 14:05:12</span></p><p class="cm-sub">The script got a refusal: denied.</p></div>' % (IC('wrench'), IC('stop')))
SIDE_NEW = ('<div class="ask apr" role="article" aria-label="Push this branch."><div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
    + tg('term', 'git push origin fix/login') + '<div class="apr-kv"><span>Why</span><b>Push this branch.</b></div>'
    '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span><span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div></div>')

# ---- captions ----
DENIED_CAP = ('Beta. A decided approval as the app draws it (web/src/features/thread/ApprovalCard.tsx; app pull request #2368, merged). Once an approval is decided the card drops its Needs you head and its buttons and keeps what it was for, the kind icon and the command, then one line: the outcome word and the time it was decided, “Declined · 14:02:07” and “Approved · 14:03:41”, or “Expired”. The words are the service’s three states and no others: Approved, Declined, Expired. The time is the decided time the service sends (decided_at), in the person’s time format setting; when the service sends none, the line is the word alone. The last block is a Code Mode call decided the same way (web/src/features/codemode/Approval.tsx, ViaDone and ViaClosed): “Declined · 14:05:12” over “The script got a refusal: denied.”; an expired Code Mode call reads “Expired · time” in the head of its grey card. '
 'jsdom, ApprovalCard.test.tsx: ‘draws a denied approval as Declined with the time it was decided (frame tc-denied-resolved)’ and ‘draws a allowed approval as Approved with the time it was decided (frame tc-denied-resolved)’ (the line reads the word, a middle dot and the clock time, and the Allow button is gone); ‘draws a decided approval with no time when the service sent none (frame tc-denied-resolved)’ (the line is the bare word); ‘offers no decisions on a closed approval’ (Expired, no Allow). codemode/Approval.test.tsx, in ‘an approval asked for by a script’: ‘shows when a Code Mode call was decided, and nothing extra when the service sent no time (frame tc-denied-resolved)’ (Approved, Declined and Expired each with the time; Declined alone when there is none). '
 'No test asserts: the command text or the icon on a decided card, a plain Expired card carrying a time (the code adds it; only the Code Mode Expired is tested with one), the 24-hour clock drawn here (the tests build the time with the person’s own setting), the sentence under the Code Mode Declined line in this exact block, the trail row above, or the header, left bar and composer, which are the sample thread. '
 'Not for the beta: the words “Allowed once” and “Always allowed” (the service has no field saying how an approval was allowed, so the card keeps Approved); the earlier Denied, Allowed once, Always allowed and Running rows with their durations; and the hint line about always-allow rules in Settings, which the app does not draw here. Names, commands and times are samples. '
 'Pass 352 (app origin/main e306c7492).')
SIDE_CAP = ('Beta. A command that needs approval in the side chat, as the app draws it. The side panel shows the thread’s own transcript for the side thread, so the card is the same Needs you card as in the main thread (web/src/features/thread/ApprovalCard.tsx): “Needs you · command” with the amber dot, “Waiting for approval” at the right with no timer, the command with its terminal icon, a Why line when the service’s summary is not the command, then More, Always allow this command, Deny and Allow. Allow decides it through the same route as in the main thread; the main thread is not involved. '
 'jsdom, web/src/features/thread/SideChatApproval.test.tsx (app pull request #2368, merged): ‘a command that needs approval in a side chat draws the same Needs you card, waiting with no timer, and Allow decides it (frame tc-side-needs-you)’. It mounts the real SideChatPanel with a pending approval in the side thread’s log and expects the card named by its summary (“Push this branch.”), the text “Needs you · command”, “Waiting for approval”, the command “git push origin fix/login”, no seconds counter, and one click on Allow sending allow=true, remember=false for that approval. '
 'No test asserts: the Why line, More, Always allow this command or Deny in the side chat (the main-thread tests in ApprovalCard.test.tsx cover those buttons on the same card), that the main turn is unaffected, the side panel’s tab strip and title, or the composer: the test replaces it with a stub, so the placeholder “Type a reply to decline with feedback” and its dimmed pickers are drawn from the earlier design and unverified. The main thread’s trail (Ran 3 commands, Edited 2 files) is the sample. '
 'Not for the beta: the earlier trail row “Waiting for you” with a $ command block and a folder footer (“~/orbyn-engineering”), and the sentence “Supervised mode asks before a command that reaches the network”; the card never names the mode, and it shows Runs in only when the approval carries a folder. Names and commands are samples. '
 'Pass 352 (app origin/main e306c7492).')
WELCOME_CAP = ('Beta. Welcome · Your agents is where a person first chooses the engine new threads start on (Use for new threads). Each row has the name and detail line, then one status cell, then the button. The status cell holds the status word (Ready, Needs sign-in, Not found; the same words as Settings · Providers) and, after it, the pills for an installed ACP engine: Unmanaged when the engine’s capabilities say managed is false, and Not verified when the service’s provider list labels it so. Kiro reads Ready, Unmanaged, Not verified; Kimi Code asks, so it has Not verified only; Claude Code has neither. The pills never replace the status word or the button. Only an installed ACP engine is listed, so Factory Droid appears signed out, with its pills and a Sign in button. '
 'jsdom, web/src/features/onboarding/WelcomePage.test.tsx (app pull request #2377, merged; docs/parity.md I63): ‘shows Unmanaged and Not verified pills after the status word of an Unmanaged ACP engine, Not verified alone for Kimi Code, and none for Claude Code (frame engine-picker-welcome-agents)’ (Kiro: Ready, Unmanaged and Not verified in that order in one cell; Kimi Code: Not verified and no Unmanaged; Claude Code: neither) and ‘draws no pill and no placeholder while the capabilities and the provider list are not known (frame engine-picker-welcome-agents)’ (Ready alone when the flag is missing and the provider list fails). '
 'No test asserts: the Factory Droid row (the same code path, signed out; its Not verified depends on the provider list, which the test gives for Kiro and Kimi Code only), the pills’ colours, the hover reason on Unmanaged, the buttons’ words, or the stepper, the computer line and Skip and Continue, which are earlier Welcome frames. In a narrow window the code hides the whole status cell, pills included (onboarding.css); no test checks that. A signed-out row reads “Not signed in” under the name with Needs sign-in and a Sign in button (welcomeModel.ts); the Welcome row does not read start_issue. '
 'Pass 352 (app origin/main e306c7492). Pass 353 (app origin/main e306c7492).')
HEADER_CAP = ('Beta. The thread header on a live thread whose engine Orbyn cannot ask before, as the app draws it. In the line under the title, after the branch and before the project name, the engine’s name, then the Unmanaged pill, then Not verified when the service’s provider list labels the engine so (web/src/features/thread/ThreadEngineMarks.tsx, drawn by ThreadView.tsx’s TopBar; app pull request #2378, merged; docs/parity.md A78). A managed engine, an engine list that has not loaded and an unknown engine id draw nothing. Before the first thread the same two words sit in the picker and on Welcome. '
 'jsdom, web/src/features/thread/ThreadEngineMarks.test.tsx: ‘shows the engine name and the Unmanaged and Not verified pills after the branch for an Unmanaged thread, and nothing while the engines are not loaded (frame engine-picker-thread-header)’ (Kiro, Unmanaged, then Not verified, after the branch and with no Ran on line) and ‘draws nothing for a managed engine or an unknown engine id (frame engine-picker-thread-header)’. '
 'No test asserts: the project name that follows the engine in the app, the run status beside it, the Details, Terminal and side panel buttons (the test mocks the rest of the header), the pills’ colours, or anything below the header: the agent line, the picker “Kiro · Default”, the Unmanaged note under the composer and the rest of the stage are earlier frames and the sample thread. '
 'Not for the beta: the composer mode pick “No approvals (Kiro)” (the app draws that pick only for Cursor; it is not part of this build). Pass 352 (app origin/main e306c7492). Pass 353 (app origin/main e306c7492).')
HISTORY_CAP = ('Beta. A thread that is archived or settled is history, and its header says which engine it ran on, as the app draws it: in the line under the title, after the branch, one plain sentence in the normal text colour with no icon and no pills, “Ran on Kiro. Orbyn cannot ask before Kiro acts.” (web/src/features/thread/ThreadEngineMarks.tsx; app pull request #2378, merged; docs/parity.md A79). It is drawn only for an engine Orbyn cannot ask before; a managed engine, and an Unmanaged thread that is still live, draw no such line (the live header is engine-picker-thread-header). '
 'jsdom, web/src/features/thread/ThreadEngineMarks.test.tsx: ‘says which engine an archived or settled Unmanaged thread ran on, in one plain sentence with no pills (frame engine-picker-thread-history)’ (both an archived and a settled thread; no Unmanaged or Not verified pill) and ‘draws no Ran on line for a managed engine, or for an Unmanaged thread that is still live (frame engine-picker-thread-history)’. '
 'No test asserts: the text colour (only the CSS sets it), that the thread has no composer (the earlier design draws none; the test renders the header alone), the project name after the sentence, or the transcript below. '
 'Pass 352 (app origin/main e306c7492). Pass 353 (app origin/main e306c7492).')

SHA = {
 'tc-denied-resolved': 'cbc006893bf726968a7e88e93248d425c58367db',
 'tc-side-needs-you': 'de63a0feeefa3529206f8436e4b5a67ef0a19486',
 'engine-picker-welcome-agents': '171e9d66a0f5fb7da4bdd904ff071fd2f8b7944b',
 'engine-picker-thread-header': '59da2b47fea70e11fd6d75dffaa3cb29f47ef601',
 'engine-picker-thread-history': '971bfe0c84a22beb452694c44ef72cd01e66a128',
 'acp-status-crew-reviewer-picker': 'dae9273262c09b9afed257fa9fe94aa4372fe3b2',
 'acp-status-crew-reviewer-picker-narrow': 'a67ec5ddff6ff1fcae8c70dbce2dcb632a3f7a78',
}
PLANNED_ST = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
BETA_ST = '<span class="st beta" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Beta</span>'
BR = '<svg class="ic sm"><use href="#i-branch"/></svg>fix/login'
PILLS = '<span class="st"><i class="sd"></i>Unmanaged</span><span class="st"><i class="sd"></i>Not verified</span>'

def set_cap(sec, cap, fid):
    if re.search(r'[<>&]', cap): fail('%s: markup or ampersand in caption' % fid)
    h = sec.index('</h2>'); pa = sec.index('<p>', h); pe = sec.index('</p>', pa) + 4
    return sec[:pa] + '<p>' + cap + ' ' + PIN + '</p>' + sec[pe:]

def e_denied(s, f):
    s = cut(s, '<div class="steps tc">', '</div></div><div class="ecomp">', DENIED_NEW, f)
    s = rep(s, PLANNED_ST, BETA_ST, f); return set_cap(s, DENIED_CAP, f)
def e_side(s, f):
    s = cut(s, '<div class="steps tc"><div class="tg"><div class="tcr s-warn is-open"', '</div></div><div class="ecomp" style="margin:0 12px 12px">', SIDE_NEW, f)
    s = rep(s, PLANNED_ST, BETA_ST, f); return set_cap(s, SIDE_CAP, f)
def e_welcome(s, f):
    s = rep(s, '<span class="st planned">Planned</span>', '', f, 3)
    s = rep(s, 'choosing the engine for new threads (Planned)</h2>', 'choosing the engine for new threads (Beta)</h2>', f)
    return set_cap(s, WELCOME_CAP, f)
def e_header(s, f):
    s = rep(s, '<span class="sub"><span class="hm">%s</span></span><span class="sub"><span class="hm">Kiro</span>%s</span>' % (BR, PILLS),
            '<span class="sub"><span class="hm">%s</span><span class="hm">Kiro %s</span></span>' % (BR, PILLS), f)
    s = rep(s, 'on an Unmanaged engine (Planned)</h2>', 'on an Unmanaged engine (Beta)</h2>', f)
    return set_cap(s, HEADER_CAP, f)
def e_history(s, f):
    s = rep(s, '<span class="sub"><span class="hm">%s</span></span><span class="sub"><span class="hm" style="color:var(--t2)">Ran on Kiro. Orbyn cannot ask before Kiro acts.</span></span>' % BR,
            '<span class="sub"><span class="hm">%s</span><span class="hm" style="color:var(--t1)">Ran on Kiro. Orbyn cannot ask before Kiro acts.</span></span>' % BR, f)
    s = rep(s, 'on an Unmanaged engine (Planned)</h2>', 'on an Unmanaged engine (Beta)</h2>', f)
    return set_cap(s, HISTORY_CAP, f)
OLDLEAD = 'Waits on an app PR: the service is ready, the web does not draw it yet (Lead ruling, pass 326; Engineering 2 builds it). Planned.'
NEWLEAD = 'Not for the beta: the service is ready, the web does not draw it yet (Lead ruling, pass 326) (Eng 2: no add-lane route; parked, Lead ruling). Planned.'
def e_label(s, f):
    s = rep(s, OLDLEAD, NEWLEAD, f)
    return rep(s, '</p><div class="stage">', ' ' + PIN + '</p><div class="stage">', f)

FRAMES = [('tc-denied-resolved', e_denied), ('tc-side-needs-you', e_side), ('engine-picker-welcome-agents', e_welcome),
          ('engine-picker-thread-header', e_header), ('engine-picker-thread-history', e_history),
          ('acp-status-crew-reviewer-picker', e_label), ('acp-status-crew-reviewer-picker-narrow', e_label)]

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0; todo = []
    for fid, fn in FRAMES:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        if sha(sec) != SHA[fid]: fail('%s: section differs from the one this pass was written for' % fid)
        todo.append((fid, fn))
    if done == len(FRAMES): print('Pass 363: already applied'); return
    if done: fail('partly applied')
    for fid, fn in todo:
        p, m = find(pages, fid)
        pages[p] = pages[p][:m.start()] + fn(m.group(0), fid) + pages[p][m.end():]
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
