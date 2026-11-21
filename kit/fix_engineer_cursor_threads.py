#!/usr/bin/env python3
"""Cursor threads (Engineer): 10 new frames, prefix cursor-thread-, drawn after the engine host frames (kits fix_engineer_engine_host.py and fix_engineer_engine_host_gaps.py).

Planned: Cursor runs through the engine host's Cursor SDK family, and Cursor SDK use is not allowed yet, so nothing here is in the app today.
Sources read (orbyn-engineering origin/main, read only): docs/engine-host-protocol.md (Cursor is pooled in one host; a pooled Cursor host cannot carry a per-run prefix),
docs/engine-run-contract.md, the existing access mode menus (composer-menus, composer-menus-engine) and engine picker (provider-picker); the lead ruling of this task.
Lead ruling (final): Cursor's SDK never asks before acting. The one-time notice reads exactly "Cursor does not ask before acting. Its own sandbox applies." with the buttons
Continue and Choose another engine (never Cancel). The reason on the mode menu and in the refusal is "Cursor does not ask before acting, so Supervised and Auto edits are not available here."
(the app's mode is named "Auto edits"; the ruling wrote "Auto-edits": the app wording wins, see the pull request).

NEW (10): cursor-thread-mode-picker(-narrow), -mode-refused(-narrow), -first-run(-narrow), -first-run-engine(-narrow), -acknowledged, -acknowledged-details.
Run: python3 kit/fix_engineer_cursor_threads.py. Idempotent: does nothing when cursor-thread-mode-picker is present; all-or-none; counts asserted.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
NEW_IDS = ['mode-picker', 'mode-picker-narrow', 'mode-refused', 'mode-refused-narrow', 'first-run', 'first-run-narrow', 'first-run-engine', 'first-run-engine-narrow',
           'acknowledged', 'acknowledged-details']
NEW_IDS = ['cursor-thread-' + n for n in NEW_IDS]
if '<section id="cursor-thread-mode-picker">' in src:
    for n in NEW_IDS:
        assert src.count('<section id="%s">' % n) == 1, n
    print('cursor thread frames already present: nothing to do')
    sys.exit(0)
for n in NEW_IDS:
    assert '<section id="%s"' % n not in src, n

# helpers of the first engine host kit (sec, sub, ic, chip, ghost, btn, quiet, step, status_line ...)
old = open(os.path.join(HERE, 'fix_engineer_engine_host.py'), encoding='utf-8').read()
a = old.index('def sec(i):')
b = old.index('# ---- 1 states table')
exec(compile(old[a:b], 'fix_engineer_engine_host.py', 'exec'), globals())

REASON = 'Cursor does not ask before acting, so Supervised and Auto edits are not available here.'
NOTICE = 'Cursor does not ask before acting. Its own sandbox applies.'
SEND_OFF_OLD = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
SEND_OFF = '<span class="send" role="button" aria-disabled="true" aria-label="Send message" style="opacity:.35"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
SEND_ON = '<span class="send" role="button" aria-label="Send message"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
PH = '<span class="phd">Ask anything. @ files, $ skills, / commands</span>'


def base(narrow):
    """Thread window cloned from the engine picker frame (the thread header, an idle thread, the composer); returns (head up to the transcript, composer html, tail)."""
    t = sec('provider-picker-narrow' if narrow else 'provider-picker')
    s = t.index('<div class="stage">')
    i = t.index('<div class="tl">')
    e = t.index('<div class="ecomp">')
    m = t.index('<div class="menu mpick"')
    tail = '</div></main></div></div></div></section>'
    assert t.endswith('</div></div></main></div></div></div></section>')
    return t[s:i], t[e:m], tail


def composer(comp, text=None, send='on'):
    """Cursor thread composer: the engine pick reads Auto (Cursor's model row), the mode pick reads Auto."""
    c = comp
    c = sub(c, 'Opus 5.5<svg', 'Auto<svg', 1)
    c = sub(c, '<use href="#i-shield"/></svg>Supervised</span>', '<use href="#i-shield"/></svg>Auto</span>', 1)
    if text:
        c = sub(c, PH, '<span class="txt">%s</span>' % text, 1)
    c = sub(c, SEND_OFF_OLD, SEND_ON if send == 'on' else SEND_OFF, 1)
    return c


def frame(narrow, fid, title, desc, tl, comp, above='', menus=''):
    head, c0, tail = base(narrow)
    if narrow:
        title = title.replace(' (Planned)', ' in a narrow window (Planned)')
    return ('<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + head + '<div class="tl">' + tl + '</div>' + above + comp + menus + tail)


def info_notice(text, actions):
    return ('<div role="group" aria-label="Before the first Cursor run" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--sel);font-size:13px;'
            'margin:0 28px 8px;max-width:660px">' + ic('info', 'ic sm', 'flex:none;margin-top:2px') +
            '<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start;min-width:0;flex:1"><span style="color:var(--t1)">' + text + '</span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">' + actions + '</span></div></div>')


FIRST_ACTIONS = btn('Continue') + ghost('Choose another engine', sm=False)
MSG = 'Run the tests.'
EMPTY_COL = '<div class="col"></div>'
STEPS = ('<div class="col"><div class="you">Run the redirect tests.</div><div class="steps">' + step('term', 'Ran <span class="t2">npm test</span>') +
         '</div><div class="say">The redirect tests pass.</div></div>')


def dis(icon, name, desc):
    return ('<div class="mi" aria-disabled="true" style="opacity:.5">%s%s<span class="k" style="font-family:var(--sans)">%s</span></div>' % (ic(icon), name, desc))


def row(icon, name, desc, on=False):
    return '<div class="mi%s">%s%s<span class="k" style="font-family:var(--sans)">%s</span></div>' % (' on' if on else '', ic(icon), name, desc)


def mode_menu(narrow, focus=False):
    left, width = (60, 440) if narrow else (190, 540)
    sup = dis('shield', 'Supervised', 'Ask before commands and file changes.')
    ae = dis('edit', 'Auto edits', 'Auto-approve edits, ask before other actions.')
    if focus:
        sup = sup.replace('style="opacity:.5"', 'style="opacity:.5;outline:2px solid var(--t1);outline-offset:-2px"')
    return ('<div class="menu" role="menu" aria-label="Access mode" style="left:%dpx;bottom:108px;width:%dpx">' % (left, width) + sup + ae +
            row('check', 'Auto', 'Supported engines approve routine actions; others still ask.', on=True) +
            '<div class="mi" style="height:auto;min-height:38px;padding:6px 9px">' + ic('bolt') + 'Full access<span class="k" style="white-space:normal;text-align:right;min-width:0;font-family:var(--sans)">'
            'Allow commands and edits without prompts in this thread. Crew mode decides for crew workers.</span></div>' +
            '<div style="padding:8px 9px 5px;margin-top:3px;border-top:1px solid var(--line2);font-size:12px;line-height:1.4;color:var(--t2);white-space:normal">' + REASON + '</div></div>')


def picker(narrow):
    t = sec('provider-picker-narrow' if narrow else 'provider-picker')
    m = t.index('<div class="menu mpick"')
    menu = t[m:t.rindex('</div></main>')]
    menu = sub(menu, '<div class="mpr on"><span class="mtx"><b>Opus 5.5</b><small>Ready</small></span><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></div>',
               '<div class="mpr"><span class="mtx"><b>Opus 5.5</b><small>Ready</small></span></div>', 1)
    menu = sub(menu, '<div class="mpr"><span class="mtx"><b>Auto</b><small>Not verified on a real install</small></span><span class="st">Not verified</span></div>',
               '<div class="mpr on"><span class="mtx"><b>Auto</b><small>Not verified on a real install</small></span><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></div>', 1)
    menu = sub(menu, 'height:430px', 'height:390px', 1)
    return menu.replace('bottom:100px', 'bottom:108px')


NEW = []


def addf(fid, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>') and html.count('<section') == 1, fid
    assert html.count('<div') == html.count('</div>'), fid
    NEW.append((fid, re.search(r'<h2>(.*?)</h2>', html).group(1), html))


for narrow in (False, True):
    sfx = '-narrow' if narrow else ''
    head, c0, tail = base(narrow)
    N = ' In a 640 px window the menu is 440 px wide and the reason wraps to two lines.' if narrow else ''
    # (a) the mode menu
    addf('cursor-thread-mode-picker' + sfx, frame(
        narrow, 'cursor-thread-mode-picker' + sfx, 'Cursor thread: access mode menu (Planned)',
        ('Planned until Cursor SDK use is allowed. The access mode menu on a Cursor thread. Cursor’s SDK never asks before acting, so Supervised and Auto edits are drawn dimmed and cannot be picked, and the menu says why in one sentence at its foot. '
         'Auto and Full access stay as the app words them; Plan shows only while Labs › Plan mode is on, as on every thread. The mode pick reads Auto: what a Cursor thread starts with is an open question.' + N),
        EMPTY_COL, composer(c0), menus=mode_menu(narrow)))
    # (b) the refusal
    addf('cursor-thread-mode-refused' + sfx, frame(
        narrow, 'cursor-thread-mode-refused' + sfx, 'Cursor thread: Supervised or Auto edits refused (Planned)',
        ('Planned until Cursor SDK use is allowed. The person picks Supervised or Auto edits on a Cursor thread anyway (a click or the keyboard on a dimmed row, or a default that names one of them). Nothing changes: the menu closes, the mode pick keeps its mode, '
         'and the red line above the composer gives the same sentence as the menu, with a Dismiss control. The line is the app’s own failed-send line (enginehost-thread-send-disabled).' + N),
        EMPTY_COL, composer(c0),
        above=redline(REASON)))
    # (c1) the notice before the first run
    addf('cursor-thread-first-run' + sfx, frame(
        narrow, 'cursor-thread-first-run' + sfx, 'Cursor thread: notice before the first run (Planned)',
        ('Planned until Cursor SDK use is allowed. The person pressed Send on a thread that uses Cursor, and Cursor has not run yet. Before it does, one notice sits above the composer with the exact text the lead ruled, '
         'and two buttons: Continue and Choose another engine (not Cancel). The thread cannot run until one is pressed: Send is dimmed, and the message stays in the box so nothing is lost. Nothing is stored by drawing it.' + N),
        EMPTY_COL, composer(c0, MSG, 'off'), above=info_notice(NOTICE, FIRST_ACTIONS)))
    # (c3) Choose another engine
    addf('cursor-thread-first-run-engine' + sfx, frame(
        narrow, 'cursor-thread-first-run-engine' + sfx, 'Cursor thread: Choose another engine (Planned)',
        ('Planned until Cursor SDK use is allowed. Choose another engine opens the engine picker (the existing one, drawn on an idle thread) with Cursor ticked. The notice closes while the picker is open and comes back if the picker is closed with Cursor still chosen: '
         'the thread still cannot run on Cursor. Picking another engine’s model ends the path, and the message stays in the box. Whether the notice closes behind the picker is an open question.' + N),
        EMPTY_COL, composer(c0, MSG, 'off'), menus=picker(narrow)))

# (c2) acknowledged: a normal thread, then the small note in Details
head, c0, tail = base(False)
addf('cursor-thread-acknowledged', frame(
    False, 'cursor-thread-acknowledged', 'Cursor thread: after Continue, a normal thread (Planned)',
    ('Planned until Cursor SDK use is allowed. Continue was pressed, so the message went out and the run started; nothing repeats the notice. The thread looks like any other thread: the transcript, the tool rows, the composer and Send. '
     'Whether the notice is asked once for the app, once per project or once per thread is an open question; this frame shows a later message in the same thread, which is the case every answer agrees on.'),
    STEPS, composer(c0)))

DETAILS = ('<div class="prpop" role="dialog" aria-label="Thread details" style="right:70px;top:34px;padding:0;background:none;box-shadow:none;width:392px"><div class="dcard" role="group" aria-label="Thread details">'
           '<div class="dh">Details</div>'
           '<div class="drow" role="button" tabindex="0" aria-label="Branch">' + ic('branch') + '<span class="dl">Branch</span><span class="dv"><span class="row1"><span class="mono" style="font-size:11.5px">fix/login</span></span><small>~/orbyn-engineering</small></span></div>'
           '<div class="drow" role="button" tabindex="0" aria-label="Changes">' + ic('diff') + '<span class="dl">Changes</span><span class="dv"><span class="row1"><span class="num">+4 <span class="r">−3</span></span> <span class="t3">· 2 files</span></span></span></div>'
           '<div class="drow" role="group" aria-label="Engine">' + ic('cpu') + '<span class="dl">Engine</span><span class="dv"><span class="row1"><span class="t2">Cursor</span></span><small style="white-space:normal">' + NOTICE + '</small></span></div>'
           '<div class="drow act" role="button" tabindex="0" aria-label="Open in editor">' + ic('edit') + '<span class="dl">Open in an outside editor</span><span class="dv"><span class="row1">⌘O</span></span></div>'
           '</div></div>')
addf('cursor-thread-acknowledged-details', frame(
    False, 'cursor-thread-acknowledged-details', 'Cursor thread: Details with the note (Planned)',
    ('Planned until Cursor SDK use is allowed. After the notice has been answered, the same sentence stays one tap away: an Engine row in the thread’s Details popover, between Changes and the outside editor, with the engine’s name and the notice in small type. '
     'It is a note, not a button: nothing on it can be pressed. The row is drawn only for Cursor. Whether Details carries the note at all is an open question; the other Details rows are as in thread-details.'),
    STEPS, composer(c0), menus=DETAILS))

# ---- the Details popover sits in the header, not in the menu slot: it is fine after the composer (position:absolute in .emain)

# ================================================================ insert the new frames, TOC, screen count
out = src
at = out.index('<section id="acp-label">')
assert out.count('<section id="acp-label">') == 1 and out[:at].rstrip().endswith('</section>')
out = out[:at] + '\n'.join(f[2] for f in NEW) + '\n' + out[at:]
anchor = '<a href="#acp-label">'
assert out.count(anchor) == 1
links = ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in NEW)
k = out.index(anchor)
out = out[:k] + links + out[k:]
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + len(NEW) and len(NEW) == 10, (n0, out.count('<section id='))
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(NEW)), 1)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids))
open(PATH, 'w', encoding='utf-8').write(out)
print('cursor threads: %d new; %d -> %d screens' % (len(NEW), n0, n0 + len(NEW)))
