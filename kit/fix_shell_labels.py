#!/usr/bin/env python3
"""Typed-shell labels (2026-11-16): every frame that still draws a shell you type in carries the same small "After the beta" pill, on the frame title and on the drawn element.
Beta decision (docs/crew/beta-rows.md, "Terminal blocks, slice 1C": a block is a command the app itself runs; commands typed in an interactive shell are After the beta) and #284
(14 frames redrawn as app-run blocks, kit/fix_engineer_sweep_7.py).
Read the app first (orbyn-dev/orbyn-engineering origin/main 93566fdc, read only): web/src/features/panels/terminal still has an xterm that sends typed input (TerminalPanel.tsx onData)
and a "New terminal" button (TerminalDrawerBody.tsx); so today the code has a typed shell and the owner's beta decision does not. The labels follow the decision; the discrepancy is in the PR.

Pill markup is the one the frames already use: .sbb-label (title: as input-single; drawn: as attention-settings' in-app pill, 11 px as comment-crew-menu's).

A  Frames about the typed shell (title pill, drawn pill, and the description ends with exactly "After the beta: terminal for commands you type."):
   x-term-tabs, x-term-end-confirm, x-term-failed, x-term-search, x-term-split, x-term-menu, x-term-ended, x-term-maximised, x-term-empty, terminal (engineer-designs.html);
   terminal-input (components.html, the editor the frames use; the pill rule is copied from engineer-designs.html).
   x-term-split loses its Planned pill (never Planned for this; the frame is the typed shell, so it is After the beta).
B  Frames that draw the typed shell's entry point incidentally (the + New terminal button in the drawer tab row; the frame itself is beta): the drawn pill sits next to the +.
C  Frames that draw a zsh tab (input-*, english-*, block-fullscreen*, attention-badge; title pill and sentence already there): the drawn pill sits on the zsh tab.
Crew Designs has no typed-shell frame (its "terminal" is a harness in the person's own terminal and the terminal block), so it is not touched.

Idempotent: python3 kit/fix_shell_labels.py edits artifacts/engineer-designs.html and artifacts/components.html in place; a second run changes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
SENT = 'After the beta: terminal for commands you type.'
LABEL = '<span class="sbb-label">After the beta</span>'
PILL = '<span class="sbb-label" style="margin:0 0 0 6px;font-size:11px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
CHANGED = {}


def span(src, sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(src, tag, sid, fn):
    a, b = span(src, sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        CHANGED.setdefault(tag, set()).add(sid)
        return src[:a] + new + src[b:]
    return src


def sub1(sec, old, new, what):
    if new in sec:
        return sec
    if sec.count(old) != 1:
        sys.exit('%r x%d (%s)' % (old[:80], sec.count(old), what))
    return sec.replace(old, new)


def title_pill(sec):
    if LABEL in sec.split('</h2>')[0]:
        return sec
    i = sec.index('</h2>')
    head = sec[:i]
    # x-term-split: the Planned pill of the title goes (never Planned for the typed shell)
    head = re.sub(r'<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>$', '', head)
    return head + LABEL + sec[i:]


def sentence(sec):
    i = sec.index('</p>')
    para = sec[:i]
    if para.endswith(SENT):
        return sec
    return para + ' ' + SENT + sec[i:]


def drawn_plus(sec):
    """Pill next to every + New terminal button of the drawer tab row (and next to the empty drawer's New terminal button)."""
    if PILL in sec:
        return sec
    plus = re.compile(r'(<span class="padd" role="button" aria-label="New terminal" title="New terminal"><svg[^>]*><use href="#i-plus"/></svg></span>)')
    new, n = plus.subn(lambda m: m.group(1) + PILL, sec)
    return new


def drawn_zsh(sec):
    old = '<span>zsh</span>'
    if old + PILL in sec:
        return sec
    if sec.count(old) != 1:
        sys.exit('zsh tab x%d' % sec.count(old))
    return sec.replace(old, old + PILL)


def run_engineer():
    path = os.path.join(ART, 'engineer-designs.html')
    src = open(path, encoding='utf-8').read()
    n_sections = src.count('<section id="')
    ids = re.findall(r'<section id="([^"]+)"', src)

    def stage(sec):
        return sec.partition('<div class="stage"')[2] or sec

    A = ['x-term-tabs', 'x-term-end-confirm', 'x-term-failed', 'x-term-search', 'x-term-split', 'x-term-menu', 'x-term-ended', 'x-term-maximised', 'x-term-empty', 'terminal']
    for sid in A:
        def a_fn(sec, sid=sid):
            if sid == 'x-term-split':
                sec = sub1(sec, 'Planned: the app has no split panes yet.', 'The app has no split panes yet.', 'split planned sentence')
            if sid == 'terminal':
                sec = sub1(sec, 'A drawer under the thread with tabs per shell;', 'A drawer under the thread with a tab for each source of commands;', 'terminal wording')
            sec = title_pill(sec)
            sec = sentence(sec)
            return sec
        src = edit(src, 'A title + sentence', sid, a_fn)
    # drawn pill on the frames' + (and the empty drawer's button)
    def empty_btn(sec):
        if '>New terminal</span>' + PILL in sec:
            return sec
        btn = re.search(r'<span class="btn[^"]*"[^>]*>New terminal</span>', sec)
        if not btn:
            sys.exit('x-term-empty button not found')
        return sec[:btn.end()] + PILL + sec[btn.end():]
    src = edit(src, 'A drawn button', 'x-term-empty', empty_btn)

    zsh_ids = [i for i in ids if '<span>zsh</span>' in stage(src[span(src, i)[0]:span(src, i)[1]])]
    for sid in zsh_ids:
        src = edit(src, 'C zsh tab', sid, drawn_zsh)
    plus_ids = [i for i in ids if i not in zsh_ids and 'aria-label="New terminal" title="New terminal"' in stage(src[span(src, i)[0]:span(src, i)[1]])]
    for sid in plus_ids:
        src = edit(src, 'A/B drawn +', sid, drawn_plus)

    if src.count('<section id="') != n_sections:
        sys.exit('section count changed')
    open(path, 'w', encoding='utf-8').write(src)


def run_components():
    path = os.path.join(ART, 'components.html')
    src = open(path, encoding='utf-8').read()
    eng = open(os.path.join(ART, 'engineer-designs.html'), encoding='utf-8').read()
    css = re.search(r'\.sbb-label\{[^}]*\}\n\.sbb-note\{[^}]*\}\n', eng).group(0)
    if css not in src:
        anchor = 'section>p{margin:0;color:var(--ink2);max-width:76ch}\n'
        if src.count(anchor) != 1:
            sys.exit('components css anchor')
        src = src.replace(anchor, anchor + css)
        CHANGED.setdefault('components css', set()).add('head')

    def fn(sec):
        sec = title_pill(sec)
        sec = sentence(sec)
        old = '<span class="pe-r">zsh · fix/login</span>'
        return sub1(sec, old, '<span class="pe-r">zsh · fix/login' + PILL + '</span>', 'drawn pill')
    src = edit(src, 'components terminal-input', 'terminal-input', fn)
    open(path, 'w', encoding='utf-8').write(src)


run_engineer()
run_components()
total = set().union(*[v for k, v in CHANGED.items() if not k.endswith('css')]) if CHANGED else set()
for k, v in sorted(CHANGED.items()):
    print('%-26s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('sections changed this run: %d' % len(total))
if os.environ.get('SHELL_LABELS_IDS'):
    json.dump(sorted(total), open(os.environ['SHELL_LABELS_IDS'], 'w'), indent=1)
