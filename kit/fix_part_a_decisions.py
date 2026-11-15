"""Engineer Designs and Components: Part A decisions of record (Products Research) and the narrow tab-strip rule.
Idempotent: every edit is guarded by its own marker. Run from the repo root.

1 MCP app access (I10): Allow once, Allow for this thread, Decline; Dismiss stays the engine's own; no standing
  "always for this project"; the URL request is marked "shown when the server sends one".
2 ACP Preview protocol (I31): shows in the engine's detail, the Details popover and the route card, not the thread header;
  an ACP 2-only engine is refused with "Orbyn can't run this engine yet" and the reason "It needs ACP 2", no workaround.
3 Provider facts (I46-I50): only what the parity notes record as observed is stated as fact; the rest says Not verified.
4 Install (I38): vendor links go to the official install page and show its domain.
5 Summaries (C4): four outcomes; No result reported vs Outcome unknown stated and shown.
6 Update all (I39): "used by other apps too" instead of "a shared binary".
7 Components: the overflow capacity rule with a 320 px example."""
import re, sys, os

ENG = 'artifacts/engineer-designs.html'
CMP = 'artifacts/components.html'
s = open(ENG).read()
c = open(CMP).read()
changed = [False]


def sec_span(t, sid):
    a = t.index('<section id="%s"' % sid)
    return a, t.index('</section>', a) + 10


def sub(t, sid, old, new, count=1):
    """Replace old by new inside section sid; no-op when old is absent (already applied)."""
    a, b = sec_span(t, sid)
    body = t[a:b]
    if old not in body or new in body:
        return t
    body = body.replace(old, new, count)
    changed[0] = True
    return t[:a] + body + t[b:]


def sub_re(t, sid, pat, new, flags=re.S):
    a, b = sec_span(t, sid)
    body = t[a:b]
    nb, n = re.subn(pat, new, body, count=1, flags=flags)
    if not n:
        return t
    changed[0] = True
    return t[:a] + nb + t[b:]


# ---------------------------------------------------------------- 0 Settings left column was styled as a diff line
# The diff line class `.l` (monospace, 11.5 px, pre-wrap, grid) leaked into the Settings left column (`.split>.l`) on 109 frames
# since the Changes frames were added. The column takes the page font again.
FIX_CSS = '/* split column is not a diff line */.split>.l{font:inherit;line-height:normal;white-space:normal;overflow-wrap:normal;color:inherit;padding-right:10px}\n'
if '/* split column is not a diff line */' not in s:
    k = s.rindex('</style>')
    s = s[:k] + FIX_CSS + s[k:]
    changed[0] = True

# ---------------------------------------------------------------- 1 MCP app access
ALLOW_OLD = '<span class="ghost">Decline</span><span class="btn">Allow</span>'
ALLOW_NEW = '<span class="ghost">Decline</span><span class="ghost">Allow for this thread</span><span class="btn">Allow once</span>'
for sid in ('mcpaccess-allow', 'mcpaccess-queued', 'mcpaccess-error'):
    s = sub(s, sid, ALLOW_OLD, ALLOW_NEW)
s = sub(s, 'mcpaccess-sending', '<span class="ghost" style="opacity:.4">Decline</span><span class="btn" style="opacity:.7">',
        '<span class="ghost" style="opacity:.4">Decline</span><span class="ghost" style="opacity:.4">Allow for this thread</span><span class="btn" style="opacity:.7">')
s = sub(s, 'mcpaccess-narrow', '<span class="ghost">Decline</span><span class="btn">Allow</span><span style="flex:1"></span><span class="icb" aria-label="More">',
        '<span class="ghost">Decline</span><span class="btn">Allow once</span><span style="flex:1"></span><span class="icb" aria-label="More: Allow for this thread, Dismiss">')
s = sub(s, 'mcpaccess-narrow', 'Dismiss moves into a ⋯ menu below 480 px.',
        'Allow for this thread and Dismiss move into a ⋯ menu below 480 px, so Decline and Allow once stay on one row.')
s = sub(s, 'mcpaccess-allow', 'Allow answers this one request; Dismiss closes the request without answering.',
        'There are three answers: Allow once answers this request; Allow for this thread answers it and answers the same request the same way for the rest of this thread, and that ends with the thread; Decline answers no. Dismiss is the engine’s own and closes the request without answering. There is no “always for this project” in the beta: a standing grant needs settings and an audit trail that do not exist yet.')
s = sub(s, 'mcpaccess-allow', 'Allow answers this one request. Orbyn passes your answer to the engine; it grants nothing itself.',
        'Allow once answers this request only. Allow for this thread also answers the same request again in this thread and stops at the end of the thread. Orbyn passes your answer to the engine; it grants nothing of its own.')
s = sub(s, 'mcpaccess-resolved', 'Allowed, Declined and Dismissed each have their own wording.',
        'Allowed once, Allowed for this thread, Declined and Dismissed each have their own wording.')
# the resolved rows are assigned as a whole: Allowed once, Allowed for this thread, Declined, Dismissed, then the result
def _step(icon, text, time=None):
    t = '<span class="t3" style="margin-left:auto">%s</span>' % time if time else ''
    return '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>%s%s</div>' % (icon, text, t)


STEPS = ('<div class="steps">'
         + _step('i-check', 'Allowed once · Linear · create issue', '14:07')
         + _step('i-check', 'Allowed for this thread · Notion · search', '14:08')
         + _step('i-x', 'Declined · GitHub · create pull request', '14:09')
         + _step('i-minus', 'Dismissed · Notion · read page', '14:10')
         + _step('i-edit', 'Created issue <span class="t2">ORB-214</span>')
         + '</div>')
a, b = sec_span(s, 'mcpaccess-resolved')
body = s[a:b]
nb, n = re.subn(r'<div class="steps">(?:<div class="step">.*?</div>)+</div>', lambda m: STEPS, body, count=1, flags=re.S)
if n and nb != body:
    s = s[:a] + nb + s[b:]
    changed[0] = True
s = sub(s, 'mcpaccess-url', 'Orbyn opens the address in your browser. It does not see what you enter there.',
        'Shown when the server sends one. Orbyn opens the address in your browser. It does not see what you enter there.')
a, b = sec_span(s, 'mcpaccess-url')
if 'whichever engine runs the thread' not in s[a:b]:
    s = sub_re(s, 'mcpaccess-url', r'(</p><div class="stage">)', ' This request is not tied to one engine: an MCP server can send it whichever engine runs the thread, so it is drawn only for the case where the server sends one. Engineering checks it per engine.\\1')

# ---------------------------------------------------------------- 2 ACP Preview protocol
HDR_CHIP = re.compile(r'(<div class="ph bar">.*?)<span class="st beta"[^>]*>Preview protocol</span>(.*?<div class="tl">)', re.S)
for sid in ('acp-label', 'acp-fallback'):
    a, b = sec_span(s, sid)
    body = s[a:b]
    nb, n = HDR_CHIP.subn(r'\1\2', body, count=1)
    if n:
        s = s[:a] + nb + s[b:]
        changed[0] = True
s = sub(s, 'acp-label',
        'It shows in three places and is the same words each time: the provider row, the engine picker and the thread header. It is a label, not a warning.',
        'It shows in three places, in the same words each time: the engine’s detail in Settings, the Details popover and the route card. It is never in the thread header. In the Settings list and the engine picker it appears as the engine’s state, in the same words. It is a label, not a warning.')
# extra rows under the existing two (Details popover row and route card row)
a, b = sec_span(s, 'acp-label')
body = s[a:b]
if 'Details popover row' not in body:
    anchor = '<b style="font-weight:400;color:var(--t1)">OpenCode</b><span class="st beta">Preview protocol</span></div>'
    extra = ('<span class="t3" style="font-size:12px;padding-top:6px">Details popover row</span>'
             '<div style="display:flex;gap:8px;align-items:center;height:32px"><span class="t3">Protocol</span><span class="st beta">Preview protocol</span><span class="t3">OpenCode · runs as ACP 1</span></div>'
             '<span class="t3" style="font-size:12px;padding-top:6px">Route card (Crew)</span>'
             '<div style="display:flex;gap:8px;align-items:center;height:32px"><b style="font-weight:400;color:var(--t1)">Engine OpenCode</b><span class="st beta">Preview protocol</span></div>')
    if anchor in body:
        body = body.replace(anchor, anchor + extra, 1)
        body = body.replace('>Provider row<', '>Engine’s detail and list row<', 1)
        s = s[:a] + body + s[b:]
        changed[0] = True

# refusal: reason line, no workaround
s = sub(s, 'acp-refused',
        '<b style="font-weight:500;color:var(--t1)">Orbyn can’t run this engine yet.</b><br><span class="t3">It speaks ACP version 2, and Orbyn speaks version 1. Nothing was started and nothing changed.</span></div><div class="end"><span class="btn sm">Choose another engine</span><span class="ghost sm">Details</span></div>',
        '<b style="font-weight:500;color:var(--t1)">Orbyn can’t run this engine yet.</b><br><span class="t3">It needs ACP 2. Nothing was started and nothing changed.</span></div><div class="end"><span class="ghost sm">Details</span></div>')
s = sub(s, 'acp-refused',
        'The thread says which engine and what the person can do: pick another engine or update Orbyn later.',
        'The thread says which engine and gives one reason line, “It needs ACP 2.” It offers no workaround: no button that starts the engine another way, and no suggestion to switch; the normal engine picker is still there.')

# new frame: the Details popover with the Protocol row
# a first build of this frame left a stray "Claude Code" label in the Protocol row: rebuild it
if 'id="acp-details-popover"' in s:
    xa, xb = sec_span(s, 'acp-details-popover')
    if 'Claude Code</small>' in s[xa:xb]:
        s = s[:xa] + s[xb:]
        s = s.replace('<a href="#acp-details-popover">ACP “Preview protocol”: in the Details popover</a>', '')
        changed[0] = True
if 'id="acp-details-popover"' not in s:
    a, b = sec_span(s, 'details-popover')
    t = s[a:b].replace('id="details-popover"', 'id="acp-details-popover"', 1)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>',
               '<h2>ACP “Preview protocol”: in the Details popover</h2><p>For an engine running a Preview protocol the Details popover has one more row, Protocol, with the label and the version the engine runs as. The row is not drawn for other engines. It is the thread’s own place for the label; it is not in the thread header.</p>',
               t, count=1, flags=re.S)
    m = re.search(r'<div class="drow" role="button" tabindex="0" aria-label="Tools">.*?</svg></div>', t, re.S)
    assert m, 'Tools row not found in details-popover'
    tools_row = m.group(0)
    proto = tools_row.replace('aria-label="Tools"', 'aria-label="Protocol"', 1)
    proto = re.sub(r'<span class="dl">Tools</span><span class="dv">.*?</small></span>',
                   '<span class="dl">Protocol</span><span class="dv"><span class="row1"><span class="st beta">Preview protocol</span></span><small>OpenCode · runs as ACP 1</small></span>',
                   proto, count=1, flags=re.S)
    t = t.replace(tools_row, tools_row.replace('<small>Claude Code</small>', '<small>OpenCode</small>', 1) + proto, 1)
    ia, ib = sec_span(s, 'acp-detail')
    s = s[:ib] + t + s[ib:]
    nav = '<a href="#acp-detail">ACP “Preview protocol”: in the provider’s detail</a>'
    s = s.replace(nav, nav + '<a href="#acp-details-popover">ACP “Preview protocol”: in the Details popover</a>', 1)
    changed[0] = True
s = sub(s, 'acp-details-popover', '>Opus 5.5<', '>DeepSeek V4<')
s = sub(s, 'details-popover', 'the values here are samples.',
        'the values here are samples. For an engine running a Preview protocol a Protocol row is added (see ACP “Preview protocol”: in the Details popover).')

# ---------------------------------------------------------------- 3 provider facts
s = sub(s, 'provider-opencode',
        'Allow once, or for this workspace, for .env files and similar.',
        'OpenCode asks before every read, .env files included. Orbyn answers with allow once and never allow always; Orbyn’s own remember rule covers repeats. Seen on OpenCode 2.2.5 on macOS.')
s = sub(s, 'provider-opencode',
        'Update to 1.14.19 or later for everything Orbyn offers.',
        'Update to 1.14.19 or later for everything Orbyn offers. The 1.14.19 minimum is not yet in the signed list of tested versions.')
s = sub(s, 'provider-cursor',
        'Change account and Sign out stop this instance’s running threads. The sub-agent threads it starts are read-only.',
        'Not verified, as designed but never seen on a real install: Change account and Sign out stop this instance’s running threads, and the sub-agent threads it starts are read-only.')
s = sub(s, 'provider-fx',
        'fx’s Auto mode writes without asking, so Orbyn cannot ask before it acts. Use Supervised if you want to be asked.',
        'fx’s Auto mode is described as writing without asking, which has not been seen on a real install. Orbyn labels it Unmanaged because it could not ask before it acts. Use Supervised if you want to be asked.')
s = sub(s, 'provider-fx',
        'Its Auto mode writes without asking, so Orbyn labels it Unmanaged and says which mode.',
        'Its Auto mode is described as writing without asking (not verified on a real install), so Orbyn labels it Unmanaged and says which mode.')

# the fx Auto-mode claim in list rows and pickers is "described as", never stated as seen
for sid in ('provider-list', 'provider-list-narrow', 'updateall-confirm', 'updateall-narrow'):
    s = sub(s, sid, 'Its Auto mode writes without asking.', 'Its Auto mode is described as writing without asking.')
for sid in ('provider-picker', 'provider-picker-narrow'):
    s = sub(s, sid, 'its Auto mode writes without asking', 'its Auto mode is described as writing without asking')

# the narrow dialog said "Update 2 engines?" but listed one: same two engines and the skipped line as the wide dialog
s = sub(s, 'updateall-narrow',
        '<div class="pa-log"><span><b>Codex</b> 0.166.0 → 0.167.0</span><span>npm install -g @openai/codex@latest</span></div><div class="acts">',
        '<div class="pa-log"><span><b>Codex</b> 0.166.0 → 0.167.0</span><span>npm install -g @openai/codex@latest</span><span style="margin-top:6px"><b>Claude Code</b> 2.1.318 → 2.1.319</span><span>brew upgrade claude-code</span></div><p style="font-size:12px">Skipped: OpenCode is used by other apps too, so update it where you installed it. Gemini CLI has no installer Orbyn recognises.</p><div class="acts">')

# ---------------------------------------------------------------- 4 vendor install links with the domain
s = sub(s, 'install-vendor', 'Open Cursor’s instructions</span>', 'Open Cursor’s instructions · cursor.com</span>')
s = sub(s, 'install-vendor', 'Follow Cursor’s own instructions. Orbyn does not install it for you.',
        'Follow Cursor’s own instructions on its official install page, cursor.com. Orbyn installs nothing itself.')
s = sub(s, 'install-vendor', 'The card shows the vendor’s own instructions and Check again;',
        'The card links to the vendor’s official install page and shows its domain, and has Check again;')
s = sub(s, 'provider-grok', 'Open xAI’s instructions</span>', 'Open xAI’s instructions · x.ai</span>')
s = sub(s, 'provider-grok', 'Follow xAI’s own instructions, then check again.', 'Follow xAI’s own instructions on its official page, x.ai, then check again.')

# ---------------------------------------------------------------- 5 summaries: four outcomes
s = s.replace('Summaries: three outcomes, never mixed', 'Summaries: four outcomes, never mixed')
s = sub(s, 'summary-outcomes',
        'each call shows one of three outcomes. “Succeeded” and “Failed” are what the engine reported. “No result reported” is a call that started and never returned a result. Older logs and items without an outcome read “Outcome unknown” and are not counted as success.',
        'each call shows one of four outcomes. “Succeeded” and “Failed” are what the engine reported. “No result reported” means the engine ended without a result for that call. “Outcome unknown” means the run was interrupted or its state was lost, so nobody can say what happened; older logs and items without an outcome read the same. Neither is counted as success.')
s = sub(s, 'summary-outcomes', 'No result reported</span>', 'No result reported · ended without one</span>')
s = sub(s, 'summary-outcomes', 'Outcome unknown · older log</span>', 'Outcome unknown · run interrupted</span>')
s = sub(s, 'summary-outcomes', 'The build step has no recorded outcome, so the summary does not count it as passed.',
        'The fetch ended without a result and the build’s run was interrupted, so the summary counts neither as passed.')

# ---------------------------------------------------------------- 6 Update all wording
s = sub(s, 'updateall-confirm',
        'Skipped: OpenCode (a shared binary), Gemini CLI (no installer Orbyn recognises).',
        'Skipped: OpenCode is used by other apps too, so update it where you installed it. Gemini CLI has no installer Orbyn recognises.')
for sid in ('updateall-confirm', 'updateall-running', 'updateall-partial', 'updateall-offline', 'updateall-none', 'updateall-narrow', 'provider-list', 'provider-list-narrow'):
    s = sub(s, sid, 'a shared binary', 'used by other apps too')

# patch a first build of the Components example whose caption was clipped inside the app box
OLD_CAP = '<div class="app" data-th="light"><span class="cap" style="display:block;margin:0 0 6px">320 px · nine open tabs · five shown, four in ⋯ · the active tab is always shown</span>'
NEW_CAP = '<span class="cap" style="flex-basis:100%">320 px · nine open tabs · five shown, four in ⋯ · the active tab is always shown</span><div class="app" data-th="light">'
if OLD_CAP in c:
    c = c.replace(OLD_CAP, NEW_CAP, 1)
    changed[0] = True

# screen count and Components
n = s.count('<section id=')
s2 = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
if s2 != s:
    s = s2
    changed[0] = True

# ---------------------------------------------------------------- 7 Components: overflow rule with the 320 px example
if 'ptabs-capacity-example' not in c:
    ea, eb = sec_span(s, 'panel-tabs-overflow')
    ov = s[ea:eb]
    m = re.search(r'<div class="tpanel" style="width:320px">.*?</div></div></div></div>', ov, re.S)
    assert m, 'overflow example not found'
    panel = m.group(0)
    panel = panel.replace('<div class="tpanel" style="width:320px">', '<div class="tpanel" style="width:320px;position:relative">', 1)
    demo = ('<div class="cmp-demo ptabs-capacity-example" style="margin-top:14px">'
            '<span class="cap" style="flex-basis:100%">320 px · nine open tabs · five shown, four in ⋯ · the active tab is always shown</span>'
            '<div class="app" data-th="light">' + panel + '</div></div>')
    a, b = sec_span(c, 'panel-tab-strip')
    body = c[a:b]
    body = body.replace('<div class="cmp-spec">', demo + '<div class="cmp-spec">', 1)
    body = body.replace('<b>Overflow</b><span>⋯ appears only when open tabs exceed the slots that fit; the active tab stays visible</span>',
                        '<b>Overflow</b><span>⋯ appears only when open tabs exceed the slots that fit; the active tab stays visible. Slots = floor((panel width − 2 px border − 16 px padding − 58 px end buttons) ÷ 34 px), where 34 px is a 32 px slot plus its 2 px gap: 7 slots at 320 px, 8 at 380 px. Tabs shown = slots − 1 for the + slot, or slots − 2 when ⋯ is needed too. The ⋯ menu lists the hidden tabs by name in their original order. This applies to every app’s side panel at every narrow width; no tab is ever cut off.</span>', 1)
    c = c[:a] + body + c[b:]
    changed[0] = True

open(ENG, 'w').write(s)
open(CMP, 'w').write(c)
print('changed' if changed[0] else 'no change')
