#!/usr/bin/env python3
"""Engineer page: the Device frames carry Eng 4's final copy and the built look (follows pass 64 #408 and pass 70 #416; code and docs/devices.md decide, frames decide look).

Eng 4's final fixed copy (the service returns these sentences, never tool output):
  invalid_action "That action is not valid." | device_not_found "That device is no longer there." | tool_missing Android "Android tools were not found. Install Android platform-tools and
  the emulator." and iOS "Xcode was not found. Install Xcode, then try again." | device_not_booted "Start the device first." | device_busy "Another action is running on this device." |
  not_foldable "This device does not fold." | action_unsupported "This device cannot do that." | tool_failed "The device tool could not do that. Try again." | tool_timeout "The device did not
  answer in time." | tool_output_too_large "The device sent more than Orbyn can read." | a platform whose list failed or timed out: available false, code tool_failed, "Couldn’t read the devices. Try again."
Not in the service contract, so Planned: booting (the state is only booted or shutdown; the web shows any other word as Unknown), frozen, crashed, tool versions, the setup wizard, agent access,
the tools drawer, float, the live screen, typing. The device now also carries the current orientation (portrait, landscape_left, portrait_upside_down, landscape_right) when it is booted and readable.

1. Copy: every placeholder sentence is replaced by the service's sentence (device-action-failed, device-platform-unavailable, device-fold-error, device-reading-failed); the placeholder captions are gone.
   device-reading-failed is now the platform whose list failed (its old drawing, the failed read of one device's actions, is the new device-reading-actions-failed, with the app's own sentence).
   Each error maps to its code in the captions; frames added where a person sees a distinct state: device-platform-unavailable-ios, device-platform-unavailable-both, device-reading-actions-failed,
   device-action-not-booted, device-action-timeout, device-action-too-large, device-setup-tools-ios-missing, device-rotate-landscape.
2. Rotate: the start is read from the device (the bar shows the orientation the device answered); Rotate sends the next one of portrait, landscape left, upside down, landscape right.
3. The 38 frames that kept the earlier design (picker chip, Record, menu) are redrawn: device-picker, -booting, -narrow-window on the built list and view; the others keep their subject and take the
   built title bar, name and state bar and toolbar (device-float keeps its drawing: it is a floating window with no bar or toolbar).
Idempotent: does nothing once device-rotate-landscape exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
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


if 'id="device-rotate-landscape"' in out:
    print('already applied: nothing to do')
    sys.exit(0)
assert 'Couldn’t read the devices' not in out, 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


# ---------------------------------------------------------------- pieces (the built panel's helpers of kit/fix_engineer_devices.py)
def balanced_div(t, start):
    """End index (after the closing tag) of the <div that begins at `start`."""
    assert t.startswith('<div', start)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


# ---------------------------------------------------------------- pieces
FOLD = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M7.5 10.5l2 1.5-2 1.5M16.5 10.5l-2 1.5 2 1.5"/></svg>'
UNFOLD = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M9.5 10.5l-2 1.5 2 1.5M14.5 10.5l2 1.5-2 1.5"/></svg>'
HINGE = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 19h13M4 19 15 6M9.5 19a5.5 5.5 0 0 0-1.9-4.1"/></svg>'
assert FOLD in src and UNFOLD in src and HINGE in src


def icb(label, icon, on=False, off=False, ring=False, hint=None):
    st = []
    if off:
        st.append('opacity:.45')
    if ring:
        st.append('outline:2px solid var(--t1);outline-offset:1px')
    return '<span class="icb%s" role="button"%s%s aria-label="%s" title="%s"%s>%s</span>' % (
        ' on' if on else '', ' aria-disabled="true"' if off else '', ' aria-haspopup="dialog"' if label == 'Hinge angle' else '', label, hint or label,
        (' style="%s"' % ';'.join(st)) if st else '', icon if icon.startswith('<svg') else svg(icon))


def toolbar(platform, fold=None, hinge_on=False, busy=False, ring=None):
    """The built toolbar. fold: None (not foldable), 'open' (Fold), 'closed' (Unfold) or 'unknown' (both)."""
    b = []

    def add(label, icon, off=False, **k):
        b.append(icb(label, icon, off=busy or off, **k))
    if platform == 'android':
        add('Back', 'i-left'); add('Home', 'i-home'); add('Recents', 'i-layers'); add('Rotate', 'i-refresh')
    else:
        add('Rotate (Planned)', 'i-refresh', off=True); add('Home (Planned)', 'i-home', off=True)
    add('Screenshot', 'i-scan'); add('Power off', 'i-bolt')
    if fold:
        b.append('<span class="pb-rsep"></span>')
        if fold in ('open', 'unknown'):
            add('Fold', FOLD, ring=ring == 'Fold')
        if fold in ('closed', 'unknown'):
            add('Unfold', UNFOLD, ring=ring == 'Unfold')
        add('Hinge angle', HINGE, on=hinge_on)
    return ''.join(b)


def rail(platform, fold=None, hinge_on=False, busy=False, horizontal=False, ring=None):
    style = ' style="flex-direction:row;flex-wrap:wrap;justify-content:center"' if horizontal else ''
    return '<div class="pb-rail"%s role="toolbar" aria-label="Device controls" aria-orientation="%s">%s</div>' % (
        style, 'horizontal' if horizontal else 'vertical', toolbar(platform, fold, hinge_on, busy, ring))


def tool_line(platform, fold=None, hinge_on=False, busy=False, ring=None):
    """The toolbar as a row (the app's layout), the separator drawn as a thin rule."""
    return toolbar(platform, fold, hinge_on, busy, ring).replace('<span class="pb-rsep"></span>', '<span aria-hidden="true" style="width:1px;height:18px;margin:0 4px;background:var(--line2)"></span>')


PLANNED_NAMES = ['Live screen', 'Record', 'Type text', 'Device tools']
PLANNED_ROW = '<div style="display:flex;flex-wrap:wrap;gap:6px">%s</div>' % ''.join('<span class="st planned" style="height:20px">%s · Planned</span>' % n for n in PLANNED_NAMES)
PLANNED_PILL = '<span class="st planned" style="margin-left:8px;vertical-align:middle;height:20px"><i class="sd"></i>Planned</span>'
NOTE = 'margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;line-height:1.4'
ALERT = ('<div role="alert" style="display:flex;align-items:flex-start;gap:8px;padding:10px 12px;border-radius:12px;background:var(--red-bg);font-size:12.5px;color:var(--t1)">'
         '<svg class="ic sm" aria-hidden="true" style="color:var(--red);flex:none;margin-top:1px"><use href="#i-alert"/></svg><span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span>%s</div>')
TRY = '<span class="ghost" role="button" style="flex:none">Try again</span>'
assert 'i-alert' in src


def head():
    return ('<div class="phd2"><b>Devices</b>%s<span class="pha"><span class="icb" role="button" aria-label="Refresh devices" title="Refresh devices">%s</span></span></div>' % (PLANNED_PILL, svg('i-refresh')))


def phone(w, h, android, label, radius=20):
    ind = '<span class="pb-punch"></span>' if android else '<span class="pb-ind"></span>'
    return ('<div class="pb-phone%s" style="width:%dpx;height:%dpx;border-radius:%dpx;flex:none" role="img" aria-label="%s"><div class="pb-app"><div class="pb-sb"><span>9:41</span>%s</div>'
            '<div class="pb-ttl">Sign in</div><span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span><span class="pb-lnk">Forgot your password?</span></div><span class="pb-home"></span></div>'
            % (' and' if android else '', w, h, radius, label, ind))


def row(name, meta, state, foldable=False, on=False):
    return ('<div class="dev-row" role="button" tabindex="0" aria-pressed="%s" style="display:flex;align-items:center;gap:8px;min-height:36px;padding:4px 6px;border-top:1px solid var(--line);%s">%s'
            '<span style="flex:1;min-width:0;overflow-wrap:anywhere;font-weight:500;color:var(--t1)">%s</span><span class="t3" style="white-space:nowrap;font-size:12px">%s</span>%s'
            '<span style="white-space:nowrap;font-size:12px;color:%s">%s</span></div>') % (
        'true' if on else 'false', 'background:var(--sel);' if on else '', svg('i-phone'), name, meta,
        '<span class="st" style="height:18px;padding:0 7px;font-size:10.5px">Foldable</span>' if foldable else '', 'var(--t1)' if state == 'Running' else 'var(--t2)', state)


def devlist(rows):
    return '<div role="list" aria-label="Devices">%s</div>' % ''.join(rows)


def platform_note(name, text):
    return '<p role="status" style="%s"><b style="color:var(--t1)">%s</b> <span>%s</span></p>' % (NOTE, name, text)


NO_SHOT = '<p style="%s">No screenshot yet. The live screen is Planned.</p>' % NOTE
BOX = '<div style="display:flex;align-items:center;justify-content:center;min-height:80px;padding:8px;border:1px solid var(--line);border-radius:8px">%s</div>'
VIEW = '<div style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:10px;min-width:0">%s</div>'


def bar_line(name, state, readout=None):
    return '<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px"><b style="color:var(--t1)">%s</b><span class="t3" style="font-size:12px">%s</span>%s</div>' % (
        name, state, ('<span aria-label="Posture" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % readout) if readout else '')


def view(name, state, stage, tools=None, readout=None, extra=''):
    rl = ('<div role="toolbar" aria-label="Device controls" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">%s</div>' % tools) if tools else ''
    return VIEW % (bar_line(name, state, readout) + BOX % stage + rl + extra + PLANNED_ROW)


def body(*parts):
    return '<div class="pbody x2-pbody"><div style="display:flex;flex-direction:column;gap:10px;padding:12px;min-width:0;height:100%%;box-sizing:border-box;overflow:auto">%s</div></div>' % ''.join(parts)


# ---------------------------------------------------------------- the frame chrome of the built frames (the thread is only the person's message there)
def chrome_of(sid):
    t = sec(src, sid).group(0)
    c = t[t.index('</h2><p>'):t.index('<div class="phd2">')]
    c = c[c.index('<div class="stage">'):]
    assert '<div class="steps">' not in c and c.count('aria-label="Devices" title="Devices"') == 1, sid
    return c


CH_WIDE, CH_NARROW = chrome_of('device-fold-unfolded'), chrome_of('device-fold-narrow')
END_AFTER = '</aside></main></div></div></div></section>'
PTAB = re.compile(r'(<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label=")[^"]*(" title=")[^"]*(")')


def retab(t):
    return PTAB.sub(r'\1Devices\2Devices\3', t, count=1)


def new_frame(sid, title, p, narrow, *parts):
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s%s%s%s' % (sid, title, p, CH_NARROW if narrow else CH_WIDE, head(), body(*parts), END_AFTER)


def bar_line(name, state, readout=None, label='Posture'):  # same as the helper, the readout's label is a parameter (Posture or Orientation)
    return '<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px"><b style="color:var(--t1)">%s</b><span class="t3" style="font-size:12px">%s</span>%s</div>' % (
        name, state, ('<span aria-label="%s" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % (label, readout)) if readout else '')


def view(name, state, stage, tools=None, readout=None, extra='', label='Posture'):
    rl = ('<div role="toolbar" aria-label="Device controls" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">%s</div>' % tools) if tools else ''
    return VIEW % (bar_line(name, state, readout, label) + BOX % stage + rl + extra + PLANNED_ROW)


# ---------------------------------------------------------------- the sentences (Eng 4, final)
MSG = {
    'invalid_action': 'That action is not valid.',
    'device_not_found': 'That device is no longer there.',
    'tool_missing_android': 'Android tools were not found. Install Android platform-tools and the emulator.',
    'tool_missing_ios': 'Xcode was not found. Install Xcode, then try again.',
    'device_not_booted': 'Start the device first.',
    'device_busy': 'Another action is running on this device.',
    'not_foldable': 'This device does not fold.',
    'action_unsupported': 'This device cannot do that.',
    'tool_failed': 'The device tool could not do that. Try again.',
    'tool_timeout': 'The device did not answer in time.',
    'tool_output_too_large': 'The device sent more than Orbyn can read.',
    'list_failed': 'Couldn’t read the devices. Try again.',
}
S_WEB = 'Planned (H20): the web panel is built hidden against a mock and Engineering 4’s service is not built. '

changed = set()
NEW = ['device-platform-unavailable-ios', 'device-platform-unavailable-both', 'device-reading-actions-failed', 'device-action-not-booted', 'device-action-timeout', 'device-action-too-large',
       'device-setup-tools-ios-missing', 'device-rotate-landscape']
new_html = {}


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    assert sid not in changed, sid
    changed.add(sid)


def get_p(t):
    return re.search(r'<section id="[^"]*"><h2>.*?</h2><p>(.*?)</p>', t, re.S).group(1)


def set_p(t, text):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + text + t[m.end(2):]


def prose(t, old, new):
    return set_p(t, once(get_p(t), old, new))


def append(t, add):
    return set_p(t, get_p(t) + add)


def drop_thread(t):
    i = t.find('<div class="steps">')
    if i >= 0:
        j = balanced_div(t, i)
        if t.startswith('<div class="say">', j):
            j = balanced_div(t, j)
        t = t[:i] + t[j:]
    return t


def swap_body(t, inner):
    i = t.index('<div class="phd2">')
    j = t.index('</aside>', i)
    rest = t[j:]
    if '<div class="menu"' in rest:
        k = rest.index('<div class="menu"')
        rest = rest[:k] + rest[balanced_div(rest, k):]
    return drop_thread(retab(t[:i] + head() + inner + rest))


def swap(t, marker, new):
    i = t.index(marker)
    return t[:i] + new + t[balanced_div(t, i):]


# ================================================================ 1. copy
# ---- device-action-failed: the service's sentence, every code mapped
def action_failed(t):
    t = once(t, 'Couldn’t take a screenshot of Pixel 8. Another action is already running on this device.', 'Couldn’t take a screenshot of Pixel 8. ' + MSG['device_busy'])
    return set_p(t, S_WEB + 'When a write fails the toolbar comes back, nothing changes on the device, and a red line says “Couldn’t take a screenshot of Pixel 8.” followed by the service’s sentence and Try again. '
                 'Drawn: 409 device_busy, “%s” (one action per device at a time). The sentences are the service’s final copy, never raw tool output, and the same red line shows the other codes: '
                 '400 invalid_action “%s”; 409 device_not_booted “%s” (device-action-not-booted); 422 not_foldable “%s”; 422 action_unsupported “%s” (for example a hinge preset the emulator rejects); '
                 '502 tool_failed “%s” (device-fold-error); 504 tool_timeout “%s” (device-action-timeout); 413 tool_output_too_large “%s” (device-action-too-large). '
                 '404 device_not_found removes the device instead (device-gone). A client without a Person session is refused with 403 person_required and the web shows that message the same way.'
                 % (MSG['device_busy'], MSG['invalid_action'], MSG['device_not_booted'], MSG['not_foldable'], MSG['action_unsupported'], MSG['tool_failed'], MSG['tool_timeout'], MSG['tool_output_too_large']))


edit('device-action-failed', action_failed)

edit('device-fold-error', lambda t: set_p(once(t, 'Couldn’t fold Pixel Fold. The device could not do that right now.', 'Couldn’t fold Pixel Fold. ' + MSG['tool_failed']),
                                           get_p(t).replace(' The message is the service’s fixed copy, never raw adb output (the earlier frame quoted adb).', ' The sentence is the service’s final copy, never raw tool output: 502 tool_failed, “%s”. '
                                                            'The other codes read the same way (device-action-failed).' % MSG['tool_failed'])
                                           .replace(' The message drawn in the red line is a placeholder: Eng 4 sends the final text with the service PR.', '')
                                           .replace('followed by the service’s message and Try again', 'followed by the service’s sentence and Try again')))
assert 'placeholder' not in get_p(sec(out, 'device-fold-error').group(0))

NOTE_TOOL = ' The sentence is the service’s final copy, never raw tool output, and the web shows it as it comes.'


def plat_unavailable(t):
    t = once(t, 'The Android tools were not found on this computer.', MSG['tool_missing_android'])
    return set_p(t, S_WEB + 'A platform the service reports as unavailable (available false, code tool_missing: adb or the emulator is not installed) shows its name and the service’s sentence above the list; '
                 'the other platform keeps working. Android says “%s”.' % MSG['tool_missing_android'] + NOTE_TOOL +
                 ' Without Xcode the iOS note reads differently (device-platform-unavailable-ios), and with neither platform the list is empty (device-platform-unavailable-both). '
                 'Actions on the missing platform answer 409 tool_missing with the same sentence.')


edit('device-platform-unavailable', plat_unavailable)

# ---- device-reading-failed becomes the platform whose list failed; its old drawing (the failed read of one device's actions) is device-reading-actions-failed
OLD_READING_FAILED = sec(src, 'device-reading-failed').group(0)
actions_failed = OLD_READING_FAILED.replace('<section id="device-reading-failed"><h2>Device: the read of its actions failed', '<section id="device-reading-actions-failed"><h2>Device: the read of its actions failed', 1)
actions_failed = set_p(actions_failed, S_WEB + 'If the read of GET /api/devices/{id} fails, the panel says “Could not read what this device can do.” in red and draws no toolbar. '
                       'That sentence is the app’s own, not the service’s: the panel shows it for every failure of this read, whatever code the service answered (tool_failed, tool_timeout, device_not_found). '
                       'Refresh devices reads the list again. (The doc says a 404 device_not_found on a {id} route removes the device; the built panel does that only for a write, as in device-gone. Engineering to align.)')
assert 'device-reading-actions-failed' in actions_failed and 'placeholder' not in actions_failed
new_html['device-reading-actions-failed'] = actions_failed


def reading_failed(t):
    t = t.replace('<h2>Device: the read of its actions failed', '<h2>Device: a platform’s list could not be read', 1)
    cap = (S_WEB + 'When the service cannot read one platform’s list (the tool failed or timed out) it still answers GET /api/devices and marks that platform available false with code tool_failed and the sentence '
           '“%s”. The panel shows the platform’s name and the sentence above the list, as for a missing tool; the other platform’s devices stay listed. Refresh devices reads the list again. '
           'A failed read of one device’s actions is a different state (device-reading-actions-failed).' % MSG['list_failed'] + NOTE_TOOL)
    t = set_p(t, cap)
    return swap_body(t, body(platform_note('Android', MSG['list_failed']), devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running'), row('iPhone 17', 'iOS 26.0', 'Shut down')])))


edit('device-reading-failed', reading_failed)

new_html['device-platform-unavailable-ios'] = new_frame(
    'device-platform-unavailable-ios', 'Device: Xcode is not available',
    S_WEB + 'The iOS platform reports available false with code tool_missing (Xcode’s tools are not installed): the note names iOS and says “%s” The Android devices stay listed and usable. '
    'Actions on iOS would answer 409 tool_missing with the same sentence.' % MSG['tool_missing_ios'] + NOTE_TOOL,
    False, platform_note('iOS', MSG['tool_missing_ios']), devlist([row('Pixel 8', 'Android 15', 'Running'), row('Pixel Fold', 'Android 15', 'Shut down', True)]))

new_html['device-platform-unavailable-both'] = new_frame(
    'device-platform-unavailable-both', 'Device: no platform is available',
    S_WEB + 'Neither Android nor iOS tools are installed: both platforms report tool_missing, each note shows its own sentence, and under them the panel says “No devices are listed.” '
    'This is not a hidden feature: the service answered, so the Devices tab is there. Refresh devices reads again once a tool is installed.' + NOTE_TOOL,
    False, platform_note('Android', MSG['tool_missing_android']), platform_note('iOS', MSG['tool_missing_ios']), '<p style="%s">No devices are listed.</p>' % NOTE)


def variant(sid, title, old_msg_verb, verb, msg, cap):
    t = sec(src, 'device-action-failed').group(0)
    t = once(t, '<section id="device-action-failed"><h2>Device: an action failed', '<section id="%s"><h2>%s' % (sid, title))
    t = once(t, 'Couldn’t take a screenshot of Pixel 8. Another action is already running on this device.', 'Couldn’t %s Pixel 8. %s' % (verb, msg))
    return set_p(t, cap)


new_html['device-action-not-booted'] = variant(
    'device-action-not-booted', 'Device: it was shut down meanwhile', None, 'take a screenshot of', MSG['device_not_booted'],
    S_WEB + 'The list still says Running, but the device was shut down somewhere else after the list was read, so the write answers 409 device_not_booted, “%s”. The toolbar stays, nothing changes, '
    'and Try again would fail the same way: Refresh devices reads the list again, the row then says Shut down and the controls go (device-shutdown).' % MSG['device_not_booted'] + NOTE_TOOL)
new_html['device-action-timeout'] = variant(
    'device-action-timeout', 'Device: it did not answer', None, 'rotate', MSG['tool_timeout'],
    S_WEB + 'The tool did not finish in time (12 s for an action, 15 s for a screenshot), so the service killed it and answers 504 tool_timeout, “%s”. Nothing is retried by itself; Try again sends the same write once more.' % MSG['tool_timeout'] + NOTE_TOOL)
new_html['device-action-too-large'] = variant(
    'device-action-too-large', 'Device: too much output', None, 'take a screenshot of', MSG['tool_output_too_large'],
    S_WEB + 'The tool sent more than the service allows (1 MiB of tool output, 16 MiB for a screenshot), so the service stops it and answers 413 tool_output_too_large, “%s”. '
    'No screenshot is drawn; the stage keeps its last one or the “No screenshot yet” line.' % MSG['tool_output_too_large'] + NOTE_TOOL)

# ---- device-gone: the code and what the app says
edit('device-gone', lambda t: append(t, ' The service’s code is device_not_found and its sentence is “%s”; the built panel does not show that sentence but its own line above (code decides). '
                                        'Engineering may switch to the service’s.' % MSG['device_not_found']))

# ================================================================ 2. the list: states
edit('device-panel-list', lambda t: prose(t, 'and its state (Running, Starting or Shut down; any other word shows as Unknown).',
                                          'and its state (Running or Shut down: the service answers only booted and shutdown; any other word shows as Unknown, and Starting is Planned, device-booting).'))
edit('device-shutdown', lambda t: prose(t, 'The same note shows for a device that is Starting; only a booted device gets a toolbar.',
                                        'The same note shows for any state that is not booted; only a booted device gets a toolbar.'))

# ================================================================ 3. Rotate and the orientation
ANDROID_ROW = lambda on: devlist([row('Pixel 8', 'Android 15', 'Running', on=on), row('iPhone 17 Pro', 'iOS 26.0', 'Running')])


def input_android(t):
    t = prose(t, 'Rotate steps through portrait, landscape left, upside down and landscape right, in that order, from portrait: the contract reports no orientation yet, so the first press assumes the device is in portrait '
                 '(the service’s answer will later carry the current orientation).',
              'The device answer carries its current orientation (portrait, landscape_left, portrait_upside_down or landscape_right) when it is booted and readable, and the bar shows it, here Portrait; '
              'with no readable orientation the bar shows none. Rotate steps through portrait, landscape left, upside down and landscape right, in that order, and sends the one after the orientation '
              'the device reports; the first press does not assume portrait. The bar then shows what the device answered (device-rotate-landscape). The built panel does not read the orientation yet (Planned; Engineering to align).')
    return swap_body(t, body(ANDROID_ROW(True), view('Pixel 8', 'Running', NO_SHOT, tool_line('android'), 'Portrait', label='Orientation')))


edit('device-input-android', input_android)

new_html['device-rotate-landscape'] = new_frame(
    'device-rotate-landscape', 'Device: rotated',
    S_WEB + 'After Rotate the service reads the state back and the bar shows the orientation the device answered, here Landscape left (landscape_left). The sketch of the last screenshot is turned to match. '
    'The next press sends portrait_upside_down, then landscape_right, then portrait. If the orientation cannot be read the bar shows none and the next press starts from portrait.',
    False, ANDROID_ROW(True), view('Pixel 8', 'Running', phone(372, 262, True, 'Device screen, landscape left'), tool_line('android'), 'Landscape left', label='Orientation'))

# ================================================================ 4. the 38 frames that kept the earlier design
LOOK = ' Drawn in the look of the built Devices panel: a name and state bar and the built toolbar beside the device; the picker chip, Record and the ⋯ menu of the earlier design are gone. This frame stays Planned.'
LOOK_TOOLS = (' Drawn in the look of the built Devices panel: a name and state bar and the built toolbar beside the device. Device tools is not in the built toolbar (a Planned pill there); '
              'it is drawn on here only because the drawer opens from it. This frame stays Planned.')
LOOK_TABS = (' The bar and the toolbar follow the built Devices panel; the tab row and the tab menu stay as the Planned per-device tabs (the built panel is one Devices tab). This frame stays Planned.')
LOOK_WIZ = ' The panel title and the refresh button follow the built Devices panel; the steps drawn here stay Planned.'
ON_BTN = re.compile(r'<span class="icb on" role="button" aria-label="([^"]*)" title="[^"]*">(<svg.*?</svg>)</span>', re.S)
STATE = re.compile(r'<span class="st[^"]*"><i class="[^"]*"[^>]*></i>([^<]*)</span>')


def new_bar(name, state):
    return '<div class="pb-bar"><b style="min-width:0;overflow-wrap:anywhere">%s</b><span class="t3">%s</span><span class="pb-sp"></span></div>' % (name, state)


def restyle(t, header=True, stage=True, keep_pills=True):
    """The built title bar; the name and state bar; the toolbar in place of the earlier rail; the Planned pills under the device when nothing else sits under it."""
    if header:
        m = re.search(r'<div class="phd2">.*?</div>', t, re.S)
        t = t[:m.start()] + head() + t[m.end():]
        t = retab(t)
    if not stage:
        return t
    i = t.index('<div class="pb-bar">')
    bar = t[i:balanced_div(t, i)]
    name = re.search(r'<b[^>]*>([^<]*)</b>', bar).group(1)
    state = STATE.search(bar).group(1)
    t = swap(t, '<div class="pb-bar">', new_bar(name, state))
    k = t.index('<div class="pb-rail')
    old = t[k:balanced_div(t, k)]
    android = name.startswith('Pixel')
    new = rail('android' if android else 'ios')
    if 'pb-rail lock' in old:
        new = new.replace('class="pb-rail"', 'class="pb-rail lock"', 1)
    on = ON_BTN.search(old)
    if on and on.group(1) not in ('Device tools', 'Type text'):
        on = None
    if on:
        new = new[:-len('</div>')] + '<span class="pb-rsep"></span>' + icb(on.group(1) + ' (Planned)', on.group(2), on=True) + '</div>'
    t = t[:k] + new + t[k + len(old):]
    if keep_pills and 'class="pb-foot"' not in t and 'class="pb-drawer"' not in t:
        t = once(t, '<div class="pb-stage">', '<div class="pb-stage" style="flex:none">')
        s = t.index('<div class="pb-stage"')
        e = balanced_div(t, s)
        t = t[:e] + '<div style="display:flex;flex-direction:column;gap:8px;padding:8px 10px 10px">%s</div>' % PLANNED_ROW + t[e:]
    return t


WIZ = ['device-setup-hub', 'device-setup-platform-windows', 'device-setup-tools-ios', 'device-setup-installing', 'device-setup-failed', 'device-setup-access', 'device-setup-done',
       'device-tool-versions', 'device-tool-versions-checking', 'device-tool-versions-offline', 'device-tool-versions-steps', 'device-tools-platforms']
for sid in WIZ:
    edit(sid, lambda t: append(restyle(t, stage=False).replace('when the Device tab opens', 'when the Devices tab opens'), LOOK_WIZ))


def setup_android(t):
    t = restyle(t, stage=False)
    t = once(t, '<div class="pb-h"><h4>Tools for the Android Emulator</h4></div>', '<div class="pb-h"><h4>Tools for the Android Emulator</h4><p>%s</p></div>' % MSG['tool_missing_android'])
    t = prose(t, 'Planned (H21): no setup hub', 'The sentence above the rows is the one the service sends for the Android platform (code tool_missing); the rows and Show steps are the Planned wizard. Planned (H21): no setup hub')
    return append(t, LOOK_WIZ)


edit('device-setup-tools-android', setup_android)

# a Mac without Xcode: the same step, the iOS sentence (the wizard is Planned)
ios = sec(out, 'device-setup-tools-ios').group(0)
ios_missing = once(ios, '<section id="device-setup-tools-ios"><h2>Device: setup, tools for iOS (step 2 of 3)', '<section id="device-setup-tools-ios-missing"><h2>Device: setup, Xcode not found (step 2 of 3)')
ios_missing = once(ios_missing, '<p>Orbyn checks what is installed. Required tools must be ready before a device can start.</p>', '<p>%s</p>' % MSG['tool_missing_ios'])
ios_missing = once(ios_missing, '<small>Version 16.2 · found at /Library/Developer</small></div><div class="pb-rr"><span class="st ok"><i class="sd"></i>Ready</span></div>',
                   '<small>Not found on this computer</small></div><div class="pb-rr"><span class="st "><i class="sd"></i>Missing</span><span class="ghost">Show steps</span></div>')
ios_missing = once(ios_missing, '<small>iOS 18.2 · 7.9 GB</small></div><div class="pb-rr"><span class="st ok"><i class="sd"></i>Ready</span></div>',
                   '<small>Needs Xcode first</small></div><div class="pb-rr"><span class="st "><i class="sd"></i>Missing</span></div>')
ios_missing = once(ios_missing, '2 of 3 ready · agent-device is optional', '0 of 3 ready · agent-device is optional')
ios_missing = once(ios_missing, '<span class="btn">Continue</span>', '<span class="ghost">Check again</span>')
ios_missing = set_p(ios_missing, 'When Xcode is missing the iOS step says what the service says for the iOS platform (code tool_missing): “%s” Orbyn installs no toolchain, so the row offers Show steps and Check again, as for Android '
                    '(device-setup-tools-android). Planned (H21): no setup hub is built in the app or the service; what is built is the note above the list (device-platform-unavailable-ios).'
                    % MSG['tool_missing_ios'] + LOOK_WIZ)
new_html['device-setup-tools-ios-missing'] = ios_missing

# ---- picker, booting, narrow-window: rebuilt on the built list and view
edit('device-picker', lambda t: swap_body(set_p(t, S_WEB + 'There is no picker menu in the built panel: the list is the picker. Every device the service lists is one row (name, platform and version, a Foldable tag, Running or Shut down), '
                                                'all in one list and not grouped by platform, and choosing a row shows its bar, stage and toolbar. There is no Create a device and no Setup and tools row (the contract has neither). '
                                                'One device is shown at a time; separate tabs for several devices are Planned (device-tabs). A shut down device gets no controls and no Start (device-shutdown).'),
                                          body(devlist([row('iPhone 16', 'iOS 18.2', 'Running', on=True), row('iPhone 16 Pro Max', 'iOS 18.2', 'Shut down'), row('iPad Pro 13-inch', 'iOS 18.2', 'Shut down'),
                                                        row('Pixel 8', 'Android 15', 'Shut down'), row('Pixel Fold', 'Android 15', 'Shut down', True)]),
                                               view('iPhone 16', 'Running', NO_SHOT, tool_line('ios')))))

SPIN = '<div style="display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12px"><i class="spin" aria-label="Starting"></i><span>Starting…</span></div>'
edit('device-booting', lambda t: swap_body(set_p(t, 'Planned: the service answers only booted and shutdown, so a device is never Starting today, and the web shows any other word as Unknown (it already has the label Starting for booting, '
                                                  'but the service never sends it). This frame draws the target if the service adds the state: the row and the bar say Starting, the stage shows a spinner with “Starting…” and there are no controls. '
                                                  'The built panel would give a device that is not booted the note “Start this device in its own tools to use the controls.”, which reads wrong while it starts (Engineering to confirm). '
                                                  'The earlier “last start took 18 seconds” line is gone: nothing measures a start.'),
                                           body(devlist([row('iPhone 16', 'iOS 18.2', 'Starting', on=True), row('Pixel 8', 'Android 15', 'Running')]),
                                                VIEW % (bar_line('iPhone 16', 'Starting') + BOX % SPIN + PLANNED_ROW))))

edit('device-narrow-window', lambda t: swap_body(set_p(t, get_p(t) + ' The panel is drawn as the built one: the list, then the chosen device’s bar, stage and a toolbar that wraps.'),
                                                 body(devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running', on=True), row('Pixel 8', 'Android 15', 'Running')]), view('iPhone 17 Pro', 'Running', NO_SHOT, tool_line('ios')))))

# ---- the frames that keep their subject: the built bar and toolbar
CAP = {
    'device-frozen': ('Planned: not in the service contract. If a device stops answering for 10 seconds the screen is replaced by a message that says so, with one action: Restart device. Input is disabled and the agent is told. '
                      'The contract has no restart action and no frozen state, and the web would show a word it does not know as Unknown, so nothing here can happen yet (device-shutdown shows what a device that is not running gets today).'),
    'device-crashed': ('Planned: not in the service contract. If the simulator process exits, the overlay says what happened (exit code and how long ago) with Start it again; red is used on the overlay because it failed, '
                       'and a device the person shut down gets no red. The contract has no start action and no crashed state, and the web would show a word it does not know as Unknown, so nothing here can happen yet (device-shutdown).'),
}
for sid in ['device-frozen', 'device-crashed']:
    edit(sid, lambda t, sid=sid: append(set_p(restyle(drop_thread(t)), CAP[sid]), LOOK))
edit('device-input-text', lambda t: append(restyle(drop_thread(t)), LOOK + ' The Type text button is drawn on only because the field opens from it; the built panel has a Planned pill for it.'))
for sid in ['device-agent-driving', 'device-agent-tools', 'device-agent-paused', 'device-agent-permission', 'device-agent-permission-lead', 'device-agent-permission-granted', 'device-agent-permission-revoked', 'device-agent-off']:
    edit(sid, lambda t, sid=sid: append((lambda x: x.replace('Start it from the Device tab.', 'Start it in its own tools.') if sid == 'device-agent-tools' else x)(restyle(t)), LOOK))
for sid in ['device-tabs', 'device-tab-rename', 'device-float-docked-hint']:
    edit(sid, lambda t, sid=sid: append((lambda x: x.replace('from the picker', 'from the list of devices') if sid == 'device-tabs' else x)(restyle(t, header=False)), LOOK_TABS))
for sid in ['device-tools-appearance', 'device-tools-text', 'device-tools-accessibility', 'device-tools-location', 'device-tools-permissions', 'device-tools-push', 'device-tools-push-android']:
    edit(sid, lambda t: append(restyle(t), LOOK_TOOLS))

# ================================================================ 5. place the new frames and the table of contents
PLACE = [('device-platform-unavailable', ['device-platform-unavailable-ios', 'device-platform-unavailable-both']), ('device-reading-failed', ['device-reading-actions-failed']),
         ('device-action-failed', ['device-action-not-booted', 'device-action-timeout', 'device-action-too-large']), ('device-input-android', ['device-rotate-landscape']),
         ('device-setup-tools-ios', ['device-setup-tools-ios-missing'])]
assert sorted(s for _, l in PLACE for s in l) == sorted(NEW) and set(new_html) == set(NEW)
for after, sids in PLACE:
    m = sec(out, after)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]
TOC = {'device-platform-unavailable-ios': 'Device: Xcode is not available', 'device-platform-unavailable-both': 'Device: no platform is available', 'device-reading-actions-failed': 'Device: the read of its actions failed',
       'device-action-not-booted': 'Device: it was shut down meanwhile', 'device-action-timeout': 'Device: it did not answer', 'device-action-too-large': 'Device: too much output',
       'device-setup-tools-ios-missing': 'Device: setup, Xcode not found (step 2 of 3)', 'device-rotate-landscape': 'Device: rotated'}
for after, sids in PLACE:
    m = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert m and len(re.findall(r'<a href="#%s">' % after, out)) == 1, after
    out = out[:m.end()] + ''.join('<a href="#%s">%s</a>' % (s, TOC[s]) for s in sids) + out[m.end():]
out = once(out, '<a href="#device-reading-failed">Device: the read of its actions failed</a>', '<a href="#device-reading-failed">Device: a platform’s list could not be read</a>')
n_before = len(re.findall(r'<section id=', src))
m = re.search(r'Sample data, not a real workspace\. (\d+) screens', out)
assert int(m.group(1)) == n_before, (m.group(1), n_before)
out = out[:m.start(1)] + str(n_before + len(NEW)) + out[m.end(1):]

# ================================================================ check and write
EXPECT_CHANGED = set(WIZ) | {'device-setup-tools-android', 'device-action-failed', 'device-fold-error', 'device-platform-unavailable', 'device-reading-failed', 'device-gone', 'device-panel-list', 'device-shutdown', 'device-input-android',
                             'device-picker', 'device-booting', 'device-narrow-window', 'device-frozen', 'device-crashed', 'device-input-text', 'device-tabs', 'device-tab-rename', 'device-float-docked-hint',
                             'device-agent-driving', 'device-agent-tools', 'device-agent-paused', 'device-agent-permission', 'device-agent-permission-lead', 'device-agent-permission-granted',
                             'device-agent-permission-revoked', 'device-agent-off', 'device-tools-appearance', 'device-tools-text', 'device-tools-accessibility', 'device-tools-location',
                             'device-tools-permissions', 'device-tools-push', 'device-tools-push-android'}
assert changed == EXPECT_CHANGED, sorted(changed ^ EXPECT_CHANGED)


def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
assert [i for i in ids(out) if i not in NEW] == ids(src)
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
for sid in sorted(changed | set(NEW)):
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert 'sbb-label">Planned</span>' in s, sid
    assert 'placeholder' not in s.lower(), sid
for bad in ('already running on this device', 'could not do that right now', 'were not found on this computer.', 'Starting or Shut down', 'assumed portrait', 'from an assumed'):
    assert not [i for i in ids(out) if i.startswith('device') and bad in sec(out, i).group(0)], bad
# a launcher frame and every other section: untouched (checked above); the TOC differs only by the links added and the one retitled
assert sec(out, 'device-float').group(0) == sec(src, 'device-float').group(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place, %d added' % (OUT, len(changed), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place, %d added' % (len(changed), len(NEW)))
