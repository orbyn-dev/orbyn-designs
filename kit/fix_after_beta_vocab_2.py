#!/usr/bin/env python3
"""After the beta becomes Planned, part 2 (lead ruling 2026-11-22; part 1 is fix_engineer_after_beta_vocab.py and fix_crew_after_beta_vocab.py).

(a) artifacts/components.html: 5 hits (3 "After the beta", 2 "after the beta").
(b) artifacts/crew-motion.html: 6 hits (5 "After the beta", 1 "comes after the beta").
(c) artifacts/engineer-designs.html: s-x-maint-updates-notify-edge (it draws the notify recovery states) gets the caption pills "built, hidden" and "not built" and one sentence
    with Eng 3's per-state answer (offline, active runs, changed release, installing, install failed are built and hidden; a refresh action, an app-install-failure pill and an
    edge or channel boundary are not built); update-tracks-switch / -nightly / -back (the Update track channel picker beyond today's dimmed Nightly row) get the same pill
    and, where the frame does not already say it, the same kind of sentence. Only these four sections change.
Both components.html and crew-motion.html are published files that earlier passes edited in place (kit/fix_components_*.py, kit/fix_crew_motion_*.py); so is this one.
Rules as in kit/after_beta_vocab_lib.py (a pill/label -> Planned, b prose -> reworded without a time). Idempotent: a second run changes nothing.
`--log PATH` writes the change log as markdown rows. Run from any directory."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGP = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
LOG = []   # (file, old, new, class)


def rd(n):
    return open(os.path.join(ROOT, 'artifacts', n), encoding='utf-8').read()


def wr(n, s):
    open(os.path.join(ROOT, 'artifacts', n), 'w', encoding='utf-8').write(s)


def apply(name, rows, hits_before):
    """rows: (old, new, count, class). Each old must occur exactly count times in the page; the sum must be the hits in the page."""
    s = rd(name)
    n = len(re.findall(r'[Aa]fter the beta', s))
    if n == 0:
        print(name, 'already applied: nothing to do')
        return
    assert n == hits_before, (name, n)
    done = 0
    for old, new, count, cls in rows:
        assert s.count(old) == count, (name, old[:80], s.count(old))
        s = s.replace(old, new)
        done += count
        LOG.extend([(name, old, new, cls)] * count)
    assert done == hits_before and not re.search(r'[Aa]fter the beta', s), (name, done)
    wr(name, s)
    print(name, 'changed', done)


# ---------------------------------------------------------------- (a) components.html
apply('components.html', [
    ('(the sync words come after the beta).', '(the sync words are Planned).', 1, 'b'),
    ('<h5>Sync · after the beta</h5>', '<h5>Sync · Planned</h5>', 1, 'a'),
    ('<h2>Terminal input editor<span class="sbb-label">After the beta</span></h2>', '<h2>Terminal input editor<span class="sbb-label">Planned</span></h2>', 1, 'a'),
    ('Used by the terminal frames in Engineer Designs. After the beta: terminal for commands you type.', 'Used by the terminal frames in Engineer Designs. Planned: terminal for commands you type.', 1, 'b'),
    ('border-color:var(--line2)">After the beta</span></span></div><div class="pe-ibody">', 'border-color:var(--line2)">Planned</span></span></div><div class="pe-ibody">', 1, 'a'),
], 5)

# ---------------------------------------------------------------- (b) crew-motion.html
apply('crew-motion.html', [
    ('Cancel reads “Use the Board card” and Reassign is After the beta.', 'Cancel reads “Use the Board card” and Reassign is Planned.', 1, 'b'),
    ('Reassign engine comes after the beta).', 'Reassign engine is Planned).', 1, 'b'),
    ('<span class="cmpl">After the beta</span>', '<span class="cmpl">Planned</span>', 2, 'a'),
    ('it is marked After the beta, as in Flow.', 'it is marked Planned, as in Flow.', 1, 'b'),
    ('Reassign is After the beta. They do not drag', 'Reassign is Planned. They do not drag', 1, 'b'),
], 6)

# ---------------------------------------------------------------- (c) Engineer: not built
ENG = 'engineer-designs.html'
CAP = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">not built</span>'
HID = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">built, hidden</span>'
EDGE = (' Built, hidden: offline, active runs (desktop only), a changed release, installing and install failed are built in Maintenance; '
        'they show only in a build with a configured updater, otherwise the app says “Updates aren’t set up for this build.” '
        'Not built: any refresh action after the release changes (the button becomes Download update, nothing refreshes), an Update failed pill or dialog Retry for an app install failure '
        '(the pill follows only library and engine run failures), and an edge or channel boundary: the app has no edge or channel concept.')
CHAN = ' Not built: no setting chooses an update channel today. Today the Update track row lists Stable, with Nightly dimmed and Planned (update-tracks).'
s = rd(ENG)
SEC = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
secs_before = SEC.findall(s)
changed = []
for sid, sentence in (('s-x-maint-updates-notify-edge', EDGE), ('update-tracks-switch', None), ('update-tracks-nightly', CHAN), ('update-tracks-back', CHAN)):
    ms = [m for m in SEC.finditer(s) if m.group(1) == sid]
    assert len(ms) == 1, sid
    m = ms[0]
    t = m.group(0)
    pills = (HID + CAP) if sid == 's-x-maint-updates-notify-edge' else CAP
    if CAP in t:
        continue
    h = '<span class="sbb-label">Planned</span></h2><p>'
    assert t.count(h) == 1, sid
    t2 = t.replace(h, '<span class="sbb-label">Planned</span>' + pills + '</h2><p>')
    if sentence:
        i = t2.index('<span class="sbb-note">') if '<span class="sbb-note">' in t2 else t2.index('</p>')
        t2 = t2[:i].rstrip() + sentence + (' ' if t2[i:].startswith('<span') else '') + t2[i:]
    LOG.append((ENG, sid + ': pill Planned', sid + (': pill Planned + "built, hidden" + "not built"' if sid.endswith('notify-edge') else ': pill Planned + "not built"') + (' + sentence' if sentence else ''), 'c'))
    s = s[:m.start()] + t2 + s[m.end():]
    changed.append(sid)
if changed:
    after = SEC.findall(s)
    assert [a for a, _ in after] == [a for a, _ in secs_before]
    assert [a for (a, x), (_, y) in zip(after, secs_before) if x != y] == changed, changed
    wr(ENG, s)
    print(ENG, 'changed', changed)
else:
    print(ENG, 'already applied: nothing to do')

if LOGP and LOG:
    with open(LOGP, 'w', encoding='utf-8') as f:
        for r in LOG:
            f.write('| %s | `%s` | `%s` | %s |\n' % tuple(x.replace('|', '\\|') for x in r))
