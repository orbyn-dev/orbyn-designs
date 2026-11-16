#!/usr/bin/env python3
"""Engineer pass 9 (2026-11-17): the damage found by eye in the 40-frame sample (seed 20261117; 24 Engineer, 16 Crew).
Compared with the real app (orbyn-dev/orbyn-engineering origin/main, read only): web/src/features/settings/secrets/SecretsSection.tsx ("The switch hides nothing today:
terminal blocks and the agent context are not built"; <Pending/> "Not applied yet" on the Terminal blocks and What agents read rows; the banner "Hiding in terminal blocks and
in what agents read is not applied yet. These choices are saved and take effect when those parts arrive. Crew already blocks every format, always.").

A  redact-settings-narrow (sample): the Secrets page drew Terminal blocks and What agents read as working, with no sign that nothing is hidden there yet. The two rows get the
   code's own "Not applied yet" marker (the Planned dot pill) and the page gets the code's banner sentence. Same page in 9 more frames (class: Secrets settings, found by
   searching "Where values are hidden"): redact-settings, redact-off-project, redact-pattern-remove, redact-pattern-menu, redact-manage-projects, redact-pattern-add,
   redact-pattern-error, redact-pattern-broad, redact-builtin-off. Decision-free (the code says it), so all 10 are fixed; only redact-settings-narrow was in the sample.

B  thread-prs-three (sample): the description said a failing check "is the first thing in its row"; the frame (and the code, PullChip.tsx and pullChip.css: state, Ready to merge, checks,
   branch, no reordering) draw it after the state. The sentence now says what the code does. Only frame with the sentence.

Idempotent: python3 kit/fix_engineer_pass_9.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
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

SECRETS = ['redact-settings', 'redact-off-project', 'redact-pattern-remove', 'redact-pattern-menu', 'redact-manage-projects', 'redact-pattern-add',
           'redact-pattern-error', 'redact-pattern-broad', 'redact-builtin-off', 'redact-settings-narrow']


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new):
    """One exact replacement, asserted; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != 1:
            sys.exit('expected 1 copy of %r, found %d' % (old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec


PILL = '<span class="st planned"><i class="sd"></i>Not applied yet</span>'
TGL = '<span class="tgl on" role="switch" aria-checked="true"></span></div><div class="srow"><div class="lab2"><b>What agents read</b>'
BANNER = ('<div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">Hiding in terminal blocks and in what agents read is not applied yet. '
          'These choices are saved and take effect when those parts arrive. Crew already blocks every format, always.</div>')
NOTE = ' Terminal blocks and What agents read carry the app’s “Not applied yet”: nothing is hidden there until those parts are built.'


def secrets(sec):
    if PILL in sec:
        return sec
    # Terminal blocks row: pill beside the switch
    m = re.search(r'(<div class="srow"><div class="lab2"><b>Terminal blocks</b>.*?</div>)(<span class="tgl on" role="switch" aria-checked="true"></span>)(</div>)', sec)
    assert m, 'terminal row'
    sec = sec[:m.start()] + m.group(1) + '<span style="display:flex;align-items:center;gap:10px">' + PILL + m.group(2) + '</span>' + m.group(3) + sec[m.end():]
    # What agents read row: pill where a switch would be
    m = re.search(r'(<div class="srow"><div class="lab2"><b>What agents read</b>.*?</div>)(</div>)', sec)
    assert m, 'agents row'
    sec = sec[:m.start()] + m.group(1) + PILL + m.group(2) + sec[m.end():]
    # banner: after the intro line when there is one, else before the first group label
    intro = re.search(r'<div class="t3"[^>]*>Orbyn hides values that look like secrets.*?</div>', sec)
    if intro:
        sec = sec[:intro.end()] + BANNER + sec[intro.end():]
    else:
        g = '<div class="grp" style="padding:18px 0 4px">Where values are hidden</div>'
        assert sec.count(g) == 1, 'group label'
        sec = sec.replace(g, BANNER + g)
    # description sentence
    m = re.search(r'(<section id="[^"]+"><h2>.*?</h2><p>)(.*?)(</p>)', sec, re.S)
    assert m
    return sec[:m.end(2)] + NOTE + sec[m.end(2):]


for sid in SECRETS:
    edit('A secrets', sid, secrets)

edit('B prs sentence', 'thread-prs-three', lambda sec: rep(
    sec, 'A failing check leads in red and is the first thing in its row;', 'A failing check is red and sits after the state and before the branch, as the code orders a row;'))

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-20s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
