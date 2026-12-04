#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 409: redraw design frames to match what the app on origin/main draws. Page 1 only, exact-string edits, idempotent; --dry-run."""
import os, re, subprocess, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
APP = '/Users/anhdang/Documents/Github/orbyn-engineering/repo/orbyn-engineering'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
def fail(m): print('Pass 409: ' + m); sys.exit(1)
def sha():
    try:
        subprocess.run(['git', '-C', APP, 'fetch', '-q', 'origin'], check=True)
        return subprocess.run(['git', '-C', APP, 'rev-parse', '--short=9', 'origin/main'], check=True, capture_output=True, text=True).stdout.strip()
    except Exception as e: fail('cannot read app origin/main: %s' % e)
PINSTART = 'Pass 409 (app origin/main '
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
def find(t, i):
    ms = [m for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S) if 'Moved to <a' not in m.group(0)]
    if len(ms) != 1: fail('section %s found %d times' % (i, len(ms)))
    return ms[0]
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:90], sec.count(old)))
    return sec.replace(old, new)

SAMPLE = '<span class="t3" style="font-size:12px">Sample data. Available with Orbyn accounts.</span>'
SAMPLE_TOP = '<span class="t3" style="font-size:12px;padding:10px 16px 0;flex:none">Sample data. Available with Orbyn accounts.</span>'
ICON = lambda n: '<svg class="ic xs"><use href="#i-%s"/></svg>' % n
PILL_OLD = '<span class="pillx" style="width:100%;justify-content:center;height:28px">'
def pill(label, spoken):
    return [(PILL_OLD, '<span class="pillx" aria-label="Updates available: %s" style="width:100%%;justify-content:center;height:28px">' % spoken, 1)]

NT_OLD = ('<h4 style="font-size:22px">What should we build in orbyn-engineering?</h4><p>Describe a change, a bug or a question.</p>'
 '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="sel"><svg class="ic sm"><use href="#i-folder"/></svg>orbyn-engineering<svg class="ic sm"><use href="#i-down"/></svg></span>'
 '<span class="sel"><svg class="ic sm"><use href="#i-tree"/></svg>New worktree<svg class="ic sm"><use href="#i-down"/></svg></span>'
 '<span class="sel"><svg class="ic sm"><use href="#i-branch"/></svg>from main<svg class="ic sm"><use href="#i-down"/></svg></span></div>')
NT_NEW = ('<h4 style="font-size:22px">What should we build in <span class="sel" role="button" aria-haspopup="listbox" style="font-size:inherit;font-weight:inherit;height:auto;padding:1px 4px 1px 8px;vertical-align:baseline">orbyn-engineering<svg class="ic sm"><use href="#i-down"/></svg></span>?</h4>'
 '<span class="t3" style="font-size:12.5px;text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px">or start without a project</span>')
NT_SUP = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
NT_END = '<use href="#i-up"/></svg></span></div></div></div></main>'
NT_CTX = ('<use href="#i-up"/></svg></span></div></div>'
 '<div style="margin:-12px 28px 16px;max-width:660px;display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:12px;color:var(--t3);flex:none">'
 '<span style="display:flex;align-items:center;gap:14px"><span role="button" aria-haspopup="menu" style="display:inline-flex;align-items:center;gap:5px;color:var(--t2)">' + ICON('folder') + 'Current checkout</span>'
 '<span style="display:inline-flex;align-items:center;gap:5px">' + ICON('branch') + 'main</span></span>'
 '<span role="button" aria-haspopup="menu" style="display:inline-flex;align-items:center;gap:5px;color:var(--t2)">' + ICON('shield') + 'Supervised</span></div></div></main>')

UP_NOTE_LIB = ' The Skills library row shows 8-character short commit ids (“8ede3c40 → 1b7e4d92”), not version numbers. The pill reads “App 1 · Engines 2 · Library 1”, one count per kind of row below, and its accessible name is “Updates available: 1 app, 2 engines, 1 Skills library”.'
VER = ('<span class="t3" style="font-size:12px">0.14 → 0.15</span>', '<span class="t3" style="font-size:12px">8ede3c40 → 1b7e4d92</span>')

FRAMES = [
 ('add-project', [
   ('<span class="k">README and initial commit</span>', '<span class="k">README and first commit</span>', 1),
   ('<span class="k">Git · main</span>', '<span class="k">Git</span>', 2)],
  ' The New project hint reads “README and first commit”. A folder row says Git or Folder; the app shows no branch there.'),
 ('add-project-new', [
   ('<span class="t3" style="font-size:12px">Creates a folder with a README and an initial commit, so worktrees work.</span>',
    '<div style="display:flex;align-items:center;gap:8px;font-size:12.5px"><span class="t2">Icon</span><span style="margin-left:auto;display:flex;align-items:center;gap:8px"><span class="t3">Automatic</span><span class="ghost sm">Choose</span></span></div>'
    '<span class="t3" style="font-size:12px">Creates a folder with a README and a first commit, so worktrees work.</span>', 1)],
  ' The Icon row starts as Automatic; Choose opens the icon picker. The dialog offers no publish option.'),
 ('add-project-clone', [
   ('A Git URL works, or an owner/name on GitHub. It is cloned', 'Any Git URL works, or an owner/name on GitHub. It is cloned', 1)],
  ' The hint opens “Any Git URL works, or an owner/name on GitHub.”'),
 ('no-projects', [('<h4>Add a project</h4>', '<h4>Add your first project</h4>', 1)],
  ' The heading reads “Add your first project”.'),
 ('new-thread', [
   (NT_OLD, NT_NEW, 1), (NT_SUP, '', 1), (NT_END, NT_CTX, 1),
   (' Pick the project, where the agent works (this checkout or a new worktree) and the branch; suggestions come from the project.',
    ' The project is a button in the heading, and “or start without a project” sits under it. The suggestions come from the project and only fill the message. Under the composer, the checkout button reads Current checkout (it also reads This worktree or New worktree, which add a purpose field and a base branch field); the branch is plain text, not a control; the permissions button sits at the right.', 1)],
  ' Simplified: the New worktree fields, the menus and the repository start controls are not drawn.'),
 ('update-notes', pill('', '1 app, 2 engines, 1 Skills library') + [
   ('Updates available · 4</span>', 'App 1 · Engines 2 · Library 1</span>', 1),
   ('<b>Release notes</b>', '', 1), (VER[0], VER[1], 1)],
  ' The app notes render as markdown, so the list has no “Release notes” label.' + UP_NOTE_LIB),
 ('update-current', pill('', '1 app, 2 engines') + [('Updates available · 3</span>', 'App 1 · Engines 2</span>', 1)],
  ' The pill reads “App 1 · Engines 2”, one count per kind of row that has an update; its accessible name is “Updates available: 1 app, 2 engines”. The library is current, so it adds no count.'),
 ('update-notes-library', pill('', '1 app, 2 engines, 1 Skills library') + [
   ('Updates available · 4</span>', 'App 1 · Engines 2 · Library 1</span>', 1), (VER[0], VER[1], 1)],
  ' The notes read “3 new changes”, then a 7-character commit id and the subject for each (the count follows the real list; three are a sample).' + UP_NOTE_LIB),
 ('dialog-base-directory-error', [
   ('<span class="icb" role="button" aria-label="Up one level" title="Up one level">', '<span class="icb" role="button" aria-label="Up one level" title="Up one level" aria-disabled="true" style="opacity:.4">', 1),
   ('<span class="v mono" style="color:var(--t1)">~/Documents/Github</span>', '<span class="v mono" style="color:var(--t1)"></span>', 1)],
  ' After a failed first browse no folder was read, so the path field is empty and Up one level is disabled.'),
 ('account', [
   ('<div class="authcard"><div style="display:flex;align-items:center;gap:10px">', '<div class="authcard"><span class="t3" style="font-size:12px"><b style="font-weight:500">Sample data.</b> Available with Orbyn accounts.</span><div style="display:flex;align-items:center;gap:10px">', 1),
   ('Use a passkey <span class="st planned"><i class="sd"></i>Planned</span></span>', 'Use a passkey</span>', 1),
   ('Optional. Engineering works without an account.', 'Optional. Engineering works fully without an account.', 1)],
  ' The build draws this card as a sample, with “Sample data. Available with Orbyn accounts.” at the top; the passkey button has a key icon and no tag. The label stays Planned.'),
 ('dialog-switch-branch', [
   ('<span class="t3" style="font-size:12px;display:flex;gap:6px;align-items:center"><span class="st planned"><i class="sd"></i>Planned</span>2 ahead</span>', '<span class="t3" style="font-size:12px"></span>', 1)],
  ' Ahead counts: Planned, waits on an app PR. The build draws none (thread/GitControl.tsx).'),
 ('connect-planner', [
   ('<div class="ecol"><div class="public"', '<div class="ecol">' + SAMPLE_TOP + '<div class="public"', 1),
   (SAMPLE + '</div></div></div></main>', '</div></div></div></main>', 1)],
  ' The note sits at the top, as in the build. The build draws a stripped settings frame (platform/SettingsFrame.tsx) where this frame draws the full app shell.'),
 ('pair-phone', [
   ('<div class="ecol"><div class="split">', '<div class="ecol">' + SAMPLE_TOP + '<div class="split">', 1),
   (SAMPLE + '</div></div></div></div></main>', '</div></div></div></div></main>', 1)],
  ' The note sits at the top, as in the build. The build draws a stripped settings frame (platform/SettingsFrame.tsx) where this frame draws the full app shell.'),
 ('conn-remote', [
   ('<span class="t3" style="font-size:12px;display:block;padding:0 16px 6px">Sample data. Available with Orbyn accounts.</span>', '', 1),
   ('<div class="phone app "><div class="ttl">Threads</div>', '<div class="phone app "><span class="t3" style="font-size:12px;display:block;padding:10px 16px 0">Sample data. Available with Orbyn accounts.</span><div class="ttl">Threads</div>', 1),
   ('<div class="phone app "><div class="ttl">Fix login redirect</div>', '<div class="phone app "><span class="t3" style="font-size:12px;display:block;padding:10px 16px 0">Sample data. Available with Orbyn accounts.</span><div class="ttl">Fix login redirect</div>', 1)],
  ' Both phones carry the sample note at the top (platform/PhoneOffline.tsx). This screen is two phones in the build, not a settings frame.'),
 ('trust', [],
  ' This frame matches onboarding/TrustFolder.tsx, the first-run page. repos/Dialogs.tsx TrustDialog is the other surface; it adds “Trusting this folder does not trust the project\'s other repositories.”'),
 ('conn-defs', [('<h2>What “offline” means</h2>', '<h2>What “offline” means<span class="sbb-label">Planned</span></h2>', 1)],
  ' Planned: not built (nothing in web/src draws it).'),
 ('conn-compare', [('<h2>The four messages side by side</h2>', '<h2>The four messages side by side<span class="sbb-label">Planned</span></h2>', 1)],
  ' Planned: not built (nothing in web/src draws it).'),
 ('quit', [],
  ' With no agent working the note reads only “Keep holding ⌘Q.”; with one it reads “1 agent is working. Keep holding ⌘Q.” (app-chrome/QuitConfirmation.tsx).'),
 ('connect-agent', [],
  ' Built but not drawn: “Looking for agents…”, “Not installed” with “Install X, then check again.”, and “Copied”.'),
]

def caption(sec, text, pin, fid):
    a = sec.index('</h2>') + 5
    s = sec.index('<p>', a)
    if s - a > 0 and sec[a:s].strip(): fail('%s: caption is not the first element after the heading' % fid)
    e = sec.index('</p>', s)
    return sec[:e].rstrip() + text + ' ' + pin + sec[e:]

def main():
    t = rd(P1); orig = t
    done = sum(1 for f in FRAMES if PINSTART in find(t, f[0]).group(0))
    if done == len(FRAMES): print('Pass 409: already applied'); return
    if done: fail('partly applied (%d of %d frames)' % (done, len(FRAMES)))
    pin = PINSTART + sha() + ').'
    for fid, edits, text in FRAMES:
        m = find(t, fid); sec = m.group(0)
        for old, new, c in edits: sec = rep(sec, old, new, fid, c)
        sec = caption(sec, text, pin, fid)
        t = t[:m.start()] + sec + t[m.end():]
    if bad(t) != bad(orig): fail('HTML balance changed')
    if dups(t) - dups(orig): fail('new duplicate ids')
    n = len(t.encode())
    if n > 16600000: fail('page 1 too large: %d' % n)
    print(os.path.basename(P1), len(orig.encode()), '->', n, pin)
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(t)
main()
