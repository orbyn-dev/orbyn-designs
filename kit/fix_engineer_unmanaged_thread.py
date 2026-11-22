#!/usr/bin/env python3
"""Unmanaged thread (Engineer): what a person sees on a thread whose engine acts without Orbyn asking (Kiro, Droid, GLM, Vibe, OMP, DeepSeek, fx).
Adds 10 frames, prefix unmanaged-thread-: open (the one mode and its reason), first-run (notice above the composer), first-action (a tool row with no approval card),
mode-refused and mode-refused-auto-edits (a saved Supervised or Auto edits meets the engine); each with a narrow twin. All Planned.

Pattern reused, not invented: the Cursor thread frames (kit/fix_engineer_cursor_threads_rulings.py) and the app's own words (web/src/product/composer/access.ts oneModeLabel/oneModeReason,
features/cursorthread NoticeCard.tsx and ModeRefusedCard.tsx). The label and its note are the rulings of kit/fix_engineer_acp_known_engines.py and engine_picker: the word Unmanaged and
"Not seen asking before it acts." No autopilot claim anywhere.
Code read (app 7d9e33752, read only): ComposerContext.tsx + ComposerBar.tsx + Composer.tsx (managed:false: the word Unmanaged with a shield-off icon in warning tone replaces the access control,
the profile picker is hidden: BUILT), ThreadRow.tsx (the word Unmanaged on the sidebar row: BUILT), product/timeline/projection.ts (an "unmanaged" activity becomes a neutral notice row, emitted only by
the terminal driver), docs/cursor-thread-contract.md (the one mode, the refusal and the one-time notice read the engine's permission_modes, so any engine that offers no_approvals gets them).
NOT in the code for these engines: the mode pick reading "No approvals (<engine>)", the notice, the refusal, the notice row for an ACP engine. So every frame here is Planned.
Frames show Kiro; the words take the engine's name.

Run: python3 kit/fix_engineer_unmanaged_thread.py. Idempotent: does nothing when unmanaged-thread-open is present; all-or-none; counts asserted; bytes outside the new sections,
their TOC links and the screen count are untouched.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
P = 'unmanaged-thread-'
KEYS = ['open', 'first-run', 'first-action', 'mode-refused', 'mode-refused-auto-edits']
NEW_IDS = [P + k + s for k in KEYS for s in ('', '-narrow')]
if '<section id="%sopen">' % P in src:
    for n in NEW_IDS:
        assert src.count('<section id="%s">' % n) == 1, n
    print('unmanaged thread frames already present: nothing to do')
    sys.exit(0)
for n in NEW_IDS:
    assert '<section id="%s"' % n not in src, n
ANCHOR = 'cursor-thread-details-other-engine'
assert src.count('<section id="%s">' % ANCHOR) == 1 and src.count('<a href="#%s">' % ANCHOR) == 1

old = open(os.path.join(HERE, 'fix_engineer_engine_host.py'), encoding='utf-8').read()
a = old.index('def sec(i):')
b = old.index('# ---- 1 states table')
exec(compile(old[a:b], 'fix_engineer_engine_host.py', 'exec'), globals())

ENGINE = 'Kiro'
MODE = 'No approvals (%s)' % ENGINE                                        # access.ts oneModeLabel
REASON = '%s does not ask before acting, so this thread has one mode.' % ENGINE  # access.ts oneModeReason
NOTE = 'Not seen asking before it acts.'                                   # ruled note under the Unmanaged label
NOTICE = '%s does not ask before acting.' % ENGINE                         # NoticeCard.tsx text, first sentence only (see the pull request)
SEND_OFF_OLD = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
SEND_OFF = '<span class="send" role="button" aria-disabled="true" aria-label="Send message" style="opacity:.35"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
SEND_ON = '<span class="send" role="button" aria-label="Send message"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
PH = '<span class="phd">Ask anything. @ files, $ skills, / commands</span>'
PICK_OLD = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
PILL = '<span class="st"><i class="sd"></i>Unmanaged</span>'
PL = 'Planned. '

# the context row under the composer, as the built frame engine-picker-thread-header draws it (branch, the word Unmanaged with its shield-off icon in warning tone), plus the ruled note
_th = sec('engine-picker-thread-header')
_i = _th.index('<div style="display:flex;justify-content:space-between')
CTX = _th[_i:_th.index('</div></div></main>')] + '</div>'
assert CTX.count('<span>Unmanaged</span></span></span></div>') == 1
CTX = CTX.replace('<span>Unmanaged</span></span></span></div>', '<span>Unmanaged</span></span><span>%s</span></span></div>' % NOTE)
assert CTX.count('<div') == CTX.count('</div>')


def base(narrow):
    t = sec('provider-picker-narrow' if narrow else 'provider-picker')
    s = t.index('<div class="stage">')
    i = t.index('<div class="tl">')
    e = t.index('<div class="ecomp">')
    m = t.index('<div class="menu mpick"')
    assert t.endswith('</div></div></main></div></div></div></section>')
    return t[s:i], t[e:m], '</div></main></div></div></div></section>'


def composer(comp, text=None, send='on', mode=MODE, dim=True):
    c = sub(comp, 'Opus 5.5<svg', '%s · Default<svg' % ENGINE, 1)
    shield = '<svg class="ic sm"><use href="#i-shield"/></svg>'
    new = ('<span class="pick" aria-disabled="true" style="opacity:.62">%s%s</span>' if dim else '<span class="pick">%s%s</span>') % (shield, mode)
    c = sub(c, PICK_OLD, new, 1)
    if text:
        c = sub(c, PH, '<span class="txt">%s</span>' % text, 1)
    return sub(c, SEND_OFF_OLD, SEND_ON if send == 'on' else SEND_OFF, 1)


def frame(narrow, fid, title, desc, tl, comp, above='', menus=''):
    head, c0, tail = base(narrow)
    if narrow:
        title = title.replace(' (Planned)', ' in a narrow window (Planned)')
    return '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + head + '<div class="tl">' + tl + '</div>' + above + comp + CTX + menus + tail


def info_notice():
    return ('<div role="group" aria-label="Before the first %s run" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--sel);font-size:13px;'
            'margin:0 28px 8px;max-width:660px">' % ENGINE + ic('info', 'ic sm', 'flex:none;margin-top:2px') +
            '<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start;min-width:0;flex:1"><span style="color:var(--t1)">' + NOTICE + '</span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">' + btn('Continue') + ghost('Choose another engine', sm=False) + '</span></div></div>')


def refusal(saved):
    return ('<div role="alert" style="display:flex;gap:8px;padding:12px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px">' + OCT +
            '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1"><b style="color:var(--red);font-weight:500">%s can’t start in %s mode</b>'
            '<span>%s does not ask before acting, so it can’t run where approvals are required.</span>'
            '<span style="color:var(--t2)">Running without approvals applies to this thread only. Orbyn does not remember it.</span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px">' % (ENGINE, saved, ENGINE) +
            btn('Run this thread without approvals') + ghost('Choose another engine', sm=False) + '</span></div></div>')


MSG = 'Run the tests.'
EMPTY = '<div class="col"></div>'
ACTED = ('<div class="col"><div class="you">Run the redirect tests.</div><div class="steps">' + step('term', 'Ran <span class="t2">npm test</span>') + '</div>'
         '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px;color:var(--t2);margin:4px 0 10px">' + PILL + '<span>' + NOTE + '</span></div>'
         '<div class="say">The redirect tests pass.</div></div>')


def tip(narrow):
    return ('<div class="menu" role="tooltip" style="left:%dpx;bottom:140px;width:auto;padding:8px 12px;color:var(--t1);font-size:12.5px;white-space:nowrap">%s</div>' % (100 if narrow else 200, REASON))


FRAMES = {}


def put(fid, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>') and html.count('<section') == 1, fid
    assert html.count('<div') == html.count('</div>'), fid
    assert fid not in FRAMES
    FRAMES[fid] = html


for narrow in (False, True):
    sfx = '-narrow' if narrow else ''
    head, c0, tail = base(narrow)
    N = ' In a 640 px window the pick keeps its label and the reason stays on one line.' if narrow else ''
    NR = ' In a 640 px window the card keeps the same layout.' if narrow else ''
    put(P + 'open' + sfx, frame(
        narrow, P + 'open' + sfx, 'Unmanaged thread: opened, the one mode (Planned)',
        (PL + 'A person opens a thread whose engine acts without Orbyn asking (Kiro here; the words take the engine’s name). The thread has one mode, shown as the pick “No approvals (Kiro)”: dimmed, it cannot be opened, '
         'and a one-line reason shows on hover or focus. Under the composer the context row keeps what the app draws today (Beta): the word Unmanaged with a shield-off icon in warning tone, where the access control would be, '
         'and no profile picker. Planned beside it: the note “Not seen asking before it acts.” and the mode pick, which the app draws only for Cursor. There is no Supervised, Auto edits, Auto or Full access row: none describes this engine. '
         'No autopilot claim. A read-only history of such a thread is engine-picker-thread-history.' + N),
        EMPTY, composer(c0), menus=tip(narrow)))
    put(P + 'first-run' + sfx, frame(
        narrow, P + 'first-run' + sfx, 'Unmanaged thread: notice before the first run (Planned)',
        (PL + 'The person pressed Send and this engine has not run in this project yet. As for Cursor, one notice sits above the composer, asked once per project, with Continue and Choose another engine (not Cancel). '
         'Send is dimmed and the message stays in the box. The text is the notice’s first sentence; the Cursor sentence about its own sandbox is left out, because nothing shows these engines are confined (open question in the pull request). '
         'The mode pick already reads the one mode.' + N),
        EMPTY, composer(c0, MSG, 'off'), above=info_notice()))
    put(P + 'first-action' + sfx, frame(
        narrow, P + 'first-action' + sfx, 'Unmanaged thread: the first action, no approval asked (Planned)',
        (PL + 'Continue was pressed and the engine ran a command. The tool row reads like any other and no approval card appears, because the engine did not ask: that is the difference from a managed thread. '
         'Once, under the first row, a neutral note carries the label and the ruled sentence (a plain line, not a warning). It is not repeated on later rows. '
         'In the app today a notice row of this kind exists only for a terminal engine (“This engine runs in a terminal. Orbyn cannot review its actions.”). The mode pick still reads the one mode.' + N),
        ACTED, composer(c0)))
    for key, saved in (('mode-refused', 'Supervised'), ('mode-refused-auto-edits', 'Auto edits')):
        fid = P + key + sfx
        put(fid, frame(
            narrow, fid, 'Unmanaged thread: a saved mode of %s, refused (Planned)' % saved,
            (PL + 'The thread or the default carries the mode %s and the engine does not ask, so the core refuses to start the run (the refusal the core already builds for an engine that offers one mode). '
             'The card sits inline above the composer, the message stays in the box and Send is dimmed. The mode pick shows the saved mode, dimmed. Two actions, as for Cursor: Run this thread without approvals '
             '(a person’s action, this thread only, not remembered, and the card says so) and Choose another engine (opens the engine picker, as in cursor-thread-refused-engine).' % saved + NR),
            EMPTY, composer(c0, MSG, 'off', mode=saved), above=refusal(saved)))
assert list(FRAMES) == NEW_IDS or sorted(FRAMES) == sorted(NEW_IDS)

# ================================================================ insert after the last Cursor thread frame, TOC, screen count
out = src
last = re.search(r'<section id="%s">.*?</section>' % ANCHOR, out, re.S)
out = out[:last.end()] + '\n' + '\n'.join(FRAMES[i] for i in NEW_IDS) + out[last.end():]
lk = re.search(r'<a href="#%s">[^<]*</a>' % ANCHOR, out)
links = ''.join('<a href="#%s">%s</a>' % (i, re.search(r'<h2>(.*?)</h2>', FRAMES[i]).group(1)) for i in NEW_IDS)
out = out[:lk.end()] + links + out[lk.end():]
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + len(NEW_IDS) and len(NEW_IDS) == 10, (n0, out.count('<section id='))
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(NEW_IDS)), 1)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids))
open(PATH, 'w', encoding='utf-8').write(out)
print('unmanaged thread: %d new; %d -> %d screens' % (len(NEW_IDS), n0, n0 + len(NEW_IDS)))
