#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 356: five built frames that were labelled Planned: codemode-paused-completed, codemode-setting-not-offered, s-x-about, profile-picker-crew, update-sources.
Each stage is made to draw what the build draws and each caption cites the test titles. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 356 (app origin/main e306c7492).'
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
def fail(m): print('Pass 356: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

BE = '<span class="sbb-label">Beta</span>'
PINS = re.compile(r'(?: Pass \d+ \(app origin/main [0-9a-f]+\)\.)+$')

def caption(sec, fid, starts, must, new):
    """Replace the whole caption (keeping its earlier pass pins); fail unless it starts and contains what was read."""
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    old = sec[a:pe]
    if not old.startswith(starts): fail('%s: caption does not start with %r' % (fid, starts))
    for s in must:
        if s not in old: fail('%s: caption lacks %r' % (fid, s))
    m = PINS.search(old)
    return sec[:a] + new + (m.group(0) if m else '') + sec[pe:]

E = {}

# 1. codemode-paused-completed: the stage already draws the build; the caption said the wait time was not recorded.
PL_ST = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
def e_paused(sec, fid):
    sec = rep(sec, PL_ST, BE, fid)
    return caption(sec, fid, 'Needs owner decision: When the resumed run finishes',
        ['waited_ms is null', 'Code Mode itself is built', 'ORBYN_CODE_MODE'],
        'Beta (jsdom-tested against the mock service, web/src/features/codemode/RunBlock.test.tsx: ‘says how long a run waited for a person and that it was resumed’ opens a completed run with one resume and a recorded wait of 52 seconds and expects the row to read 1m 04s, the Run ID line to say “resumed once” and the footer to say “waited 52s for you”; ‘shows the run id, the script excerpt, the calls, the logs, the result and the footer’ covers the Run ID line, the five-line script excerpt with “Show all 12 lines” and its sha256, the Calls group, Logs, Result, Completed and the Raw result button). '
        'When the resumed run finishes, the block reads as any completed run with one more part in the footer, in this order: Completed, the time, the number of calls, then “waited 52s for you”. The part is drawn only when the run record carries a wait above zero (RunBlock.tsx, the completed branch of Footer). The service records it: waited_ms adds up the person’s approvals and survives a pause (crates/orbyn-core/src/crew/tests/code_mode_cancel.rs, waited_ms_sums_two_approvals_and_survives_a_pause). The reply the engine reads is status completed with the result. '
        'What the tests do not assert: the frame draws six calls and its own script, the tests use three calls, so the six-call list and “6 calls” in the footer are the same component with other sample data, not a tested string. '
        'Code Mode itself is built: core has orbyn_code_run, orbyn_code_search and orbyn_code_describe, and the service offers them only when it runs with the ORBYN_CODE_MODE flag set (it is off unless set) and the engine’s own switch in Settings › Providers is turned on (it is off by default); so Code Mode is on behind a switch in this build.')
E['codemode-paused-completed'] = e_paused

# 2. codemode-setting-not-offered: the stage already draws the build (switch off and frozen, the Planned pill the app itself draws, no error).
def e_notoffered(sec, fid):
    sec = rep(sec, PL_ST, BE, fid)
    return caption(sec, fid, 'Needs owner decision: When the service runs without Code Mode',
        ['code_mode_switch.rs::with_code_mode_off_every_client_route_is_not_offered', 'This is how the setting reads until the service flag is on'],
        'Beta (jsdom-tested, web/src/features/codemode/CodeModeSetting.test.tsx: ‘is not offered when the service answers 404: switch off and frozen, Planned stays, no error, nothing written’, ‘goes back to not offered, with no error, when the write itself answers 404’ and ‘keeps the Planned pill and a frozen switch until the service has answered the read’). '
        'When the service runs without Code Mode (ORBYN_CODE_MODE unset) every client route (the setting, a thread’s runs and a run) answers 404 “code mode not found” (crates/orbynd/tests/code_mode_switch.rs, with_code_mode_off_every_client_route_is_not_offered) and the app reads that as “not offered”: the switch is off and cannot be pressed, nothing is written, and nothing shows an error. The small Planned pill beside the Code Mode group is the app’s own pill (CodeModeSetting.tsx draws it until the service has answered the read with a value), not this frame’s label. '
        'The stage draws the Claude Code engine, so the description has no Codex sentence; for a Codex engine the same row adds “Codex also has its own code mode. Both work, and neither needs the other.” (‘adds Codex’s own code mode to the description for a Codex engine’). The rest of the Providers page around the group is not part of this component and is not asserted here. This is how the setting reads until the service flag is on.')
E['codemode-setting-not-offered'] = e_notoffered

# 3. s-x-about: draw the Third-party notices row as Not for the beta; the label becomes Beta.
def e_about(sec, fid):
    sec = rep(sec, '<h2>Settings · About: platform, triage and licences</h2>', '<h2>Settings · About: platform, triage and licences' + BE + '</h2>', fid)
    sec = rep(sec, '<b>Third-party notices</b><span class="st planned"><i class="sd"></i>Planned</span>', '<b>Third-party notices</b><span class="st"><i class="sd"></i>Not for the beta</span>', fid)
    return caption(sec, fid, 'Needs owner decision: Planned. Built and tested (app pull request #2296',
        ['Third-party notices row', 'The failed-start state is s-x-about-triage-error'],
        'Beta (jsdom-tested, web/src/features/settings/sections/DesignSections.test.tsx: ‘starts triage by opening a draft holding the playbook, and sends nothing’ (the description is shown, Start triage puts the playbook in the new-thread draft, and nothing is written), ‘says why triage couldn’t start and opens no draft’, ‘opens the licence lists from About and narrows them by package name’, ‘lists the installed agent CLIs and their versions on About’ (“Claude Code 2.1.318 · Codex 0.98”), ‘leads the About card with the 40 px mark tile, not a lettered placeholder’ and ‘lists the five About rows the design draws, and the orbyn.dev link, with no platform line’, whose title predates the Platform row: it asserts the card heading, the rows Check for updates automatically, Agent CLIs and Open-source licences, and the orbyn.dev description and its Open link to https://orbyn.dev; and web/src/features/settings/sections/AboutPlatform.test.tsx: ‘draws macos as macOS’, ‘draws windows as Windows’, ‘draws linux as Linux’, ‘draws an unknown platform as text, never as markup’, ‘caps a very long unknown platform’, ‘draws no Platform row before the info is read’ and ‘keeps the logo card beside the row’). '
        'The page draws, in this order (AboutSection.tsx): the card “Orbyn Engineering {version}” with the 40 px mark, Platform (macOS, Windows or Linux from GET /api/info, which reports the OS name only; an unknown value is drawn as text capped at 80 characters; no row until the info is read), Check for updates automatically, Agent CLIs with Check, Triage a problem with Start triage, Open-source licences with View, and orbyn.dev with Open. Triage a problem starts a thread with a support playbook for this version; nothing is sent until you send it. Open-source licences opens the list. The failed-start state is s-x-about-triage-error. '
        'What no web test asserts: the order of the rows, the state of the automatic-check switch, and what the Check button does. '
        'Not for the beta: the Third-party notices row between Open-source licences and orbyn.dev, with “Terminal completions use open command specs (MIT).” and View. The app has no such row (see s-about-notices); the stage keeps it so the design is not lost, and tags it.')
E['s-x-about'] = e_about

# 4. profile-picker-crew: the build opens this dialog only from a terminal block (BlockCard), always with the block's goal, brief and evidence chip.
def e_crew(sec, fid, pages):
    sec = rep(sec, '<h2>Crew: the Start a crew dialog</h2>', '<h2>Crew: the Start a crew dialog' + BE + '</h2>', fid)
    _, m = find(pages, 'block-start-crew')
    bs = m.group(0)
    b0 = bs.index('<div class="stage">'); b1 = bs.rindex('</section>')
    s0 = sec.index('<div class="stage">'); s1 = sec.rindex('</section>')
    stage = bs[b0:b1]
    if 'aria-label="Start a crew"' not in stage or 'Secrets are hidden before this is sent.' not in stage: fail(fid + ': block-start-crew stage is not the dialog')
    sec = sec[:s0] + stage + sec[s1:]
    return caption(sec, fid, 'Needs owner decision: Planned. The Start a crew dialog without a terminal block',
        ['Reassign engine', 'crew-budget-start'],
        'Beta (jsdom-tested, web/src/features/crew/brief/StartCrewDialog.test.tsx: ‘sends the chosen profile’ (with profiles offered the Profile select lists the service’s profiles, here Night shift, and the start request carries the chosen id), ‘hides the Profile row when the service does not offer profiles’, ‘prefills the goal and brief from the failed command and names the evidence’ (Goal, Brief, the evidence chip, “Secrets are hidden before this is sent.”, the Preview label with “Workers run as you, with your machine’s permissions.”, Cancel and Start crew) and ‘sends project, goal, brief and evidence ids only, with no profile when none was chosen’). '
        'The stage now draws what the build draws: the dialog the terminal block opens (block-start-crew), in this order: Goal, Brief, the evidence chip with its remove button, “Secrets are hidden before this is sent.”, Profile (starting on No profile), the Preview line, Cancel and Start crew. Profile is a native select and appears only when the service offers profiles; once a profile is chosen the dialog adds one line under it describing that profile. The tests choose a profile and read the request; they do not assert that the closed select reads No profile when the row is shown. The dialog has no Budget or Autopilot row: the route that starts a crew from a brief takes only the goal, the brief, the evidence and the profile. A task on the Taskboard can still be given another profile (Reassign engine). Crew Designs’ budget dialog (crew-budget-start) is separate. '
        'Not for the beta: opening this dialog from the Crew page or the composer with no terminal block, which an earlier version of this frame drew. The build opens it only from a terminal block’s Start a crew with this brief button (BlockCard.tsx), always with that block’s goal, brief and evidence.')
E['profile-picker-crew'] = e_crew

# 5. update-sources: the pill names its sources today, in the order App, Engines, Library, with the 16 px mark.
def pill(label, aria, text):
    return ('<figure class="source-sample"><figcaption>%s</figcaption><div class="app"><button class="pillx" type="button" aria-label="%s">'
            '<svg class="mk" width="16" height="16" aria-hidden="true" style="color:inherit"><use href="#m-eng-16"/></svg><span>%s</span></button>'
            '<div class="nav"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div></figure>') % (label, aria, text)
NOPILL = ('<figure class="source-sample"><figcaption>No update channel · No other updates</figcaption><div class="app"><div class="nav">'
          '<svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div></figure>')
def e_sources(sec, fid):
    sec = rep(sec, '<h2>Sidebar updates by source (Planned)</h2>', '<h2>Sidebar updates by source' + BE + '</h2>', fid)
    sec = rep(sec, '#update-sources .pillx .usrc{white-space:nowrap}\n', '', fid)
    g0 = sec.index('<div class="source-grid"'); g1 = sec.index('</div>\n<p class="note">')
    grid = sec[g0:g1]
    if grid.count('<figure class="source-sample"') != 7: fail(fid + ': expected 7 samples, found %d' % grid.count('<figure class="source-sample"'))
    new = ('<div class="source-grid" aria-label="Sidebar foot in each state">'
           + pill('Configured desktop · App, engine and library', 'Updates available: 1 app, 1 engine, 1 Skills library', 'App 1 · Engines 1 · Library 1') + '\n'
           + pill('No update channel · Engine and library', 'Updates available: 1 engine, 1 Skills library', 'Engines 1 · Library 1') + '\n'
           + NOPILL + '\n'
           + pill('An app update this build can’t apply · No count (a server, or runs still active)', 'App update', 'App update') + '\n')
    sec = sec[:g0] + new + sec[g1:]
    n0 = sec.index('<p class="note">'); n1 = sec.index('</p>', n0)
    if 'Omit zero sources.' not in sec[n0:n1]: fail(fid + ': note changed')
    sec = sec[:n0] + ('<p class="note">Each excerpt is the sidebar foot at 224px (the default width; the sidebar runs from 180 to 420px). The pill lists only the sources that have an update, in the order App, Engines, Library, with the 16 px Orbyn mark before the names, and opens the Update everything dialog. '
        'The Skills library counts once and each engine with an update once. App appears only for an available app release this build can apply, so a build without an update channel never counts the app. With only an app update that cannot be applied here (a server, or a desktop whose runs are still active) the pill has no count and reads App update; the dialog keeps its reason. '
        'The pill has a minimum height of 28px, not a fixed one (shell.css, .update-pill), so it can grow to a second line; no web test measures that, so no narrow sample is drawn. Counts above one (Engines 2, “2 engines” in the spoken label) and the App-only and Engines-only pills come from the same code, but no test asserts them, so they are not drawn. Updating n/m and Update failed use the same pill.') + sec[n1:]
    return caption(sec, fid, 'Needs owner decision: Planned, proposed for #537.',
        ['names nothing', 'grows to a second line'],
        'Beta (jsdom-tested, web/src/app/App.test.tsx, describe “updates”: ‘marks the pill with the 16 px mark and gives only the app row a 28 px tile’ finds the pill named “Updates available: 1 app, 1 engine, 1 Skills library”, expects the text “App 1 · Engines 1 · Library 1” and the 16 px mark; ‘labels the library and engine notices when the app has no channel’ expects the name “Updates available: 1 engine, 1 Skills library” and the text “Engines 1 · Library 1” with no Orbyn Engineering row in the dialog; ‘offers no app update without a channel, even if a previous version check is still present’ expects no pill; ‘reads App update when only an app update exists that this build cannot apply’ and ‘reads App update in server mode when the manual release is the only update’ expect a button named and reading “App update”; ‘shows the button only when something is available’; the tests open the Update everything dialog by clicking the pill). '
        'Today’s pill already names its sources: N counts each engine with an update, the Skills library when it is behind, and the app only when it can be applied here, and the label reads them as App, Engines, Library. This frame used to say the pill names nothing and to propose it; that was wrong, and the stage is now redrawn from the build.')
E['update-sources'] = e_sources

IDS = list(E)

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = E[fid](sec, fid, pages) if fid == 'profile-picker-crew' else E[fid](sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 356: already applied'); return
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
