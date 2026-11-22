#!/usr/bin/env python3
"""Engineer page: ACP provider-list rows as orbyn-engineering #1201 draws them (code decides).

#1201 (web ProviderTable.tsx): the Status cell reads a failed start (start_issue.kind failed or the start_failed label) as a warning pill "Start failed" instead of Ready,
and a signed-out start (auth logged out, start_issue.kind signed_out or the signed_out label) as the Signed out pill with its sign-in command; `Labels` drops the
signed_out and start_failed labels, so neither word is drawn a second time. What follows the status is Unmanaged, then Not verified (the service's order).

Pictures changed (list rows only): engine-acp-list-signed-out, engine-acp-list-failed, engine-acp-list-failed-narrow, acp-status-list-mixed,
acp-status-list-signed-out-narrow, engine-new-list, engine-new-list-narrow, engine-new-error.
Captions changed: those, plus engine-new-signin and the six engine-acp-*-states (their shared sentences were stale). No Beta/Planned label changes: no Planned frame qualifies.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; the bytes outside the changed sections are asserted
identical; no id, TOC line or section count changes."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
CHIPS_RE = re.compile(r'(<span style="display:flex;gap:6px;flex-wrap:wrap;(?:justify-content:flex-end(?:;max-width:[0-9]+px)?|align-items:center;grid-column:2;padding-top:4px)">)'
                      r'((?:<span class="(?:st|mono)[^"]*"[^>]*>(?:<i class="sd"></i>)?[^<]*</span>)+)(</span>)')
CHIP_RE = re.compile(r'<span class="(st|mono)([^"]*)"([^>]*)>(<i class="sd"></i>)?([^<]*)</span>')

DOT = '<span class="st "><i class="sd"></i>%s</span>'
FAILED = '<span class="st warn">Start failed</span>'  # ProviderTable.tsx: set-pill warn, no dot
EXTRA = DOT % 'Unmanaged' + DOT % 'Not verified'
STATUS_ONLY = {'engine-new-error', 'engine-new-list-narrow'}  # no room for the two labels (the sentence column, the frame's height): the status alone, the caption says so

# frame id: (rows with the signed-out label chip dropped, failed rows turned from Ready + chip into the status, bare failed rows given status + labels)
STAGE = {
    'engine-acp-list-signed-out': (6, 0, 0),
    'engine-acp-list-failed': (0, 6, 0),
    'engine-acp-list-failed-narrow': (0, 2, 0),
    'acp-status-list-mixed': (2, 1, 0),
    'acp-status-list-signed-out-narrow': (6, 0, 0),
    'engine-new-list': (0, 0, 1),
    'engine-new-list-narrow': (0, 0, 1),
    'engine-new-error': (0, 0, 5),
}

R1_OLD = 'the Signed out status with its command, the Signed out and Start failed chips (providerLabels.ts, #1194), the detail banner'
R1_NEW = ('the Signed out status with its command or the Start failed status in place of Ready (once each, in the Status cell: #1201), the labels Unmanaged and Not verified after it '
          '(the Signed out and Start failed labels of providerLabels.ts, #1194, are not drawn again as chips), the detail banner')
R2_OLD = ('; the labels (Unmanaged, then Signed out or Start failed, then Not verified, a plain chip each) follow the status, so a signed-out ACP row says Signed out twice '
          'and a failed one reads Ready beside Start failed (the status cell does not read start_issue); the detail')
R2_NEW = ('; a failed start reads Start failed, a warning pill, in place of Ready, once (#1201); the labels that follow the status are Unmanaged, then Not verified, a plain chip each '
          '(the Signed out and Start failed labels are not drawn again as chips); the detail')

# (frame ids, old, new, count in each frame)
CAPTION = [
    (None, R1_OLD, R1_NEW, 1),
    (None, R2_OLD, R2_NEW, 1),
    (['engine-acp-list-signed-out'],
     'Beta: the app draws the note, the Signed out status and the command, then the labels as plain chips (Unmanaged, Signed out, Not verified, in the service’s order).',
     'Beta: the app draws the note, the Signed out status and the command, then the labels as plain chips (Unmanaged, Not verified, in the service’s order).', 1),
    (['engine-acp-list-signed-out'],
     'The Signed out label (providerLabels.ts, #1194) repeats the status word, so an ACP row says Signed out twice; Codex, which has no start issue here, shows the status alone.',
     'The service still sends the Signed out label (providerLabels.ts, #1194), but since orbyn-engineering #1201 the row does not draw it again as a chip, so an ACP row says Signed out once, like Codex.', 1),
    (['engine-acp-list-failed'],
     'and a provider label (here Start failed, a plain chip: providerLabels.ts, #1194). The row’s note is the issue message, in one line; the Status cell still reads Ready, because it does not read start_issue, and the engine',
     'and a provider label (Start failed, providerLabels.ts, #1194). The row’s note is the issue message, in one line; the Status cell reads Start failed, a warning pill, instead of Ready, '
     'once (orbyn-engineering #1201: the label is not drawn again as a chip), and the engine', 1),
    (['engine-acp-list-failed-narrow'],
     'A failed row reads Ready (the Status cell does not read start_issue), then Unmanaged, Start failed and Not verified as plain chips.',
     'A failed row reads Start failed, a warning pill in place of Ready (orbyn-engineering #1201), then Unmanaged and Not verified as plain chips.', 1),
    (['acp-status-list-mixed'], 'Oh My Pi Ready with Start failed,', 'Oh My Pi Start failed,', 1),
    (['acp-status-list-mixed'],
     'Signed out and Start failed are built (orbyn-engineering #1187, #1194): a signed-out row reads the Signed out status and then the label chip Signed out; '
     'a failed row reads Ready (the Status cell does not read start_issue) and then Start failed, a plain chip;',
     'Signed out and Start failed are built (orbyn-engineering #1187, #1194, #1201): a signed-out row reads the Signed out status once (the Signed out label is not drawn again as a chip); '
     'a failed row reads Start failed, a warning pill, in place of Ready, once;', 1),
    (['acp-status-list-signed-out-narrow'],
     'which the app draws as the status, the row note and the Signed out label chip (so the word shows twice, as in engine-acp-list-signed-out).',
     'which the app draws as the status and the row note, the word once (orbyn-engineering #1201, as in engine-acp-list-signed-out).', 1),
    (['acp-status-list-signed-out-narrow'],
     'which was not checked against the app at 560 px.',
     'which was not checked against the app at 560 px (the app’s row has no narrow rule in settingsDesign.css: it keeps its six columns, so this stacked arrangement is not what the code draws).', 1),
    (['engine-new-list'],
     'The words are the app’s own; the next frames draw every engine in each state.',
     'The words are the app’s own; the next frames draw every engine in each state. Mistral Vibe’s failed row reads Start failed, a warning pill, then Unmanaged and Not verified (the app, '
     'orbyn-engineering #1201); its group here, Found, can’t start, and its Open button are not built: the app keeps a failed ACP engine in More engines, with nothing to open.', 1),
    (['engine-new-list-narrow'],
     'nothing is cut. The values are samples.',
     'nothing is cut. Mistral Vibe’s failed row reads Start failed, a warning pill (the app, orbyn-engineering #1201), and the app adds Unmanaged and Not verified after it, left out here so the frame keeps its height; '
     'its group here, Found, can’t start, and its Open button are not built: the app keeps a failed ACP engine in More engines, with nothing to open. The values are samples.', 1),
    (['engine-new-error'],
     'reads the start-failed sentence and the label Start failed (ProviderLabel start_failed), a plain chip like Can’t start in the app (providerLabels.ts, #1194).',
     'reads the start-failed sentence and Start failed as its status, a warning pill (ProviderTable.tsx, orbyn-engineering #1201); the app adds Unmanaged and Not verified after it, left out here so the sentence keeps its width.', 1),
    (['engine-new-error'],
     'with the Status Ready, not under Found, can’t start,',
     'with the Status Start failed and no Open button (no ACP engine has a detail page), not under Found, can’t start,', 1),
    (['engine-new-signin'],
     'The app adds a Signed out label chip beside the status; this frame draws the status only.',
     'The app draws the status once too: the Signed out label is not drawn again as a chip (orbyn-engineering #1201).', 1),
]

# every changed frame must exist; frame ids listed above that do not exist are only tolerated for the shared-sentence groups
ids = [m.group(1) for m in SEC_RE.finditer(src)]
n_sections = len(re.findall(r'<section id=', src))
assert n_sections == len(ids) == 1581, (n_sections, len(ids))
toc = re.findall(r'<a href="#[^"]+">[^<]*</a>', src)

if R2_OLD not in src and R1_OLD not in src:
    print('already applied: nothing to do')
    sys.exit(0)


def stage_of(sec):
    i = sec.find('class="stage"')
    return sec[i:] if i >= 0 else ''


def chips_of(inner):
    return [(m.group(1), m.group(2).strip(), m.group(5)) for m in CHIP_RE.finditer(inner)]


def rewrite_stage(sid, stage):
    drop, failed, bare = STAGE[sid]
    got = [0, 0, 0]

    def one(m):
        inner = m.group(2)
        chips = chips_of(inner)
        labels = [c[2] for c in chips if c[0] == 'st']
        if labels.count('Signed out') == 2:
            # status first, then the label chip after Unmanaged (or after the command): drop the second
            seen, out = 0, []
            for cm in CHIP_RE.finditer(inner):
                if cm.group(1) == 'st' and cm.group(5) == 'Signed out':
                    seen += 1
                    if seen == 2:
                        continue
                out.append(cm.group(0))
            got[0] += 1
            return m.group(1) + ''.join(out) + m.group(3)
        if 'Start failed' in labels and 'Ready' in labels:
            assert labels[0] == 'Ready' and labels.count('Start failed') == 1, labels
            rest = [cm.group(0) for cm in CHIP_RE.finditer(inner) if cm.group(5) not in ('Ready', 'Start failed')]
            got[1] += 1
            return m.group(1) + FAILED + ''.join(rest) + m.group(3)
        if labels == ['Start failed']:
            got[2] += 1
            if sid in STATUS_ONLY:
                return m.group(1) + FAILED + m.group(3)
            return m.group(1).replace('flex-end">', 'flex-end;max-width:300px">') + FAILED + EXTRA + m.group(3)
        return m.group(0)

    new = CHIPS_RE.sub(one, stage)
    assert tuple(got) == (drop, failed, bare), (sid, got)
    return new


changed, pictures = {}, set()


def swap(m):
    sid, old = m.group(1), m.group(0)
    new = old
    for frames, a, b, count in CAPTION:
        if (frames is None or sid in frames) and a in new:
            assert new.count(a) == count, (sid, a[:50])
            new = new.replace(a, b)
    if sid in STAGE:
        i = new.find('class="stage"')
        new = new[:i] + rewrite_stage(sid, new[i:])
    if new != old:
        changed[sid] = old
        if stage_of(old) != stage_of(new):
            pictures.add(sid)
    return new


out = SEC_RE.sub(swap, src)

# the shared sentences sit in 13 + 8 frames; every named frame's own rule hit
for frames, a, b, count in CAPTION:
    if frames is None:
        assert sum(1 for m in SEC_RE.finditer(src) if a in m.group(0)) == (13 if a == R1_OLD else 8), a[:40]
    else:
        for f in frames:
            assert f in changed, (f, a[:40])
assert set(STAGE) <= pictures, set(STAGE) - pictures
assert set(pictures) == set(STAGE)
assert R1_OLD not in out and R2_OLD not in out
assert 'says Signed out twice' not in out and 'reads Ready beside Start failed' not in out

# bytes outside the changed sections are identical; ids, TOC, section count stable
def strip(text):
    return SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)


assert strip(src) == strip(out)
assert [m.group(1) for m in SEC_RE.finditer(out)] == ids
assert len(re.findall(r'<section id=', out)) == n_sections
assert re.findall(r'<a href="#[^"]+">[^<]*</a>', out) == toc
# the h2 (title and Beta/Planned label) of every changed section is untouched
H2 = re.compile(r'<h2>.*?</h2>', re.S)
for m in SEC_RE.finditer(out):
    if m.group(1) in changed:
        assert H2.search(m.group(0)).group(0) == H2.search(changed[m.group(1)]).group(0), m.group(1)
# caption-only frames keep their picture byte for byte
for m in SEC_RE.finditer(out):
    if m.group(1) in changed and m.group(1) not in pictures:
        assert stage_of(m.group(0)) == stage_of(changed[m.group(1)]), m.group(1)
# stage totals: Ready is gone from the failed rows, Signed out chips: one per signed-out row
tot = lambda text, w: sum(stage_of(m.group(0)).count(w) for m in SEC_RE.finditer(text) if m.group(1) in STAGE)
assert tot(src, 'Signed out</span>') - tot(out, 'Signed out</span>') == 6 + 2 + 6
assert tot(src, 'Ready</span>') - tot(out, 'Ready</span>') == 6 + 2 + 1
print('changed %d frames (%d pictures, %d caption-only), 0 TOC lines, 0 labels' % (len(changed), len(pictures), len(changed) - len(pictures)))
print('pictures:', ' '.join(sorted(pictures)))
print('caption-only:', ' '.join(sorted(set(changed) - pictures)))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
