"""Engineer Designs: a limit window is shown only for Codex; Claude Code and OpenCode read "Not reported".
Idempotent (every edit sets a fixed end state). Run from the repo root.

Frames (ids unchanged): usage-claude-windows, -loading, -near, -reached, -unavailable, -signedout, -narrow,
usage-limits, usage-providers, usage-providers-narrow, usage-providers-error.
Only existing classes are used (grp, pc-win, pc-row, pc-bar, st, pl, ghost, t3), so no new CSS.
"""
import re

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()


def sec(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def retitle(sid, new_title, desc):
    """Set the h2 and the page-nav title, and replace the description paragraph."""
    global s
    m = sec(sid)
    h = m.group(0)
    old_title = re.search(r'<h2>(.*?)</h2>', h).group(1)
    h = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda _: '<h2>%s</h2><p>%s</p>' % (new_title, desc), h, count=1, flags=re.S)
    s = s[:m.start()] + h + s[m.end():]
    old_nav = '<a href="#%s">%s</a>' % (sid, old_title)
    new_nav = '<a href="#%s">%s</a>' % (sid, new_title)
    if old_nav != new_nav and old_nav in s:
        assert s.count(old_nav) == 1, (sid, 'nav')
        s = s.replace(old_nav, new_nav)
    else:
        assert new_nav in s, (sid, 'nav missing')


def set_pad(sid, content):
    """Replace the page body (everything inside the padded column) of a Limits frame."""
    global s
    m = sec(sid)
    h = m.group(0)
    start = '<div class="pad" style="padding-top:0">'
    j = h.index(start)
    k = h.rindex('</div></div></main>')
    h = h[:j] + start + content + h[k:]
    s = s[:m.start()] + h + s[m.end():]


# ---- building blocks (same markup the existing frames use) ----
def grp(t):
    return '<div class="grp" style="padding:18px 0 4px">%s</div>' % t


NR = '<span class="st "><i class="sd"></i>Not reported</span>'


def not_reported_row(label, small):
    return ('<div class="pc-win" style="grid-template-columns:minmax(0,1fr) auto"><div>'
            '<b style="font-weight:400;color:var(--t1)">%s</b><small>%s</small></div>%s</div>' % (label, small, NR))


def window(name, sub, pct, resets, state='', dim=False):
    right = ('<span class="st "><i class="sd"></i>%s</span>' % state) if state else ''
    return ('<div class="pc-win"><div><b style="font-weight:400;color:var(--t1)">%s</b><small>%s</small></div>'
            '<div style="display:flex;align-items:center;gap:10px"><span class="pc-bar"><i style="width:%d%%"></i></span>'
            '<span class="t2" style="font-size:12.5px;min-width:70px">%d%% used</span></div>'
            '<span style="display:flex;gap:8px;justify-content:flex-end;align-items:center;white-space:nowrap">'
            '<span class="t3" style="font-size:12.5px">%s</span>%s</span></div>' % (name, sub, pct, pct, resets, right))


def tile(letter):
    return '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % letter


def prow(letter, name, sub, right):
    return ('<div class="pc-row"><span>%s</span><span><b>%s</b><small>%s</small></span>'
            '<span style="display:flex;gap:8px;align-items:center">%s</span></div>' % (tile(letter), name, sub, right))


CLAUDE = grp('Claude Code · Personal')
CLAUDE_ROW = not_reported_row('Subscription window', 'Claude Code doesn’t report one. Usage and cost are on the Usage tab.')
SPIN = '<i class="spin" aria-label="Loading"></i>'

# ---- the seven Claude-window frames ----
retitle('usage-claude-windows', 'Usage, Limits: Claude Code, no window',
        'Claude Code does not report a subscription window to Orbyn, so its row reads Not reported: no bar, no percentage and no reset time. '
        'Its usage and cost are still on the Usage tab, from the history files on this computer. Nothing here is a zero or an estimate.')
set_pad('usage-claude-windows', CLAUDE + CLAUDE_ROW)

retitle('usage-claude-windows-loading', 'Usage, Limits: Codex window, loading',
        'Opening Limits asks Codex once, through its own app-server. The label stays and the figure loads: nothing shows for the first 400 ms, '
        'then the Codex row shows a quiet placeholder bar. Claude Code is not asked: its row already reads Not reported.')
set_pad('usage-claude-windows-loading',
        CLAUDE + CLAUDE_ROW + grp('Codex')
        + '<div class="t3" style="font-size:12px;padding:2px 0 6px">Asking Codex…</div>'
        + '<div class="pc-win"><div><b style="font-weight:400;color:var(--t1)">Weekly limit</b></div>'
          '<div style="display:flex"><span class="pc-bar"><i style="width:0"></i></span></div><span class="t3">%s</span></div>' % SPIN)

retitle('usage-claude-windows-near', 'Usage, Limits: a Codex window near its cap',
        'Only Codex reports a window. At 90% or more the row stays in neutral ink and says Near the limit, with when it resets; amber is only for Needs you, '
        'so the bar and the number are not coloured. The thread header shows the same window beside the engine (see thread limit near).')
set_pad('usage-claude-windows-near',
        CLAUDE + CLAUDE_ROW + grp('Codex')
        + window('5-hour window', 'Resets in 38 min', 93, 'Resets 15:10', state='Near the limit')
        + window('Weekly limit', 'Resets Mon 9 Nov', 62, 'Resets Mon 9 Nov'))

retitle('usage-claude-windows-reached', 'Usage, Limits: a Codex window reached',
        'At 100% the Codex row says Limit reached and when it resets, in neutral ink. Orbyn does not block the thread: the engine reports its own refusal in the thread, '
        'which is where the person decides whether to wait or switch engine. Claude Code has no window to reach, so its row stays Not reported.')
set_pad('usage-claude-windows-reached',
        CLAUDE + CLAUDE_ROW + grp('Codex')
        + window('5-hour window', 'Resets in 1 h 02 min', 100, 'Resets 16:20', state='Limit reached')
        + window('Weekly limit', 'Resets Mon 9 Nov', 71, 'Resets Mon 9 Nov'))

retitle('usage-claude-windows-unavailable', 'Usage, Limits: Claude Code beside Codex',
        'Claude Code doesn’t report a window, so its row says Not reported in plain words and the engines that do report keep theirs. '
        'It never shows a zero, and nothing tells the person to update Claude Code to get one.')
set_pad('usage-claude-windows-unavailable',
        CLAUDE + not_reported_row('Subscription window', 'Claude Code doesn’t report one.') + grp('Codex')
        + window('Weekly limit', 'Resets Mon 9 Nov', 62, 'Resets Mon 9 Nov'))

retitle('usage-claude-windows-signedout', 'Usage, Limits: Codex signed out',
        'If Codex is signed out its window can’t be read. The row says so and sends the person to Providers; the sign-in happens in the engine’s own way '
        'and Orbyn handles no credentials. Claude Code keeps its Not reported row, signed in or not.')
set_pad('usage-claude-windows-signedout',
        CLAUDE + not_reported_row('Subscription window', 'Claude Code doesn’t report one.') + grp('Codex')
        + '<div class="pc-win" style="grid-template-columns:minmax(0,1fr) auto"><div><b style="font-weight:400;color:var(--t1)">Weekly limit</b>'
          '<small>Codex is signed out. Sign in with the CLI, then check again.</small></div>'
          '<span style="display:flex;gap:8px"><span class="ghost sm">Open Providers</span><span class="ghost sm">Check again</span></span></div>')

retitle('usage-claude-windows-narrow', 'Usage, Limits: Claude Code and Codex, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, '
        'longer text wraps inside its column, and nothing is cut off or scrolls sideways.')
set_pad('usage-claude-windows-narrow',
        CLAUDE + not_reported_row('Subscription window', 'Claude Code doesn’t report one. Usage and cost are on the Usage tab.') + grp('Codex')
        + window('Weekly limit', 'Resets Mon 9 Nov', 62, 'Resets Mon 9 Nov'))

# ---- usage-limits: no Claude Code windows in the pooled table ----
m = sec('usage-limits')
h = m.group(0)
row_c = lambda text: ('<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">C</span> Claude Code</span><span>%s</span></div>' % text)
old1, old2 = row_c('5-hour limit 41% used · resets 16:20'), row_c('Weekly limit 38% used · resets Mon 9 Nov')
new1 = row_c('<span class="t3">Not reported</span>')
if old1 in h:
    h = h.replace(old1 + old2, new1)
    assert old2 not in h
h = h.replace('Windows close to their cap are amber.',
              'Only Codex reports a window; Claude Code reads Not reported, never a zero. Windows close to their cap stay in neutral ink, because amber is for Needs you.')
s = s[:m.start()] + h + s[m.end():]

# ---- other providers: OpenCode Go reports no allowance; the read-failed example is Codex ----
OC_BAR = ('<span class="pc-bar" style="min-width:90px"><i style="width:24%"></i></span><span class="t2" style="font-size:12.5px">24% used</span>'
          '<span class="st "><i class="sd"></i>Not verified</span>')
OC_NARROW = '<span class="pc-bar" style="min-width:60px"><i style="width:24%"></i></span><span class="st "><i class="sd"></i>Not verified</span>'
for sid, old_right in (('usage-providers', OC_BAR), ('usage-providers-narrow', OC_NARROW)):
    m = sec(sid)
    h = m.group(0)
    old = prow('O', 'OpenCode Go', 'Monthly allowance', old_right)
    new = prow('O', 'OpenCode Go', 'No supported route yet', NR)
    if old in h:
        h = h.replace(old, new)
    assert new in h, sid
    s = s[:m.start()] + h + s[m.end():]
retitle('usage-providers', 'Usage, Limits: other providers',
        'Antigravity, OpenCode Go, Cursor and Grok each get a row. In the beta none of them reports a limit to Orbyn, so each row says Not reported and why: no bar, no percentage '
        'and no reset time. A provider whose own CLI or session protocol later reports a window shows it like Codex’s; the allowed route is settled separately for each. '
        'Everything on this page is Not verified until a real install is observed.')

m = sec('usage-providers-error')
h = m.group(0)
old = ('<div class="pc-row"><span>%s</span><span><b>OpenCode Go</b><small style="color:var(--red)">Couldn’t read the limit. Last read 13:41.</small></span>'
       '<span style="display:flex;gap:8px;align-items:center"><span class="pc-bar pc-dim" style="min-width:90px"><i style="width:24%%"></i></span>'
       '<span class="ghost sm">Try again</span></span></div>' % tile('O'))
new = ('<div class="pc-row"><span>%s</span><span><b>Codex</b><small style="color:var(--red)">Couldn’t read the limit. Last read 13:41.</small></span>'
       '<span style="display:flex;gap:8px;align-items:center"><span class="pc-bar pc-dim" style="min-width:90px"><i style="width:62%%"></i></span>'
       '<span class="ghost sm">Try again</span></span></div>' % tile('X'))
if old in h:
    h = h.replace(old, new)
assert new in h
s = s[:m.start()] + h + s[m.end():]
retitle('usage-providers-error', 'Usage, Limits: a provider’s limit couldn’t be read',
        'If an engine’s own call fails, its row says it couldn’t read the limit and keeps the last figure dimmed with its time; the other providers are unaffected. '
        'Try again asks that engine only. Red because the read failed. The example is Codex, the engine whose window Orbyn reads.')

open(P, 'w', encoding='utf-8').write(s)
