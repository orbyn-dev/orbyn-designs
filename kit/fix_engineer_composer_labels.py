#!/usr/bin/env python3
"""Sweep (2026-11-18, pass 15): composer control labels, Engineer side. Decides, composer by composer, whether opacity .6 on the pickers is right.

Ruling (Products Research, final): the app's .composer-control (web/src/styles/model-picker.css, read only, origin/main) is color var(--color-muted) at full opacity;
opacity 0.6 applies only to :disabled. In ComposerBar.tsx the model picker, the effort trigger and the access button are disabled={busy}, and busy is
thread.active_run !== null (Composer.tsx; the run state awaiting_approval is an active run). So:
  - a composer on a thread that is running or waiting (the composer ends in Stop or Queue, or the thread header says Running, Waiting for you, Needs you, Waiting, Compacting)
    has truly disabled pickers: .6 stays;
  - a composer on an idle thread has enabled pickers: full colour (--t3 is the design token for the app's --color-muted).
Not composers of the pickers: the service-down frames (the app dims the whole composer lane to .6 there: .thread-stage[data-connection="service-down"] .composer-lane).

Result of the sweep: every composer in Engineer Designs that is drawn at .6 is on a running or waiting thread, so none is changed. The script asserts that (a composer drawn at .6 on an
idle thread would be rewritten to full colour and the counts would then fail), and prints the counts the PR reports. Studio frames are not touched.

Idempotent: python3 kit/fix_engineer_composer_labels.py edits artifacts/{engineer-designs,components,crew-motion}.html in place only if a composer needs it; a second run changes nothing.
Crew Designs is rebuilt by kit/crew.py (kit/fix_crew_composer_labels.py does the same check on its sections).
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIM = '<span class="pick" style="opacity:.6">'
PLAIN = '<span class="pick">'
ROW = re.compile(r'<div class="r">((?:(?!<div class="r">).){0,1800}?class="send[^"]*"[^>]*>)', re.S)
RUNNING = re.compile(r'(Working|Running|Waiting for you|Needs you|Waiting ·|Compacting)')
EXPECT = {  # artifact -> (composers at .6 kept: total, ending in Stop, ending in Queue, ending in Send on a running thread; labels kept; composers un-dimmed)
    'engineer-designs': (308, 306, 1, 1, 920, 0),
    'components': (0, 0, 0, 0, 0, 0),
    'crew-motion': (0, 0, 0, 0, 0, 0),
}

for name, (n_kept, n_stop, n_queue, n_send, n_labels, n_undim) in EXPECT.items():
    path = os.path.join(ROOT, 'artifacts', name + '.html')
    src = open(path, encoding='utf-8').read()
    kept = {'Stop': 0, 'Queue': 0, 'Send': 0}
    labels, undim, changed = 0, 0, []
    out, pos = [], 0
    for m in re.finditer(r'<section id="([^"]+)".*?</section>', src, re.S):
        sec = m.group(0)
        running = bool(RUNNING.search(re.sub(r'<[^>]+>', '|', sec)))
        parts, p, hit = [], 0, 0
        for r in ROW.finditer(sec):
            row = r.group(1)
            n = row.count(DIM)
            if not n:
                continue
            end = 'Stop' if 'aria-label="Stop"' in row else 'Queue' if 'aria-label="Queue"' in row else 'Send'
            if end != 'Send' or running:   # busy: the pickers are disabled, .6 is right
                kept[end] += 1
                labels += n
                continue
            parts.append(sec[p:r.start(1)])   # idle: enabled pickers, full colour
            parts.append(row.replace(DIM, PLAIN))
            p = r.end(1)
            undim += 1
            hit += 1
        parts.append(sec[p:])
        if hit:
            changed.append(m.group(1))
        out.append(src[pos:m.start()])
        out.append(''.join(parts))
        pos = m.end()
    out.append(src[pos:])
    got = (sum(kept.values()), kept['Stop'], kept['Queue'], kept['Send'], labels, undim)
    if got != (n_kept, n_stop, n_queue, n_send, n_labels, n_undim):
        sys.exit('%s: expected %s, found %s (un-dimmed: %s)' % (name, (n_kept, n_stop, n_queue, n_send, n_labels, n_undim), got, changed))
    if changed:
        open(path, 'w', encoding='utf-8').write(''.join(out))
    print('%-18s composers at .6 kept %3d (Stop %3d, Queue %d, Send on a running thread %d), labels %3d, composers un-dimmed %d' % ((name,) + got[:4] + got[4:]))
