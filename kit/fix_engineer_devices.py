#!/usr/bin/env python3
"""Engineer page: the Device frames follow docs/devices.md and the built panel (Code decides, frames decide look).

Read against the app (read only): docs/devices.md, docs/parity.md rows H20 to H32, web/src/features/devices/{DevicesPanel.tsx,contract.ts,model.ts,devices.css},
web/src/features/panels/strip/tabs.ts.

What the code and the doc say:
- The panel is one "Devices" tab, hidden until GET /api/devices answers. It draws a list (name, platform and version, a Foldable tag, the state Running, Starting, Shut down or
  Unknown), a Refresh devices button, a note per unavailable platform, and, for the selected device, a bar (name, state, the posture the service answered), a stage that holds the
  last screenshot or "No screenshot yet. The live screen is Planned.", a toolbar, the hinge popover, a working line, a failure line with Try again, and four Planned pills
  (Live screen, Record, Type text, Device tools). There is no Start (the contract has no boot action), no Create, no Record, no per-device tabs, no float, no setup hub,
  no tool versions, no tools drawer and no agent access: all of those are Planned and have no service.
- Toolbar: Android booted is Back, Home, Recents, Rotate, Screenshot, Power off (each only when the device's actions list it). iOS booted is Screenshot and Power off, with Rotate and Home
  disabled and marked Planned. Foldable and booted Android adds a separator, Fold or Unfold (both when the posture is not reported), and Hinge angle. iOS is never foldable.
- Hinge popover: a slider 1 to 179, Set angle, the presets Closed, Half open and Open (hinge_preset, never a number), and a note. Error text is the service's fixed copy, never raw tool output.
- The service is not built (Eng 4) and nothing ran against adb or simctl, so every frame is Planned. Nothing is Beta.

54 frames changed in place (the "+ menu" device-launcher frames are left alone) and 9 added after device-none and device-fold-none. Frames this script does not rebuild keep their body
and take the Planned label, a banner sentence that says what is and is not built, and the sentences that disagreed with the doc or code.
Idempotent: does nothing when device-panel-list exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW = ['device-panel-list', 'device-panel-list-narrow', 'device-platform-unavailable', 'device-reading-actions', 'device-reading-failed', 'device-panel-screenshot', 'device-action-failed',
       'device-gone', 'device-fold-unreported']
LEFT_ALONE = ['device-launcher', 'device-launcher-disabled']


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


if 'id="device-panel-list"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)

ALL = [m.group(1) for m in re.finditer(r'<section id="(device-[^"]*)">', src)]
assert len(ALL) == 56 and len(set(ALL)) == 56, len(ALL)
EXISTING = [i for i in ALL if i not in LEFT_ALONE]
assert len(EXISTING) == 54


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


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


# ---------------------------------------------------------------- the frame chrome (thread, side panel) shared by the new frames
WIDE = sec(src, 'device-fold-unfolded').group(0)
NARROW = sec(src, 'device-fold-narrow').group(0)
END_AFTER = '</aside></main></div></div></div></section>'
assert WIDE.endswith(END_AFTER) and NARROW.endswith(END_AFTER)
THREAD = re.compile(r'<div class="steps">(?:<div class="step">.*?</div>)+</div><div class="say">.*?</div>', re.S)
PTAB = re.compile(r'(<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label=")[^"]*(" title=")[^"]*(")')


def retab(t):
    return PTAB.sub(r'\1Devices\2Devices\3', t, count=1)


def chrome(t):
    c = t[t.index('</h2><p>'):t.index('<div class="phd2">')]
    c = c[c.index('<div class="stage">'):]
    assert len(THREAD.findall(c)) == 1 and len(PTAB.findall(c)) == 1
    return retab(THREAD.sub('', c))


CH_WIDE, CH_NARROW = chrome(WIDE), chrome(NARROW)


def new_frame(sid, title, p, narrow, *parts):
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s%s%s%s' % (sid, title, p, CH_NARROW if narrow else CH_WIDE, head(), body(*parts), END_AFTER)


# ---------------------------------------------------------------- text
S_WEB = 'Planned: the web panel is built hidden against a mock (H20, H23 to H25 are partial) and Engineering 4’s service is not built, so nothing here has run against a real device, adb or simctl. '
NO3D = ' Fold is H25 and the hinge is the 2D part of H24; the 3D model of H24 is not drawn (no 3D).'
TAILS = {
    'setup': ('Planned (H21): no setup hub is built in the app or the service. What is built is smaller: the panel reads GET /api/devices and, when a platform’s tools are missing, shows that platform’s message '
              'while the other platform keeps working (device-platform-unavailable). Orbyn installs no toolchain, and the service has no agent-device helper.'),
    'access': ('Planned (H27): the agent-device CLI is not integrated. Turning agent device access on is refused with a plain reason and the setting always resolves off, so the permission flow drawn here cannot happen yet (H42).'),
    'versions': 'Planned (H31): the service has no tool version check, so no row here can come from real data.',
    'tools': ('Planned (H26): the tools drawer has no service. The doc leaves it to its own later contract, and the panel draws Device tools only as a Planned pill. The Not verified labels stay until that contract exists.'),
    'tabs': 'Planned (H22): the built panel is one Devices tab with a list. It has no per-device tabs, no rename and no float.',
    'start': ('Planned: the contract has no start or restart action and no frozen or crashed state. A state other than shutdown, booting or booted shows as Unknown, and a device that is not running shows no controls '
              '(device-shutdown). The Starting label is built; everything else on this frame is not.'),
    'input': ('Planned (H22, H23): live view, touch, swipe and typing need the preview stream, which is not built. What is built is the toolbar: Back, Home and Recents, Rotate, Screenshot and Power off on Android, '
              'and Screenshot and Power off on iOS (device-input-android, device-running).'),
    'web': S_WEB.strip(),
}
GROUP = {'device-setup-hub': 'setup', 'device-setup-platform-windows': 'setup', 'device-setup-tools-ios': 'setup', 'device-setup-tools-android': 'setup', 'device-setup-installing': 'setup',
         'device-setup-failed': 'setup', 'device-setup-done': 'setup', 'device-setup-access': 'access', 'device-tool-versions': 'versions', 'device-tool-versions-checking': 'versions',
         'device-tool-versions-offline': 'versions', 'device-tool-versions-steps': 'versions', 'device-picker': 'start', 'device-booting': 'start', 'device-frozen': 'start', 'device-crashed': 'start',
         'device-input-text': 'input', 'device-agent-driving': 'access', 'device-agent-tools': 'access', 'device-agent-paused': 'access', 'device-tabs': 'tabs', 'device-tab-rename': 'tabs',
         'device-float': 'tabs', 'device-float-docked-hint': 'tabs', 'device-tools-appearance': 'tools', 'device-tools-text': 'tools', 'device-tools-accessibility': 'tools', 'device-tools-location': 'tools',
         'device-tools-permissions': 'tools', 'device-tools-push': 'tools', 'device-tools-push-android': 'tools', 'device-tools-platforms': 'tools', 'device-agent-permission': 'access',
         'device-agent-permission-lead': 'access', 'device-agent-permission-granted': 'access', 'device-agent-permission-revoked': 'access', 'device-agent-off': 'access', 'device-narrow-window': 'web'}
STALE = re.compile(r'The Device tab is Beta:[^.]*\.')
changed = set()


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    changed.add(sid)


def get_p(t):
    return re.search(r'<section id="[^"]*"><h2>.*?</h2><p>(.*?)</p>', t, re.S).group(1)


def set_p(t, text):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + text + t[m.end(2):]


def label_h2(t):
    m = re.search(r'<h2>(.*?)</h2>', t, re.S)
    h = m.group(1)
    if 'sbb-label">Beta</span>' in h:
        h = h.replace('sbb-label">Beta</span>', 'sbb-label">Planned</span>')
    else:
        assert 'sbb-label' not in h
        h += '<span class="sbb-label">Planned</span>'
    return t[:m.start(1)] + h + t[m.end(1):]


def head_pill(t):
    m = re.findall(r'<span class="st beta" style="margin-left:\dpx;vertical-align:middle"><i class="sd"></i>Beta</span>', t)
    assert len(m) == 1, len(m)
    return t.replace(m[0], PLANNED_PILL)


def thread_clean(t):
    return THREAD.sub('', t) if THREAD.search(t) else t


# ================================================================ 1. text-only frames: label, banner sentence, the sentences that disagreed
def text_only(sid):
    def fn(t):
        t = label_h2(head_pill(t))
        p = get_p(t)
        assert len(STALE.findall(p)) == 1, sid
        return set_p(t, STALE.sub(TAILS[GROUP[sid]], p))
    edit(sid, fn)


for sid in GROUP:
    text_only(sid)

edit('device-picker', lambda t: set_p(t, once(get_p(t), 'Choosing a shut down device starts it.', 'Choosing a shut down device would start it, but the contract has no start action, so this menu is not built.')))
edit('device-setup-tools-android', lambda t: set_p(t, once(get_p(t), 'The exact commands are examples that Engineering confirms against the Android tools. ', '')))
edit('device-booting', lambda t: set_p(t, once(get_p(t), 'the app measured it', 'the app would measure it; nothing measures it today')))
edit('device-narrow-window', lambda t: set_p(t, once(get_p(t), 'the Device tab is the whole side panel', 'the Devices tab is the whole side panel')))


# ================================================================ 2. frames rebuilt on the built panel (a list, a view and a toolbar under it)
def rebuild_body(sid, p, inner):
    def fn(t):
        t = set_p(label_h2(t), p)
        i = t.index('<div class="phd2">'); j = t.index('</aside>', i)
        rest = t[j:]
        if '<div class="menu"' in rest:  # a menu drawn over the old picker is not part of the built panel
            k = rest.index('<div class="menu"')
            rest = rest[:k] + rest[balanced_div(rest, k):]
        return thread_clean(retab(t[:i] + head() + inner + rest))
    edit(sid, fn)


P_LIST = ('Planned (H20): the web panel is built hidden against a mock and the service is not built. The Devices tab lists what GET /api/devices answered, one row for each device: its name, platform and version, a Foldable tag '
          'when the service proved it, and its state (Running, Starting or Shut down; any other word shows as Unknown). The list is rebuilt from the platform tools on each call, and Refresh devices reads it again. '
          'Nothing is selected until a row is chosen. The tab shows only when the service answers the route: on a 404 or any failure there is no Devices tab and no + entry, and no error.')

rebuild_body('device-fold-picker',
             'Planned (H20, H24): the web panel is built hidden against a mock and the service is not built. The list marks a device the service proved foldable with a Foldable tag (an AVD that declares a foldable profile, or a booted device '
             'whose posture the emulator reports; never the name). That tag is the only sign: Fold and Hinge angle exist only for a booted Android device that carries it and only when its actions list them. Choosing Pixel Fold shows its bar '
             'with the posture the service reported, here Open · 180°. A device whose foldable check fails or times out is listed as not foldable.' + NO3D,
             body(devlist([row('Pixel Fold', 'Android 15', 'Running', True, on=True), row('Pixel 8', 'Android 15', 'Running'), row('Pixel 9 Pro Fold', 'Android 15', 'Shut down', True), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')]),
                  view('Pixel Fold', 'Running', NO_SHOT, tool_line('android', 'open'), 'Open · 180°')))

rebuild_body('device-shutdown',
             'Planned (H20): the web panel is built hidden against a mock and the service is not built. A device whose state is shutdown is listed and can be chosen, but it gets no controls: the panel says “Start this device in its own tools '
             'to use the controls.” There is no Start in Orbyn: the contract has no boot action, only power_off (a Start button was drawn here before). The same note shows for a device that is Starting; only a booted device gets a toolbar.',
             body(devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Shut down', on=True), row('Pixel 8', 'Android 15', 'Running')]),
                  VIEW % (bar_line('iPhone 17 Pro', 'Shut down') + BOX % NO_SHOT + '<p style="%s">Start this device in its own tools to use the controls.</p>' % NOTE + PLANNED_ROW)))

rebuild_body('device-none',
             'Planned (H20): the web panel is built hidden against a mock and the service is not built. The tools are there but the service lists no AVD or simulator: the panel says “No devices are listed.” Orbyn cannot create a device (the contract has '
             'no create action), so there is no Create a device button; Refresh devices reads the list again. When a platform’s tools are missing the panel says that instead (device-platform-unavailable).',
             body('<p style="%s">No devices are listed.</p>' % NOTE))

rebuild_body('device-running',
             S_WEB + 'iOS, booted. The toolbar of an iOS simulator is Screenshot and Power off. Rotate and Home are drawn disabled and marked Planned (Eng 4’s ruling), and no simulator is foldable, so there is no Fold or Hinge angle. '
             'The stage shows the last screenshot, not a live screen: the live screen, Record, Type text and Device tools are Planned pills below the toolbar. Screenshot is a Person-class write; the PNG comes back from the service.',
             body(devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running', on=True), row('Pixel 8', 'Android 15', 'Running')]), view('iPhone 17 Pro', 'Running', NO_SHOT, tool_line('ios'))))

rebuild_body('device-input-android',
             S_WEB + 'Android, booted. The toolbar is Back, Home and Recents (button), Rotate, Screenshot and Power off, each drawn only when the device’s actions list it. Rotate steps through portrait, landscape left, upside down and landscape right '
             'from an assumed portrait start, because the contract reports no orientation. Power off shuts the device down at once: there is no confirmation and no Start afterwards. Touch, swipe and typing are Planned (H22, H23).',
             body(devlist([row('Pixel 8', 'Android 15', 'Running', on=True), row('iPhone 17 Pro', 'iOS 26.0', 'Running')]), view('Pixel 8', 'Running', NO_SHOT, tool_line('android'))))

rebuild_body('device-narrow-panel',
             S_WEB + 'At 320 px the panel is one column: the list, then the chosen device’s bar, stage and toolbar, which wraps instead of cutting a button off. This is an iOS simulator, so Rotate and Home are disabled and marked Planned.',
             body(devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running', on=True), row('Pixel 8', 'Android 15', 'Running')]), view('iPhone 17 Pro', 'Running', NO_SHOT, tool_line('ios'))))

BAR = lambda name, readout: ('<div class="pb-bar"><b style="min-width:0;overflow-wrap:anywhere">%s</b><span class="t3">Running</span><span class="pb-sp"></span>%s</div>' % (
    name, ('<span aria-label="Posture" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % readout) if readout else ''))


def swap(t, marker, new):
    i = t.index(marker)
    return t[:i] + new + t[balanced_div(t, i):]


def design_bar_rail(t, bar, railhtml, planned_tail, extra=''):
    """The design look (a device with a toolbar beside or under it): replace the bar and the toolbar, then the line under the device and the Planned pills."""
    t = swap(t, '<div class="pb-bar">', bar)
    # the toolbar and the Planned pills sit right under the device, not at the foot of the panel
    t = t.replace('<div class="pb-stage" style="', '<div class="pb-stage" style="flex:none;', 1) if '<div class="pb-stage" style="' in t else once(t, '<div class="pb-stage">', '<div class="pb-stage" style="flex:none">')
    t = swap(t, '<div class="pb-rail', railhtml)
    k = t.index('</div></div></aside>', t.index('<div class="phd2">'))
    mid, tail = t[:k], t[k:]
    if 'class="pb-foot"' in mid:
        mid = mid[:mid.index('<div class="pb-foot"')]
    if 'role="alert"' in mid:
        mid = mid[:mid.rindex('<div role="alert"')]
    return mid + '<div style="display:flex;flex-direction:column;gap:8px;padding:8px 10px 10px">%s%s</div>' % (extra, PLANNED_ROW) + tail


def touch(t):
    t = label_h2(head_pill(t))
    t = set_p(t, 'Planned (H22, H23): touch, swipe and scroll need the live preview stream, which is not built, so the ring on the screen is a sketch of what comes. What is built is the toolbar: on iOS Screenshot and Power off, with Rotate and Home disabled and '
                 'marked Planned; on Android Back, Home and Recents, Rotate, Screenshot and Power off (device-input-android). Power off shuts the device down at once, without a confirmation. Orbyn adds none of the Simulator’s own shortcuts.')
    t = retab(t)
    t = re.sub(r'<div class="phd2"><b>[^<]*</b>', '<div class="phd2"><b>Devices</b>', t, count=1)
    t = once(t, '<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span>' % svg('i-more'),
             '<span class="pha"><span class="icb" role="button" aria-label="Refresh devices" title="Refresh devices">%s</span></span>' % svg('i-refresh'))
    return thread_clean(design_bar_rail(t, BAR('iPhone 17 Pro', None), rail('ios'), None))


edit('device-input-touch', touch)


# ================================================================ 3. the fold frames (the design look: the device with a toolbar beside or under it)
def fold_frame(sid, p, fold='open', readout='Open · 180°', busy=False, horizontal=False, hinge_on=False, ring=None, foot=None, alert=None, name='Pixel Fold'):
    def fn(t):
        t = label_h2(head_pill(t))
        t = retab(set_p(t, p))
        t = re.sub(r'<div class="phd2"><b>[^<]*</b>', '<div class="phd2"><b>Devices</b>', t, count=1)
        t = once(t, '<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span>' % svg('i-more'),
                 '<span class="pha"><span class="icb" role="button" aria-label="Refresh devices" title="Refresh devices"%s>%s</span></span>' % (' style="opacity:.45" aria-disabled="true"' if busy else '', svg('i-refresh')))
        extra = ''
        if foot:
            extra += '<p role="status" style="%s">%s</p>' % (NOTE, foot)
        if alert:
            extra += ALERT % (alert, TRY)
        t = design_bar_rail(t, BAR(name, readout), rail('android', fold, hinge_on, busy, horizontal, ring), None, extra)
        t = t.replace('aria-label="Device screen, unfolded"', 'aria-label="Last screenshot, unfolded"')
        return thread_clean(t)
    edit(sid, fn)


S_FOLD = 'Planned: the web panel is built hidden against a mock and Engineering 4’s service is not built. '
fold_frame('device-fold-unfolded', S_FOLD + 'A foldable Android device, booted, with the posture the service answered in the bar, Open · 180°. Fold and Hinge angle follow a separator because the device is foldable and booted and its actions list fold, unfold and hinge. '
           'Fold is one write to the service (the app never runs adb itself). The picture is a sketch of the last screenshot: the live screen is Planned, as are Record, Type text and Device tools, drawn as pills under the toolbar.' + NO3D)
fold_frame('device-fold-working', S_FOLD + 'A write is running. Every control is disabled, and a ref blocks a second write, so nothing can be sent twice; the line “Working on Pixel Fold…” shows at once (there is no spinner on the button and no 400 ms delay). '
           'The bar keeps the posture it had until the service answers.' + NO3D, busy=True, foot='Working on Pixel Fold…')
fold_frame('device-fold-folded', S_FOLD + 'Posture Closed: Unfold takes the place of Fold (Fold shows only when the posture is not closed). Hinge angle stays: a preset or an angle is one write, and the bar shows the posture and angle the service answers, never one the app '
           'assumed. The narrow outer screen is a sketch; the panel is 420 px wide in the fold frames.' + NO3D, fold='closed', readout='Closed · 0°')
fold_frame('device-fold-unfolded-again', S_FOLD + 'Unfold was pressed on the folded device. The service reads the state back and the bar shows what it answered, Open · 180°, and Fold is back; keyboard focus stays on the button. Nothing else confirms it: the spoken line '
           'drawn here before is not in the app.' + NO3D, ring='Fold')
fold_frame('device-fold-none', S_FOLD + 'Pixel 8 is not foldable, so the toolbar is the Android toolbar of device-input-android and nothing else: no Fold, no Hinge angle, no dimmed placeholder. The same holds for every iOS simulator (never foldable in the UI) and for a device the service did not '
           'prove foldable. Its list row has no Foldable tag.' + NO3D, fold=None, readout=None, name='Pixel 8')
fold_frame('device-fold-error', S_FOLD + 'A write failed. The posture stays as it was, the controls come back, and a red line says “Couldn’t fold Pixel Fold.” followed by the service’s message and Try again. The message is the service’s fixed copy, never raw adb output (the earlier frame '
           'quoted adb). Nothing is retried by itself. A 404 device_not_found drops the device from the list instead (device-gone).' + NO3D,
           alert='Couldn’t fold Pixel Fold. The device could not do that right now.')
fold_frame('device-fold-narrow', S_FOLD + 'At 320 px the toolbar is a row under the device and wraps instead of cutting a button off; Fold and Hinge angle follow the separator, and the Planned pills wrap under it. The device is a sketch of the last screenshot and shrinks to fit.' + NO3D,
           horizontal=True)
fold_frame('device-fold-hinge', S_FOLD + 'The Hinge angle button opens a popover with a slider from 1° to 179°, Set angle (one write with the slider’s value) and three presets, Closed, Half open and Open, which send hinge_preset and never a raw number. The slider starts at the '
           'reported angle, or 90. Closed and Open are what Fold and Unfold do, so the controls never disagree. After a write the bar shows the posture and angle the service answered, whatever was asked, here Half open · 130°; the app never assumes half_opened at 130 '
           '(the preset values are to confirm against the emulator). The device is drawn in two halves split by the hinge as a sketch of the half-open posture.' + NO3D, hinge_on=True, readout='Half open · 130°')
fold_frame('device-fold-hinge-narrow', S_FOLD + 'At 320 px the popover (270 px wide) opens in the space above the device. It has the same slider, Set angle, the three presets and the one-line note as the wide frame; the toolbar is a row under the device.' + NO3D,
           horizontal=True, hinge_on=True, readout='Half open · 130°')


def hinge_menu(t):
    i = t.index('<div class="menu" role="dialog" aria-label="Hinge angle"')
    j = balanced_div(t, i)
    style = re.match(r'<div class="menu" role="dialog" aria-label="Hinge angle" style="([^"]*)"', t[i:j]).group(1)
    # below the toolbar and the Planned pills, so neither the device nor a pill is hidden
    style = style.replace('top:130px', 'top:500px').replace('top:410px', 'top:490px')
    assert 'top:500px' in style or 'top:490px' in style
    new = ('<div class="menu" role="dialog" aria-label="Hinge angle" style="%s"><div style="display:flex;align-items:baseline;gap:8px"><b style="font-weight:500;color:var(--t1)">Hinge angle</b>'
           '<span class="k" style="margin-left:auto;font-family:var(--mono);font-size:12px;color:var(--t1)">130°</span></div>'
           '<div role="slider" tabindex="0" aria-label="Angle in degrees" aria-valuemin="1" aria-valuemax="179" aria-valuenow="130" aria-valuetext="130 degrees" style="position:relative;height:20px;margin:2px 4px">'
           '<div style="position:absolute;left:0;right:0;top:8px;height:4px;border-radius:2px;background:var(--line2)"></div><div style="position:absolute;left:0;width:72.5%%;top:8px;height:4px;border-radius:2px;background:var(--t1)"></div>'
           '<div style="position:absolute;left:calc(72.5%% - 8px);top:2px;width:16px;height:16px;border-radius:50%%;background:var(--main);box-shadow:0 0 0 2px var(--t1)"></div></div>'
           '<div style="display:flex;justify-content:space-between;font-size:11px;color:var(--t2)"><span>1°</span><span>179°</span></div>'
           '<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="btn sm" role="button">Set angle</span><span class="ghost sm" role="button">Closed</span><span class="ghost sm" role="button">Half open</span><span class="ghost sm" role="button">Open</span></div>'
           '<div style="font-size:11.5px;color:var(--t2);line-height:1.4">Closed and Open are what Fold and Unfold do. The device answers with the posture it ends in.</div></div>') % style
    return t[:i] + new + t[j:]


for sid in ('device-fold-hinge', 'device-fold-hinge-narrow'):
    edit(sid, hinge_menu)

# ================================================================ 4. new frames
new_html = {}
LIST3 = [row('Pixel 8', 'Android 15', 'Running'), row('Pixel Fold', 'Android 15', 'Running', True), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')]
PAIR = [row('Pixel 8', 'Android 15', 'Running', on=True), row('iPhone 17 Pro', 'iOS 26.0', 'Running')]
Pix8 = lambda mid: VIEW % (bar_line('Pixel 8', 'Running') + BOX % NO_SHOT + mid + PLANNED_ROW)
new_html['device-panel-list'] = new_frame('device-panel-list', 'Device: the list', P_LIST, False, devlist(LIST3))
new_html['device-panel-list-narrow'] = new_frame('device-panel-list-narrow', 'Device: the list in a narrow panel',
    'Planned (H20): the web panel is built hidden against a mock. At 320 px a row keeps its name, platform and version, Foldable tag and state on one line; a long name wraps instead of being cut, and the state stays on its row.', True,
    devlist([row('Pixel 9 Pro Fold API 35 large screen test', 'Android 15', 'Running', True), row('Pixel 8', 'Android 15', 'Shut down'), row('iPhone 17 Pro', 'iOS 26.0', 'Running')]))
new_html['device-platform-unavailable'] = new_frame('device-platform-unavailable', 'Device: a platform is not available',
    'Planned (H20): the web panel is built hidden against a mock. A platform the service reports as unavailable (code tool_missing when adb or Xcode’s tools are not installed) shows its name and the service’s message above the list; the other platform keeps working. '
    'The message is the service’s fixed copy, never raw tool output, and the words drawn here are an example. An empty list with these notes shows “No devices are listed.” under them. Actions on the missing platform would answer 409 tool_missing.', False,
    platform_note('Android', 'The Android tools were not found on this computer.'), devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running'), row('iPhone 17', 'iOS 26.0', 'Shut down')]))
new_html['device-reading-actions'] = new_frame('device-reading-actions', 'Device: reading what a device can do',
    'Planned (H20): the web panel is built hidden against a mock. After a device is chosen the panel reads GET /api/devices/{id} for the actions it supports right now, and draws only those controls. While that read is open it says “Reading what this device can do…” and shows no toolbar.', False,
    devlist(PAIR), Pix8('<p style="%s">Reading what this device can do…</p>' % NOTE))
new_html['device-reading-failed'] = new_frame('device-reading-failed', 'Device: the read of its actions failed',
    'Planned (H20): the web panel is built hidden against a mock. If the read of GET /api/devices/{id} fails, the panel says “Could not read what this device can do.” in red and draws no toolbar. Refresh devices reads the list again.', False,
    devlist(PAIR), Pix8(ALERT % ('Could not read what this device can do.', '')))
new_html['device-panel-screenshot'] = new_frame('device-panel-screenshot', 'Device: a screenshot',
    'Planned (H20): the web panel is built hidden against a mock. Screenshot is a Person-class write; the PNG the service returns is shown in the stage, at most 360 px high, with the alternative text “Screenshot of Pixel 8”. It replaces the “No screenshot yet” line. '
    'Only a PNG within 16 MiB is shown: anything else says “The service sent something that is not a usable screenshot.” Nothing is saved to the thread or the composer yet.', False,
    devlist(PAIR), view('Pixel 8', 'Running', phone(150, 300, True, 'Screenshot of Pixel 8', 22), tool_line('android')))
new_html['device-action-failed'] = new_frame('device-action-failed', 'Device: an action failed',
    'Planned (H20): the web panel is built hidden against a mock. When a write fails the toolbar comes back, nothing changes on the device, and a red line says “Couldn’t take a screenshot of Pixel 8.” followed by the service’s fixed message and Try again. '
    'The message shown here is an example (409 device_busy: one action per device at a time); a client without a Person session is refused with 403 person_required and the web shows that message the same way.', False,
    devlist(PAIR), view('Pixel 8', 'Running', NO_SHOT, tool_line('android'), None, ALERT % ('Couldn’t take a screenshot of Pixel 8. Another action is already running on this device.', TRY)))
new_html['device-gone'] = new_frame('device-gone', 'Device: it is gone',
    'Planned (H20): the web panel is built hidden against a mock. When a request answers 404 device_not_found, the panel removes that device from its list, clears the selection, says “That device is gone. The list is up to date.” and reads the list again. '
    'No error is shown: the device simply is not there any more.', False,
    '<p role="status" style="%s">That device is gone. The list is up to date.</p>' % NOTE, devlist([row('Pixel 8', 'Android 15', 'Running'), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')]))

# the unreported-posture frame: the fold frames' chrome, built from the (already rebuilt) unfolded frame
unr = sec(out, 'device-fold-unfolded').group(0)
unr = once(unr, '<section id="device-fold-unfolded"><h2>Device: a foldable device, unfolded', '<section id="device-fold-unreported"><h2>Device: a foldable device whose posture is not reported')
unr = set_p(unr, S_FOLD + 'A booted foldable device whose posture the tool cannot read (fold: posture null, hinge_angle null). The bar says “Not reported”, and because the app cannot tell which applies it shows both Fold and Unfold, with Hinge angle after them. '
                         'It never assumes a posture or an angle: after a write it shows what the service answers.' + NO3D)
unr = swap(unr, '<div class="pb-bar">', BAR('Pixel Fold', 'Not reported'))
unr = swap(unr, '<div class="pb-rail', rail('android', 'unknown'))
new_html['device-fold-unreported'] = unr
assert set(new_html) == set(NEW)


# ================================================================ 5. place the new frames and the table of contents
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


place('device-none', NEW[:8])
place('device-fold-none', ['device-fold-unreported'])
TOC = {'device-panel-list': 'Device: the list', 'device-panel-list-narrow': 'Device: the list in a narrow panel', 'device-platform-unavailable': 'Device: a platform is not available',
       'device-reading-actions': 'Device: reading what a device can do', 'device-reading-failed': 'Device: the read of its actions failed', 'device-panel-screenshot': 'Device: a screenshot',
       'device-action-failed': 'Device: an action failed', 'device-gone': 'Device: it is gone', 'device-fold-unreported': 'Device: a foldable device whose posture is not reported'}
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
out = once(out, '<a href="#device-none">Device: no device</a>', '<a href="#device-none">Device: no device</a>' + ''.join(link(s) for s in NEW[:8]))
out = once(out, '<a href="#device-fold-none">Device: no fold controls on a normal phone</a>', '<a href="#device-fold-none">Device: no fold controls on a normal phone</a>' + link('device-fold-unreported'))
n_before = len(re.findall(r'<section id=', src))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ write
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
assert changed == set(EXISTING), sorted(set(EXISTING) ^ changed)
for sid in EXISTING + NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert 'Engineering 1 builds it' not in s, sid
    assert 'Beta' not in re.sub(r'<[^>]+>', ' ', s.split('<div class="stage">')[0]), (sid, 'text')
    assert 'class="st beta"' not in s, (sid, 'pill')
    assert 'sbb-label">Planned</span>' in s, sid
for sid in LEFT_ALONE:
    assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place, %d added' % (OUT, len(EXISTING), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place, %d added' % (len(EXISTING), len(NEW)))
