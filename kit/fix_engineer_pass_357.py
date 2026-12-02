#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 357: built frames still labelled Planned: Kiro and Codex signed out (redrawn as built, stay Planned), the engine picker open and narrow frames, the project default and Maintenance app updates (Beta). Idempotent; --dry-run; --out-page1/--out-page2."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 357 (app origin/main e306c7492).'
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
def fail(m): print('Pass 357: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

PADM = '<div class="pad" style="gap:0px">'
PADE = '</div></div></div></div></main>'
def swap_pad(sec, sha, body, fid):
    if sec.count(PADM) != 1 or sec.count(PADE) != 1: fail(fid + ': pad markers')
    a = sec.index(PADM) + len(PADM); b = sec.rindex(PADE)
    if hashlib.sha256(sec[a:b].encode()).hexdigest()[:16] != sha: fail(fid + ': the stage differs from the one this pass was written against')
    return sec[:a] + body + sec[b:]

def set_caption(sec, start, text, fid):
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    old = sec[a:pe]
    if not old.startswith(start): fail(fid + ': caption starts differently')
    pins = re.search(r'((?: Pass \d+ \(app origin/main [0-9a-f]+\)\.)*)\s*$', old).group(1)
    return sec[:a] + text + pins + ' ' + PIN + sec[pe:]

def svg(i, cls='ic sm'): return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)
BE = '<span class="sbb-label">Beta</span>'
PL = '<span class="sbb-label">Planned</span>'
PLAN = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
SM = '<small style="white-space:normal;overflow:visible;text-overflow:clip">'
COL = '<span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">'
CODEMODE = ('<div class="grp" style="padding:18px 0 4px">Code Mode' + PLAN + '</div>'
  '<div class="srow"><div class="lab2"><b>Use Code Mode</b><small>Lets this engine write one short script that calls many Orbyn tools. Every call in the script still asks as usual.%s</small></div><span class="tgl" role="switch" aria-checked="false"></span></div>'
  '<div class="srow" style="min-height:0"><div class="lab2"><small>Off by default. The three tools are not listed to this engine.</small></div></div>')
MODELS = '<div class="grp" style="padding:18px 0 4px">Models</div><div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Sign in to see the models this account can use.</span></div>'
COPY = '<span class="icb" role="button" aria-label="Copy sign-in command" title="Copy sign-in command">' + svg('i-copy', 'ic') + '</span>'

def login(cmd): return ('<div class="srow"><div class="lab2"><b>Login</b><small>Not signed in</small></div><span class="mono t2" style="font-size:11.5px">' + cmd + '</span>' + COPY + '<span class="ghost sm">Check again</span></div>')

KIRO = (
  '<div class="banner err" style="margin:6px 0">' + svg('i-alert') + "<div>Kiro isn't signed in. Run kiro-cli login, then try again.</div>" + '<div class="end"><span class="ghost sm" role="button">Check again</span></div></div>'
  '<div class="srow"><div class="lab2"><b>Version</b><small>Unknown</small></div><span class="ghost sm">Check for update</span></div>'
  + login('kiro-cli login') +
  '<div class="srow"><div class="lab2"><b>Location</b><small><span class="pd-ex">/usr/local/bin/kiro-cli</span></small></div></div>'
  + CODEMODE % '' + MODELS +
  '<div class="srow"><div class="lab2"><b>Remove</b><small>Removes this engine from Orbyn. Its sign-in and sessions stay with the engine.</small></div><span style="color:var(--red)">Remove…</span></div>')

CODEX = (
  '<div class="srow"><div class="lab2"><b>Version</b><small>0.166.0</small></div><span class="ghost sm" role="button">Check for update</span></div>'
  + login('codex login') +
  '<div class="srow"><div class="lab2"><b>Location</b><small><span class="pd-ex">/usr/local/bin/codex</span></small></div></div>'
  + CODEMODE % ' Codex also has its own code mode. Both work, and neither needs the other.' + MODELS +
  '<div class="srow" style="margin-top:14px"><div class="lab2"><b>Send feedback</b><small>About this provider in Orbyn</small></div><span class="ghost sm" role="button">Open</span></div>')

INH = '<span class="inh" title="Set for this project" aria-label="Set for this project">' + svg('i-layers') + '</span>'
PROJECT = (
  '<div class="srow"><div class="lab2"><b>Default model</b><small>Overrides General</small></div><span style="display:inline-flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end">'
  + INH + INH + '<span class="sel">Default' + svg('i-down') + '</span><span class="st"><i class="sd"></i>Unmanaged</span><span class="st"><i class="sd"></i>Not verified</span><span class="ghost sm">Automatic</span><span class="ghost sm">Inherit</span></span></div>'
  '<div class="srow" style="min-height:0"><div class="lab2"><small>Orbyn cannot ask before Kiro acts. New threads on it carry no access control.</small></div></div>')

# the picker rows: a signed-out row loses its Planned chip; a failed row loses Check again and the Planned chip and gains the sentence's end
SO_OLD = COL + '<span class="st "><i class="sd"></i>Signed out</span><span class="st planned">Planned</span></span>'
SO_NEW = COL + '<span class="st "><i class="sd"></i>Signed out</span></span>'
GLM_OLD = (SM + "Couldn't run GLM. The agent did not answer its handshake.</small></span>" + COL + '<span class="st err"><i class="sd"></i>Start failed</span><span class="ghost sm" role="button">Check again</span><span class="st planned">Planned</span></span>')
GLM_NEW = (SM + "Couldn't run GLM. The agent did not answer its handshake. Open Settings > Providers to start it.</small></span>" + COL + '<span class="st err"><i class="sd"></i>Start failed</span></span>')

C_KIRO = ("Needs a signed-in provider: Planned. Kiro signed out, drawn as the app's provider page draws it (ProviderDetail.tsx). The service's own sentence, "
  "“Kiro isn't signed in. Run kiro-cli login, then try again.”, shows alone in the red banner above the rows (line 124 reads start_issue.message, with no path before it) and the banner has Check again. "
  "Version reads Unknown with Check for update, no note and no status chips. Login reads Not signed in with the command, a copy button and Check again. Then come Location, a Code Mode group with its Planned pill (off and not pressable until the service offers it), "
  "Models (“Sign in to see the models this account can use.”) and Remove. "
  "Test: ProviderModels.test.tsx ‘shows only the service's sentence for a failed or signed-out start, not the path before it’ renders ProviderDetail with a failed start issue (“Couldn’t run Kiro. The program exited with code 1.”) on a Claude engine and asserts the banner text, no path in it and Check again in it. "
  "It does not render a signed-out Kiro, and no test renders this page's Version, Login, Models or Remove rows for Kiro. "
  "Why it stays Planned: the beta opens a provider page only for Claude, Codex and OpenCode (providerDetailFamily.ts); ProviderStates.test.tsx ‘keeps a non-beta detail closed even when older catalog data says it opens’ keeps such a row closed, and its signed-out ACP row (‘says Signed out once for a signed-out ACP engine, with its sign-in command’) is not openable. "
  "The list row of this state is built: acp-status-list-signed-out-narrow. "
  "Not for the beta (drawn here before, not built): a note under the Version row, the Unmanaged and Not verified chips on the Version row, the “Orbyn has not seen kiro-cli launch” banner and the “What it can do” row. Values are samples.")

C_CODEX = ("Needs a signed-in provider: Planned. Codex signed out, drawn as ProviderDetail.tsx draws a built-in native engine. Version reads 0.166.0 with Check for update. Login reads Not signed in with codex login, a copy button and Check again (a logged-out engine shows its sign-in command). "
  "Then come Location, a Code Mode group with its Planned pill, Models (“Sign in to see the models this account can use.”) and a group with Send feedback, the row only Codex has (hasFeedback). There is no Remove: a native engine has none. There is no banner, since Codex has no start issue here. "
  "No Engine host group: the service reports no host row for Codex (the core has no Codex slot on the host, app #1150), and EngineHostProviders.test.tsx ‘changes nothing on a detail page while no host is reported’ asserts the Codex page draws no Engine host group and no API key storage while no host is reported (it renders the mock service's Codex, not a signed-out one). "
  "Why it stays Planned: no test renders Codex's page signed out. The nearby tests cover other surfaces: ProviderStates.test.tsx ‘shows Signed out for a signed-out engine even with no sign-in command’ and ‘says Signed out once for a signed-out ACP engine, with its sign-in command’ are list rows, and ProviderFeedback.test.tsx ‘shows the terminal sign-in an ACP agent named, and nothing when it named none’ asserts the command and Copy sign-in command on an OpenCode page. "
  "Not for the beta (drawn here before, not built): the Planned chip beside the title, the Engine host group with State Not started, and the note under Models; host-codex-differences draws what the host path would change. Values are samples.")

CAP_PICK_TAIL = ("Built (acpPickerStates.tsx): a Signed out or Start failed state row sits in the slot where the models would be, with the service's own sentence, the state word and the state chip, and no button, because the service has no engine start route; a Start failed sentence ends with “Open Settings > Providers to start it.”; "
  "Not installed keeps its gap row, the Not found chip and Check again; Unmanaged then Not verified follow the name, and Kimi Code, which asks, has Not verified alone. "
  "Since app #1245 the Claude engine is drawn as two sections, Claude (SDK) and Claude (CLI), each with its state word and helper line, and the picker is %s px wide while Claude is listed. ")

C_OPEN = ("Beta (jsdom-tested; ModelPickerAcpStates.test.tsx: ‘draws Signed out, Start failed and Not verified rows for ACP engines (frame acp-status-picker-states)’). One picker, the other half of acp-status-picker-states: the same state rows on other engines, so that with it every engine shows in two states. "
  "Rows: Kiro ready (its model row, Default, with kiro-cli under it), Factory Droid Signed out with no command, Kimi Code Signed out with kimi login, Oh My Pi Not installed, GLM Start failed (“The agent did not answer its handshake”). "
  + CAP_PICK_TAIL % '480' +
  "The test asserts these with other engines: Signed out with a command (Kiro) and without one (GLM), three Start failed rows with the full sentence, Not installed with Not found, Unmanaged and Not verified on the right headings with Not verified waiting for the service's list, no button on a state row, and no model listed for a state engine. "
  "No test renders this engine-to-state assignment, and none asserts the line under Default on a ready row. Earlier versions of this frame drew a Planned chip on the state rows and Check again on Start failed; the build draws neither. Nothing here is Not for the beta. Code read (app origin/main e306c7492): ModelPicker.tsx, acpPickerStates.tsx.")

C_NARROW = ("Beta (jsdom-tested; ModelPickerAcpStates.test.tsx: ‘draws the same rows at 640 px, with a mix of states (frame acp-status-picker-states-narrow)’). At 640 px the picker is 320 px wide. The chip row stays on one line and scrolls sideways, so the visible Unmanaged word on a chip is cut with its chip and the full name stays in the chip's accessible name; under each engine's name the labels wrap and the state chip moves under the sentence. The list scrolls. "
  "The jsdom test sets the viewport width but does not measure the wrapping or the scrolling. Rows: Kiro ready (Default, with kiro-cli under it), Factory Droid Signed out with no command, GLM Start failed (“The agent did not answer its handshake”); the same state rows as engine-picker-open-states. "
  + CAP_PICK_TAIL % '320' +
  "The test asserts Oh My Pi Signed out with no command, Mistral Vibe Start failed with the full sentence, Kiro Not installed, and the ready engines listing their model; it does not render this engine-to-state assignment and does not assert the line under Default on a ready row. Earlier versions of this frame drew a Planned chip on the state row and Check again on Start failed; the build draws neither. Nothing here is Not for the beta. Code read (app origin/main e306c7492): ModelPicker.tsx, acpPickerStates.tsx.")

C_PROJECT = ("Beta (jsdom-tested; ProjectModelDefaults.test.tsx: ‘draws Unmanaged and Not verified with the reason for an Unmanaged project default’). Settings · Projects · Default model, for a project whose own default is Kiro, an engine the service says Orbyn cannot ask. The row opens the same picker as the composer (engine-picker-open-unmanaged, acp-status-picker-states). "
  "Built beside the picker button: the Unmanaged and Not verified chips, in that order, and the sentence under the row, “Orbyn cannot ask before Kiro acts. New threads on it carry no access control.” The test asserts the button, the two chips in that order, the sentence, and that opening and reading write nothing. "
  "Also built in the row and not asserted by that test: the description “Overrides General” (the project-scoped one), the two “Set for this project” layer buttons, and Automatic and Inherit; ‘inherits the whole tuple together while Automatic sets every key explicitly’ presses Inherit and Automatic on a Codex default, and ‘draws no Unmanaged words for a managed project default’ and ‘removes the Unmanaged words when the picker changes the default to a managed engine’ cover the other side. "
  "The frame draws this row only; the Effort and options row and the rest of the Projects page are not drawn. Default is a sample model name (the test's model is named kiro-default), and the button also carries the engine's glyph, not drawn. The default may be an Unmanaged engine; only Crew's writers refuse one. Code read (app origin/main e306c7492): ProjectModelDefaults.tsx.")

C_MAINT = ("Beta (jsdom-tested; MaintenanceStates.test.tsx: ‘shows Stable as the only live update track, with Nightly dimmed and Planned’: Stable is checked with “Tested releases. Recommended.”, Nightly is unchecked, aria-disabled and carries Planned, and the Version row reads “0.42.1 · up to date”; "
  "‘shows the Checking… spinner in place of the check button while a check is running’ presses Check for updates; App.test.tsx ‘checks from Settings without applying anything’ presses it and turns Background checks off). "
  "Built as drawn (Maintenance.tsx): Version with Check for updates, the Update track and Background checks, in that order, under App updates. Stable is the track a build follows (Current); Nightly is dimmed and Planned until the release feed carries one, so there is nothing to switch to (see Update tracks). An update downloads in the background and asks to restart. "
  "Not asserted: the “Applies to this computer” line (SettingsPage.tsx), the “Look for updates while the app runs” description of Background checks, and the group's heading. The real page draws Diagnostics, Cleanup and the other groups above App updates; this frame draws App updates only. "
  "Nightly stays Planned inside the frame. Not for the beta: a build that follows Nightly (update-tracks-switch, update-tracks-nightly, update-tracks-back). "
  '<span class="sbb-note">The unsigned beta has no update feed: the app says “Updates aren’t set up for this build.” in Maintenance and “This build has no update channel.” where it cannot restart. This frame is the build that has a feed; the unsigned beta has none.</span>')

H = {  # id -> (old h2 tail, new h2 tail)
  'engine-picker-open-states': ('Engine picker: Unmanaged, signed out, not installed and start failed (Planned)</h2>', 'Engine picker: Unmanaged, signed out, not installed and start failed' + BE + '</h2>'),
  'engine-picker-open-narrow': ('Engine picker in a narrow window: Unmanaged and start states (Planned)</h2>', 'Engine picker in a narrow window: Unmanaged and start states' + BE + '</h2>'),
  'engine-picker-project-default': ('Settings · Projects: the project default engine (Planned)</h2>', 'Settings · Projects: the project default engine' + BE + '</h2>'),
  's-x-maint-updates': ('Settings · Maintenance: app updates' + PL + '</h2>', 'Settings · Maintenance: app updates' + BE + '</h2>'),
}
IDS = ['engine-new-kiro-signed-out', 'engine-acp-codex-signed-out', 'engine-picker-open-states', 'engine-picker-open-narrow', 'engine-picker-project-default', 's-x-maint-updates']

def edit(sec, fid):
    if fid in H: sec = rep(sec, H[fid][0], H[fid][1], fid)
    if fid == 'engine-new-kiro-signed-out':
        sec = swap_pad(sec, 'a4dbdacb25b01a13', KIRO, fid)
        sec = set_caption(sec, 'Needs a signed-in provider: Planned. Kiro is signed out.', C_KIRO, fid)
    elif fid == 'engine-acp-codex-signed-out':
        sec = swap_pad(sec, '4ef8a62622535ac9', CODEX, fid)
        sec = rep(sec, '<span class="st planned" style="margin-left:10px">Planned</span>', '', fid)
        sec = set_caption(sec, 'Needs a signed-in provider: Planned. Codex reports it is not signed in', C_CODEX, fid)
    elif fid == 'engine-picker-open-states':
        sec = rep(sec, SO_OLD, SO_NEW, fid, 2)
        sec = rep(sec, GLM_OLD, GLM_NEW, fid)
        sec = set_caption(sec, 'Needs a signed-in provider: Planned. One picker, every state of an engine row', C_OPEN, fid)
    elif fid == 'engine-picker-open-narrow':
        sec = rep(sec, SO_OLD, SO_NEW, fid)
        sec = rep(sec, GLM_OLD, GLM_NEW, fid)
        sec = set_caption(sec, 'Needs a signed-in provider: Planned. At 640 px the picker is 320 px wide.', C_NARROW, fid)
    elif fid == 'engine-picker-project-default':
        sec = swap_pad(sec, '42d44fb5661d9c50', PROJECT, fid)
        sec = set_caption(sec, 'Needs a signed-in provider: Planned. Settings · Projects · Default model', C_PROJECT, fid)
    elif fid == 's-x-maint-updates':
        sec = set_caption(sec, 'Waits on an app PR: Version, Check for updates', C_MAINT, fid)
    return sec

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 357: already applied'); return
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
