#!/usr/bin/env python3
"""Cursor threads, the lead's final rulings (Engineer): rebuilds the 10 merged cursor-thread-* frames in place (same ids) and adds 5 frames. Run after fix_engineer_cursor_threads.py (PR #369).
Planned until Cursor SDK use is allowed.

Rulings drawn (lead, final):
 1. A Cursor thread has ONE mode: "No approvals (Cursor)". The mode pick is disabled, with a one-line reason. Auto and Full access are not shown.
 2. A saved or default mode of Supervised or Auto edits meets a Cursor thread: the core refuses to start. The refusal is inline above the composer with two actions: "Run this thread without approvals"
    (a person action, this thread only, not remembered) and "Choose another engine" (opens the engine picker). Replaces the old "mode refused when picked" frames.
 3. The first-run notice is asked once per project, inline above the composer, exact text "Cursor does not ask before acting. Its own sandbox applies." with Continue / Choose another engine.
 4. The Engine row in Details is shown for every engine, not only Cursor.

REBUILT in place (10): cursor-thread-mode-picker(-narrow), -mode-refused(-narrow), -first-run(-narrow), -first-run-engine(-narrow), -acknowledged, -acknowledged-details.
NEW (5): cursor-thread-mode-refused-auto-edits(-narrow), -refused-engine(-narrow) (Choose another engine opens the picker), -details-other-engine.
Run: python3 kit/fix_engineer_cursor_threads_rulings.py. Idempotent: does nothing when cursor-thread-details-other-engine is present; all-or-none; counts asserted; bytes outside the changed
sections, their TOC links and the screen count are untouched.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
P = 'cursor-thread-'
REBUILT_IDS = [P + n for n in ['mode-picker', 'mode-picker-narrow', 'mode-refused', 'mode-refused-narrow', 'first-run', 'first-run-narrow', 'first-run-engine', 'first-run-engine-narrow',
                               'acknowledged', 'acknowledged-details']]
NEW_IDS = [P + n for n in ['mode-refused-auto-edits', 'mode-refused-auto-edits-narrow', 'refused-engine', 'refused-engine-narrow', 'details-other-engine']]
if '<section id="%sdetails-other-engine">' % P in src:
    for n in REBUILT_IDS + NEW_IDS:
        assert src.count('<section id="%s">' % n) == 1, n
    print('cursor thread rulings already applied: nothing to do')
    sys.exit(0)
for n in REBUILT_IDS:
    assert src.count('<section id="%s">' % n) == 1, n
for n in NEW_IDS:
    assert '<section id="%s"' % n not in src, n

old = open(os.path.join(HERE, 'fix_engineer_engine_host.py'), encoding='utf-8').read()
a = old.index('def sec(i):')
b = old.index('# ---- 1 states table')
exec(compile(old[a:b], 'fix_engineer_engine_host.py', 'exec'), globals())

MODE = 'No approvals (Cursor)'
REASON = 'Cursor does not ask before acting, so this thread has one mode.'
NOTICE = 'Cursor does not ask before acting. Its own sandbox applies.'
SEND_OFF_OLD = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
SEND_OFF = '<span class="send" role="button" aria-disabled="true" aria-label="Send message" style="opacity:.35"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
SEND_ON = '<span class="send" role="button" aria-label="Send message"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
PH = '<span class="phd">Ask anything. @ files, $ skills, / commands</span>'
PICK_OLD = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'


def base(narrow):
    t = sec('provider-picker-narrow' if narrow else 'provider-picker')
    s = t.index('<div class="stage">')
    i = t.index('<div class="tl">')
    e = t.index('<div class="ecomp">')
    m = t.index('<div class="menu mpick"')
    tail = '</div></main></div></div></div></section>'
    assert t.endswith('</div></div></main></div></div></div></section>')
    return t[s:i], t[e:m], tail


def composer(comp, text=None, send='on', mode=MODE, engine='Auto', dim_mode=True):
    """Composer of a thread. Cursor: the model pick reads Auto (Cursor's model row); the mode pick is the one mode, disabled."""
    c = comp
    if engine:
        c = sub(c, 'Opus 5.5<svg', engine + '<svg', 1)
    if mode:
        if dim_mode:
            new = ('<span class="pick" aria-disabled="true" style="opacity:.62"><svg class="ic sm"><use href="#i-shield"/></svg>%s</span>' % mode)
        else:
            new = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>%s</span>' % mode
        c = sub(c, PICK_OLD, new, 1)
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


def refusal(saved):
    """The core refuses to start a Cursor thread whose mode is Supervised or Auto edits; the card is inline above the composer."""
    inner = ('<div role="alert" style="display:flex;gap:8px;padding:12px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px">' + OCT +
             '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1"><b style="color:var(--red);font-weight:500">Cursor can’t start in %s mode</b>'
             '<span>Cursor does not ask before acting, so it can’t run where approvals are required.</span>'
             '<span style="color:var(--t2)">Running without approvals applies to this thread only. Orbyn does not remember it.</span>'
             '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px">' % saved +
             btn('Run this thread without approvals') + ghost('Choose another engine', sm=False) + '</span></div></div>')
    return inner


FIRST_ACTIONS = btn('Continue') + ghost('Choose another engine', sm=False)
MSG = 'Run the tests.'
EMPTY_COL = '<div class="col"></div>'
STEPS = ('<div class="col"><div class="you">Run the redirect tests.</div><div class="steps">' + step('term', 'Ran <span class="t2">npm test</span>') +
         '</div><div class="say">The redirect tests pass.</div></div>')


def tip(narrow):
    left = 100 if narrow else 200
    return ('<div class="menu" role="tooltip" style="left:%dpx;bottom:108px;width:auto;padding:8px 12px;color:var(--t1);font-size:12.5px;white-space:nowrap">%s</div>' % (left, REASON))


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


FRAMES = {}  # id -> html


def put(fid, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>') and html.count('<section') == 1, fid
    assert html.count('<div') == html.count('</div>'), fid
    assert fid not in FRAMES
    FRAMES[fid] = html


PL = 'Planned until Cursor SDK use is allowed. '
for narrow in (False, True):
    sfx = '-narrow' if narrow else ''
    head, c0, tail = base(narrow)
    N = ' In a 640 px window the pick keeps its label and the reason stays on one line.' if narrow else ''
    NR = ' In a 640 px window the card keeps the same layout.' if narrow else ''
    put(P + 'mode-picker' + sfx, frame(
        narrow, P + 'mode-picker' + sfx, 'Cursor thread: the one mode, with the picker disabled (Planned)',
        (PL + 'A Cursor thread has one mode only. The mode pick reads “No approvals (Cursor)”, is dimmed and cannot be opened, and a one-line reason shows when it is hovered or focused. '
         'Supervised, Auto edits, Auto and Full access are not listed: none of them describes what Cursor does, because its SDK never asks before acting. Plan is not drawn here.' + N),
        EMPTY_COL, composer(c0), menus=tip(narrow)))
    for key, saved, sfx2 in (('', 'Supervised', ''), ('-auto-edits', 'Auto edits', '-auto-edits')):
        fid = P + 'mode-refused' + key + sfx
        title = 'Cursor thread: a saved mode of %s, refused (Planned)' % saved
        put(fid, frame(
            narrow, fid, title,
            (PL + 'The thread or the default carries the mode %s and the engine is Cursor, so the core refuses to start the run (Engineering builds the refusal). The card sits inline above the composer, '
             'the message stays in the box and Send is dimmed. The mode pick shows the saved mode, dimmed. Two actions: Run this thread without approvals (a person’s action, this thread only, not remembered, and the card says so) '
             'and Choose another engine (opens the engine picker, cursor-thread-refused-engine).' % saved + NR),
            EMPTY_COL, composer(c0, MSG, 'off', mode=saved), above=refusal(saved)))
    put(P + 'refused-engine' + sfx, frame(
        narrow, P + 'refused-engine' + sfx, 'Cursor thread: Choose another engine, after a refusal (Planned)',
        (PL + 'Choose another engine opens the engine picker (the existing one, drawn on an idle thread) with Cursor ticked. The refusal card closes while the picker is open and comes back if the picker is closed with Cursor still chosen. '
         'Picking another engine’s model ends the refusal: the saved mode is valid there and the message stays in the box.' + N),
        EMPTY_COL, composer(c0, MSG, 'off', mode='Supervised'), menus=picker(narrow)))
    put(P + 'first-run' + sfx, frame(
        narrow, P + 'first-run' + sfx, 'Cursor thread: notice before the first run (Planned)',
        (PL + 'The person pressed Send on a thread that uses Cursor, and Cursor has not run in this project yet. Before it does, one notice sits above the composer with the exact text the lead ruled, '
         'and two buttons: Continue and Choose another engine (not Cancel). The notice is asked once per project. The thread cannot run until one is pressed: Send is dimmed, and the message stays in the box so nothing is lost. '
         'The mode pick already reads the one mode, No approvals (Cursor).' + N),
        EMPTY_COL, composer(c0, MSG, 'off'), above=info_notice(NOTICE, FIRST_ACTIONS)))
    put(P + 'first-run-engine' + sfx, frame(
        narrow, P + 'first-run-engine' + sfx, 'Cursor thread: Choose another engine (Planned)',
        (PL + 'Choose another engine opens the engine picker (the existing one, drawn on an idle thread) with Cursor ticked. The notice closes while the picker is open and comes back if the picker is closed with Cursor still chosen: '
         'the thread still cannot run on Cursor. Picking another engine’s model ends the path, and the message stays in the box. The notice is asked once per project.' + N),
        EMPTY_COL, composer(c0, MSG, 'off'), menus=picker(narrow)))

head, c0, tail = base(False)
put(P + 'acknowledged', frame(
    False, P + 'acknowledged', 'Cursor thread: after Continue, a normal thread (Planned)',
    (PL + 'Continue was pressed, so the message went out and the run started; nothing repeats the notice in this project. The thread looks like any other thread: the transcript, the tool rows, the composer and Send. '
     'The mode pick reads the one mode, No approvals (Cursor), dimmed.'),
    STEPS, composer(c0)))


def details(engine_value, engine_small):
    return ('<div class="prpop" role="dialog" aria-label="Thread details" style="right:70px;top:34px;padding:0;background:none;box-shadow:none;width:392px"><div class="dcard" role="group" aria-label="Thread details">'
            '<div class="dh">Details</div>'
            '<div class="drow" role="button" tabindex="0" aria-label="Branch">' + ic('branch') + '<span class="dl">Branch</span><span class="dv"><span class="row1"><span class="mono" style="font-size:11.5px">fix/login</span></span><small>~/orbyn-engineering</small></span></div>'
            '<div class="drow" role="button" tabindex="0" aria-label="Changes">' + ic('diff') + '<span class="dl">Changes</span><span class="dv"><span class="row1"><span class="num">+4 <span class="r">−3</span></span> <span class="t3">· 2 files</span></span></span></div>'
            '<div class="drow" role="group" aria-label="Engine">' + ic('cpu') + '<span class="dl">Engine</span><span class="dv"><span class="row1"><span class="t2">' + engine_value + '</span></span><small style="white-space:normal">' + engine_small + '</small></span></div>'
            '<div class="drow act" role="button" tabindex="0" aria-label="Open in editor">' + ic('edit') + '<span class="dl">Open in an outside editor</span><span class="dv"><span class="row1">⌘O</span></span></div>'
            '</div></div>')


put(P + 'acknowledged-details', frame(
    False, P + 'acknowledged-details', 'Cursor thread: Details with the Engine row (Planned)',
    (PL + 'Every thread’s Details popover has an Engine row, between Changes and the outside editor, with the engine’s name and one line under it. For Cursor the line is the notice, in small type, so it stays one tap away after it was answered. '
     'It is a note, not a button. The other Details rows are as in thread-details. A thread on another engine is cursor-thread-details-other-engine.'),
    STEPS, composer(c0), menus=details('Cursor', NOTICE)))
head, c0, tail = base(False)
c_other = composer(c0, mode='Supervised', engine='Opus 5.5', dim_mode=False)
put(P + 'details-other-engine', frame(
    False, P + 'details-other-engine', 'Thread on another engine: Details with the Engine row (Planned)',
    (PL + 'The Engine row on a thread that is not Cursor: the engine’s name, and the model under it. The row is there for every engine, so a person can always see which engine a thread runs on; only Cursor adds its notice under the name. '
     'The thread is a Claude Code thread, so its mode pick is as in the app today (Supervised, enabled).'),
    STEPS, c_other, menus=details('Claude Code', 'Opus 5.5')))

# ================================================================ rebuild in place, insert the new frames, TOC, screen count
out = src
title_changes = {}
for fid in REBUILT_IDS:
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(fid), out, re.S)
    h_old = re.search(r'<h2>(.*?)</h2>', m.group(0)).group(1)
    h_new = re.search(r'<h2>(.*?)</h2>', FRAMES[fid]).group(1)
    if h_old != h_new:
        title_changes[fid] = (h_old, h_new)
    out = out[:m.start()] + FRAMES[fid] + out[m.end():]
# the new frames go after the last cursor-thread section, in the order of FRAMES
last = re.search(r'<section id="%sacknowledged-details">.*?</section>' % P, out, re.S)
ins = '\n'.join(FRAMES[i] for i in NEW_IDS)
out = out[:last.end()] + '\n' + ins + out[last.end():]
lk = re.search(r'<a href="#%sacknowledged-details">[^<]*</a>' % P, out)
links = ''.join('<a href="#%s">%s</a>' % (i, re.search(r'<h2>(.*?)</h2>', FRAMES[i]).group(1)) for i in NEW_IDS)
out = out[:lk.end()] + links + out[lk.end():]
for fid, (o, n) in title_changes.items():
    ol = '<a href="#%s">%s</a>' % (fid, o)
    assert out.count(ol) == 1, (fid, o)
    out = out.replace(ol, '<a href="#%s">%s</a>' % (fid, n))
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + len(NEW_IDS) and len(NEW_IDS) == 5, (n0, out.count('<section id='))
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(NEW_IDS)), 1)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids))
open(PATH, 'w', encoding='utf-8').write(out)
print('cursor thread rulings: %d rebuilt, %d new, %d titles changed; %d -> %d screens' % (len(REBUILT_IDS), len(NEW_IDS), len(title_changes), n0, n0 + len(NEW_IDS)))
