#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 411: shell, composer and Tools frames drawn as the build on main draws them. Page 1 only. Idempotent; --dry-run."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 411 (app origin/main c4feaa1be).'
HASH = {
 "panel_empty_aside": "3f41a864fac9bd26",
 "sc_old": "30cf30781c21f7dd",
 "sl_old": "ace3dfc49a35dbf2",
 "g_old": "7f6b2a70dc08b601",
 "cm_old": "b471e7143c4a599a",
 "ce_old": "834bc28f876e74be",
 "p_composer": "a350d4b1f7559d99",
 "p_engine": "14195718a65be4f1",
 "p_banners": "b3c75b02812dfa95",
 "p_git": "b2c34f28c565efd3",
 "p_tools_empty": "e175a4ca6f4c7a0a"
}
PANEL_EMPTY_ASIDE = '<aside class="panel"><div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs"><span class="padd" role="button" aria-haspopup="menu" aria-label="Open a tab" title="Open a tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span><span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="Maximise panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span><span class="icb" role="button" aria-label="Close side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span></div><div class="pbody x2-pbody"><div class="x2empty"><svg class="ic big" aria-hidden="true"><use href="#i-panel"/></svg><h4>Nothing open</h4><span>Add a tab with +, or open a file from the left bar.</span><div class="x2chips"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools</span></div></div></div></aside>'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))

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
def fail(m): print('Pass 411: '+m); sys.exit(1)
def H(x): return hashlib.sha256(x.encode('utf-8')).hexdigest()[:16]
def find(page, i):
    ms = [m for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % re.escape(i), page, re.S) if 'Moved to <a' not in m.group(0)]
    if len(ms) != 1: fail('section %s: expected 1, found %d' % (i, len(ms)))
    return ms[0]
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
def guard(x, key, fid):
    if H(x) != HASH[key]: fail('%s: region %s changed (hash %s, expected %s)' % (fid, key, H(x), HASH[key]))
def p_span(sec):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    return a, sec.index('</p>', a)
def new_p(sec, key, text, fid):
    a, b = p_span(sec); guard(sec[a:b], key, fid)
    return sec[:a] + text + sec[b:]
def pin(sec):
    a, b = p_span(sec)
    return sec[:b].rstrip() + ' ' + PIN + sec[b:]
def region(sec, start, end, key, fid, new):
    a = sec.index(start); b = sec.index(end, a) if isinstance(end, str) else end(sec)
    if sec.count(start) != 1: fail('%s: start marker not unique' % fid)
    guard(sec[a:b], key, fid)
    return sec[:a] + new + sec[b:]

def ic(n, c='ic sm'): return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (c, n)
PLAN = ' Planned: waits on an app PR'

# ---- 1 banners
LIMIT_OLD = '<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Usage limit reached</span><span class="q">Claude Code reached its usage limit. Switch to another model or wait.</span></div><div class="acts"><span class="ghost">Wait</span><span class="btn">Use Sonnet 5.5</span></div></div>'
LIMIT_NEW = ('<div class="card" role="group" aria-label="Limited" style="flex-direction:column;align-items:stretch;gap:10px;padding:12px 14px"><div style="display:flex;flex-direction:column;gap:3px">'
  '<span style="display:inline-flex;align-items:center;gap:7px;color:var(--t2);font-weight:500;font-size:12px"><span class="dot"></span>Rate limited</span>'
  '<span>Claude Code reached its usage limit. Resets Fri, 3:40 PM.</span></div>'
  '<div class="acts" style="display:flex;gap:6px"><span class="ghost">Resume</span><span class="ghost">Resume at reset</span><span class="ghost">Snooze until reset</span></div></div>')
DETAILS_OLD = '<span style="display:flex;gap:6px;align-items:center"><span class="ghost">Details</span><span class="st planned"><i class="sd"></i>Planned</span></span>'
RECONNECT_OLD = '<div class="card" style="flex-direction:row;align-items:center;gap:12px"><span><i class="spin" aria-label="Working"></i></span><span class="t2">Reconnecting to orbynd… your messages will send when it’s back.</span></div>'
P_BANNERS = ('Limits stay in neutral ink, since nothing needs an answer; failures say what broke (red); the rest stays ink too: context nearly full. '
  'A limit reads “Rate limited” and the engine’s own message, with Resume, “Resume at reset” and “Snooze until reset”. The stage draws it at rest: '
  'while a wait is ahead the card also has a countdown, and once set the buttons read “Cancel auto-resume” and “Wake now”. '
  'x-chat-ratelimit and x-chat-error own those states in detail. The failure card is a red notice with Retry and a dismiss icon. '
  'The context line says how full and offers Compact now.'
  + PLAN + ': a Details button on the failure card, the model switch (Use Sonnet 5.5), and a reconnecting line (“Reconnecting to orbynd…”). The build draws none of them.')
def f_banners(s):
    s = rep(s, LIMIT_OLD, LIMIT_NEW, 'banners'); s = rep(s, DETAILS_OLD, '', 'banners'); s = rep(s, RECONNECT_OLD, '', 'banners')
    return pin(new_p(s, 'p_banners', P_BANNERS, 'banners'))

# ---- 2 git
GIT_ITEMS = [('git','Commit'),('up','Commit and push'),('pr','Commit, push and create pull request'),('up','Push'),('pr','Create pull request')]
MENU = ('<div class="menu" role="menu" aria-label="Git actions" style="right:18px;top:76px;width:330px;padding:6px">'
  + ''.join('<div class="mi" role="menuitem">%s%s</div>' % (ic(i), l) for i, l in GIT_ITEMS)
  + '<div class="msep"></div><div class="mi" role="menuitem" aria-disabled="true" style="opacity:.5">%sPublish repository</div></div>' % ic('share'))
PARA = 'Review and confirm your changes. Leave text blank to auto-generate it when your engine supports writing; this uses engine usage. If generation fails, a blank commit message or PR title uses the thread title. Otherwise a blank PR title uses the thread title.'
DIALOG = ('<div class="scrim"><div class="dlg" style="width:520px"><h4>Commit and push</h4><div class="form" style="width:auto">'
  '<span class="t2" style="font-size:13px;line-height:1.45">' + PARA + '</span><label>Commit message</label>'
  '<div class="field" style="height:auto;min-height:72px;align-items:flex-start;padding:9px 12px">Leave empty to auto-generate</div></div>'
  '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Commit and push</span></div></div></div>')
P_GIT = ('The Git button in the thread header opens a menu of six actions: Commit, Commit and push, Commit, push and create pull request, Push, Create pull request and Publish repository '
  '(dimmed here, since this project already has a remote). Each opens a dialog; the second stage draws Commit and push, with the commit message empty and the line that says blank text is written for you. '
  'A thread started in a new worktree shows its path, its branch and a Setup line.'
  + PLAN + ': a commit message drafted ahead of time (“Written by the agent · edit freely”), a file count line in the dialog, and “from main” on the branch. The build draws none of them.')
def f_git(s):
    s = pin(new_p(s, 'p_git', P_GIT, 'git'))
    s = rep(s, '<div class="tbr"><span class="sel"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login · 2 changes</span></div>', '', 'git')
    s = rep(s, '<div class="ph bar" style="padding-right:190px">', '<div class="ph bar">', 'git')
    s = rep(s, '<div class="acts"><span class="dbtn" role="button" aria-haspopup="dialog"', '<div class="acts"><span class="dbtn" role="button" aria-haspopup="menu" aria-expanded="false" aria-label="Git">' + ic('git') + 'Git' + ic('down', 'ic xs') + '</span><span class="dbtn" role="button" aria-haspopup="dialog"', 'git')
    s = rep(s, '<b class="mono">fix/login from main</b>', '<b class="mono">fix/login</b>', 'git')
    s = rep(s, '<b><svg class="ic sm"><use href="#i-check"/></svg> npm ci · 38s</b>', '<b><svg class="ic sm"><use href="#i-check"/></svg> Setup npm ci finished</b>', 'git')
    st = s.index('<div class="stage">') + len('<div class="stage">')
    a = s.index('<div class="menu" style="right:18px;top:32px')
    old_tail = s[a:-len('</section>')]; guard(old_tail, 'g_old', 'git')
    app = s[st:a]
    one = app.replace('aria-expanded="false" aria-label="Git"', 'aria-expanded="true" aria-label="Git"')
    return (s[:st-len('<div class="stage">')] + '<div class="xg-cap-label">The Git menu.</div><div class="stage">' + one + MENU + '</div></div>'
      + '<div class="xg-cap-label" style="padding-top:20px">The dialog for Commit and push.</div><div class="stage">' + app + DIALOG + '</div></div></section>')

# ---- 3 composer menus
SEG = [('lock','Supervised','Ask before commands and file changes.'),('edit','Auto-accept edits','Auto-approve edits, ask before other actions.'),
       ('sparkle','Auto','Supported engines approve routine actions; others still ask.'),
       ('bolt','Full access','Allow commands and edits without prompts in this thread. Crew mode decides for crew workers.')]
def traits(modes, left):
    chosen = modes[0]
    segs = ''.join('<span class="icb%s" role="menuitemradio" aria-checked="%s" aria-label="%s" title="%s">%s</span>' % (' on' if l == chosen else '', 'true' if l == chosen else 'false', l, l, ic(i)) for i, l, _ in modes_of(modes))
    note = [n for _, l, n in SEG if l == chosen][0]
    return ('<div class="menu" role="menu" aria-label="Composer options" style="left:%dpx;bottom:62px;width:250px;padding:12px;gap:8px"><div class="mh2" style="padding:0">Permissions</div>'
      '<div role="group" aria-label="Permissions" style="display:flex;gap:4px">%s</div><span class="t3" style="font-size:12px;line-height:1.4">%s</span></div>' % (left, segs, note))
def modes_of(modes): return [x for x in SEG if x[1] in modes]
SLASH = ('<div class="menu" role="listbox" aria-label="Suggestions" style="left:22px;bottom:62px;width:300px"><div class="mi on" role="option" aria-selected="true">/compact<span class="k">Summarise to free context</span></div>'
  '<div class="mi" role="option" aria-selected="false">/cost<span class="k">This thread’s usage</span></div></div>')
SLASH_NOTE = ' Typing / lists the engine’s commands as one plain list with no headings; “/co” keeps only /compact and /cost.'
P_COMPOSER = ('The access mode sits at the foot of the composer options menu, under Permissions: an icon-only segmented control (Supervised, Auto-accept edits, Auto, Full access) with one note under it for the chosen mode. '
  'Each icon carries its name only as its label and tooltip. Full access allows commands and edits without prompts in this thread only; for crew workers, Crew mode decides. '
  'The same menu lists the model’s own settings, such as effort, above Permissions; the stage draws only the Permissions part.' + SLASH_NOTE +
  ' The list follows the selected engine and offers the modes that engine supports. If a saved mode isn’t supported by the engine, the thread runs and shows as Supervised.'
  + PLAN + ': project actions in the slash list (a “Project actions” group, “Run dev server ⌘⇧R”) and its section headings.')
P_ENGINE = ('An engine that supports fewer modes offers the modes it supports. Here an engine with fewer modes offers Supervised and Full access, drawn the same way: an icon-only segmented control with one note under it for the chosen mode.'
  + SLASH_NOTE + ' The list follows the selected engine and offers the modes that engine supports. If a saved mode isn’t supported by the engine, the thread runs and shows as Supervised.'
  + PLAN + ': project actions in the slash list and its section headings.')
def f_composer(s, key_p, text, key_old, modes):
    fid = 'composer'
    s = pin(new_p(s, key_p, text, fid))
    a = s.index('<div class="menu" style="left:324px;bottom:62px;width:599px">'); b = s.rindex('</div></main>')
    guard(s[a:b], key_old, fid)
    return s[:a] + traits(modes, 330) + SLASH + s[b:]

# ---- 4 shell-console
def f_console(s):
    a = s.index('<aside class="panel">'); b = s.index('</aside>', a) + 8
    guard(s[a:b], 'sc_old', 'shell-console'); guard(PANEL_EMPTY_ASIDE, 'panel_empty_aside', 'shell-console')
    s = s[:a] + PANEL_EMPTY_ASIDE + s[b:]
    s = rep(s, 'The panel starts with no tabs.', 'The panel starts with no tabs, so the stage draws it empty, with the three most used choices (Changes, Browser and Tools); see Side panel: no tabs.', 'shell-console')
    return pin(s)

# ---- 5 shell-ledger
def f_ledger(s):
    a = s.index('<aside class="panel" style="width:300px'); b = s.index('</aside>', a) + 8
    guard(s[a:b], 'sl_old', 'shell-ledger')
    s = s[:a] + s[b:]
    s = rep(s, '<span class="icb on" role="button" aria-label="Show side panel">', '<span class="icb" role="button" aria-label="Show side panel">', 'shell-ledger')
    s = rep(s, '<div class="ph bar"><h3>Project icon picker</h3>', '<div class="ph bar" style="padding-right:190px"><h3>Project icon picker</h3>', 'shell-ledger')
    s = rep(s, 'and a details rail replaces the side panel until you open a tab.', 'and the thread has no side panel until you open a tab. A details rail (Waiting, Changes, Tests, Branch, Worktree, Pull request, Model, Context) is Not for the beta; Details opens the popover (see Details popover).', 'shell-ledger')
    return pin(s)

# ---- 6 question
def f_question(s):
    s = rep(s, '<span style="justify-self:end;color:var(--t3);font-size:12px;text-align:right">Recommended</span>', '', 'question')
    s = rep(s, 'The thread shows amber in the sidebar until it is answered.', 'The thread shows amber in the sidebar until it is answered. A “Recommended” tag on an option is' + PLAN + '; the build draws none.', 'question')
    return pin(s)

# ---- 7 tasks
CK = ic('check2', 'ic xs')
def f_tasks(s):
    f = 'tasks'
    s = rep(s, 'grid-template-columns:minmax(0,1fr) 170px 170px 60px"', 'grid-template-columns:minmax(0,1fr) 170px 170px 60px 64px"', f, 5)
    s = rep(s, '<span>Last run</span><span>On</span></div>', '<span>Last run</span><span>On</span><span></span></div>', f)
    s = rep(s, '<span><span class="t3">Today 09:00 · done</span></span>', '<span><span class="t3">' + CK + ' Started 3 hr. ago</span></span>', f)
    s = rep(s, '<span><span class="res amber"><span class="dot amber"></span>Needs you</span></span>', '<span><span class="t3">' + CK + ' Started 4 days ago</span></span>', f)
    s = rep(s, '<span><span class="tgl on"></span></span></div>', '<span><span class="tgl on"></span></span><span><span class="ghost sm" role="button">Edit</span></span></div>', f, 3)
    s = rep(s, '<span><span class="tgl"></span></span></div>', '<span><span class="tgl"></span></span><span><span class="ghost sm" role="button">Edit</span></span></div>', f)
    s = rep(s, 'The header button appears once a task exists.', 'The header button appears once a task exists. The Last run column reads “Started …” with a check, “Failed · {reason}” in red, or a dash before the first run; each row has an Edit button. A “done” result and a “Needs you” state are' + PLAN + '; the build draws neither.', f)
    return pin(s)

# ---- 8 palette
def f_palette(s):
    f = 'palette'
    row = '<div class="mi">' + ic('sparkle') + '%s<span class="k"></span></div>'
    s = rep(s, '<div class="mi"><svg class="ic sm"><use href="#i-edit"/></svg>New thread in...<span class="k"></span></div>', '<div class="mi"><svg class="ic sm"><use href="#i-edit"/></svg>New thread in...<span class="k"></span></div>' + row % 'Welcome' + row % 'Welcome steps', f)
    s = rep(s, 'Toggle theme, New thread, New thread in..., Add project and, in a thread', 'Toggle theme, New thread, New thread in..., Welcome, Welcome steps, Add project and, in a thread', f)
    return pin(s)

# ---- 9 tools
P_TOOLS_EMPTY = ('Before the engine has run there is nothing to list, so the Tools row in the Details popover reads “Shown once this engine has run” in plain grey, and the tab says why and when it fills in. '
  'Orbyn’s own skills library is still shown, because Orbyn knows that without asking the engine. An engine that cannot list its tools at all is a different state: the row reads “Not reported by {Engine}”, '
  'and the tab says “{Engine} doesn’t list its tools to Orbyn, so there is nothing to show here. Orbyn’s own skills are still available.”')
def f_tools_empty(s): return pin(new_p(s, 'p_tools_empty', P_TOOLS_EMPTY, 'thread-tools-empty'))
def f_tools_loading(s):
    s = rep(s, 'the tab shows “Couldn’t read the tools. Try again.” with a Try again button, and the card row reads “Not reported yet”.', 'the tab shows “Couldn’t read the tools.” with the reason and a Try again button, and the card row reads “Couldn’t read”.', 'thread-tools-loading')
    return pin(s)
def f_tools(s):
    f = 'thread-tools'
    s = rep(s, '<small>26 tools · repos, issues and pull requests</small>', '<small>Repos, issues and pull requests</small>', f)
    s = rep(s, '<small>9 tools · read-only queries on the dev database</small>', '<small>9 tools</small>', f)
    s = rep(s, '<span class="tglk" role="button">Open Skills</span></div></div></div></aside>', '<span class="tglk" role="button">Open Skills</span></div><div class="tgnote"><span class="tglk" role="link" style="margin-left:0;font-size:11.5px">Tools and connectors settings</span></div></div></div></aside>', f)
    s = rep(s, 'Each row has the name, one line of description and a status', 'Each row has the name, one line (its description, or its tool count when it has none) and a status', f)
    s = rep(s, 'The gear button in the tab’s header opens Settings › Tools and connectors.', 'The gear button in the tab’s header opens Settings › Tools and connectors, and the tab ends with a text link to the same page, “Tools and connectors settings”.', f)
    return pin(s)
def f_tools_codex(s):
    s = rep(s, 'so the card reads “5 ready · 1 starting”.', 'so the card reads “8 ready · 1 starting” (Orbyn’s 5, filesystem, GitHub and orbyn-skills are ready; Google Calendar is starting), with “1 needs sign-in” on its second line for Gmail.', 'thread-tools-codex')
    return pin(s)

JOBS = [('banners', f_banners), ('git', f_git),
  ('composer-menus', lambda s: f_composer(s, 'p_composer', P_COMPOSER, 'cm_old', ['Supervised', 'Auto-accept edits', 'Auto', 'Full access'])),
  ('composer-menus-engine', lambda s: f_composer(s, 'p_engine', P_ENGINE, 'ce_old', ['Supervised', 'Full access'])),
  ('shell-console', f_console), ('shell-ledger', f_ledger), ('question', f_question), ('tasks', f_tasks), ('palette', f_palette),
  ('thread-tools-empty', f_tools_empty), ('thread-tools-loading', f_tools_loading), ('thread-tools', f_tools), ('thread-tools-codex', f_tools_codex)]
def main():
    page = rd(P1); orig = page; done = 0
    for fid, fn in JOBS:
        m = find(page, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        page = page[:m.start()] + fn(sec) + page[m.end():]
        # positions shift, so re-find each time (done above by find at loop start)
    if done == len(JOBS): print('Pass 411: already applied'); return
    if done: fail('partly applied (%d of %d)' % (done, len(JOBS)))
    if bad(page) != bad(orig): fail('HTML balance changed')
    if dups(page) - dups(orig): fail('new duplicate ids')
    if len(page.encode()) > 16600000: fail('page 1 too large')
    print(os.path.basename(P1), len(orig.encode()), '->', len(page.encode()))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(page)
main()
