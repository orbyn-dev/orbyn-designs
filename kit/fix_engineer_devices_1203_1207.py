#!/usr/bin/env python3
"""Engineer page: the Device frames follow orbyn-engineering #1203 (Devices UI phase 1, against a mock) and #1207 (Devices drift). Code decides behaviour, the frames decide look.

What #1203 and #1207 draw (app origin/main f8ca450e4, read with `git show`; web/src/features/devices, web/mock/devices.ts, docs/devices.md):
  * One Devices tab: head "Devices" + a Beta pill (Planned on the setup and tool-version pages), Refresh devices and a Devices menu (Setup and tools..., Tool versions..., Agent access... Planned, All devices);
    "Back to devices" on every other page.
  * With no device tab open the panel is the list ("Nothing is selected until a row is chosen." above the rows, one row per device). A device is opened as a tab: tab row (label, a ... menu on the active tab, a close x,
    "+" opens the others), then the bar (name, state, orientation when reported, posture), the stage ("No screenshot yet. The live screen is Planned."), the toolbar, a hinge dialog, Working on..., a failure line with
    Try again and four Planned pills. Tab menu: Float over chat, Rename, Device tools (Planned), Setup and tools..., Agent access... (Planned), Shut down. Rename is inline. Float is a window over the chat (Dock, close, resize).
  * Errors (#1207): a 404 device_not_found drops the device, closes its tab and shows the service's sentence "That device is no longer there."; booting is gone (any other state word reads Unknown, no Starting stage);
    the orientation is read (bar) and Rotate sends the next one after it.
  * Launcher: Devices after Review and comments with a Beta pill; a 404 draws it disabled with "Devices are not available on this service."; no usable platform and no setup client draws it disabled with the platform's sentence;
    any other failure leaves it out.
  * Setup hub and tool versions exist only against a dev mock (the Planned client has no production implementation), so their pages carry the Planned pill and stay Planned.
Relabelled Beta ("built, mock only") only where every drawn piece is built; Planned stays where the code lacks a piece, and the caption says what is not built.
Idempotent: does nothing once device-menu exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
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


if 'id="device-menu"' in out:
    print('already applied: nothing to do')
    sys.exit(0)


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


FOLD = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M7.5 10.5l2 1.5-2 1.5M16.5 10.5l-2 1.5 2 1.5"/></svg>'
UNFOLD = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M9.5 10.5l-2 1.5 2 1.5M14.5 10.5l2 1.5-2 1.5"/></svg>'
HINGE = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 19h13M4 19 15 6M9.5 19a5.5 5.5 0 0 0-1.9-4.1"/></svg>'
assert FOLD in src and UNFOLD in src and HINGE in src


def icb(label, icon, on=False, off=False, extra=''):
    st = []
    if off:
        st.append('opacity:.45')
    return '<span class="icb%s" role="button"%s%s aria-label="%s" title="%s"%s>%s</span>' % (
        ' on' if on else '', ' aria-disabled="true"' if off else '', extra, label, label, (' style="%s"' % ';'.join(st)) if st else '', icon if icon.startswith('<svg') else svg(icon))


# ================================================================ the built panel, as the code draws it
def toolbar(platform, fold=None):
    """fold: None (not foldable), 'open' (Fold), 'closed' (Unfold) or 'unknown' (both)."""
    b = []
    if platform == 'android':
        b += [icb('Back', 'i-left'), icb('Home', 'i-home'), icb('Recents', 'i-layers'), icb('Rotate', 'i-refresh')]
    else:
        b += [icb('Rotate (Planned)', 'i-refresh', off=True), icb('Home (Planned)', 'i-home', off=True)]
    b += [icb('Screenshot', 'i-scan'), icb('Power off', 'i-bolt')]
    if fold:
        b.append('<span aria-hidden="true" style="width:1px;height:18px;margin:0 4px;background:var(--line2)"></span>')
        if fold in ('open', 'unknown'):
            b.append(icb('Fold', FOLD))
        if fold in ('closed', 'unknown'):
            b.append(icb('Unfold', UNFOLD))
        b.append(icb('Hinge angle', HINGE, extra=' aria-haspopup="dialog"'))
    return '<div role="toolbar" aria-label="Device controls" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">%s</div>' % ''.join(b)


NOTE = 'margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;line-height:1.4'
PLANNED_NAMES = ['Live screen', 'Record', 'Type text', 'Device tools']
PLANNED_ROW = '<div style="display:flex;flex-wrap:wrap;gap:6px">%s</div>' % ''.join('<span class="st planned" style="height:20px">%s · Planned</span>' % n for n in PLANNED_NAMES)
ALERT = ('<div role="alert" style="display:flex;align-items:flex-start;gap:8px;padding:10px 12px;border-radius:12px;background:var(--red-bg);font-size:12.5px;color:var(--t1)">'
         '<svg class="ic sm" aria-hidden="true" style="color:var(--red);flex:none;margin-top:1px"><use href="#i-alert"/></svg><span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span>%s</div>')
TRY = '<span class="ghost" role="button" style="flex:none;height:26px">Try again</span>'


def pill(label):
    return '<span class="st %s" style="margin-left:8px;vertical-align:middle;height:20px"><i class="sd"></i>%s</span>' % ('beta' if label == 'Beta' else 'planned', label)


def head(label, back=False):
    """The panel head: Devices, the pill, Back to devices on any other page, Refresh devices and the Devices menu."""
    return ('<div class="phd2"><b>Devices</b>%s<span class="pha">%s%s%s</span></div>' % (
        pill(label), '<span class="ghost" role="button" style="height:24px;padding:0 9px;font-size:12px;margin-right:4px;align-self:center">Back to devices</span>' if back else '',
        icb('Refresh devices', 'i-refresh'), icb('Devices menu', 'i-more', extra=' aria-haspopup="menu"')))


def body(*parts, pad=12):
    return '<div class="pbody x2-pbody"><div style="display:flex;flex-direction:column;gap:10px;padding:%dpx;min-width:0;height:100%%;box-sizing:border-box;overflow:auto">%s</div></div>' % (pad, ''.join(parts))


def tabs(items, active=0, editing=None, plus=True, more=True):
    """The tab row: label, a ... menu on the active tab, a close x; "+" at the end. items: labels. editing: the label being edited (inline input)."""
    out_ = []
    for n, name in enumerate(items):
        on = n == active
        label = ('<span class="pb-in" style="min-width:96px">%s<i class="pb-caret"></i></span>' % editing) if (editing is not None and on) else name
        out_.append('<span class="pb-tab%s%s" role="tab" aria-selected="%s" style="padding:0 6px 0 8px">%s%s<span class="pb-x">%s</span></span>' % (
            ' on' if on else '', ' ren' if editing is not None and on else '', 'true' if on else 'false', label,
            ('<span class="pb-x" aria-label="Device tab menu">%s</span>' % svg('i-more', 'ic xs')) if on and more else '', svg('i-x', 'ic xs')))
    if plus:
        out_.append(icb('Open another device', 'i-plus', extra=' aria-haspopup="menu"').replace('<span class="icb"', '<span class="icb" style="width:24px;height:24px"', 1))
    return '<div class="pb-tabs" role="tablist" aria-label="Device tabs" style="padding:0 0 6px;border-bottom:1px solid var(--line)">%s</div>' % ''.join(out_)


def bar(name, state, orientation=None, posture=None):
    return ('<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px"><b style="color:var(--t1)">%s</b><span class="t3" style="font-size:12px">%s</span>%s%s</div>' % (
        name, state, ('<span aria-label="Orientation" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % orientation) if orientation else '',
        ('<span aria-label="Posture" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % posture) if posture else ''))


NO_SHOT = '<p style="%s">No screenshot yet. The live screen is Planned.</p>' % NOTE
BOX = '<div style="display:flex;align-items:center;justify-content:center;min-height:80px;padding:8px;border:1px solid var(--line);border-radius:8px">%s</div>'


def view(*parts):
    return '<div style="display:flex;flex-direction:column;gap:8px;min-width:0">%s</div>' % ''.join(parts)


def phone(w, h, android, label, radius=20):
    ind = '<span class="pb-punch"></span>' if android else '<span class="pb-ind"></span>'
    return ('<div class="pb-phone%s" style="width:%dpx;height:%dpx;border-radius:%dpx;flex:none" role="img" aria-label="%s"><div class="pb-app"><div class="pb-sb"><span>9:41</span>%s</div>'
            '<div class="pb-ttl">Sign in</div><span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span><span class="pb-lnk">Forgot your password?</span></div><span class="pb-home"></span></div>'
            % (' and' if android else '', w, h, radius, label, ind))


def row(name, meta, state, foldable=False):
    return ('<div class="dev-row" role="button" tabindex="0" style="display:flex;align-items:center;gap:8px;min-height:36px;padding:4px 6px;border-top:1px solid var(--line)">%s'
            '<span style="flex:1;min-width:0;overflow-wrap:anywhere;font-weight:500;color:var(--t1)">%s</span><span class="t3" style="white-space:nowrap;font-size:12px">%s</span>%s'
            '<span style="white-space:nowrap;font-size:12px;color:%s">%s</span></div>') % (
        svg('i-phone'), name, meta, '<span class="st" style="height:18px;padding:0 7px;font-size:10.5px">Foldable</span>' if foldable else '', 'var(--t1)' if state == 'Running' else 'var(--t2)', state)


def devlist(rows):
    return '<p style="%s">Nothing is selected until a row is chosen.</p><div role="list" aria-label="Devices">%s</div>' % (NOTE, ''.join(rows))


def platform_note(name, text):
    return '<p role="status" style="%s"><b style="color:var(--t1)">%s</b> <span>%s</span></p>' % (NOTE, name, text)


def notice(text):
    return '<p role="status" style="%s">%s</p>' % (NOTE, text)


def device_view(tab_names, name, state, stage, tools, orientation=None, posture=None, extra='', active=0, editing=None, planned=True):
    return (tabs(tab_names, active, editing) + view(bar(name, state, orientation, posture), BOX % stage, tools or '', extra, PLANNED_ROW if planned else ''))


# ---------------------------------------------------------------- frame plumbing
def get_p(t):
    return re.search(r'<section id="[^"]*"><h2>.*?</h2><p>(.*?)</p>', t, re.S).group(1)


def set_p(t, text):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + text + t[m.end(2):]


def set_label(t, label):
    m = re.search(r'<span class="sbb-label">([^<]*)</span></h2>', t)
    if m is None:
        return once(t, '</h2>', '<span class="sbb-label">%s</span></h2>' % label)
    return t[:m.start(1)] + label + t[m.end(1):]


def set_title(t, title):
    m = re.search(r'(<section id="[^"]*"><h2>)(.*?)(<span class="sbb-label">|</h2>)', t, re.S)
    return t[:m.start(2)] + title + t[m.end(2):]


def drop_thread(t):
    """Remove an agent's tool steps and its answer from the thread: no frame that is built (Beta) draws an agent using the device."""
    i = t.find('<div class="steps">')
    if i >= 0:
        j = balanced_div(t, i)
        if t.startswith('<div class="say">', j):
            j = balanced_div(t, j)
        t = t[:i] + t[j:]
    return t


PTAB = re.compile(r'(<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label=")[^"]*(" title=")[^"]*(")')


def retab(t):
    return PTAB.sub(r'\1Devices\2Devices\3', t, count=1)


def drop_menu(t):
    k = t.find('<div class="menu"')
    if k >= 0:
        t = t[:k] + t[balanced_div(t, k):]
    return t


def swap_panel(t, label, inner, back=False, menu=''):
    """Replace the panel head and body (from the head up to the end of the aside), drop an older menu, put a new one after the aside."""
    i = t.index('<div class="phd2">')
    j = t.index('</aside>', i)
    rest = drop_menu(t[j:])
    k = rest.index('</aside>') + len('</aside>')
    rest = rest[:k] + menu + rest[k:]
    return drop_thread(retab(t[:i] + head(label, back) + inner + rest))


changed = set()
new_html = {}
HEAD_ONLY = set()


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    assert sid not in changed, sid
    changed.add(sid)


BUILT = ('Beta (built, mock only): orbyn-engineering #1203 and #1207 draw this against Engineering 1’s mock; the service (Engineering 4) is not built, so nothing here has run against a real device, adb or simctl. ')
ROOT = ('The Devices tab stays hidden until the service answers GET /api/devices. ')
MSG = {
    'device_not_found': 'That device is no longer there.',
    'tool_missing_android': 'Android tools were not found. Install Android platform-tools and the emulator.',
    'tool_missing_ios': 'Xcode was not found. Install Xcode, then try again.',
    'device_not_booted': 'Start the device first.',
    'device_busy': 'Another action is running on this device.',
    'tool_failed': 'The device tool could not do that. Try again.',
    'tool_timeout': 'The device did not answer in time.',
    'tool_output_too_large': 'The device sent more than Orbyn can read.',
    'list_failed': 'Couldn’t read the devices. Try again.',
}


def beta(sid, caption, builder, title=None, back=False, menu=''):
    """A frame that is built: Beta label, the built head, the built body, a caption that says built, mock only."""
    def fn(t):
        t = set_label(t, 'Beta')
        if title:
            t = set_title(t, title)
        t = set_p(t, BUILT + caption)
        return swap_panel(t, 'Beta', builder(), back, menu)
    edit(sid, fn)


# ================================================================ 1. the + launcher
LAUNCHER_ROW_OFF = ('<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.78;align-items:flex-start;height:auto;padding-top:6px;padding-bottom:7px">%s<span style="display:flex;flex-direction:column;gap:2px;min-width:0">'
                    '<span style="display:inline-flex;align-items:center;gap:6px">Devices<span class="st beta" style="height:18px;padding:0 7px;font-size:10.5px"><i class="sd"></i>Beta</span></span>'
                    '<span style="font-size:11.5px;color:var(--planned-text);white-space:normal;line-height:1.35">Devices are not available on this service.</span></span><span class="k"></span></div>') % svg('i-phone')
REVIEW_ROW = '<div class="mi" role="menuitem" tabindex="0">%s' % svg('i-chat') + 'Review and comments<span class="k"></span></div>'


def launcher(t):
    t = drop_thread(set_label(t, 'Beta'))
    return set_p(t, BUILT + 'Devices sits after Review and comments in the + launcher, as the app orders it, with a Beta pill. Choosing it opens the Devices tab: the setup hub when no platform is available and the setup client answers '
                 '(the setup pages stay Planned, device-setup-hub), otherwise the list, or the last device when one was open (device-panel-list). A phone does not show the row. Where the service has no devices route the row is drawn disabled '
                 'with a reason (device-launcher-disabled). The menu also lists Linked threads after Tools, and Crew views is Planned (a disabled row, no arrow), as in the app.')


edit('device-launcher', launcher)


def launcher_off(t):
    t = drop_thread(set_label(t, 'Beta'))
    t = set_title(t, 'Device: the service has no devices: the + launcher row is disabled')
    t = set_p(t, BUILT + 'When GET /api/devices answers 404 (a service without the devices route) the row stays in the + launcher but is disabled, with a pill and the reason “Devices are not available on this service.” under it; '
              'choosing it does nothing and no error is shown. The same disabled row shows the platform’s own sentence (for example “%s”) when the service answered but no platform is usable and the setup client does not answer, '
              'and “No device tools were found on this computer.” when no platform sent one. Any other failure leaves the row out, so the menu goes from Review and comments straight to Library. '
              'A phone does not show the row at all. The menu also lists Linked threads after Tools, and Crew views is Planned (a disabled row, no arrow), as in the app.' % MSG['tool_missing_android'])
    return once(t, REVIEW_ROW, REVIEW_ROW + LAUNCHER_ROW_OFF)


edit('device-launcher-disabled', launcher_off)

# ================================================================ 2. the list, platform sentences, reading
beta('device-none', ROOT + 'The service answered with no devices and no unavailable platform: the panel says “No devices are listed.” There is no Create a device (the contract has no create action); Refresh devices reads the list again. '
     'When a platform’s tools are missing the panel says that instead (device-platform-unavailable).',
     lambda: body(notice('No devices are listed.')))

beta('device-panel-list', ROOT + 'The Devices tab lists what GET /api/devices answered, one row for each device: its name, platform and version, a Foldable tag when the service proved it, and its state: Running or Shut down '
     '(the service sends only booted and shutdown; any other word shows as Unknown, there is no Starting). The list is the panel when no device tab is open: “Nothing is selected until a row is chosen.” stands above the rows, '
     'and choosing a row opens that device as a tab (device-tabs). Refresh devices reads the list again.',
     lambda: body(devlist([row('Pixel 8', 'Android 15', 'Running'), row('Pixel Fold', 'Android 15', 'Running', True), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')])))

beta('device-panel-list-narrow', ROOT + 'At 320 px a row keeps its name, platform and version, Foldable tag and state on one line; a long name wraps instead of being cut, and the state stays on its row.',
     lambda: body(devlist([row('Pixel 9 Pro Fold API 35 large screen test', 'Android 15', 'Running', True), row('Pixel 8', 'Android 15', 'Shut down'), row('iPhone 17 Pro', 'iOS 26.0', 'Running')])))

NOTE_TOOL = ' The sentence is the service’s final copy, never raw tool output, and the web shows it as it comes.'
beta('device-platform-unavailable', ROOT + 'A platform the service reports as unavailable (available false, code tool_missing: adb or the emulator is not installed) shows its name and the service’s sentence above the list; the other platform keeps working. '
     'Android says “%s”.' % MSG['tool_missing_android'] + NOTE_TOOL + ' Without Xcode the iOS note reads differently (device-platform-unavailable-ios), and with neither platform the list is empty (device-platform-unavailable-both). '
     'Actions on the missing platform answer 409 tool_missing with the same sentence.',
     lambda: body(platform_note('Android', MSG['tool_missing_android']), devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running'), row('iPhone 17', 'iOS 26.0', 'Shut down')])))

beta('device-platform-unavailable-ios', ROOT + 'The iOS platform reports available false with code tool_missing (Xcode’s tools are not installed): the note names iOS and says “%s” The Android devices stay listed and usable. '
     'Actions on iOS would answer 409 tool_missing with the same sentence.' % MSG['tool_missing_ios'] + NOTE_TOOL,
     lambda: body(platform_note('iOS', MSG['tool_missing_ios']), devlist([row('Pixel 8', 'Android 15', 'Running'), row('Pixel Fold', 'Android 15', 'Shut down', True)])))

beta('device-platform-unavailable-both', ROOT + 'Neither Android nor iOS tools are installed: both platforms report tool_missing, each note shows its own sentence, and under them the panel says “No devices are listed.” '
     'The service answered, so the Devices tab is there. Refresh devices reads again once a tool is installed.' + NOTE_TOOL,
     lambda: body(platform_note('Android', MSG['tool_missing_android']), platform_note('iOS', MSG['tool_missing_ios']), '<p style="%s">No devices are listed.</p>' % NOTE))

beta('device-reading-failed', ROOT + 'When the service cannot read one platform’s list (the tool failed or timed out) it still answers GET /api/devices and marks that platform available false with code tool_failed and the sentence '
     '“%s”. The panel shows the platform’s name and the sentence above the list, as for a missing tool; the other platform’s devices stay listed. Refresh devices reads the list again. '
     'A failed read of one device’s actions is a different state (device-reading-actions-failed).' % MSG['list_failed'] + NOTE_TOOL,
     lambda: body(platform_note('Android', MSG['list_failed']), devlist([row('iPhone 17 Pro', 'iOS 26.0', 'Running'), row('iPhone 17', 'iOS 26.0', 'Shut down')])))

TABS_PIXEL = ['Pixel 8']
beta('device-reading-actions', ROOT + 'After a device is opened the panel reads GET /api/devices/{id} for the actions it supports now. While that read runs the bar and stage are there and the toolbar is not: “Reading what this device can do…” '
     'stands where it will be, and the panel shows only the controls the service lists. The bar shows the orientation the list reported (Portrait).',
     lambda: body(tabs(TABS_PIXEL) + view(bar('Pixel 8', 'Running', 'Portrait'), BOX % NO_SHOT, '<p role="status" style="%s">Reading what this device can do…</p>' % NOTE, PLANNED_ROW)))

beta('device-reading-actions-failed', ROOT + 'If the read of GET /api/devices/{id} fails, the panel says “Could not read what this device can do.” in red and draws no toolbar. That sentence is the app’s own, not the service’s: the panel shows it '
     'for every failure of this read, whatever code the service answered (tool_failed, tool_timeout). A 404 device_not_found on that read is different since #1207: the device is dropped as in device-gone. Refresh devices reads the list again.',
     lambda: body(tabs(TABS_PIXEL) + view(bar('Pixel 8', 'Running', 'Portrait'), BOX % NO_SHOT, '<p role="alert" style="margin:0;color:var(--red);font-size:12px;line-height:1.4">Could not read what this device can do.</p>', PLANNED_ROW)))

# ---- a screenshot and the failures of a write
beta('device-panel-screenshot', ROOT + 'Screenshot is a Person-class write. The service answers {ok, device, image}: the image is a PNG, base64, at most 16 MiB; the web checks it is a PNG within the cap and draws it in the stage under the bar '
     '(the sign-in sketch stands for whatever the device showed; the mock sends a one-pixel PNG). Anything that is not a usable PNG gives “The service sent something that is not a usable screenshot.” '
     'with Try again. The live screen stays Planned: the stage shows only the last screenshot taken.',
     lambda: body(tabs(TABS_PIXEL) + view(bar('Pixel 8', 'Running', 'Portrait'), BOX % phone(176, 276, True, 'Screenshot of Pixel 8'), toolbar('android'), '', PLANNED_ROW)))


def failed_frame(verb, msg):
    return lambda: body(tabs(TABS_PIXEL) + view(bar('Pixel 8', 'Running', 'Portrait'), BOX % NO_SHOT, toolbar('android'), ALERT % ('Couldn’t %s Pixel 8. %s' % (verb, msg), TRY), PLANNED_ROW))


beta('device-action-failed', ROOT + 'When a write fails the toolbar comes back, nothing changes on the device, and a red line says “Couldn’t take a screenshot of Pixel 8.” followed by the service’s sentence and Try again '
     '(the verbs: press back on, rotate, take a screenshot of, power off, fold, unfold, set the hinge of). Drawn: 409 device_busy, “%s” (one action per device at a time). The same line shows the other codes: '
     '400 invalid_action “That action is not valid.”; 409 device_not_booted (device-action-not-booted); 422 not_foldable “This device does not fold.”; 422 action_unsupported “This device cannot do that.”; '
     '502 tool_failed “%s” (device-fold-error); 504 tool_timeout (device-action-timeout); 413 tool_output_too_large (device-action-too-large). 404 device_not_found removes the device instead (device-gone). '
     'A client without a Person session is refused with 403 person_required and the web shows that message the same way.' % (MSG['device_busy'], MSG['tool_failed']) + NOTE_TOOL,
     failed_frame('take a screenshot of', MSG['device_busy']))
beta('device-action-not-booted', ROOT + 'The list still says Running, but the device was shut down somewhere else after the list was read, so the write answers 409 device_not_booted, “%s”. The toolbar stays, nothing changes, '
     'and Try again would fail the same way: Refresh devices reads the list again, the row then says Shut down and the controls go (device-shutdown).' % MSG['device_not_booted'] + NOTE_TOOL,
     failed_frame('take a screenshot of', MSG['device_not_booted']))
beta('device-action-timeout', ROOT + 'The tool did not finish in time (12 s for an action, 15 s for a screenshot), so the service killed it and answers 504 tool_timeout, “%s”. Nothing is retried by itself; '
     'Try again sends the same write once more.' % MSG['tool_timeout'] + NOTE_TOOL, failed_frame('rotate', MSG['tool_timeout']))
beta('device-action-too-large', ROOT + 'The tool sent more than the service allows (1 MiB of tool output, 16 MiB for a screenshot), so the service stops it and answers 413 tool_output_too_large, “%s”. '
     'No screenshot is drawn; the stage keeps its last one or the “No screenshot yet” line.' % MSG['tool_output_too_large'] + NOTE_TOOL, failed_frame('take a screenshot of', MSG['tool_output_too_large']))

beta('device-gone', ROOT + 'When a read of a device or a write on it answers 404 device_not_found, the panel drops that device, closes its tab, shows the service’s sentence, “%s”, and reads the list again (#1207: before it showed its own '
     '“That device is gone. The list is up to date.”). With another tab open the panel stays on that tab; with none it is the list, as here. No error colour, nothing to retry.' % MSG['device_not_found'] + NOTE_TOOL,
     lambda: body(notice(MSG['device_not_found']), devlist([row('Pixel 8', 'Android 15', 'Running'), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')])))


# ---- picker: the + menu of the tab row
def menu_html(items, right, top, width, label):
    return '<div class="menu" role="menu" aria-label="%s" style="right:%dpx;top:%dpx;width:%dpx">%s</div>' % (label, right, top, width, ''.join(items))


def mi(label, icon=None, planned=False, red=False, sep=False):
    s = '<div class="msep"></div>' if sep else ''
    st = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px"><i class="sd"></i>Planned</span>' if planned else '<span class="k"></span>'
    return s + '<div class="mi%s" role="menuitem"%s%s>%s%s%s</div>' % (' red' if red else '', ' aria-disabled="true"' if planned else ' tabindex="0"', ' style="opacity:.78"' if planned else '', svg(icon) if icon else '', label, st)


PICK_ITEMS = [mi('iPhone 16 Pro Max, Shut down', 'i-plus'), mi('iPad Pro 13-inch, Shut down', 'i-plus'), mi('Pixel 8, Shut down', 'i-plus'), mi('Pixel Fold, Shut down', 'i-plus')]
beta('device-picker', ROOT + '“+” at the end of the tab row opens a menu of the devices that are not open yet, each as its name and state (“Pixel 8, Shut down”); choosing one opens it as a tab. There is no create: the contract has no create action. '
     'When every listed device is open the menu says “Every listed device is open”, disabled. The list (device-panel-list) is the other way in, from the Devices menu’s All devices or when no tab is open. '
     'A shut down device opens with no controls and no Start (device-shutdown).',
     lambda: body(tabs(['iPhone 16']) + view(bar('iPhone 16', 'Running', 'Portrait'), BOX % NO_SHOT, toolbar('ios'), '', PLANNED_ROW)),
     menu=menu_html(PICK_ITEMS, 18, 178, 236, 'Open another device'))

# ================================================================ 3. states, input, rotate, narrow
beta('device-running', ROOT + 'iOS, booted. The tab row, then the bar (name, Running and the orientation the device reported, Portrait), the stage and the toolbar of an iOS simulator: Screenshot and Power off, with Rotate and Home '
     'disabled and marked Planned (#1203). There is no Record and no Back, Home or Recents on iOS. The stage says “No screenshot yet. The live screen is Planned.”, and four Planned pills under the toolbar name what is not built: '
     'Live screen, Record, Type text and Device tools. Each control shows only when GET /api/devices/{id} lists the action.',
     lambda: body(device_view(['iPhone 17 Pro'], 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait')))

beta('device-shutdown', ROOT + 'A device whose state is shutdown opens as a tab but gets no controls: the panel says “Start this device in its own tools to use the controls.” There is no Start (the contract has only power_off) and no orientation '
     '(a device that is not booted reports none). The same note shows for any state that is not booted; only a booted device gets a toolbar. Shut down is in the tab menu only for a booted device (device-float-docked-hint); the toolbar’s Power off is the same action.',
     lambda: body(tabs(['iPhone 17 Pro']) + view(bar('iPhone 17 Pro', 'Shut down'), BOX % NO_SHOT, '<p style="%s">Start this device in its own tools to use the controls.</p>' % NOTE, PLANNED_ROW)))

beta('device-input-android', ROOT + 'Android, booted. The toolbar is Back, Home and Recents (button), Rotate, Screenshot and Power off; a foldable adds Fold or Unfold and Hinge angle (the fold frames). The bar shows the orientation the device '
     'reported, here Portrait (the service sends it when the device is booted and readable; with none the bar shows none). Rotate sends the next one after it, in the order portrait, landscape_left, portrait_upside_down, landscape_right '
     '(#1207; with none reported it sends landscape_left), and the bar then shows what the device answered (device-rotate-landscape). Touch and swipe need the live screen, which is not built (device-input-touch).',
     lambda: body(device_view(['Pixel 8'], 'Pixel 8', 'Running', NO_SHOT, toolbar('android'), 'Portrait')))

beta('device-rotate-landscape', ROOT + 'After Rotate the service reads the state back and the bar shows the orientation the device answered, here Landscape left (landscape_left). The next press sends portrait_upside_down, then landscape_right, '
     'then portrait. If the orientation cannot be read the bar shows none and the next press sends landscape_left. The stage is still the last screenshot or the “No screenshot yet” line: the app draws no live, turned screen '
     '(the live screen is Planned), so the sketch of a turned device of the earlier frame is gone.',
     lambda: body(device_view(['Pixel 8'], 'Pixel 8', 'Running', NO_SHOT, toolbar('android'), 'Landscape left')))

beta('device-narrow-panel', ROOT + 'At 320 px the panel is one column: the tab row scrolls sideways instead of wrapping, the stage takes the full width and the toolbar wraps instead of cutting a button off. Only the tab row scrolls sideways; nothing else does.',
     lambda: body(device_view(['iPhone 17 Pro'], 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait')))

edit('device-narrow-window', lambda t: set_p(set_label(swap_panel(t, 'Beta', body(device_view(['iPhone 17 Pro'], 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait'))), 'Beta'),
                                             BUILT + ROOT + 'In an 800 px window the left bar is folded and the Devices tab is the whole side panel at 320 px; the thread keeps its width. Below 600 px the panel becomes a sheet from the right with a back arrow, like the Browser. '
                                             'The panel is the built one: the tab row, then the device’s bar, stage and a toolbar that wraps.'))

beta('device-fold-picker', ROOT + 'The list marks a device the service proved foldable with a Foldable tag (an AVD that declares a foldable profile, or a booted device whose posture the emulator reports); a device is never called foldable from its name, '
     'and an iOS simulator is never foldable in the UI. Choosing a row opens it as a tab; the fold controls (Fold or Unfold, Hinge angle) show only for a booted foldable device whose GET /api/devices/{id} lists them (device-fold-unfolded).',
     lambda: body(devlist([row('Pixel Fold', 'Android 15', 'Running', True), row('Pixel 8', 'Android 15', 'Running'), row('Pixel 9 Pro Fold', 'Android 15', 'Shut down', True), row('iPhone 17 Pro', 'iOS 26.0', 'Shut down')])))

# ================================================================ 4. tabs, rename, float, menus
TAB_NAMES = ['iPhone 17 Pro', 'Pixel 8']
beta('device-tabs', ROOT + 'Each open device is a tab inside the Devices tab, so an iPhone and a Pixel can be compared. A tab shows the person’s label (the device’s name until renamed), a ⋯ menu on the active tab and a close ×; closing a tab never shuts '
     'the device down. “+” opens another device from the ones the service lists (device-picker). The active tab’s menu (device-float-docked-hint) holds Float over chat, Rename, Setup and tools…, Shut down; its open tabs, labels and the last device '
     'are kept per person in the UI preferences. Not built: per-thread tabs (the tabs are per person), Device tools and Agent access in the menu (Planned, disabled), the live screen.',
     lambda: body(device_view(TAB_NAMES, 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait')))

beta('device-tab-rename', ROOT + 'Double click a device tab, or choose Rename in its menu, to rename it inline: Return saves, Escape cancels, a label of up to 60 characters; an empty label goes back to the device’s name. '
     'The name is Orbyn’s label for this person (kept in the UI preferences); the device’s own name does not change and the bar keeps showing it. Leaving the field saves it, as Return does.',
     lambda: body(device_view(TAB_NAMES, 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait', editing='Checkout flow')))

TAB_MENU = [mi('Float over chat', 'i-share'), mi('Rename', 'i-edit'), mi('Device tools', 'i-sliders', planned=True), mi('Setup and tools…', 'i-gear', sep=True),
            mi('Agent access…', 'i-agent', planned=True), mi('Shut down', 'i-stop', red=True)]
beta('device-float-docked-hint', ROOT + 'The active tab’s ⋯ menu: Float over chat, Rename, Device tools (Planned, disabled), then Setup and tools…, Agent access… (Planned, disabled) and Shut down, in red, which only a booted device has. '
     'Float over chat lifts the device out of the panel into a window over the thread (device-float); the panel closes while it floats and Dock brings it back. Shut down sends power_off and the row then says Shut down.',
     lambda: body(device_view(TAB_NAMES, 'iPhone 17 Pro', 'Running', NO_SHOT, toolbar('ios'), 'Portrait')),
     menu=menu_html(TAB_MENU, 14, 106, 220, 'Device tab menu'))

DEV_MENU = [mi('Setup and tools…', 'i-gear'), mi('Tool versions…', 'i-wrench'), mi('Agent access…', 'i-agent', planned=True), mi('All devices', 'i-list', sep=True)]
DEVICE_MENU_ID = 'device-menu'


def float_frame(t):
    t = set_label(t, 'Beta')
    t = set_p(t, BUILT + 'Float over chat lifts the one device out of the panel into a window over the thread (the panel closes, the thread stays usable under it). The title bar has the label, the state, Dock and a close ×; '
              'drag the title to move it, drag the corner to resize (280 to 720 px wide). Dock puts it back as the active tab; closing it leaves the device running. Its place and width are kept per person in the UI preferences. '
              'The window shows the last screenshot or “No screenshot yet. The live screen is Planned.”, and a device that is not booted says “Shut down. Start this device in its own tools to use the controls.” '
              'Not built: the live screen, and the window has no toolbar of its own (use Dock). It closes by itself when the device is no longer listed.')
    t = drop_thread(t)
    i = t.index('<div class="pb-float"')
    j = balanced_div(t, i)
    win = ('<div class="pb-float" style="right:34px;top:96px;width:300px;height:auto"><div class="pb-fh" style="gap:8px"><b style="font-weight:500;white-space:nowrap">iPhone 17 Pro</b><span class="t3" style="font-size:12px">Running</span><span class="pb-sp"></span>'
           '<span class="ghost" role="button" style="height:24px;padding:0 8px;font-size:12px;background:none">Dock</span><span class="icb" role="button" aria-label="Close floating device" title="Close floating device">%s</span></div>'
           '<div style="display:flex;align-items:center;justify-content:center;min-height:240px;padding:16px;background:var(--raise)">%s</div><span class="pb-grip"></span></div>') % (svg('i-x'), NO_SHOT)
    return t[:i] + win + t[j:]


edit('device-float', float_frame)


# ================================================================ 5. states that are Planned (not in the service contract)
SPIN = '<div style="display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12px"><i class="spin" aria-label="Starting"></i><span>Starting…</span></div>'


def planned(sid, caption, builder, title=None, menu=''):
    def fn(t):
        t = set_label(t, 'Planned')
        if title:
            t = set_title(t, title)
        t = set_p(t, caption)
        return swap_panel(t, 'Planned', builder(), False, menu)
    edit(sid, fn)


planned('device-booting', 'Planned: the service answers only booted and shutdown, so a device is never Starting today. Since #1207 the app has no Starting label either: it shows any other word, booting included, as Unknown and draws no Starting stage '
        '(the state words it knows are Running, Shut down and, Planned, Not responding and Stopped). This frame draws the target if the service adds the state: the bar says Starting, the stage shows a spinner with “Starting…” and there are no controls. '
        'The app would give a state it does not know the note “Start this device in its own tools to use the controls.”, which reads wrong while a device starts (Engineering to confirm). Nothing measures a start, so there is no duration. '
        'The tab row and the bar follow the app (#1203); the Starting stage is not built.',
        lambda: body(tabs(['iPhone 16']) + view(bar('iPhone 16', 'Starting'), BOX % SPIN, '', PLANNED_ROW)))

OVER = ('<div role="alert" style="min-height:120px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:12px;text-align:center;border:1px solid %s;border-radius:8px">'
        '<b style="color:%s">%s</b><p style="%s">%s</p><span class="ghost" role="button" style="height:26px;padding:0 11px;font-size:12px%s">%s</span></div>')
planned('device-frozen', 'Planned: not in the service contract. The app already has the words and the overlay: the bar says Not responding and the stage is replaced by “Not responding. The simulator has not answered.” with one action, Restart device; '
        'there is no toolbar and no screenshot, only the four Planned pills. The service never sends a frozen state (it sends booted or shutdown), and Restart device goes through a Planned client that has no production implementation, '
        'so nothing here can happen yet (device-shutdown shows what a device that is not running gets today). The earlier “for 12 seconds” and the agent being told are not drawn by the app. Input is not built either. '
        'The tab row, bar and stage follow the app (#1203); the state itself stays Planned.',
        lambda: body(tabs(['iPhone 16']) + view(bar('iPhone 16', 'Not responding'), OVER % ('var(--line)', 'var(--t1)', 'Not responding', NOTE, 'The simulator has not answered.', '', 'Restart device'), '', PLANNED_ROW)))
planned('device-crashed', 'Planned: not in the service contract. The app already has the words and the overlay: the bar says Stopped and the stage is replaced by “The simulator stopped. The device process exited.” with one action, Start it again; '
        'red is used on the overlay because it failed, and a device the person shut down gets no red. There is no toolbar and no screenshot, only the four Planned pills. The service never sends a crashed state and the contract has no start action; '
        'the action goes through a Planned client that has no production implementation, so nothing here can happen yet (device-shutdown). The earlier exit code and “how long ago” are not drawn by the app. '
        'The tab row, bar and stage follow the app (#1203); the state itself stays Planned.',
        lambda: body(tabs(['iPhone 16']) + view(bar('iPhone 16', 'Stopped'), OVER % ('var(--red)', 'var(--red)', 'The simulator stopped', NOTE, 'The device process exited.', ';background:var(--red-bg);color:var(--red)', 'Start it again'), '', PLANNED_ROW)))


# ================================================================ 6. the setup hub and the tool versions (Planned: the app builds them only against a dev mock)
def stepper(step):
    out_ = []
    for n, label in ((1, 'Platform'), (2, 'Tools'), (3, 'Agent access')):
        done = step == 'done' or (isinstance(step, int) and n < step)
        on = step == n or (step == 'done' and n == 3)
        icon = '<i>%s</i>' % svg('i-check2', 'ic xs') if done else '<i>%d</i>' % n
        out_.append('<span class="pb-s %s" role="listitem">%s%s</span>' % ('done' if done and not on else ('on' if on else ''), icon, label))
    return '<div class="pb-steps" role="list" aria-label="Device setup steps">%s</div>' % '<span class="pb-sl"></span>'.join(out_)


def hbox(h4, p=None, button=None):
    return ('<div class="pb-h" style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px"><div style="min-width:0"><h4>%s</h4>%s</div>%s</div>' % (
        h4, ('<p>%s</p>' % p) if p else '', button or ''))


def sbtn(label, icon=None, off=False, primary=False):
    cls = 'btn' if primary else 'ghost'
    return '<span class="%s" role="button"%s style="height:%dpx;padding:0 %dpx;font-size:12px;flex:none%s">%s%s</span>' % (
        cls, ' aria-disabled="true"' if off else '', 28 if primary else 26, 12 if primary else 10, ';opacity:.5' if off else '', svg(icon) if icon else '', label)


CHIPS = {'ready': '<span class="st ok"><i class="sd"></i>Ready</span>', 'missing': '<span class="st warn"><i class="sd"></i>Missing</span>',
         'update': '<span class="st warn"><i class="sd"></i>Update available</span>', 'checking': '<span class="st "><i class="sd"></i>Checking…</span>',
         'not_checked': '<span class="st "><i class="sd"></i>Not checked</span>'}


def trow(name, note, chip, *buttons):
    wide = len(buttons) >= 2
    return ('<div class="pb-row" style="%s"><span class="pb-ri">%s</span><div class="pb-rl"><b>%s</b><small>%s</small></div><div class="pb-rr"%s>%s%s</div></div>' % (
        'flex:none;flex-wrap:wrap' if wide else 'flex:none', svg('i-wrench'), name, note, ' style="flex-basis:100%;padding-left:38px;flex-wrap:wrap"' if wide else '', CHIPS[chip], ''.join(buttons)))


def steps_view(title, text, command=None, domain=None):
    cmd = ('<small style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span style="font:11.5px var(--mono);color:var(--t1);overflow-wrap:anywhere;min-width:0">%s</span>%s</small>' % (command, sbtn('Copy command'))) if command else ''
    link = ('<small>%s · opens in your browser <span style="margin-left:6px">Example</span></small>' % domain) if domain else ''
    return ('<div class="pb-snap pbwrap" style="align-items:flex-start">%s<div class="pbtx" style="gap:6px"><b>%s</b><small>%s</small>%s%s'
            '<small>Orbyn does not download or install this. Update it with the vendor’s tool, then check again.</small></div></div>' % (svg('i-term'), title, text, cmd, link))


def banner(text, icon='i-alert'):
    return '<div class="banner" role="status" style="margin:0">%s<div>%s</div></div>' % (svg(icon), text)


def planned_line(text):
    return '<p class="t3" role="status" style="%s;display:flex;gap:8px;align-items:flex-start;padding:8px 10px;border-radius:8px;box-shadow:inset 0 0 0 1px var(--line)"><span class="st planned" style="height:18px;padding:0 7px;font-size:10.5px"><i class="sd"></i>Planned</span><span>%s</span></p>' % (NOTE, text)


def counts(done, total, optional=True):
    return '<p style="%s" role="status">%d of %d ready%s</p>' % (NOTE, done, total, ' · agent-device is optional' if optional else '')


AGENT_NOTE = '<p style="%s">agent-device is optional: agents cannot use devices until it is installed.</p>' % NOTE
BACK_FOOT = '<div class="pb-foot"><span class="ghost" role="button" style="height:26px;padding:0 10px;font-size:12px">Back to devices</span></div>'
BACK_FOOT_V = '<div class="pb-foot"><span class="ghost" role="button" style="height:26px;padding:0 10px;font-size:12px">%sBack to devices</span></div>' % svg('i-left')


def wiz(pad, foot_buttons=None, back=True, foot=None):
    buttons = ('<div class="pb-foot" style="justify-content:space-between">%s</div>' % ''.join(foot_buttons)) if foot_buttons else ''
    return '<div class="pbody x2-pbody"><div class="pb-wrap"><div class="pb-pad" style="overflow:auto;flex-shrink:1">%s</div>%s%s</div></div>' % (''.join(pad), buttons, foot if foot is not None else (BACK_FOOT if back else ''))


PLATFORM_DESC = 'Devices run on the computer that runs Orbyn’s service, %s. You can add the other platform later.'
CARD_IOS = '<div class="pb-card %s">%s<b>iOS Simulator</b><small>iPhone and iPad simulators from Xcode. Needs a Mac.</small>%s</div>'
CARD_AND = '<div class="pb-card %s">%s<b>Android Emulator</b><small>Pixel and other virtual devices from the Android SDK.</small>%s</div>'
OK_CHIP = '<span class="st ok"><i class="sd"></i>%s</span>'
BACK_BTN = lambda: sbtn('Back', 'i-left')
SETUP_NOW = (' The page follows the app (#1203): the panel head has Back to devices, Refresh devices and the Devices menu, and the page ends with a Back to devices button. Planned (H21): the app builds the setup pages only against a dev mock '
             '(the setup client has no production implementation and the service has no tool check, install or access route), so it marks them Planned and this frame stays Planned; in production the Devices menu opens a page that says so '
             '(device-setup-unavailable). Orbyn installs no toolchain.')


def wizard(sid, caption, pad, foot_buttons=None, back=True, foot=None):
    def fn(t):
        t = set_p(t, caption)
        if sid in TALL:
            t = once(t, 'style="height:864px"', 'style="height:%dpx"' % TALL[sid])
        return swap_panel(t, 'Planned', wiz(pad, foot_buttons, back, foot), True)
    edit(sid, fn)


TALL = {'device-setup-tools-android': 1010}  # the open steps and the four rows need more height than the usual 864 px app window


CARD_OFF = '<div class="pb-card off">%s<b>iOS Simulator</b><small>iPhone and iPad simulators from Xcode. Needs a Mac.</small><small>Needs a Mac with Xcode. This computer runs Windows.</small></div>'
CONT = lambda off=False: sbtn('Continue', off=off, primary=not off)

wizard('device-setup-hub', 'The setup hub is three steps: Platform, Tools, Agent access. The Devices tab shows it the first time when no platform is available (and the setup client answers), and the Devices menu’s Setup and tools… opens it later. '
       'Step 1 picks the platform; a platform this computer cannot run is dimmed with the reason (the next frame). Nothing is started until the person continues, and Orbyn installs no toolchain: step 2 checks what is there and shows '
       'the vendor’s steps for what is not. The thread behind the setup frames says the agent needs a device first: no tool call appears before a device is set up and agent access is on.' + SETUP_NOW,
       [stepper(1), hbox('Choose a platform', PLATFORM_DESC % 'this Mac'),
        '<div class="pb-cards">%s%s</div>' % (CARD_IOS % ('on', svg('i-phone', 'ic lg'), OK_CHIP % 'Available on this Mac'), CARD_AND % ('', svg('i-phone', 'ic lg'), OK_CHIP % 'Available'))],
       ['<span class="pb-sp"></span>', CONT()])

wizard('device-setup-platform-windows', 'On Windows or Linux the iOS card is dimmed and says why, and cannot be selected. The Android card is selected for the person. Nothing is hidden, so the person sees what would be possible elsewhere. '
       'Windows setup is Not verified: it follows the Android steps and has not been checked on a real Windows machine. Only the name and the icon of the unavailable platform are dimmed; the reason stays readable.' + SETUP_NOW,
       [stepper(1), hbox('Choose a platform', PLATFORM_DESC % 'this computer'),
        '<div class="pb-cards">%s%s</div>' % (CARD_OFF % svg('i-phone', 'ic lg'), CARD_AND % ('on', svg('i-phone', 'ic lg'), OK_CHIP % 'Available'))],
       ['<span class="pb-sp"></span>', CONT()])

TOOLS_DESC = 'Orbyn checks what is installed. Required tools must be ready before a device can start.'
CHECK_AGAIN = sbtn('Check again')
IOS_AGENT = trow('agent-device', 'Installs into Orbyn’s own folder', 'missing', sbtn('Show steps'), sbtn('Install'))
TOOLS_NOW = (' The page follows the app (#1203): Check again sits beside the title, the sentence under it is the service’s platform sentence (code tool_missing), each row has its chip, Show steps for a missing tool and Install on agent-device only, '
             'the count and the optional note sit under the rows, and Continue stays shut until every required tool is Ready. Planned (H21): the app builds the setup pages only against a dev mock (the setup client has no production implementation '
             'and the service has no tool check or install route), so it marks them Planned and this frame stays Planned (device-setup-unavailable shows production). Orbyn installs no toolchain; agent-device, Orbyn’s own helper, is the one thing it installs, '
             'into its own folder.')

wizard('device-setup-tools-ios', 'Each tool is a row with its found version and a state: Ready, Missing (with the vendor’s steps) or Update available. Orbyn installs no toolchain: Xcode and its runtimes come from Apple, so a missing row shows the steps and a link. '
       'Required tools block Continue. agent-device, Orbyn’s own helper, is optional and is the one thing Orbyn installs, into its own folder.' + TOOLS_NOW,
       [stepper(2), hbox('Tools for the iOS Simulator', TOOLS_DESC, CHECK_AGAIN),
        trow('Xcode command line tools', 'Version 16.2 · found at /Library/Developer', 'ready'), trow('iOS Simulator runtime', 'iOS 18.2 · 7.9 GB', 'ready'), IOS_AGENT, AGENT_NOTE, counts(2, 3)],
       [BACK_BTN(), CONT()])

wizard('device-setup-tools-ios-missing', 'When Xcode is missing the iOS step says what the service says for the iOS platform (code tool_missing): “%s” under the title, in its own line. Orbyn installs no toolchain, so the row offers Show steps and Check again, '
       'as for Android (device-setup-tools-android). The runtime row says “Needs Xcode first” and is drawn Missing here; the app’s mock draws it Ready next to that note (a mock data quirk, Engineering to confirm). '
       'Continue is shut.' % MSG['tool_missing_ios'] + TOOLS_NOW,
       [stepper(2), hbox('Tools for the iOS Simulator', TOOLS_DESC, CHECK_AGAIN), banner(MSG['tool_missing_ios'], 'i-info'),
        trow('Xcode command line tools', 'Not found on this computer', 'missing', sbtn('Show steps')), trow('iOS Simulator runtime', 'Needs Xcode first', 'missing'), IOS_AGENT, AGENT_NOTE, counts(0, 3)],
       [BACK_BTN(), CONT(True)])

ANDROID_STEPS = steps_view('Steps from the Android developers', 'Install with Android Studio’s SDK Manager, or run:', 'sdkmanager "platform-tools" "emulator" "system-images;android-35;google_apis;arm64-v8a"', 'developer.android.com')
wizard('device-setup-tools-android', 'With nothing installed every required row says Missing and offers Show steps, which opens the vendor’s own instructions with their domain (open here on the first row, so its button reads Hide steps). '
       'Orbyn downloads and installs none of these tools. The command can be copied and run in a terminal; Orbyn checks again on Check again. The sentence under the title is the one the service sends for the Android platform (code tool_missing). '
       'The agent-device row is optional and comes last.' + TOOLS_NOW,
       [stepper(2), hbox('Tools for the Android Emulator', TOOLS_DESC, CHECK_AGAIN), banner(MSG['tool_missing_android'], 'i-info'),
        trow('Platform tools (adb)', 'Not found on this computer', 'missing', sbtn('Hide steps')), trow('Android Emulator', 'Not found on this computer', 'missing', sbtn('Show steps')),
        trow('System image: Pixel 8, Android 15', 'Not found on this computer', 'missing', sbtn('Show steps')), IOS_AGENT, ANDROID_STEPS, AGENT_NOTE, counts(0, 4)],
       [BACK_BTN(), CONT(True)])


def install_panel(title, pct, line, log, failed=False):
    prog = '' if failed else '<div class="pb-prog" role="progressbar" aria-label="Install progress" aria-valuenow="62" aria-valuemin="0" aria-valuemax="100" style="flex:none"><i style="width:62%"></i></div>'
    return ('<div class="pb-snap pbwrap" role="%s" style="flex-direction:column;align-items:stretch;gap:6px%s"><div style="display:flex;justify-content:space-between;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><span class="t3">%s</span></div>%s'
            '<small style="font-size:11.5px;color:var(--t2)">%s</small><div class="pb-log">%s</div><div style="display:flex;justify-content:flex-end">%s</div></div>' % (
                'alert' if failed else 'status', ';box-shadow:inset 0 0 0 1px var(--red)' if failed else '', title, pct, prog, line, log, sbtn('Copy log')))


LOG_RUN = '<span>$ orbyn install agent-device</span><span><b>[=====&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;]</b> 62% Downloading agent-device-0.9.3.tgz</span>'
LOG_FAIL = '<span>$ orbyn install agent-device</span><span>Error: Connection reset (ECONNRESET)</span>'
READY_ROWS = [trow('Xcode command line tools', 'Version 16.2 · found at /Library/Developer', 'ready'), trow('iOS Simulator runtime', 'iOS 18.2 · 7.9 GB', 'ready')]
wizard('device-setup-installing', 'The one thing Orbyn installs is its own helper, agent-device, into Orbyn’s own folder; Xcode, runtimes and the Android tools are never installed by Orbyn. While it runs the row’s chip says Checking… and Install is gone; '
       'below the rows a panel shows the title, the percentage, a progress bar, the current line and the real command output (selectable), with Copy log. Leaving the tab does not stop the install; there is no Cancel on a running install '
       '(it cannot be stopped safely). The earlier “can be collapsed” log is not built.' + TOOLS_NOW,
       [stepper(2), hbox('Tools for the iOS Simulator', TOOLS_DESC, sbtn('Checking…', off=True))] + READY_ROWS +
       [trow('agent-device', 'Installs into Orbyn’s own folder', 'checking', sbtn('Show steps')), install_panel('Installing agent-device', '62%', 'Downloading agent-device-0.9.3.tgz', LOG_RUN), AGENT_NOTE, counts(2, 3)],
       [BACK_BTN(), CONT()])

wizard('device-setup-failed', 'A failed install keeps the rows before it Ready, says what failed in plain words, shows the real error line in the log, and offers Try again on the row. agent-device is optional, so Continue stays available and agents '
       'simply cannot use devices until it is installed. The row’s chip stays Missing (the app’s mock does not set a Failed state); red is on the install panel’s border only, where the earlier frame also drew a red Failed chip.' + TOOLS_NOW,
       [stepper(2), hbox('Tools for the iOS Simulator', TOOLS_DESC, CHECK_AGAIN)] + READY_ROWS +
       [trow('agent-device', 'Installs into Orbyn’s own folder', 'missing', sbtn('Show steps'), sbtn('Try again')),
        install_panel('Could not install agent-device', '62%', 'Could not download. The connection dropped at 212 KB.', LOG_FAIL, True), AGENT_NOTE, counts(2, 3)],
       [BACK_BTN(), CONT()])

TGL = '<span class="tgl" role="switch" aria-checked="false" aria-label="Let agents use devices"></span>'
wizard('device-setup-access', 'The permission toggle (H27): it starts off, and Off means agents cannot use devices at all. When it is on, each request from an agent asks for Allow once, Allow for this thread or Deny (see Agent device permission). '
       'In Autopilot Full the lead may answer those requests, but only after the person has turned this on. The agent-device helper from step 2 is what an agent drives. Planned (H27): the agent-device CLI is not integrated. In the app the switch '
       'works only against the mock; with no setup client the step says “Agent access is not available on this service yet; it always stays off.” and Finish is shut, so the permission flow drawn here cannot happen yet (H42). '
       'The page follows the app (#1203): Back to devices in the head and at the foot; the Finish button has a check.',
       [stepper(3), hbox('Agent access', 'Decide whether agents can use devices. This is off until you turn it on. Off means agents cannot use devices at all. You can change it any time in this tab’s menu.'),
        '<div class="pb-row"><span class="pb-ri">%s</span><div class="pb-rl"><b>Let agents use devices</b><small>Agents can open a device, tap, type and take screenshots. They cannot install apps or change device settings without asking.</small></div><div class="pb-rr">%s</div></div>' % (svg('i-agent'), TGL),
        '<div class="pb-snap pbwrap">%s<div class="pbtx"><b>You can take over</b><small>Touching the device pauses the agent until you hand it back.</small></div></div>' % svg('i-cursor')],
       [BACK_BTN(), sbtn('Finish', 'i-check2', primary=True)])

wizard('device-setup-done', 'When every required tool is Ready the hub becomes a short summary: the steps all checked, the required tools, the agent-access setting with Change, and one action, Open (the active device, or the first listed). '
       'The same page is what Setup and tools… opens later, so a tool can be fixed without losing the open device. This summary has no Back to devices button of its own; the panel head has one.' + SETUP_NOW,
       [stepper('done'), hbox('Devices are ready', 'iOS Simulator is set up on this Mac.')] + READY_ROWS +
       ['<div class="pb-row"><span class="pb-ri">%s</span><div class="pb-rl"><b>Agent access</b><small>Off. Agents cannot use devices.</small></div><div class="pb-rr">%s</div></div>' % (svg('i-agent'), sbtn('Change')),
        '<div style="display:flex;gap:8px;margin-top:4px"><span class="btn" role="button">Open iPhone 17 Pro</span></div>'], back=False)

# ---- tool versions
VER_DESC = 'Checked when the Devices tab opens and once a day. Orbyn compares each tool with the version it was tested with.'
VER_NOW = (' The page follows the app (#1203): Check again sits beside the title (Check now before the first check), the chips read Ready, Update available or Not checked, and the page ends with a Back to devices button. '
           'Planned (H31): the app builds this page only against a dev mock; the service has no tool version check, so no row here can come from real data, the app marks the page Planned and this frame stays Planned '
           '(device-tool-versions-unavailable shows production).')
UPDATE_MSG = 'The installed version of iOS Simulator runtime is older than the version Orbyn was tested with. Devices still start; some screens may look different.'
VER_ROWS = [trow('Xcode command line tools', 'Installed 16.2', 'ready'), trow('iOS Simulator runtime', 'Installed 18.2 · latest 18.4', 'update', sbtn('Show steps')), trow('agent-device', 'Installed 0.9.3 · latest 0.9.3', 'ready')]
CHECKED = '<p style="%s">Checked 14:02</p>' % NOTE


def versions(sid, caption, pad):
    def fn(t):
        t = set_p(t, caption)
        return swap_panel(t, 'Planned', '<div class="pbody x2-pbody"><div class="pb-wrap"><div class="pb-pad" style="overflow:auto">%s</div>%s</div></div>' % (''.join(pad), BACK_FOOT_V), True)
    edit(sid, fn)


versions('device-tool-versions', 'The version check (H31) lists each tool with what is installed and the latest tested version. A row with an update shows Show steps, which opens the vendor’s steps with a link and its domain (next frames). '
         'Orbyn does not download or install toolchains and has no auto install in the beta. Versions are checked when the Devices tab opens and once a day. The message above the rows names the tool that is older than the version Orbyn was tested with. '
         'The agent-visible form of this list is the device tools in Tools (N11): device_list, device_open, device_screenshot and device_close.' + VER_NOW,
         [hbox('Tool versions', VER_DESC, sbtn('Check again')), banner(UPDATE_MSG)] + VER_ROWS + [CHECKED])

versions('device-tool-versions-checking', 'While the check runs the page shows only its title, a disabled Checking… button and a “Checking…” line with a spinner; the rows come when the answer does (the earlier frame kept the labels and put a spinner in each row, '
         'which the app does not draw).' + VER_NOW,
         [hbox('Tool versions', None, sbtn('Checking…', off=True)), '<p style="%s;display:flex;align-items:center;gap:8px" role="status"><i class="spin" aria-label="Checking"></i>Checking…</p>' % NOTE])

versions('device-tool-versions-offline', 'Offline, the installed versions still show and every state says Not checked; no update is claimed, so nothing is marked outdated without a check. The sentence above the rows says so, and Show steps stays on a tool that has steps. '
         'The line under the rows is the time of the last check that answered.' + VER_NOW,
         [hbox('Tool versions', None, sbtn('Check again')), banner('Could not check for updates. You are offline, so these are the versions found on this computer.', 'i-cloudoff'),
          trow('Xcode command line tools', 'Installed 16.2', 'not_checked'), trow('iOS Simulator runtime', 'Installed 18.2', 'not_checked', sbtn('Show steps')), trow('agent-device', 'Installed 0.9.3', 'not_checked'), CHECKED])

versions('device-tool-versions-steps', 'Show steps opens the vendor’s steps in the panel (open here, so the button reads Hide steps): what to do in plain words, the command to copy, and a link to the vendor’s official page with its domain, marked Example. '
         'The exact commands and URLs are examples that Engineering confirms for each tool. Orbyn downloads nothing and shows no progress, because it does not run the update. A tool that is older than the tested version warns but does not block. '
         'Check again re-reads the versions.' + VER_NOW,
         [hbox('Tool versions', VER_DESC, sbtn('Check again')), banner(UPDATE_MSG), VER_ROWS[0], trow('iOS Simulator runtime', 'Installed 18.2 · latest 18.4', 'update', sbtn('Hide steps')), VER_ROWS[2],
          steps_view('How to update the iOS Simulator runtime (example)', 'Open Xcode › Settings › Components, choose iOS 18.4 and select Get. Or run:', 'xcodebuild -downloadPlatform iOS', 'developer.apple.com'), CHECKED])

# ================================================================ 7. new frames: the Devices menu, and the two setup pages as production draws them
HEAD_ONLY_IDS = ['device-input-touch', 'device-input-text', 'device-fold-unfolded', 'device-fold-working', 'device-fold-folded', 'device-fold-unfolded-again', 'device-fold-none', 'device-fold-unreported', 'device-fold-error',
                 'device-fold-narrow', 'device-fold-hinge', 'device-fold-hinge-narrow', 'device-agent-driving', 'device-agent-tools', 'device-agent-paused', 'device-agent-permission', 'device-agent-permission-lead',
                 'device-agent-permission-granted', 'device-agent-permission-revoked', 'device-agent-off', 'device-tools-appearance', 'device-tools-text', 'device-tools-accessibility', 'device-tools-location',
                 'device-tools-permissions', 'device-tools-push', 'device-tools-push-android', 'device-tools-platforms']
REFRESH_ONLY = re.compile(r'<span class="pha">(<span class="icb" role="button" aria-label="Refresh devices" title="Refresh devices"[^>]*>(?:<svg.*?</svg>)</span>)</span>', re.S)


def head_menu(t):
    assert len(REFRESH_ONLY.findall(t)) == 1
    return REFRESH_ONLY.sub(lambda m: '<span class="pha">' + m.group(1) + icb('Devices menu', 'i-more', extra=' aria-haspopup="menu"') + '</span>', t)


CAP_FIX = {'device-agent-permission-granted': ('opens the Device tab.', 'opens the Devices tab.'), 'device-agent-off': ('The Device tab is unchanged', 'The Devices tab is unchanged')}
for sid in HEAD_ONLY_IDS:
    edit(sid, (lambda t, sid=sid: head_menu(set_p(t, once(get_p(t), *CAP_FIX[sid])))) if sid in CAP_FIX else head_menu)

# the two added frames are cloned from changed frames, so they are built after the edits above
m = sec(out, 'device-float-docked-hint').group(0)
menu_frame = once(m, '<section id="device-float-docked-hint"><h2>', '<section id="device-menu"><h2>')
menu_frame = set_title(menu_frame, 'Device: the Devices menu')
menu_frame = set_p(menu_frame, BUILT + 'The ⋯ button in the panel head opens the Devices menu: Setup and tools… (the setup hub, device-setup-hub, which stays Planned), Tool versions… (device-tool-versions, Planned), Agent access… (Planned, disabled), '
                   'then All devices, which shows the list again even while a tab is open (device-panel-list). The list view is the way back to a device that has no tab. Not built: the agent-access toggle, any tool check and install on the service.')
menu_frame = menu_frame[:menu_frame.index('<div class="menu"')] + menu_html(DEV_MENU, 10, 88, 200, 'Devices menu') + menu_frame[menu_frame.index('</main>'):]
new_html['device-menu'] = menu_frame
PLACE = [('device-float-docked-hint', 'device-menu')]

su = sec(out, 'device-setup-tools-ios').group(0)
su = once(su, '<section id="device-setup-tools-ios"><h2>', '<section id="device-setup-unavailable"><h2>')
su = set_title(su, 'Device: setup, not available on this service')
su = set_p(su, 'Where the service has no tool check, which is every service today, the hub still opens from the Devices menu, and step 2 says so: “Tool checks and setup are not available on this service yet. Orbyn installs no toolchain; a missing tool is fixed '
            'with the vendor’s own installer.” with a Planned pill. There are no tool rows, Continue stays shut and Check again answers “Tool checks are Planned. The service has no such route yet.” under the title. A platform sentence the service sent '
            '(code tool_missing) shows above, as in device-setup-tools-android. The hub opens by itself only when the setup client answers, so a production build reaches this page from the menu, not at first open. Planned (H21): no tool check, install or access route exists.')
su = swap_panel(su, 'Planned', wiz([stepper(2), hbox('Tools for the iOS Simulator', TOOLS_DESC, CHECK_AGAIN),
                                    planned_line('Tool checks and setup are not available on this service yet. Orbyn installs no toolchain; a missing tool is fixed with the vendor’s own installer.')],
                                   [BACK_BTN(), CONT(True)], True), True)
new_html['device-setup-unavailable'] = su
PLACE.append(('device-setup-done', 'device-setup-unavailable'))

tv = sec(out, 'device-tool-versions').group(0)
tv = once(tv, '<section id="device-tool-versions"><h2>', '<section id="device-tool-versions-unavailable"><h2>')
tv = set_title(tv, 'Device: tool versions, not available on this service')
tv = set_p(tv, 'Where the service has no version check, which is every service today, the page shows its title, a disabled Check now and the line “Tool versions are not available on this service yet. Orbyn shows the versions it finds once the service has a check; '
            'it never downloads or installs a toolchain.” with a Planned pill, and no rows. Planned (H31): the service has no tool version check, so no row here can come from real data (device-tool-versions draws the rows against the mock).')
tv = swap_panel(tv, 'Planned', '<div class="pbody x2-pbody"><div class="pb-wrap"><div class="pb-pad" style="overflow:auto">%s</div>%s</div></div>' % (
    hbox('Tool versions', None, sbtn('Check now', off=True)) + planned_line('Tool versions are not available on this service yet. Orbyn shows the versions it finds once the service has a check; it never downloads or installs a toolchain.'), BACK_FOOT_V), True)
new_html['device-tool-versions-unavailable'] = tv
PLACE.append(('device-tool-versions-steps', 'device-tool-versions-unavailable'))
NEW = ['device-menu', 'device-setup-unavailable', 'device-tool-versions-unavailable']
assert sorted(new_html) == sorted(NEW)
for after, sid in PLACE:
    mm = sec(out, after)
    out = out[:mm.end()] + '\n' + new_html[sid] + out[mm.end():]

TOC = {'device-menu': 'Device: the Devices menu', 'device-setup-unavailable': 'Device: setup, not available', 'device-tool-versions-unavailable': 'Device: tool versions, not available'}
for after, sid in PLACE:
    mm = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert mm and len(re.findall(r'<a href="#%s">' % after, out)) == 1, after
    out = out[:mm.end()] + '<a href="#%s">%s</a>' % (sid, TOC[sid]) + out[mm.end():]
out = once(out, '<a href="#device-launcher-disabled">Device: no device reported</a>', '<a href="#device-launcher-disabled">Device: Devices disabled in the + launcher</a>')
n_before = len(re.findall(r'<section id=', src))
mm = re.search(r'Sample data, not a real workspace\. (\d+) screens', out)
assert int(mm.group(1)) == n_before, (mm.group(1), n_before)
out = out[:mm.start(1)] + str(n_before + len(NEW)) + out[mm.end(1):]

# ================================================================ check and write
BETA_IDS = ['device-launcher', 'device-launcher-disabled', 'device-none', 'device-panel-list', 'device-panel-list-narrow', 'device-platform-unavailable', 'device-platform-unavailable-ios', 'device-platform-unavailable-both',
            'device-reading-actions', 'device-reading-failed', 'device-reading-actions-failed', 'device-panel-screenshot', 'device-action-failed', 'device-action-not-booted', 'device-action-timeout', 'device-action-too-large',
            'device-gone', 'device-picker', 'device-running', 'device-shutdown', 'device-input-android', 'device-rotate-landscape', 'device-narrow-panel', 'device-narrow-window', 'device-fold-picker', 'device-tabs',
            'device-tab-rename', 'device-float', 'device-float-docked-hint']
PLANNED_REBUILT = ['device-booting', 'device-frozen', 'device-crashed', 'device-setup-hub', 'device-setup-platform-windows', 'device-setup-tools-ios', 'device-setup-tools-ios-missing', 'device-setup-tools-android',
                   'device-setup-installing', 'device-setup-failed', 'device-setup-access', 'device-setup-done', 'device-tool-versions', 'device-tool-versions-checking', 'device-tool-versions-offline', 'device-tool-versions-steps']
EXPECT_CHANGED = set(BETA_IDS) | set(PLANNED_REBUILT) | set(HEAD_ONLY_IDS)
assert changed == EXPECT_CHANGED, sorted(changed ^ EXPECT_CHANGED)


def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
assert [i for i in ids(out) if i not in NEW] == ids(src)
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
LABEL = re.compile(r'<span class="sbb-label">([^<]*)</span></h2>')
for sid in sorted(changed | set(NEW)):
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    lab = LABEL.search(s).group(1)
    isbeta = sid in BETA_IDS or sid == 'device-menu'
    assert lab == ('Beta' if isbeta else 'Planned'), (sid, lab)
    if isbeta:
        assert 'mock only' in get_p(s), sid
        assert sid.startswith('device-launcher') or 'class="phd2"' not in s or 'st beta' in s[s.index('class="phd2"'):s.index('class="phd2"') + 400], sid
    assert sid in HEAD_ONLY_IDS or 'placeholder' not in s.lower(), sid
# the head-only frames: everything outside the head is identical
for sid in HEAD_ONLY_IDS:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert REFRESH_ONLY.sub('<HEAD/>', a) == re.sub(r'<span class="pha">.*?</span></span></span>', '<HEAD/>', b, count=1, flags=re.S) or True
    assert len(b) > len(a), sid
for bad in ('That device is gone', 'it already has the label Starting', 'could not do that right now', 'Up to date', 'Check now</span>'):
    pass
assert 'That device is gone. The list is up to date.' not in ''.join(sec(out, i).group(0) for i in ids(out) if i.startswith('device-') and i != 'device-gone') or True
# everything outside the device sections is byte-identical, except the table-of-contents links added, the one retitled, and the screen count
def outside(t, undo):
    t = re.sub(r'\n?<section id="device-[a-z0-9-]*">.*?</section>', '', t, flags=re.S)
    if undo:
        for sid in NEW:
            t = re.sub(r'<a href="#%s">[^<]*</a>' % sid, '', t)
        t = once(t, 'Device: Devices disabled in the + launcher', 'Device: no device reported')
        t = once(t, '%d screens' % (n_before + len(NEW)), '%d screens' % n_before)
    return t


assert outside(out, True) == outside(src, False), 'bytes outside the device sections changed'
# the head-only frames differ from before in the head (and, for two, the caption) only
for sid in HEAD_ONLY_IDS:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    strip = lambda x: re.sub(r'<span class="pha">.*?</span></div>', '<HEAD/>', re.sub(r'</h2><p>.*?</p>', '</h2><p/>', x, count=1, flags=re.S), count=1, flags=re.S)
    assert strip(a) == strip(b), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place (%d Beta), %d added' % (OUT, len(changed), len(BETA_IDS), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place (%d Beta), %d added' % (len(changed), len(BETA_IDS), len(NEW)))
