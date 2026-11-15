#!/usr/bin/env python3
"""Engineer sweep 7 (2026-11-15): the fixes #282 decided on seven Engineer frames, applied to the remaining frames of the same classes.
Compared with the real app (orbyn-dev/orbyn-engineering origin/main fbf19fee, read only): docs/crew/beta-rows.md H20 to H27 and H31 (Device: all open, "no Device
surface exists anywhere"), web/src/features/panels/strip/tabs.ts (the panel's tabs: Changes, Browser, Activity, Side chat, Tools; no Device),
web/src/features/panels/diff/DiffPanel.tsx (the Changes footer: Restore files to before this response and Create pull request; no Discard, no Open pull request),
web/src/features/panels/terminal (the beta terminal is app-run blocks: no prompt line, tab named Agent; see block-default and redact-chip, #282).

Idempotent: python3 kit/fix_engineer_sweep_7.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
The Crew artifact is not touched (the tag-* and lease-* frames of #282's list live there, not in Engineer Designs).

A  Device is Planned: a small Planned pill on the Device title (panel header, floating window, + launcher entry), and one sentence in the description (as device-shutdown, #282).
   summary-crew-expanded: Planned after Preview, as its six sibling frames.
B  Beta terminal = app-run blocks: no prompt line, tab "Agent", the command in a block header (as redact-chip, #282):
   terminal, tc-terminal, x-term-tabs/-running/-end-confirm/-failed/-search/-split/-menu/-agent/-ended/-maximised, redact-block, redact-revealed.
   Light contrast: the dimmed block of redact-block, redact-revealed and redact-chip no longer uses opacity (the rule block-failed and its siblings already have).
   Frames that are only meaningful with a typed shell or a full-screen program (block-fullscreen, block-fullscreen-ended, input-completions-path, english-redacted)
   get the label and the sentence their sibling input-* frames carry: After the beta, "Target design: the beta runs app-run blocks, not an interactive shell."
C  Changes footer: "Create pull request" (the code's label) and Discard (no counterpart) gets Planned, as question (#282), in the 23 frames that still drew Discard and Open pull request.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}

PL_E = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PL_E_HEAD = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PL_E_SUM = '<span class="st planned" style="margin-left:6px">Planned</span>'
IDS = re.findall(r'<section id="([^"]+)"', src)


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def run(item, ids, fn):
    global src
    CHANGED.setdefault(item, set())
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        new = fn(sec)
        if new != sec:
            src = src[:a] + new + src[b:]
            CHANGED[item].add(sid)


def sub1(sec, old, new, what, n=1):
    """Replace old by new (n times). Skipped when already applied; stops when neither is found."""
    if new in sec:
        return sec
    if old not in sec:
        sys.exit('%r not found (%s)' % (old[:90], what))
    if sec.count(old) != n:
        sys.exit('expected %d x %r, found %d (%s)' % (n, old[:90], sec.count(old), what))
    return sec.replace(old, new)


def add_to_desc(sec, note):
    """Append a sentence to the description paragraph that follows the h2."""
    if note in sec:
        return sec
    i = sec.index('</p>')
    return sec[:i] + note + sec[i:]


# ---------------------------------------------------------------------------------------------- A  Device
DONE_282 = ['device-shutdown', 'device-tabs', 'device-none']
DEVICE = [i for i in IDS if i.startswith('device-') and i not in DONE_282]
DEV_NOTE = ' The Device tab is Planned: the app has no device panel yet (H20 to H27 and H31 are open).'


def device(sec):
    sid = re.match(r'<section id="([^"]+)"', sec).group(1)
    if sid == 'device-launcher':
        sec = sub1(sec, '>Device<span class="k"></span></div>', '>Device' + PL_E_HEAD + '<span class="k"></span></div>', 'launcher entry')
    elif sid == 'device-launcher-disabled':
        # the entry itself is drawn at 55% opacity, so the pill sits on the reason line, which is not dimmed
        sec = sub1(sec, 'This one has neither.</span></div>', 'This one has neither.' + PL_E_HEAD + '</span></div>', 'launcher reason')
    elif sid == 'device-float':
        # the title row needs 32 px more for the pill: the floating window is 268 px wide instead of 236
        sec = sub1(sec, '<div class="pb-float" style="right:34px;top:96px">', '<div class="pb-float" style="right:34px;top:96px;width:268px">', 'float width')
        sec = sub1(sec, '<b style="font-weight:500">iPhone 16</b><span class="pb-sp">',
                   '<b style="font-weight:500;white-space:nowrap">iPhone 16</b>' + PL_E_HEAD.replace('margin-left:8px', 'margin-left:6px') + '<span class="pb-sp">', 'float title')
    else:
        m = re.search(r'<div class="phd2"><b>([^<]*)</b>(<span class="pha">)', sec)
        if not m:
            if '<div class="phd2"><b>' in sec and PL_E_HEAD + '<span class="pha">' in sec:
                return add_to_desc(sec, DEV_NOTE)
            sys.exit('no Device title in ' + sid)
        sec = sec[:m.end(1) + 4] + PL_E_HEAD + sec[m.end(1) + 4:]
    return add_to_desc(sec, DEV_NOTE)


run('A device', DEVICE, device)

run('A crew summary', ['summary-crew-expanded'], lambda sec: add_to_desc(sub1(
    sec, '<b>Crew summary</b><span class="st beta">Preview</span><span class="t3"',
    '<b>Crew summary</b><span class="st beta">Preview</span>' + PL_E_SUM + '<span class="t3"', 'summary pill'),
    ' The card is Planned: the app draws no crew summary in the thread.'))

# ---------------------------------------------------------------------------------------------- B  terminal
MK_OK = '<span class="pd-mk"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg></span>'
MK_ER = '<span class="pd-mk er"><svg class="ic xs" aria-hidden="true"><use href="#i-x"/></svg></span>'
MK_RUN = '<span class="pd-mk"><i class="spin" aria-label="Running"></i></span>'


def block(cmd, out, kind='fail', meta=None):
    if kind == 'fail':
        mk, cls, m = MK_ER, 'pd-blk pd-fail', '<span class="pd-meta er">%s</span>' % (meta or 'exit 1')
    elif kind == 'run':
        mk, cls, m = MK_RUN, 'pd-blk', ''
    else:
        mk, cls, m = MK_OK, 'pd-blk', '<span class="pd-meta">%s</span>' % (meta or 'exit 0')
    return ('<div class="%s" role="group" aria-label="Command %s"><div class="pd-bh">%s<span class="pd-cmd">%s</span>%s</div>'
            '<div class="pd-out">%s</div></div>' % (cls, cmd, mk, cmd, m, out))


CURSOR = '<span style="background:var(--t2);color:var(--main)"> </span>'
TERM_TEST = re.compile(
    r'<div class="term"(?P<st>[^>]*)><span class="p">[^<]*\$</span> (?P<cmd>[^\n<]*)\n\n(?P<out>.*?)'
    r'(?:\n<span class="p">[^<]*\$</span> ' + re.escape(CURSOR) + r')?</div>', re.S)


def rename_zsh(sec):
    sec = sec.replace('<span class="ptl">zsh · dev + tests</span>', '<span class="ptl">dev + tests</span>')
    sec = sec.replace('aria-label="Close zsh · dev + tests"', 'aria-label="Close dev + tests"')
    sec = sec.replace('<span class="ptl">zsh</span>', '<span class="ptl">Agent</span>')
    sec = sec.replace('</svg></span>zsh</span><span class="ptx"', '</svg></span>Agent</span><span class="ptx"')
    sec = sec.replace('<span>zsh</span>', '<span>Agent</span>')
    sec = sec.replace('aria-label="Close zsh"', 'aria-label="Close Agent"')
    return sec


def test_term(sec, cmd=None):
    def f(m):
        out = m.group('out')
        return '<div class="pd-blks"%s>%s</div>' % (m.group('st'), block(cmd or m.group('cmd'), out))
    if '<div class="pd-blks"' in sec:
        return sec
    new, n = TERM_TEST.subn(f, sec, count=1)
    if n != 1:
        sys.exit('terminal text not found')
    return new


def finish(sec, sid):
    sec = rename_zsh(sec)
    if 'zsh' in sec.split('<div class="stage"')[1]:
        sys.exit('zsh left in ' + sid)
    return sec


def t_plain(sec):
    return finish(test_term(sec), 'plain')


for sid in ('terminal', 'x-term-tabs', 'x-term-menu', 'x-term-maximised', 'x-term-failed', 'tc-terminal'):
    run('B terminal', [sid], t_plain)


def t_running(sec):
    if '<div class="pd-blks"' in sec:
        return sec
    m = re.search(r'<div class="term"><span class="p">[^<]*\$</span> npm run dev\n\n(?P<out>.*?)</div>(?=<div class="dock">)', sec, re.S)
    if not m:
        sys.exit('running output not found')
    out = m.group('out')
    sec = sec[:m.start()] + '<div class="pd-blks">' + block('npm run dev', out, 'run') + '</div>' + sec[m.end():]
    return finish(sec, 'running')


run('B terminal', ['x-term-running', 'x-term-end-confirm'], t_running)


def t_agent(sec):
    if '<div class="pd-blks"' in sec:
        return sec
    m = re.search(r'<div class="term"><span class="p">[^<]*\$</span> npm test\n\n(?P<out>.*?)</div>(?=<div class="dock">)', sec, re.S)
    if not m:
        sys.exit('agent output not found')
    sec = sec[:m.start()] + '<div class="pd-blks">' + block('npm test', m.group('out'), 'run') + '</div>' + sec[m.end():]
    sec = finish(sec, 'agent')
    # the tab the agent started carries its own Agent chip, so the other tab is not also called Agent
    return sec.replace('<span class="ptl">Agent</span><span class="ptx" aria-label="Close Agent">', '<span class="ptl">dev</span><span class="ptx" aria-label="Close dev">', 1)


run('B terminal', ['x-term-agent'], t_agent)


def t_ended(sec):
    if '<div class="pd-blks"' in sec:
        return sec
    old = ('<div class="term"><span class="p">~/orbyn-engineering (fix/login) $</span> exit\n\n'
           '<span class="p">[Process completed, exit code 0]</span>\n<span class="p">This shell has ended.</span></div>')
    if old not in sec:
        sys.exit('ended output not found')
    sec = sec.replace(old, '<div class="pd-blks">' + block('npm run build', '<span class="p">[Process completed, exit code 0]</span>', 'ok') + '</div>')
    return finish(sec, 'ended')


run('B terminal', ['x-term-ended'], t_ended)


def t_search(sec):
    if '<div class="pd-blks"' in sec:
        return sec
    m = re.search(r'<div class="term"> (?P<out><span class="ok">✓</span> auth/redirect.test.ts.*?)</div>(?=</div></div><aside)', sec, re.S)
    if not m:
        sys.exit('search output not found')
    out = ' ' + m.group('out')
    sec = sec[:m.start()] + '<div class="pd-blks">' + block('npm test', out) + '</div>' + sec[m.end():]
    return finish(sec, 'search')


run('B terminal', ['x-term-search'], t_search)


def t_split(sec):
    sec = sec.replace('<span class="mono">zsh</span></div><div class="term"><span class="p">~/orbyn-engineering $</span> npm test\n',
                      '<span class="mono">npm test</span></div><div class="term">')
    sec = sec.replace('\n<span class="p">~/orbyn-engineering $</span> ' + CURSOR + '</div>', '</div>')
    return finish(sec, 'split')


run('B terminal', ['x-term-split'], t_split)


def t_pd_prompt(sec):
    sec, _ = re.subn(r'<div class="pd-prompt"><span class="p">[^<]*</span><span class="pd-caret"></span></div>', '', sec)
    if 'pd-prompt' in sec:
        sys.exit('prompt left')
    return finish(sec, 'pd-prompt')


run('B terminal', ['redact-block', 'redact-revealed'], t_pd_prompt)

TC_OLD = 'After the beta: Open in terminal needs an interactive terminal (the zsh tab and its prompt line); the beta shows blocks for commands Orbyn itself runs.'
TC_NEW = 'After the beta: Open in terminal needs an interactive terminal; the beta shows blocks for commands Orbyn itself runs, as drawn here.'
run('B terminal desc', ['tc-terminal'], lambda sec: sub1(sec, TC_OLD, TC_NEW, 'tc description'))

# a drawer with a bar under the output (Running, Exited, Search) needs 40 px more for one block: 230 to 270 px
for sid in ('x-term-running', 'x-term-end-confirm', 'x-term-failed', 'x-term-search'):
    run('B drawer height', [sid], lambda sec: sub1(sec, '<div class="drawer" style="height:230px;', '<div class="drawer" style="height:270px;', 'drawer height'))

# frames that need a typed shell or a full-screen program: label and sentence as the sibling input-* frames
LABEL = '<span class="sbb-label">After the beta</span>'
NOTE = ' <span class="sbb-note">Target design: the beta runs app-run blocks, not an interactive shell.</span>'


def target_design(sec, label=True):
    if NOTE in sec:
        return sec
    if label and LABEL not in sec:
        sec = sec.replace('</h2><p>', LABEL + '</h2><p>', 1)
    i = sec.index('</p>')
    return sec[:i] + NOTE + sec[i:]


run('B target design', ['block-fullscreen', 'block-fullscreen-ended', 'english-redacted'], target_design)
run('B target design', ['input-completions-path'], lambda sec: target_design(sec, False))

# ---------------------------------------------------------------------------------------------- C  Changes footer
# in the footer row the pill is centred on the buttons (flex item): #282's pill sat about 3 px high there
PL_FOOT = PL_E.replace('vertical-align:middle;margin:0 2px', 'align-self:center;margin:0 2px')
FOOT_RE = re.compile(r'<span class="ghost">Discard</span><span class="ghost">(<svg[^>]*><use href="#i-pr"/></svg>)Open pull request</span></div>')
FOOTER = [i for i in IDS if FOOT_RE.search(src[span(i)[0]:span(i)[1]])]
run('C footer', FOOTER, lambda sec: FOOT_RE.sub(lambda m: '<span class="ghost">Discard</span>' + PL_FOOT + '<span class="ghost">' + m.group(1) + 'Create pull request</span></div>', sec))
run('C footer pill', ['question'], lambda sec: sub1(sec, '<span class="ghost">Discard</span>' + PL_E + '<span class="ghost">', '<span class="ghost">Discard</span>' + PL_FOOT + '<span class="ghost">', 'question pill'))

# ---------------------------------------------------------------------------------------------- shared style (head)
CSS_ANCHOR = '#block-narrow .pd-dim .pd-out{color:var(--t3)}\n'
IDS_T = '#redact-block,#redact-revealed,#redact-chip'
CONV = ['terminal', 'tc-terminal', 'x-term-tabs', 'x-term-running', 'x-term-end-confirm', 'x-term-failed', 'x-term-search', 'x-term-menu',
        'x-term-agent', 'x-term-ended', 'x-term-maximised']
CSS_NEW = (
    '/* Engineer sweep 7: the dimmed block keeps full opacity in these frames (text stays 4.5:1 in Light); converted drawers get the block meta margin */\n'
    + ','.join('%s .pd-dim' % i for i in IDS_T.split(',')) + '{opacity:1}\n'
    + ','.join('%s .pd-dim .pd-cmd' % i for i in IDS_T.split(',')) + '{color:var(--t2)}\n'
    + ','.join('%s .pd-dim .pd-out' % i for i in IDS_T.split(',')) + '{color:var(--t3)}\n'
    + ','.join('#%s .pd-bh .pd-meta:last-child' % i for i in CONV + ['redact-block', 'redact-revealed', 'redact-chip']) + '{margin-right:8px}\n')
if CSS_NEW not in src:
    if src.count(CSS_ANCHOR) != 1:
        sys.exit('css anchor found %d times' % src.count(CSS_ANCHOR))
    src = src.replace(CSS_ANCHOR, CSS_ANCHOR + CSS_NEW)
    CHANGED.setdefault('css', set()).add('head')

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()) - {'head'})
for k, v in sorted(CHANGED.items()):
    print('%-18s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('SWEEP7_IDS'):
    json.dump(changed_all, open(os.environ['SWEEP7_IDS'], 'w'), indent=1)
