#!/usr/bin/env python3
"""Engineer page: the Device frames after Eng 4's answers (#408; audit/pass-64-devices.md, open questions). Code and docs/devices.md decide, frames decide look.

1. Power off has no confirmation in the app (lead ruling). No device frame draws a confirmation dialog or step (checked: none); device-shutdown now says what Power off does
   and that its result is this state, with nothing asked first. device-input-touch and device-input-android already say "no confirmation" (unchanged).
2. Rotate: portrait, landscape left, upside down, landscape right, starting from portrait; the device answer will later carry the orientation, until then the first press
   assumes portrait (device-input-android).
3. Hinge: presets Closed 0, Half open 130, Open 180 (Not verified against a real emulator); the free angle is 1 to 179 only, and 0 and 180 are reached only through a preset,
   Fold or Unfold. A posture name is shown only when the service reports one and is never worked out from the angle: the two hinge frames show the angle alone ("130°",
   the device-fold-unreported pattern), and their title and the sketch's label lose "half open". Frames that show "Open . 180" or "Closed . 0" keep them (the service's own
   posture field) and say so, with Not verified.
4. device-action-failed, device-reading-failed, device-platform-unavailable (and the red line of device-fold-error): the drawn wording is a placeholder (Eng 4 sends the final text with the service PR).
5. device-panel-screenshot: the answer is {ok, device, image}; the image is the screenshot of the device the answer names, nothing else comes with it.
6. enginehost-picker-narrow: the Planned pill leaves the search field (search is built, as in enginehost-picker-missing).

17 frames changed (ids stable, nothing added or removed): device-shutdown, device-input-android, device-fold-picker, -unfolded, -working, -folded, -unfolded-again, -unreported,
-error, -narrow, -hinge, -hinge-narrow, device-panel-screenshot, device-reading-failed, device-action-failed, device-platform-unavailable, enginehost-picker-narrow;
plus the table-of-contents link of device-fold-hinge. Bytes outside these are identical.
Idempotent: does nothing once device-shutdown says "Power off lands here". `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


MARK = 'Power off lands here'
if MARK in sec(out, 'device-shutdown').group(0):
    assert 'Device: hinge angle, half open' not in out
    print('already applied: nothing to do')
    sys.exit(0)
assert 'Device: hinge angle, half open' in out, 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


changed = set()


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    assert sid not in changed
    changed.add(sid)


def prose(t, old, new):
    """Replace text inside the frame's first paragraph (the caption)."""
    m = re.search(r'(</h2><p>)(.*?)(</p>)', t, re.S)
    body = once(m.group(2), old, new)
    return t[:m.start(2)] + body + t[m.end(2):]


def append(t, add):
    m = re.search(r'(</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.end(2)] + add + t[m.end(2):]


# ---- 1. Power off: nothing asked first
edit('device-shutdown', lambda t: append(t, ' Power off lands here: it shuts the device down at once, with no confirmation and nothing asked first. The service reads the state back, '
                                            'so the list row and the bar then say Shut down and the toolbar goes, as drawn.'))

# ---- 2. Rotate
edit('device-input-android', lambda t: prose(
    t, 'Rotate steps through portrait, landscape left, upside down and landscape right from an assumed portrait start, because the contract reports no orientation.',
    'Rotate steps through portrait, landscape left, upside down and landscape right, in that order, from portrait: the contract reports no orientation yet, so the first press '
    'assumes the device is in portrait (the service’s answer will later carry the current orientation).'))

# ---- 3. Hinge and posture
NV = ' Not verified: the 0° and 180° readings drawn here are examples and have not been seen on a real emulator.'
FOLD_NOTE = ' The posture name in the bar is the posture the service answered (a separate field from the angle), never worked out from the angle.' + NV
for sid in ('device-fold-picker', 'device-fold-unfolded', 'device-fold-working', 'device-fold-folded', 'device-fold-unfolded-again', 'device-fold-error', 'device-fold-narrow'):
    edit(sid, lambda t: append(t, FOLD_NOTE + (' The message drawn in the red line is a placeholder: Eng 4 sends the final text with the service PR.' if 'fold command failed' in t else '')))

edit('device-fold-unreported', lambda t: append(
    t, ' The same rule applies when only the angle is known: the bar shows the angle alone and no posture name (device-fold-hinge).'))

HINGE_OLD = ('After a write the bar shows the posture and angle the service answered, whatever was asked, here Half open · 130°; the app never assumes half_opened at 130 '
             '(the preset values are to confirm against the emulator). The device is drawn in two halves split by the hinge as a sketch of the half-open posture.')
HINGE_NEW = ('After a write the bar shows what the service answered, whatever was asked. Here it answered an angle and no posture, so the bar shows 130° alone: a posture name '
             '(Closed, Half open, Open) is shown only when the service reports one and is never worked out from the angle, and whether Android reports half_opened at 130 is not known. '
             'The presets send Closed 0°, Half open 130° and Open 180°; Not verified: these three values have not been checked against a real emulator. '
             'The slider takes 1° to 179° only; 0° and 180° are reached only through Closed, Open, Fold or Unfold. The device is drawn in two halves split by the hinge as a sketch of the hinge at 130°.')


def hinge_common(t):
    t = once(t, 'font-variant-numeric:tabular-nums">Half open · 130°</span>', 'font-variant-numeric:tabular-nums">130°</span>')
    return once(t, 'aria-label="Device screen, half open at 130 degrees"', 'aria-label="Device screen, hinge at 130 degrees"')


def hinge(t):
    t = prose(t, HINGE_OLD, HINGE_NEW)
    t = once(t, 'Device: hinge angle, half open<span', 'Device: hinge angle<span')
    return hinge_common(t)


edit('device-fold-hinge', hinge)
edit('device-fold-hinge-narrow', lambda t: hinge_common(append(
    t, ' The bar shows the angle alone, 130°, because the service answered no posture; a name is never worked out from the angle. '
       'Not verified: the preset values (Closed 0°, Half open 130°, Open 180°) have not been checked against a real emulator, and the slider takes 1° to 179° only.')))
out = once(out, '<a href="#device-fold-hinge">Device: hinge angle, half open</a>', '<a href="#device-fold-hinge">Device: hinge angle</a>')

# ---- 4. placeholders
PH = ' The wording drawn here is a placeholder: Eng 4 sends the final text with the service PR.'
edit('device-action-failed', lambda t: append(t, PH))
edit('device-reading-failed', lambda t: append(t, PH))
edit('device-platform-unavailable', lambda t: prose(t, 'and the words drawn here are an example.', 'and the words drawn here are a placeholder: Eng 4 sends the final text with the service PR.'))

# ---- 5. screenshot answer
edit('device-panel-screenshot', lambda t: prose(
    t, 'Screenshot is a Person-class write; the PNG the service returns is shown in the stage,',
    'Screenshot is a Person-class write. The service answers {ok, device, image}: the image is the PNG screenshot of the device the answer names (here Pixel 8), and no other field comes with it. '
    'It is shown in the stage,'))

# ---- 6. the search pill
PILL = '<span>Search models</span><span class="st planned" style="margin-left:6px">Planned</span></div>'
edit('enginehost-picker-narrow', lambda t: once(t, PILL, '<span>Search models</span></div>'))

# ---- check and write
EXPECT = {'device-shutdown', 'device-input-android', 'device-fold-picker', 'device-fold-unfolded', 'device-fold-working', 'device-fold-folded', 'device-fold-unfolded-again',
          'device-fold-unreported', 'device-fold-error', 'device-fold-narrow', 'device-fold-hinge', 'device-fold-hinge-narrow', 'device-panel-screenshot', 'device-reading-failed',
          'device-action-failed', 'device-platform-unavailable', 'enginehost-picker-narrow'}
assert changed == EXPECT, sorted(changed ^ EXPECT)
assert len(changed) == 17


def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert ids(out) == ids(src)
for sid in changed:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
assert 'Half open · 130°' not in out
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed' % (OUT, len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed' % len(changed))
