#!/usr/bin/env python3
"""Engineer Designs: Products Research rulings on the group 5 frames that #252 left unlabelled. Compared with the real
app code (orbyn-code, read only). Only the named sections change, plus the text of the table-of-contents links of the
five renamed ACP frames. Idempotent: an edit that is already applied is skipped. From the repository root:
  python3 kit/fix_group5_rulings.py

  1. Library (workflow-*, 19 frames): a small Planned pill on the Library header (the + menu item in workflow-launcher).
  2. acp-* (6 frames incl. details-popover): no "Preview protocol" label; the plain line "Prefers ACP v2, falls back to v1";
     OpenCode is not drawn as an ACP row (the example agent is Goose, an example row of the ACP registry).
  3. changes-scope-menu: the code's menu (Changes, Uncommitted, Latest turn, Turn, Commits); no Thread scope.
  4. comment-crew-menu: "After the beta" on Brief a worker and Finding for a reviewer lane.
  5. composer, composer-no-effort: the model menu is the model picker (no number hints, no Effort row).
  6. Gemini CLI is not a built-in provider: removed from model-picker*, provider-picker*, connect-agent*.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

PLANNED = '<span class="st planned" style="margin-left:8px;height:20px"><i class="sd"></i>Planned</span>'
PLANNED_INLINE = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
AFTER = '<span class="sbb-label" style="margin:0;font-size:11px">After the beta</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(sid, old, new):
    """Replace old by new once in section sid; skip when already applied; stop when neither is there."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if old in new and new in sec:
        return  # already applied (the old text is a prefix of the new text)
    if old in sec:
        if sec.count(old) != 1:
            sys.exit('%s: %r found %d times' % (sid, old[:60], sec.count(old)))
        src = src[:a] + sec.replace(old, new) + src[b:]
    elif new not in sec:
        sys.exit('%s: %r not found' % (sid, old[:60]))


def between(sid, start, end, new):
    """Replace from start (inclusive) up to end (exclusive) in section sid; skip when already applied."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if new in sec:
        return
    i = sec.find(start)
    if i < 0:
        sys.exit('%s: start %r not found' % (sid, start[:60]))
    j = sec.index(end, i)
    src = src[:a] + sec[:i] + new + sec[j:] + src[b:]


def section(sid):
    a, b = span(sid)
    return src[a:b]


def para(sid, add):
    """Append a sentence to the section's first paragraph (skipped when it is already there)."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if add in sec:
        return
    i = sec.index('</p>')
    src = src[:a] + sec[:i] + add + sec[i:] + src[b:]


# ---------------------------------------------------------------- 1. Library
WORKFLOW = re.findall(r'<section id="(workflow-[^"]+)"', src)
assert len(WORKFLOW) == 19, WORKFLOW
for sid in WORKFLOW:
    if sid == 'workflow-launcher':
        a_, b_ = span(sid)
        sec_ = src[a_:b_]
        old_ = 'Library<span class="k"></span></div>'
        new_ = 'Library<span class="k">' + PLANNED + '</span></div>'
        if old_ in sec_:
            assert sec_.count(old_) == 1
            src = src[:a_] + sec_.replace(old_, new_) + src[b_:]
        elif new_ not in sec_:
            sys.exit('launcher menu item not found')
        continue
    edit(sid, '<b>Library</b>', '<b>Library</b>' + PLANNED)
LIB_NOTE = ' The Library is Planned: the beta app has no workflows, prompts or env sets yet, so the Library header carries a small Planned pill; the rest of the frame is the design.'
LIB_NOTE_MENU = ' The Library is Planned: the beta app has no workflows, prompts or env sets yet, so its item in the menu carries a small Planned pill; the rest of the frame is the design.'
for sid in WORKFLOW:
    para(sid, LIB_NOTE_MENU if sid == 'workflow-launcher' else LIB_NOTE)

# ---------------------------------------------------------------- 2. ACP
PREFERS = 'Prefers ACP v2, falls back to v1'
TOC = [
    ('acp-label', 'ACP “Preview protocol”: where the label shows', 'ACP protocol: where it shows'),
    ('acp-fallback', 'ACP “Preview protocol”: Orbyn runs it as version 1', 'ACP protocol: an agent that has not moved to v2'),
    ('acp-refused', 'ACP “Preview protocol”: the engine speaks only version 2', 'ACP agent: could not start'),
    ('acp-detail', 'ACP “Preview protocol”: in the provider’s detail', 'ACP protocol: in the agent’s detail'),
    ('acp-details-popover', 'ACP “Preview protocol”: in the Details popover', 'ACP protocol: in the Details popover'),
]
for sid, old, new in TOC:
    edit(sid, '<h2>' + old + '</h2>', '<h2>' + new + '</h2>')
    old_a = '<a href="#%s">%s</a>' % (sid, old)
    new_a = '<a href="#%s">%s</a>' % (sid, new)
    if old_a in src:
        assert src.count(old_a) == 1
        src = src.replace(old_a, new_a)
    elif new_a not in src:
        sys.exit('toc link %s not found' % sid)

# acp-label
edit('acp-label',
     '<p>Orbyn speaks ACP version 1. The label “Preview protocol” marks an engine that answered with a newer version and is running in version 1’s shape. It shows in three places, in the same words each time: the engine’s detail in Settings, the Details popover and the route card. It is not in the thread header. In the Settings list and the engine picker it appears as the engine’s state, in the same words. It is a label, not a warning.</p>',
     '<p>Orbyn prefers ACP v2 and falls back to v1 for an agent that has not moved to v2. For an agent from the ACP registry that is one plain line, “' + PREFERS + '”, in the agent’s detail in Settings and in the Details popover. It is text, not a label or a warning, and it is not in the thread header. Codex, Claude, Cursor, Grok, OpenCode and Pi are providers of their own and do not carry it. Goose is an example row from the ACP registry.</p>')
between('acp-label', '<div class="card" style="gap:6px"><span class="t3" style="font-size:12px">Engine’s detail and list row</span>', '</div></div><div class="ecomp">',
        '<div class="card" style="gap:6px;margin-bottom:14px"><span class="t3" style="font-size:12px">Agent’s detail and list row (Settings › Providers)</span>'
        '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto;border:0;min-height:36px"><span class="pl" style="background:var(--sel);color:var(--t1)">G</span>'
        '<span>Goose <span class="t3">· 1.4.0</span><br><span class="t3" style="font-size:12px">' + PREFERS + '</span></span>'
        '<span style="display:flex;gap:6px"><span class="st ok"><i class="sd"></i>Ready</span></span></div>'
        '<span class="t3" style="font-size:12px;padding-top:6px">Details popover row</span>'
        '<div style="display:flex;gap:8px;align-items:center;height:32px"><span class="t3">Protocol</span><span style="color:var(--t1)">' + PREFERS + '</span><span class="t3">Goose</span></div>')

# acp-fallback
edit('acp-fallback',
     '<p>When an engine replies with version 2 but in version 1’s shape, Orbyn runs it as version 1 and says so once in the thread, in a quiet line that does not ask for anything. No setting changes.</p>',
     '<p>Orbyn prefers ACP v2. An agent that has not moved to v2 still works: Orbyn negotiates v1 and runs it through the same integration. The thread says so once, in a quiet line that does not ask for anything. No setting changes. The line is ' + PLANNED_INLINE + ': the beta app does not show it.</p>')
edit('acp-fallback', '<div>This engine answered with ACP version 2 in version 1’s shape. Orbyn is running it as version 1.</div><div class="end"><span class="ghost sm">Details</span></div>',
     '<div>Goose has not moved to ACP v2, so Orbyn is running it as v1.</div><div class="end">' + PLANNED_INLINE + '<span class="ghost sm">Details</span></div>')

# acp-refused: Orbyn speaks v2 as well as v1, so "needs ACP 2" cannot happen; the frame is an agent that does not start
edit('acp-refused',
     '<p>An engine that replies in version 2’s own shape cannot run: Orbyn does not speak that version yet and no engine that does has been seen. The thread says which engine and gives one reason line, “It needs ACP 2.” It offers no workaround: no button that starts the engine another way, and no suggestion to switch; the normal engine picker is still there. Red is not used: nothing failed, it is not supported.</p>',
     '<p>When an ACP agent does not start, the thread says which agent and gives one line pointing to its detail in Settings › Providers. It offers no workaround: no button that starts the agent another way and no suggestion to switch; the normal engine picker is still there. Orbyn speaks ACP v2 and v1, so a protocol version is not the reason this frame draws.</p>')
edit('acp-refused', '<b style="font-weight:500;color:var(--t1)">Orbyn can’t run this engine yet.</b><br><span class="t3">It needs ACP 2. Nothing was started and nothing changed.</span>',
     '<b style="font-weight:500;color:var(--t1)">Orbyn could not start Goose.</b><br><span class="t3">Open its detail in Settings › Providers to see why. No setting changed.</span>')

# acp-detail
edit('acp-detail',
     '<p>The provider’s own page has a Protocol row with the version Orbyn offered and the version the engine answered, so the label can be traced. “Not verified” covers the version 2 path: no engine seen speaks it.</p>',
     '<p>An ACP agent’s own page has a Protocol row with one plain line, “' + PREFERS + '”: Orbyn offers v2 and negotiates v1 with an agent that has not moved. It is text, not a label. OpenCode is a provider of its own and is not drawn as an ACP agent. Goose is an example row from the ACP registry.</p>')
edit('acp-detail', '<h3 style="font-size:18px">OpenCode · over ACP</h3>', '<h3 style="font-size:18px">Goose · from the ACP registry</h3>')
edit('acp-detail', '<div class="lab2"><b>Version</b><small>2.2.5</small></div>', '<div class="lab2"><b>Version</b><small>1.4.0</small></div>')
edit('acp-detail', '<small>Orbyn offered ACP 1. OpenCode answered with 2 in version 1’s shape, so it runs as version 1.</small></div><span class="st beta">Preview protocol</span></div>',
     '<small>' + PREFERS + '.</small></div></div>')
edit('acp-detail', '<div class="srow"><div class="lab2"><b>Version 2</b><small>Orbyn does not speak ACP 2’s own shape. No engine seen speaks it, so this path is not verified.</small></div><span class="st "><i class="sd"></i>Not verified</span></div>', '')

# acp-details-popover
edit('acp-details-popover',
     '<p>For an engine running a Preview protocol the Details popover has one more row, Protocol, with the label and the version the engine runs as. The row is not drawn for other engines. It is the thread’s own place for the label; it is not in the thread header.</p>',
     '<p>For an ACP agent from the registry the Details popover has one more row, Protocol, with one plain line: “' + PREFERS + '”. The row is not drawn for the providers of their own (Codex, Claude, Cursor, Grok, OpenCode, Pi). It is text, not a label, and it is not in the thread header. Goose is an example row from the ACP registry.</p>')
edit('acp-details-popover', '<span class="row1"><span class="t2">10 ready</span></span><small>OpenCode</small>', '<span class="row1"><span class="t2">10 ready</span></span><small>Goose</small>')
edit('acp-details-popover', '<span class="row1"><span class="st beta">Preview protocol</span></span><small>OpenCode · runs as ACP 1</small>',
     '<span class="row1"><span class="t2">' + PREFERS + '</span></span><small>Goose</small>')
# details-popover: its description pointed at the label
edit('details-popover',
     'For an engine running a Preview protocol a Protocol row is added (see ACP “Preview protocol”: in the Details popover).',
     'For an ACP agent from the registry a Protocol row is added with the line “' + PREFERS + '” (see ACP protocol: in the Details popover).')

# ---------------------------------------------------------------- 3. Changes scope menu
edit('changes-scope-menu',
     '<p>Five scopes in one menu, with what each means in plain words. Turn and Commit open a second list to pick which one. The current scope is marked and named on the button. A scope with nothing in it is still listed; choosing it shows the empty state.</p>',
     '<p>The scope menu has the code’s labels in the code’s order: Changes (the branch against its base), Uncommitted (the working tree) and Latest turn, then two submenus, Turn (one entry per turn) and Commits (the branch’s commits). The current scope is marked and named on the button, here Uncommitted. A tool call is a scope too, but it is picked from a tool call in the thread, not from this menu; the button then reads Tool call. There is no Thread scope. An empty scope is still listed; choosing it shows the empty state.</p>')
edit('changes-scope-menu', '<span class="scope on" role="button" aria-haspopup="menu" aria-label="Scope: Working tree">Working tree<svg',
     '<span class="scope on" role="button" aria-haspopup="menu" aria-label="Diff scope: Uncommitted">Uncommitted<svg')
CHK = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>'
GAP = '<svg class="ic sm" aria-hidden="true" style="visibility:hidden"><use href="#i-check"/></svg>'
between('changes-scope-menu', '<div class="menu" role="menu" aria-label="Scope"', '</main></div></div></div>',
        '<div class="menu" role="menu" aria-label="Diff scope" style="left:566px;top:116px;width:220px">'
        '<div class="mi" role="menuitemradio" aria-checked="false" tabindex="0">' + GAP + 'Changes<span class="k"></span></div>'
        '<div class="mi on" role="menuitemradio" aria-checked="true" tabindex="0">' + CHK + 'Uncommitted<span class="k"></span></div>'
        '<div class="mi" role="menuitemradio" aria-checked="false" tabindex="0">' + GAP + 'Latest turn<span class="k"></span></div>'
        '<div class="mi" role="menuitem" aria-haspopup="menu" tabindex="0">' + GAP + 'Turn<span class="k" style="color:var(--t2)">›</span></div>'
        '<div class="mi" role="menuitem" aria-haspopup="menu" tabindex="0">' + GAP + 'Commits<span class="k" style="color:var(--t2)">›</span></div></div>')

# ---------------------------------------------------------------- 4. Comment menu in a crew
edit('comment-crew-menu',
     'Brief a worker… (turns the lines and text into a task brief for a crew worker, opening the brief form pre-filled), and Finding for a reviewer lane… (files it as an unconfirmed finding with the path and line, for a chosen reviewer lane). Outside a crew the menu is not shown.',
     'Brief a worker… (turns the lines and text into a task brief for a crew worker, opening the brief form pre-filled), and Finding for a reviewer lane… (files it as an unconfirmed finding with the path and line, for a chosen reviewer lane). Adding a lane left the beta, so Brief a worker… and Finding for a reviewer lane… each carry a small After the beta label. Outside a crew the menu is not shown.')
edit('comment-crew-menu', 'aria-label="Send as" style="right:30px;top:522px;width:260px"', 'aria-label="Send as" style="right:30px;top:522px;width:380px"')
edit('comment-crew-menu', 'Brief a worker…<span class="k"></span>', 'Brief a worker…<span class="k">' + AFTER + '</span>')
edit('comment-crew-menu', 'Finding for a reviewer lane…<span class="k"></span>', 'Finding for a reviewer lane…<span class="k">' + AFTER + '</span>')

# ---------------------------------------------------------------- 6. Gemini CLI is not a built-in provider
MP_CHIP = '<span class="mc" role="tab">Gemini CLI</span>'
MP_GROUP_START = '<div class="mph">Gemini CLI</div><div class="mpr" role="option"'
for sid in ['model-picker', 'model-picker-scroll-end', 'model-picker-narrow']:
    edit(sid, MP_CHIP, '')
    a, b = span(sid)
    sec = src[a:b]
    if MP_GROUP_START in sec:
        i = sec.index(MP_GROUP_START)
        j = sec.index('<div class="mph">OpenCode', i)
        src = src[:a] + sec[:i] + sec[j:] + src[b:]
edit('model-picker-narrow', 'The chips stay on one row and scroll sideways, with a fade at the right edge where they continue; the last chip is cut at the edge rather than wrapping.',
     'The chips stay on one row and scroll sideways when they do not all fit, with a fade at the right edge where they continue; a chip is cut at the edge rather than wrapping.')
# the end-of-list frame: with the Gemini CLI rows gone the Claude Code rows are the ones scrolled out above the top fade
mp_ = section('model-picker')
CLAUDE_ROWS = mp_[mp_.index('<div class="mph">Claude Code</div>'):mp_.index('<div class="mph">Codex</div>')]
assert CLAUDE_ROWS.count('<div class="mpr') == 3
LIST_END = '<div class="mpl end" role="listbox" aria-label="Models">'
if CLAUDE_ROWS not in section('model-picker-scroll-end'):
    edit('model-picker-scroll-end', LIST_END + '<div class="mph">Codex</div>', LIST_END + CLAUDE_ROWS + '<div class="mph">Codex</div>')
for sid in ['provider-picker', 'provider-picker-narrow']:
    # Grok is a provider of its own in the code; the signed-out row stays as the example of a signed-out engine
    edit(sid, '<div class="mph">Gemini CLI</div>', '<div class="mph">Grok</div>')
for sid, old in [('connect-agent', '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 230px 90px"><span><span class="pl" style="background:var(--sel);color:var(--t1)">G</span></span><span><b style="font-weight:500">Gemini CLI</b><br><span class="t3" style="font-size:12px">Not installed</span></span><span><span class="mono t2" style="font-size:11.5px">npm i -g @google/gemini-cli</span></span><span><span class="ghost"><svg class="ic sm"><use href="#i-copy"/></svg>Copy</span></span></div>'),
                 ('connect-agent-ready', '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 230px 90px"><span><span class="pl" style="background:var(--sel);color:var(--t1)">G</span></span><span><b style="font-weight:500">Gemini CLI</b><br><span class="t3" style="font-size:12px">0.31 · installed</span></span><span><span class="t3"></span></span><span><span class="pillx "><svg class="ic sm"><use href="#i-check"/></svg>Ready</span></span></div>')]:
    edit(sid, old, '')

# ---------------------------------------------------------------- 5. Composer: the model menu is the model picker
mp = section('model-picker')
mi = mp.index('<div class="menu mpick"')
MPICK = mp[mi:mp.index('</div></div></div>', mp.index('<span class="sb"', mi)) + len('</div></div>')]
assert MPICK.startswith('<div class="menu mpick"') and MPICK.count('<div class="mpr') == 7 and 'Gemini' not in MPICK, MPICK.count('<div class="mpr')
MPICK = re.sub(r'style="width:380px;left:96px;bottom:100px"', 'style="width:350px;left:96px;bottom:150px"', MPICK)
ROW_OPUS_ON = re.search(r'<div class="mpr on" role="option" aria-selected="true"><span class="mtx"><b>Opus 5\.5</b>.*?</span>(<svg[^>]*>.*?</svg>)</div>', MPICK)
CHECK_SVG = ROW_OPUS_ON.group(1)
MPICK_OPUS = MPICK
OPUS_OFF = ROW_OPUS_ON.group(0).replace('mpr on', 'mpr').replace('aria-selected="true"', 'aria-selected="false"').replace(CHECK_SVG, '')
MPICK_CODEX = MPICK.replace(ROW_OPUS_ON.group(0), OPUS_OFF)
GPT = '<div class="mpr" role="option" aria-selected="false"><span class="mtx"><b>GPT-5.2 Codex</b><small>Strong at long edits across many files.</small></span></div>'
assert MPICK_CODEX.count(GPT) == 1
MPICK_CODEX = MPICK_CODEX.replace(GPT, GPT.replace('mpr"', 'mpr on"').replace('aria-selected="false"', 'aria-selected="true"').replace('</span></div>', '</span>' + CHECK_SVG + '</div>'))

OLD_MENU_OPUS = re.compile(r'<div class="menu" style="left:150px;bottom:62px;width:250px"><div class="mh2">Claude Code</div>.*?<div class="mi "><svg[^>]*><use href="#i-[a-z]+"/></svg>Fast mode<span class="k">off</span></div></div>(?=<div class="menu" style="left:470px)', re.S)
for sid, new in [('composer', MPICK_OPUS), ('composer-no-effort', MPICK_CODEX)]:
    a, b = span(sid)
    sec = src[a:b]
    if new in sec:
        continue
    m = OLD_MENU_OPUS.search(sec)
    if not m:
        sys.exit('%s: old model menu not found' % sid)
    src = src[:a] + sec[:m.start()] + new + sec[m.end():] + src[b:]
FILES_MENU_OLD = '<div class="menu" style="left:470px;bottom:62px;width:290px"><div class="mh2">Files</div>'
FILES_MENU_NEW = '<div class="menu" style="left:470px;bottom:150px;width:290px"><div class="mh2">Files</div>'
for sid in ['composer', 'composer-no-effort']:
    edit(sid, FILES_MENU_OLD, FILES_MENU_NEW)
edit('composer',
     'and the access mode. Menus cast a shadow.',
     'and the access mode. The model menu is the model picker (see Model picker): a search field, provider chips and models, with no number hints and no Effort row; effort and Fast mode are set outside that menu. Menus cast a shadow.')
edit('composer-no-effort',
     'hides the effort pill and the Effort row in the model menu. No other control moves;',
     'hides the effort pill. The model menu is the same model picker as in the Composer frame, with GPT-5.2 Codex checked and no number hints. No other control moves;')

# ---------------------------------------------------------------- absolute wording and "end-to-end" in the frames this PR touches
def edit_n(sid, old, new, n):
    """Replace old by new in exactly n places of section sid (idempotent)."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if sec.count(old) == n:
        src = src[:a] + sec.replace(old, new) + src[b:]
    elif sec.count(old) != 0 or new not in sec:
        sys.exit('%s: %r found %d times, expected %d' % (sid, old[:60], sec.count(old), n))


for sid in WORKFLOW:
    if 'One end-to-end test still expects the old page;' in section(sid):
        edit(sid, 'One end-to-end test still expects the old page;', 'One test still expects the old page;')
edit('workflow-personal', 'They live only on this computer, are not in any repository and are not synced', 'They live on this computer, are not in a repository and are not synced')
edit('workflow-personal', 'so it is never unclear what a teammate can see.', 'so it is clear what a teammate can see.')
edit('workflow-insert', 'It never runs anything.', 'It does not run anything.')
edit('workflow-insert', 'the menu has only the composer and Copy in the beta.', 'the menu has the composer and Copy in the beta.')
edit('workflow-run', 'The command is only the text shown:', 'The command is the text shown:')
edit('workflow-run-error', 'The form never runs a command with a half-built line.', 'The form does not run a command with a half-built line.')
edit('workflow-run-result', 'masked as in any block.', 'masked as in a block.')
edit('workflow-env', 'The repo file never contains a secret’s value: only its name, so committing an env set cannot leak it.', 'The repo file does not contain a secret’s value, just its name, so committing an env set does not carry it.')
edit('workflow-env', 'shows the values on this screen only, hides them again', 'shows the values on this screen, hides them again')
edit_n('workflow-env', 'lists the secrets by name only (', 'lists the secrets by name (', 1)
edit_n('workflow-env', 'a secret’s value is kept on this computer only.', 'a secret’s value is kept on this computer.', 1)
edit_n('workflow-env-apply', 'lists the secrets by name only (', 'lists the secrets by name (', 1)
edit_n('workflow-env-apply', 'a secret’s value is kept on this computer only.', 'a secret’s value is kept on this computer.', 1)
edit('workflow-env-apply', 'nothing is written to disk,', 'no file is written,')
edit('workflow-env-apply', 'so a command never runs with a variable that is silently empty.', 'so a command does not run with a variable that is silently empty.')
edit('provider-picker-narrow', 'labels wrap, never truncate.', 'labels wrap and are not truncated.')
edit('connect-agent', 'Orbyn never sees the password.', 'Orbyn does not see the password.')
edit('connect-agent', 'it shows only while an agent is missing.', 'it shows while an agent is not ready.')
edit('connect-agent-ready', 'there is nothing to look again for, so Check again is not shown. Continue is the only forward step.', 'there is no agent to look for again, so Check again is not shown. Continue is the forward step.')

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')
