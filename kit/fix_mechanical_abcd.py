#!/usr/bin/env python3
"""Engineer Designs: four mechanical Products Research rulings on the open items of #255. Compared with the real app
code (orbyn-code, read only). Only the named sections change, plus the text of three table-of-contents links.
Idempotent: an edit that is already applied is skipped. From the repository root:
  python3 kit/fix_mechanical_abcd.py

  a. The Changes scope button reads "Uncommitted" (the code's label), not "Working tree" (105 frames), and the
     sentences that name that button or the scope menu.
  b. OpenCode is a provider of its own: no "over ACP" / "via ACP" on its rows (and on the Cursor, fx and "other
     engines" rows of the same frames); the example ACP agent (Goose) keeps "via ACP".
  c. Gemini CLI is not a supported agent: the installed-agent, CLI update and install rows show Goose (1.4.0, as in
     the acp-* frames). s-x-acp-states keeps its "Example rows from the ACP registry".
  d. No Protocol row or line in the app (the code has none): the acp-* frames keep the sentence "Prefers ACP v2,
     falls back to v1" as a description only.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def rep(sid, old, new, n=1):
    """Replace old by new (n times) in section sid; skip when already applied; stop when neither is there."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if old in sec:
        if sec.count(old) != n:
            sys.exit('%s: %r found %d times, expected %d' % (sid, old[:70], sec.count(old), n))
        src = src[:a] + sec.replace(old, new) + src[b:]
    elif new == '' or new in sec:
        return  # already applied
    else:
        sys.exit('%s: %r not found' % (sid, old[:70]))


def ids():
    return re.findall(r'<section id="([^"]+)"', src)


# ------------------------------------------------------------------ a. Changes scope: Uncommitted
SCOPE_OLD = 'aria-label="Scope: Working tree">Working tree<'
SCOPE_NEW = 'aria-label="Scope: Uncommitted">Uncommitted<'
for sid in ids():
    a, b = span(sid)
    if SCOPE_OLD in src[a:b]:
        rep(sid, SCOPE_OLD, SCOPE_NEW)

rep('changes-default', 'what is being compared (Working tree, Turn, Thread, Branch or Commit)',
    'what is being compared (Changes, Uncommitted, Latest turn, a Turn or a Commit)')
rep('changes-compare-menu', 'It matters for Branch and Commit scopes; for Working tree the pair',
    'It matters for the Changes and Commit scopes; for Uncommitted the pair')
rep('changes-staged', 'In the Working tree scope the file list', 'In the Uncommitted scope the file list')
rep('changes-markdown-rendered', 'Rendered is offered in the Working tree and Thread scopes only',
    'Rendered is offered in the Uncommitted and Thread scopes only')
rep('changes-empty', 'A scope with no changes says “No changes in {scope}.” in one line, for any scope, and offers',
    'A scope with no changes says so in one line (“No changes in {scope}.”; for Uncommitted, “No uncommitted changes.”) and offers')
for sid in ('changes-empty', 'thread-details-empty'):
    rep(sid, '<h4>No changes in Working tree</h4>', '<h4>No uncommitted changes</h4>')

# ------------------------------------------------------------------ b. OpenCode is its own provider
rep('s-providers', '>OpenCode</b><br><span class="t3" style="font-size:12px">via ACP</span></span>',
    '>OpenCode</b></span>')
for sid in ('provider-list', 'provider-list-narrow', 'updateall-confirm', 'updateall-narrow'):
    rep(sid, '2.2.5 · over ACP', '2.2.5')
    rep(sid, 'Starts over ACP. Not verified on a real install.', 'Not verified on a real install.')
    rep(sid, 'Starts over ACP. Its Auto mode is described', 'Its Auto mode is described')
    rep(sid, '“Not verified” is never a promise that a feature works', '“Not verified” is not a promise that a feature works')
rep('provider-list-more', 'Starts over ACP when found.', 'Starts when found.')
rep('provider-opencode', '<h3 style="font-size:18px">OpenCode · over ACP</h3>', '<h3 style="font-size:18px">OpenCode</h3>')
rep('provider-opencode', 'OpenCode is Crew’s third engine and the ACP reference, so',
    'OpenCode is Crew’s third engine and a provider of its own, so')
rep('provider-opencode', 'Nothing else is drawn: a limit window', 'No other row is drawn: a limit window')
rep('provider-cursor', 'program over ACP.', 'program.')
rep('provider-fx', 'fx runs over ACP as fx acp.', 'fx runs as fx acp.')
rep('provider-fx', '<small>Starts over ACP</small>', '<small>Starts when found</small>')
rep('provider-extras', 'Hermes Agent start over ACP when found', 'Hermes Agent start when found')
rep('provider-extras', 'These start over ACP when Orbyn finds', 'These start when Orbyn finds')

# ------------------------------------------------------------------ c. Goose instead of Gemini CLI
VER_OLD = re.compile(r'(?<![\d.])0\.31(?![\d])')
VER2_OLD = re.compile(r'(?<![\d.])0\.33(?![\d])')
GEMINI_SECTIONS = ['s-providers', 's-x-provider-detail-update', 's-x-instance-editor', 's-x-instance-editor-args',
                   's-x-instance-editor-error', 's-x-provider-add', 'provider-list', 'provider-list-narrow',
                   'updateall-confirm', 'updateall-narrow', 'update', 'update-current', 'update-notes',
                   'update-notes-library']
for sid in GEMINI_SECTIONS:
    a, b = span(sid)
    sec = src[a:b]
    if 'Gemini' not in sec and 'gemini' not in sec:
        continue  # already applied
    for old, new in (('Gemini CLI', 'Goose'), ('gemini auth login', 'goose configure'), ('bin/gemini', 'bin/goose'),
                     ('--sandbox', 'acp')):
        sec = sec.replace(old, new)
    sec = VER_OLD.sub('1.4.0', sec)
    sec = VER2_OLD.sub('1.5.0', sec)
    src = src[:a] + sec + src[b:]

# install-registry: Goose is already a row there (uvx), so the Gemini CLI row (npx) goes
GEM_ROW = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" '
           'style="background:var(--sel);color:var(--t1)">G</span></span><span><b style="font-weight:400;'
           'color:var(--t1)">Gemini CLI</b><br><small class="t3" style="font-size:12px">Runs with npx · downloads '
           'when you start it</small></span><span class="st">npx</span><span><span class="btn sm">Install</span>'
           '</span></div>')
rep('install-registry', GEM_ROW, '')

# s-x-acp-registry: the installed row becomes Goose, and the old Goose Add row goes (no duplicate)
ROW = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 110px"><span><span class="pl" '
       'style="background:var(--sel);color:var(--t1)">G</span></span><span><b style="font-weight:500">%s</b><br>'
       '<span class="t3" style="font-size:12px">%s</span></span><span>%s</span></div>')
INST = '<span class="pillx "><svg class="ic sm"><use href="#i-check"/></svg>Installed</span>'
rep('s-x-acp-registry', ROW % ('Gemini CLI', 'Google', INST), ROW % ('Goose', 'Block', INST))
rep('s-x-acp-registry', ROW % ('Goose', 'Block', '<span class="btn">Add</span>'), '')

# ------------------------------------------------------------------ d. no Protocol row or line in the app
rep('acp-label', '<br><span class="t3" style="font-size:12px">Prefers ACP v2, falls back to v1</span>', '')
rep('acp-label', '<span class="t3" style="font-size:12px;padding-top:6px">Details popover row</span><div style="display:flex;'
    'gap:8px;align-items:center;height:32px"><span class="t3">Protocol</span><span style="color:var(--t1)">'
    'Prefers ACP v2, falls back to v1</span><span class="t3">Goose</span></div>', '')
rep('acp-label', 'Agent’s detail and list row (Settings › Providers)', 'List row (Settings › Providers)')
a, b = span('acp-label')
sec = src[a:b]
i = sec.index('<p>') + 3
j = sec.index('</p>')
NEW_P = ('Orbyn prefers ACP v2 and falls back to v1 for an agent that has not moved to v2, in one plain sentence: '
         '“Prefers ACP v2, falls back to v1”. It is a description, not a screen: the app draws no protocol line, row '
         'or label in the agent’s detail, the Details popover or the thread header. Codex, Claude, Cursor, Grok, '
         'OpenCode and Pi are providers of their own. Goose is an example row from the ACP registry.')
src = src[:a] + sec[:i] + NEW_P + sec[j:] + src[b:]

rep('acp-detail', '<div class="srow"><div class="lab2"><b>Protocol</b><small>Prefers ACP v2, falls back to v1.</small>'
    '</div></div>', '')
rep('acp-detail', 'An ACP agent’s own page has a Protocol row with one plain line, “Prefers ACP v2, falls back to v1”: '
    'Orbyn offers v2 and negotiates v1 with an agent that has not moved. It is text, not a label.',
    'An ACP agent’s own page shows its version and state and no protocol row: “Prefers ACP v2, falls back to v1” is '
    'a description of how Orbyn negotiates (it offers v2 and negotiates v1 with an agent that has not moved), not a line '
    'in the app.')
rep('acp-details-popover', 'For an ACP agent from the registry the Details popover has one more row, Protocol, with one '
    'plain line: “Prefers ACP v2, falls back to v1”. The row is not drawn for the providers of their own (Codex, Claude, '
    'Cursor, Grok, OpenCode, Pi). It is text, not a label, and it is not in the thread header.',
    'For an ACP agent from the registry the Details popover has the same rows as for any provider and no protocol row: '
    '“Prefers ACP v2, falls back to v1” is a description of how Orbyn negotiates, not a line in the app, and it is not in '
    'the thread header.')
a, b = span('acp-details-popover')
sec = src[a:b]
m = re.search(r'<div class="drow" role="button" tabindex="0" aria-label="Protocol">.*?</div>(?=<div class="drow")',
              sec, re.S)
if m:
    src = src[:a] + sec[:m.start()] + sec[m.end():] + src[b:]
rep('details-popover', ' For an ACP agent from the registry a Protocol row is added with the line “Prefers ACP v2, falls '
    'back to v1” (see ACP protocol: in the Details popover).', '')

for sid, old, new in (('acp-label', 'ACP protocol: where it shows', 'ACP protocol: not shown in the app'),
                      ('acp-detail', 'ACP protocol: in the agent’s detail', 'ACP protocol: not in the agent’s detail'),
                      ('acp-details-popover', 'ACP protocol: in the Details popover',
                       'ACP protocol: not in the Details popover')):
    rep(sid, '<h2>%s</h2>' % old, '<h2>%s</h2>' % new)
    src = src.replace('>%s</a>' % old, '>%s</a>' % new)

# ------------------------------------------------------------------ checks
for sid in ids():
    sec = src[span(sid)[0]:span(sid)[1]]
    if 'Scope: Working tree' in sec:
        sys.exit('Working tree scope left in ' + sid)
    if 'Gemini' in sec and sid != 's-x-acp-states':
        sys.exit('Gemini left in ' + sid)
    if 'aria-label="Protocol"' in sec or '<b>Protocol</b>' in sec:
        sys.exit('Protocol row left in ' + sid)
open(PATH, 'w', encoding='utf-8').write(src)
