#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 390: redraw 7 stages to the build and flip them to Beta with the test titles (app origin/main 99fdc02a6). Idempotent; --dry-run; --out-page1/--out-page2."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 390 (app origin/main 99fdc02a6).'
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
def fail(m): print('Pass 390: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
import html as _h
DATA = json.loads(r'''{"preview-more-menu": {"tests": [["web/src/features/panels/browser/BrowserPanel.more.test.tsx", "preview-more-menu: lists the menu's items in order, plain, with the last two in the danger colour and no Open DevTools"]]}, "provider-opencode": {"tests": [["web/src/features/settings/providers/ProviderModels.test.tsx", "provider-opencode: draws the older OpenCode with its limited-support banner above version, login, location, models and the Crew tier mapping"]]}, "s-x-inherit": {"tests": [["web/src/features/settings/rows/PreferenceRows.test.tsx", "s-x-inherit: keeps an equal-valued explicit override resettable and explains all three layers"]]}, "s-x-instance-editor-args": {"tests": [["web/src/features/settings/providers/ProviderInstanceFrames.test.tsx", "s-x-instance-editor-args: an instance that runs as a command also has Arguments, added after the command every time"]]}, "s-x-provider-add": {"tests": [["web/src/features/settings/providers/ProviderFrames.test.tsx", "s-x-provider-add: the Add provider dialog offers what was found, the ACP registry and a local command, with Cancel and Continue"]]}, "s-x-provider-states": {"tests": [["web/src/features/settings/providers/ProviderFrames.test.tsx", "s-x-provider-states: while the engines are read the list says it is loading"], ["web/src/features/settings/providers/ProviderFrames.test.tsx", "s-x-provider-states: with no engines the list says No providers yet and offers Add provider and the ACP registry"], ["web/src/features/settings/providers/ProviderFrames.test.tsx", "s-x-provider-states: offline, the list says the versions are from the last check and offers Check again, and keeps its rows"]]}, "s-x-source-states": {"tests": [["web/src/features/settings/sections/SettingsScopedFrames.test.tsx", "s-x-source-states: scanning, no hosts, a failed check and offline each say so in their own words"]]}}''')
EDITS = json.loads(r'''[["preview-more-menu", "Appearance, Hide device toolbar, Float over chat", "Appearance, Show device toolbar, Float over chat"], ["preview-more-menu", "role=\"menuitem\" tabindex=\"0\">Hide device toolbar<span class=\"k\"></span>", "role=\"menuitem\" tabindex=\"0\">Show device toolbar<span class=\"k\"></span>"], ["preview-more-menu", "aria-haspopup=\"menu\" aria-label=\"More\" title=\"More\">", "aria-haspopup=\"menu\" aria-label=\"More page actions\" title=\"More page actions\">"], ["provider-opencode", "the app has no Limited support label on the detail page and no Crew tier mapping row, so that row, a link to Settings › Crew, is Planned. No other row", "the app has no Limited support label on the detail page. While Crew is on, the Crew tier mapping row below the models points to Settings › Crew with an Open Settings › Crew button. No other row"], ["provider-opencode", "<span class=\"ghost sm\">Open Settings › Crew</span><span class=\"st planned\"><i class=\"sd\"></i>Planned</span>", "<span class=\"ghost sm\">Open Settings › Crew</span>"], ["s-x-inherit", "or Default. Only settings", "or Default. Choosing the icon opens a list of the layers, Project, Environment and Default, each with its value and a tick on the one in use; a row set for this project also has an Inherit button that goes back to the inherited value. Only settings"], ["s-x-inherit", "<span class=\"inh\" title=\"Set for this project\" aria-label=\"Set for this project\"><svg class=\"ic sm\"><use href=\"#i-layers\"/></svg></span><span class=\"tin mono\"", "<span class=\"inh\" title=\"Set for this project\" aria-label=\"Set for this project\"><svg class=\"ic sm\"><use href=\"#i-layers\"/></svg></span><span class=\"ghost sm\" title=\"Reset to inherited value\" aria-label=\"Reset Branch prefix to default\">Inherit</span><span class=\"tin mono\""], ["s-x-inherit", "<span class=\"inh\" title=\"From this device\" aria-label=\"From this device\"><svg class=\"ic sm\"><use href=\"#i-layers\"/></svg></span><span class=\"tgl on\"></span>", "<span style=\"position:relative;display:inline-flex\"><span class=\"inh\" title=\"Set for this project\" aria-label=\"Set for this project\" aria-expanded=\"true\"><svg class=\"ic sm\"><use href=\"#i-layers\"/></svg></span><div class=\"menu\" role=\"dialog\" aria-label=\"Automatically pull\" style=\"right:-108px;top:24px;width:240px\"><div class=\"mi\" aria-current=\"true\" style=\"justify-content:space-between;background:var(--sel);color:var(--t1)\"><span>Project</span><span style=\"display:inline-flex;align-items:center;gap:6px\">On<svg class=\"ic sm\"><use href=\"#i-check\"/></svg></span></div><div class=\"mi\" style=\"justify-content:space-between\"><span>Environment</span><span>On</span></div><div class=\"mi\" style=\"justify-content:space-between\"><span>Default</span><span>Off</span></div></div></span><span class=\"ghost sm\" title=\"Reset to inherited value\" aria-label=\"Reset Automatically pull to default\">Inherit</span><span class=\"tgl on\"></span>"], ["s-x-instance-editor-args", "have an Arguments field, added after the command every time.", "have an Arguments field, added after the command every time, and call the path field Executable."], ["s-x-instance-editor-args", "<h4>Edit Goose</h4>", "<h4>Edit Goose · Goose</h4>"], ["s-x-instance-editor-args", "<label>Binary path</label>", "<label>Executable</label>"], ["s-x-provider-add", "lists what Orbyn found on this computer and the ACP registry underneath. Choosing one opens the instance editor with its path filled in.", "lists what Orbyn found on this computer, then the ACP registry and a local ACP command. Choosing a found agent opens the instance editor with its path filled in; the registry choice opens the registry."], ["s-x-provider-add", "<b>Another agent from the ACP registry</b><small>Opens the registry</small></div></div>", "<b>Another agent from the ACP registry</b><small>Opens the registry</small></div></div><div class=\"choice\"><span class=\"radio\" style=\"margin-top:3px\"></span><div><b>A local ACP command</b><small>Runs a program you point to</small></div></div>"], ["s-x-provider-states", "Providers · loading</span></div>", "Providers · loading</span></div><span role=\"status\" style=\"position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap\">Loading providers</span>"], ["s-x-provider-states", "Offline is this device having no network;", "Offline is this device having no network, and the one Claude engine keeps its two rows, Claude (SDK) and Claude (CLI);"], ["s-x-provider-states", "<div class=\"app\" style=\"width:auto;height:300px;grid-template-rows:minmax(0,1fr)\"><main class=\"emain flat\"><div class=\"ecol\"><div class=\"ph\" style=\"padding:14px 20px 4px\"><span class=\"t3\" style=\"font-size:12px\">Providers · offline", "<div class=\"app\" style=\"width:auto;height:380px;grid-template-rows:minmax(0,1fr)\"><main class=\"emain flat\"><div class=\"ecol\"><div class=\"ph\" style=\"padding:14px 20px 4px\"><span class=\"t3\" style=\"font-size:12px\">Providers · offline"], ["s-x-provider-states", "<div class=\"tr\" style=\"grid-template-columns:28px minmax(0,1fr) 90px\"><span><span class=\"pl\" style=\"background:var(--sel);color:var(--t1)\">C</span></span><span>Claude Code</span><span><span class=\"t3\">2.1.318</span></span></div>", "<div class=\"tr\" style=\"grid-template-columns:28px minmax(0,1fr) 90px\"><span><span class=\"pl\" style=\"background:var(--sel);color:var(--t1)\">C</span></span><span><b style=\"font-weight:500\">Claude (SDK)</b><br><span class=\"t3\" style=\"font-size:12px\">Runs through Orbyn’s engine host with the Claude Agent SDK, using your own Claude Code. Default.</span></span><span><span class=\"t3\">2.1.318</span></span></div><div class=\"tr\" style=\"grid-template-columns:28px minmax(0,1fr) 90px\"><span><span class=\"pl\" style=\"background:var(--sel);color:var(--t1)\">C</span></span><span><b style=\"font-weight:500\">Claude (CLI)</b><br><span class=\"t3\" style=\"font-size:12px\">Runs your Claude Code directly, without the engine host.</span></span><span><span class=\"t3\">2.1.318</span></span></div><div style=\"display:flex;gap:6px;padding-top:12px\"><span class=\"ghost sm\"><svg class=\"ic sm\"><use href=\"#i-plus\"/></svg>Add provider</span><span class=\"ghost sm\"><svg class=\"ic sm\"><use href=\"#i-refresh\"/></svg>Check again</span></div>"], ["s-x-source-states", "an error says “Couldn’t check source control” with Retry;", "an error says “Couldn't check source control” with Retry; Rescan stays in the Hosts header above each of these;"], ["s-x-source-states", "<div class=\"pad\" style=\"padding:0 20px 14px;gap:0\"><div class=\"empty\" style=\"align-items:flex-start\"><h4>No Git hosts found", "<div class=\"pad\" style=\"padding:0 20px 14px;gap:0\"><div style=\"display:flex;align-items:center;padding:4px 0 4px\"><b style=\"font-weight:500;flex:1;color:var(--t1)\">Hosts</b><span class=\"ghost sm\"><svg class=\"ic sm\"><use href=\"#i-refresh\"/></svg>Rescan</span></div><div class=\"empty\" style=\"align-items:flex-start\"><h4>No Git hosts found"], ["s-x-source-states", "<div class=\"pad\" style=\"padding:0 20px 14px;gap:0\"><div class=\"banner err\" role=\"alert\" style=\"margin:10px 0;align-items:flex-start\">", "<div class=\"pad\" style=\"padding:0 20px 14px;gap:0\"><div style=\"display:flex;align-items:center;padding:4px 0 4px\"><b style=\"font-weight:500;flex:1;color:var(--t1)\">Hosts</b><span class=\"ghost sm\"><svg class=\"ic sm\"><use href=\"#i-refresh\"/></svg>Rescan</span></div><div class=\"banner err\" role=\"alert\" style=\"margin:10px 0;align-items:flex-start\">"], ["s-x-source-states", "display:block\">Couldn’t check source control</b>", "display:block\">Couldn't check source control</b>"]]''')
def esc(s): return _h.escape(s, quote=False)
def tests_sentence(fid):
    d = DATA[fid]; by = {}
    for f, t in d['tests']: by.setdefault(os.path.basename(f), []).append(t)
    parts = ['%s %s' % (f, ' and '.join('\u201c%s\u201d' % esc(t) for t in ts)) for f, ts in by.items()]
    s = ' Tests (vitest, jsdom only; no layout or colour is measured): ' + '; '.join(parts) + '.'
    s += ' The stage was redrawn to what these tests assert; layout and colour are not measured.'
    return s
IDS = list(DATA)
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        h = re.match(r'<section id="%s"><h2>([^<]*)</h2><p>' % re.escape(fid), sec)
        if not h: fail(fid + ': h2 is not chip-less plain text')
        sec = rep(sec, h.group(0), '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2><p>Beta. ' % (fid, h.group(1)), fid)
        for f_, o_, n_ in EDITS:
            if f_ == fid: sec = rep(sec, o_, n_, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + tests_sentence(fid) + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 390: already applied'); return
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
