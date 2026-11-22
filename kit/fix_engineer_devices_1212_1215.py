#!/usr/bin/env python3
"""Engineer page: the Device frames follow orbyn-engineering #1212 (Devices phase 3: tools drawer H26, agent permission H27) and #1215 (Devices phase 2: live screen, input, agent driving, frozen and crashed overlays).
Code decides behaviour, the frames decide look. Read with `git show origin/main:<path>` (app f395517c6) from web/src/features/devices (tools/, agent/, DeviceView.tsx, DevicesLivePreview.tsx, DevicesToolsPreview.tsx, planned.ts), web/mock/devices.ts.
All of this is Planned: every piece is drawn only against the Planned clients and their dev-only mock (production answers null and draws the Planned note), so no frame here is Beta.
Idempotent: does nothing once device-tools-unavailable exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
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


if 'id="device-tools-unavailable"' in out:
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



# ================================================================ frame plumbing (new in this pass)
changed = set()
new_html = {}


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    assert sid not in changed, sid
    changed.add(sid)


def swap_keep(t, inner):
    """Replace the panel head and body (up to the end of the aside) and keep the thread and everything else as it is."""
    i = t.index('<div class="phd2">')
    j = t.index('</aside>', i)
    return t[:i] + head('Planned') + inner + t[j:]


def get_p(t):
    return re.search(r'<section id="[^"]*"><h2>.*?</h2><p>(.*?)</p>', t, re.S).group(1)


def set_p(t, text):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + text + t[m.end(2):]


def set_title(t, title):
    m = re.search(r'(<section id="[^"]*"><h2>)(.*?)(<span class="sbb-label">|</h2>)', t, re.S)
    return t[:m.start(2)] + title + t[m.end(2):]


def dsvg(i, px=14):
    return '<svg class="ic sm" aria-hidden="true" style="width:%dpx;height:%dpx"><use href="#%s"/></svg>' % (px, px, i)


# ---------------------------------------------------------------- the drawer (web/src/features/devices/tools/DeviceTools.tsx, ToolsContent.tsx, DeviceToolsPlatforms.tsx, tools.css)
TABS = [('Appearance', 'i-sun'), ('Text', 'i-text'), ('Accessibility', 'i-eye'), ('Location', 'i-pin'), ('Permissions', 'i-shield'), ('Push', 'i-bell')]
IBTN = 'width:26px;height:26px'


def ibtn(label, icon):
    return '<span class="icb" role="button" aria-label="%s" title="%s" style="%s">%s</span>' % (label, label, IBTN, dsvg(icon))


def drawer(tab, body_html, view='tools'):
    """The drawer over the bottom of the panel: [six tab icons][spacer][title][Info][Close X]; in the platform view [spacer][Platforms][Back to tools][Close X]."""
    if view == 'tools':
        tabs_h = ''.join('<span class="%s" role="tab" aria-selected="%s" aria-label="%s" title="%s">%s</span>' % (
            'on' if name == tab else '', 'true' if name == tab else 'false', name, name, dsvg(ic)) for name, ic in TABS)
        mid = '<span class="pb-sp"></span><b class="pb-dn">%s</b>%s' % (tab, ibtn('What each platform can do', 'i-info'))
    else:
        tabs_h = ''
        mid = ('<span class="pb-sp"></span><b class="pb-dn">Platforms</b><i role="button" style="font-style:normal;padding:2px 4px;margin-right:2px;color:var(--t3);font-size:12px;white-space:nowrap">Back to tools</i>')
    return ('<div class="pb-drawer" role="region" aria-label="Device tools" style="max-height:72%%;overflow:auto"><div class="pb-dtabs" role="tablist" aria-label="Device tools tabs">%s%s%s</div><div class="pb-dc">%s</div></div>'
            % (tabs_h, mid, ibtn('Close tools', 'i-x'), body_html))


VERIFY = '<div style="display:flex;align-items:center;gap:8px;margin-bottom:2px"><span class="st "><i class="sd"></i>Not verified</span><span class="t3" style="font-size:11.5px">Not seen on a real device yet</span></div>'


def prow(label, small, right='', icon=None):
    ic = ('<span class="pb-ri">%s</span>' % dsvg(icon)) if icon else ''
    return '<div class="pb-row">%s<div class="pb-rl"><b>%s</b>%s</div>%s</div>' % (ic, label, ('<small>%s</small>' % small) if small else '', ('<div class="pb-rr">%s</div>' % right) if right else '')


def seg(label, items, pressed=None, off=()):
    bs = []
    for n, it in enumerate(items):
        on = it == pressed
        st = 'display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:6px;font-size:11.5px;' + ('background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)' if on else 'color:var(--t3)') + (';opacity:.6' if it in off else '')
        bs.append('<span role="button" aria-pressed="%s"%s style="%s">%s</span>' % ('true' if on else 'false', ' aria-disabled="true"' if it in off else '', st, it))
    return '<span role="group" aria-label="%s" style="display:inline-flex;align-items:center;gap:1px;padding:2px;border-radius:8px;background:var(--raise);flex:none">%s</span>' % (label, ''.join(bs))


def switch(label, on, off=False):
    return '<span class="tgl%s" role="switch" aria-checked="%s"%s aria-label="%s"%s></span>' % (' on' if on else '', 'true' if on else 'false', ' aria-disabled="true"' if off else '', label, ' style="opacity:.45"' if off else '')


def select(label, text, off=False):
    return ('<span role="combobox" aria-label="%s"%s style="display:inline-flex;align-items:center;gap:6px;max-width:170px;box-sizing:border-box;padding:4px 6px 4px 8px;border:1px solid var(--line2);border-radius:6px;background:var(--main);color:var(--t1);font-size:12px%s">%s%s</span>'
            % (label, ' aria-disabled="true"' if off else '', ';opacity:.55' if off else '', text, dsvg('i-down', 12)))


NOTE_LINE = 'margin:0;color:var(--t3);font-size:12px;overflow-wrap:anywhere'


def pane_appearance():
    return VERIFY + prow('Appearance', 'The device’s own setting', seg('Appearance', ['Light', 'Dark'], 'Light')) + prow('Increase contrast', '', switch('Increase contrast', False)) + prow('Reduce motion', '', switch('Reduce motion', False))


def pane_text():
    return VERIFY + prow('Text size', 'Large · step 4 of 12', seg('Text size', ['−', 'Default', '+'])) + prow('Bold text', '', switch('Bold text', False))


ELEM = [('Sign in · Button', 'Label “Sign in”, enabled, 192 × 32'), ('Email · Text field', 'Label “Email”, empty')]


def pane_accessibility(selected=None):
    rows = ''.join('<div class="pb-row"%s><span class="pb-ri">%s</span><div class="pb-rl"><b>%s</b><small>%s</small></div></div>' % (
        ' style="background:var(--sel)"' if selected == n else '', dsvg('i-eye'), a, b) for n, (a, b) in enumerate(ELEM))
    return VERIFY + prow('Show elements', 'Outline every element the device exposes', switch('Show elements', True)) + rows


def pane_accessibility_off():
    return VERIFY + prow('Show elements', 'Outlines need a live screen.', switch('Show elements', False, True)) + '<p role="status" style="%s;padding:8px 2px 0">No screen is live.</p>' % NOTE_LINE


def pane_location():
    return (VERIFY + prow('Place', 'Used by maps and location APIs on the device', select('Place', 'Berlin, Germany'))
            + prow('Coordinates', '', '<span role="textbox" aria-label="Coordinates" style="display:inline-flex;align-items:center;width:128px;box-sizing:border-box;padding:4px 6px;border:1px solid var(--line2);border-radius:6px;background:var(--main);color:var(--t1);font-size:12px;font-variant-numeric:tabular-nums">52.5200, 13.4050</span><span class="ghost sm" role="button">Set</span>'))


def pane_permissions():
    rows = [('Camera', 'Acme · asked once', 'Ask'), ('Notifications', 'Acme', 'Allow'), ('Location', 'Acme', 'Deny')]
    return VERIFY + ''.join(prow(n, a, seg(n + ' permission', ['Ask', 'Allow', 'Deny'], p)) for n, a, p in rows)


PAYLOAD = '{ "aps": { "alert": { "title": "Order shipped", "body": "Arrives Friday" } } }'


def pane_push():
    return (VERIFY + '<div role="textbox" aria-multiline="true" aria-label="Notification payload" style="width:100%%;box-sizing:border-box;min-height:84px;padding:4px 6px;border:1px solid var(--line2);border-radius:6px;background:var(--main);color:var(--t1);font-family:var(--mono);font-size:11.5px;line-height:1.6;overflow-wrap:anywhere">%s</div>'
            '<div style="display:flex;align-items:center;gap:8px;margin-top:4px">%s<span class="pb-sp"></span><span class="btn sm" role="button">Send</span></div>' % (PAYLOAD, select('App', 'Acme')))


def pane_push_android():
    return (VERIFY + prow('Push notification', 'Sending a test notification to the app', '<span class="t3" style="font-size:12px;white-space:nowrap">Not available on Android</span>', 'i-bell')
            + '<div style="display:flex;align-items:center;gap:8px;margin-top:4px">%s<span class="pb-sp"></span><span class="btn sm dis" role="button" aria-disabled="true">Send</span></div>' % select('App', 'Acme', True))


def pane_planned():
    return ('<div role="status" style="display:flex;align-items:flex-start;gap:8px;padding:8px 0"><span class="st planned" style="flex:none"><i class="sd"></i>Planned</span>'
            '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Device tools are Planned. The service has no tools route yet, so Orbyn cannot change this device’s appearance, text, accessibility, location, permissions or push. The Not verified labels stay until that contract exists.</p></div>')


PLAT = [('Appearance', 'Light and Dark, content size', 'i-sun', 'iOS · Not verified', 'Android · Not verified'),
        ('Text size', 'Dynamic Type or font scale', 'i-text', 'iOS · Not verified', 'Android · Not verified'),
        ('Accessibility', 'Outline elements and read the tree', 'i-eye', 'iOS · Not verified', 'Android · Not verified'),
        ('Location', 'A simulated place', 'i-pin', 'iOS · Not verified', 'Android · Not verified'),
        ('Permissions', 'Grant, deny and reset per app', 'i-shield', 'iOS · Not verified', 'Android · Not verified'),
        ('Push', 'A test notification', 'i-bell', 'iOS · Not verified', 'Not available on Android'),
        ('Hardware keys', 'Back and Recents', 'i-phone', 'Not available on iOS', 'Android · Not verified')]


def pane_platforms():
    def st(x):
        return '<span style="font-size:12px;white-space:nowrap;color:%s">%s</span>' % ('var(--t3)' if x.startswith('Not available') else 'var(--t2)', x)
    rows = ''.join('<div class="pb-row"><span class="pb-ri">%s</span><div class="pb-rl"><b>%s</b><small>%s</small></div><div style="display:flex;flex:none;flex-direction:column;align-items:flex-end;gap:3px">%s%s</div></div>' % (dsvg(ic), n, note, st(i), st(a))
                   for n, note, ic, i, a in PLAT)
    return ('<div style="display:flex;flex-direction:column;gap:8px"><div><h3 style="margin:0;font-size:13px;font-weight:600;color:var(--t1)">Device tools by platform</h3>'
            '<p style="margin:3px 0 0;color:var(--t3);font-size:12px;line-height:1.5">Not verified means Orbyn has not yet seen this work on a real device.</p></div><div style="display:flex;flex-direction:column">%s</div></div>' % rows)


def planned_row(open_trigger=False):
    pills = ''.join('<span class="st planned" style="height:20px">%s · Planned</span>' % n for n in ['Live screen', 'Record', 'Type text'])
    trig = '<span class="st planned" role="button" aria-expanded="%s" aria-label="Device tools" style="height:20px%s">Device tools · Planned</span>' % (
        'true' if open_trigger else 'false', ';background:var(--sel);color:var(--t1)' if open_trigger else '')
    return '<div style="display:flex;flex-wrap:wrap;gap:6px">%s%s</div>' % (pills, trig)


def with_drawer(inner_body, drawer_html):
    assert inner_body.endswith('</div></div>')
    return inner_body[:-len('</div>')] + drawer_html + '</div>'


def tools_panel(drawer_html, android=False):
    name = 'Pixel 8' if android else 'iPhone 16'
    shell = device_view([name], name, 'Running', NO_SHOT, toolbar('android' if android else 'ios'), orientation='Portrait', extra=planned_row(True), planned=False)
    return with_drawer(body(shell), drawer_html)


TOOLS_TAIL = (' Planned (H26, #1212): the drawer is built against the Planned client and its dev-only mock. In production it reads nothing and draws one Planned note (device-tools-unavailable), so no control here works outside the preview. '
              'Every pane carries Not verified until Engineering checks it against simctl and adb. The Info button beside Close tools shows what each platform can do in place of the tools, with a Back to tools link (device-tools-platforms). '
              'The panel behind is the built one: tab row, bar, the stage’s Planned note, the toolbar and the Planned pills; Device tools · Planned is the pill that opens the drawer, drawn open here.')


def tools_frame(sid, caption, tab, pane, android=False, view='tools'):
    def fn(t):
        t = set_p(t, caption + TOOLS_TAIL)
        return swap_keep(t, tools_panel(drawer(tab, pane, view), android))
    edit(sid, fn)


tools_frame('device-tools-appearance', 'Device tools open as a drawer over the bottom of the Devices panel. Appearance sets the simulated device to Light or Dark and has two switches, Increase contrast and Reduce motion; it changes the device, not Orbyn. '
            'Each change is one write and the controls are disabled while it runs; a failed write shows its sentence in red under the controls.', 'Appearance', pane_appearance())
tools_frame('device-tools-text', 'Text size changes the device’s Dynamic Type or font scale in steps, and the row names the current one (“Large · step 4 of 12”). − and + move one step (− is disabled at the first step, + at the last); Default sets a quarter of the way up '
            '(step 3 of 12) and is marked only when the device is on it. Bold text is a switch. The device re-lays out at once so wrapping and clipping can be checked.', 'Text', pane_text())
tools_frame('device-tools-accessibility', 'Accessibility shows what the device exposes to assistive tools: a Show elements switch (“Outline every element the device exposes”) and one row for each element the device lists, with its role and detail. Choosing a row marks it. '
             'The app records the switch and lists the elements; it does not draw outlines over the screen, and the stage keeps its Planned note (the outlines come with the live screen, and device-tools-accessibility-no-screen draws the switch with no screen).', 'Accessibility', pane_accessibility())
tools_frame('device-tools-location', 'Location sets a fixed place for the device: a Place list that starts with None, and Coordinates with a Set button. Picking a place sends it with its coordinates, and None clears them. The place is simulated; the person’s real location is never used.', 'Location', pane_location())
tools_frame('device-tools-permissions', 'Permissions lists each permission the app on the device asked for (here Camera, Notifications and Location for Acme), with Ask, Allow and Deny. Ask resets the permission so the app asks again; “asked once” says it already has. '
              'Agents change these only when Agent access allows it.', 'Permissions', pane_permissions())
tools_frame('device-tools-push', 'Push sends a test notification to an app on the device: a payload editor for the JSON (up to 4,000 characters), an App list and Send. In production a send answers “Sending a test notification is Planned. The service has no such route yet.” in red under the editor; '
            'the platform’s own error line shows there too.', 'Push', pane_push())
tools_frame('device-tools-push-android', 'On an Android device the Push tab says “Not available on Android” and offers nothing to send: the push test goes through the iOS Simulator’s own tool. The App list and Send are disabled, the tab stays so the person sees why, and the other tabs keep working.', 'Push', pane_push_android(), android=True)
tools_frame('device-tools-platforms', 'The Info button (“What each platform can do”) swaps the drawer body for the platform table; it is not a popover. The tab icons go away, the title reads Platforms, a Back to tools link replaces Info and Close tools stays. '
            'Each row names a tool with its note and says per platform Not verified or “Not available on iOS” or “Not available on Android” (Push on Android, Hardware keys on iOS). The table is what the tabs promise, not a claim that any of it works.', 'Platforms', pane_platforms(), view='platforms')

# ---- new: the outlines state without a screen (Planned, built after phase 2 live screen), and production's Planned drawer
m = sec(out, 'device-tools-accessibility').group(0)
nos = once(m, '<section id="device-tools-accessibility"><h2>', '<section id="device-tools-accessibility-no-screen"><h2>')
nos = set_title(nos, 'Device tools: accessibility with no live screen')
nos = set_p(nos, 'Planned (H26): outlines with no live screen, built after phase 2’s live screen in a follow-up PR; the app does not draw this yet. With no screen to outline the Show elements switch keeps its label and is disabled, off and dimmed, and the line under the label gives the reason, '
            '“Outlines need a live screen.” The list under it is one muted line, “No screen is live.” The switch turns itself off when the screen goes away. The rest of the drawer, the panel and the Not verified label are as in device-tools-accessibility.')
nos = swap_keep(nos, tools_panel(drawer('Accessibility', pane_accessibility_off())))
new_html['device-tools-accessibility-no-screen'] = nos

m = sec(out, 'device-tools-accessibility').group(0)
una = once(m, '<section id="device-tools-accessibility"><h2>', '<section id="device-tools-unavailable"><h2>')
una = set_title(una, 'Device tools: not available on this service')
una = set_p(una, 'Planned (H26): what production draws today. The service has no tools route, so the drawer reads the Planned client, which answers nothing, and the body is one Planned pill with “Device tools are Planned. The service has no tools route yet, so Orbyn cannot change this device’s appearance, text, '
            'accessibility, location, permissions or push. The Not verified labels stay until that contract exists.” and no control. The six tab icons, the title, the Info button and Close tools are drawn, and Orbyn’s own appearance is never touched. '
            'device-tools-appearance and its siblings draw the same drawer against the dev-only mock.')
una = swap_keep(una, tools_panel(drawer('Appearance', pane_planned())))
new_html['device-tools-unavailable'] = una


# ================================================================ H27: agent permission (the panel is the built one; the thread stays the design's own)
H27_TAIL = (' Planned (H27, #1212 and #1215): this exists only against the Planned client and its dev-only mock. Production answers nothing, so agent access always resolves off and no request, chip or driving agent can appear until the agent-device CLI is integrated (H42). '
            'The thread is the design’s own (the preview draws a stand-in thread); the Devices panel beside it is the built one: tab row, bar, the stage’s Planned note, toolbar and Planned pills.')


def h27_panel():
    return body(device_view(['iPhone 16'], 'iPhone 16', 'Running', NO_SHOT, toolbar('ios'), orientation='Portrait', planned=True))


def cut_tail(cap, marker='Planned (H27)'):
    i = cap.index(marker)
    return cap[:i].rstrip()


def h27(sid, fix=None, caption=None):
    def fn(t):
        cap = caption if caption is not None else cut_tail(get_p(t))
        t = set_p(t, cap + H27_TAIL)
        if fix:
            t = fix(t)
        return swap_keep(t, h27_panel())
    edit(sid, fn)


h27('device-agent-permission')
h27('device-agent-permission-lead')


def chip_fix(t):
    old = '<span class="pillx" style="margin-left:6px" title="Claude Code · this thread"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg> Device</span>'
    new = ('<span class="pillx" role="button" aria-label="Device" title="Claude Code · this thread" style="margin-left:6px;height:20px;padding:0 7px;gap:4px;border:1px solid var(--line);font-weight:600">'
           '<i aria-hidden="true" style="width:5px;height:5px;border-radius:50%;background:var(--green);display:inline-block"></i>' + svg('i-phone', 'ic xs') + 'Device</span>')
    return once(t, old, new)


h27('device-agent-permission-granted', fix=chip_fix)
h27('device-agent-permission-revoked')
h27('device-agent-off')

# ================================================================ #1215: the live screen, input and the agent that drives (DeviceView.tsx, devices.css, DevicesLivePreview.tsx)
KB = re.search(r'<div class="pb-kb">.*?</div>', sec(src, 'device-input-text').group(0), re.S).group(0)
assert KB.count('<span>') == 28
KB = KB.replace('<div class="pb-kb">', '<div class="pb-kb" style="height:96px;gap:4px 3px;padding:6px">').replace('<span>', '<span style="width:12px;height:22px">')


def lphone(name, extra='', email='Email', focus=False):
    f = '<span class="pb-f" style="color:var(--t1);border-color:var(--t1)">%s</span>' % email if focus else '<span class="pb-f">Email</span>'
    return ('<div class="pb-phone" role="img" aria-label="Live screen of %s" style="width:172px;height:352px;border-radius:26px;flex:none"><div class="pb-app"><div class="pb-sb"><span>9:41</span><span class="pb-ind"></span></div>'
            '<div class="pb-ttl">Sign in</div>%s<span class="pb-f">Password</span><span class="pb-b">Sign in</span><span class="pb-lnk">Forgot your password?</span></div>%s<span class="pb-home"></span></div>' % (name, f, extra))


RING = '<span aria-hidden="true" style="position:absolute;left:124px;top:248px;width:26px;height:26px;margin:-13px 0 0 -13px;box-sizing:border-box;border:1.5px solid var(--t1);border-radius:50%"><i style="position:absolute;left:9px;top:9px;width:5px;height:5px;border-radius:50%;background:var(--t2)"></i></span>'
CURSOR = '<span aria-hidden="true" style="position:absolute;left:104px;top:106px;width:14px;height:14px;margin:-7px 0 0 -7px;box-sizing:border-box;border:2px solid var(--main);border-radius:50%;background:var(--t1);box-shadow:0 0 0 1px var(--t1)"></span>'


def agent_bar(text, button, paused=False):
    return ('<div role="status" style="position:absolute;left:8px;right:8px;bottom:8px;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 8px;border:1px solid %s;border-radius:8px;background:var(--main);font-size:12px;color:var(--t1);box-shadow:0 6px 18px rgba(0,0,0,.12)">'
            '<span style="min-width:0;overflow-wrap:anywhere">%s</span><span class="ghost sm" role="button" style="flex:none">%s</span></div>' % ('var(--amber-line)' if paused else 'var(--line2)', text, button))


def live_stage(phone, overlay=''):
    return '<div style="position:relative;display:flex;align-items:center;justify-content:center;min-height:120px;padding:8px;box-sizing:border-box;border:1px solid var(--line);border-radius:8px;overflow:hidden">%s%s</div>' % (phone, overlay)


FORM = ('<div style="display:flex;align-items:center;gap:6px"><span role="textbox" aria-label="Text to type" style="flex:1;min-width:0;padding:6px 8px;border:1px solid var(--line2);border-radius:6px;background:var(--main);color:var(--t1);font-size:12px">user@example.com</span>'
        '<span class="btn sm" role="button">Send</span></div>')


def live_panel(name, stage, typing=False, dim=False):
    tb = toolbar('ios')
    if dim:
        tb = once(tb, 'style="display:flex', 'style="opacity:.55;display:flex')
    tt = ('<div style="display:flex;justify-content:flex-end"><span class="ghost sm" role="button" aria-pressed="%s"%s>Type text</span></div>' % ('true' if typing else 'false', ' style="background:var(--sel);color:var(--t1)"' if typing else ''))
    return body(tabs([name]) + view(bar(name, 'Running'), stage, tt, FORM if typing else '', tb, PLANNED_ROW))


def live(sid, name, stage, caption, typing=False, dim=False, fix=None):
    def fn(t):
        t = set_p(t, caption)
        if fix:
            t = fix(t)
        return swap_keep(t, live_panel(name, stage, typing, dim))
    edit(sid, fn)


LIVE_TAIL = (' The screen, its input and the agent are Planned: the app asks a Planned client for frames, and in production that answers nothing, so the stage keeps “No screenshot yet. The live screen is Planned.” while Screenshot, Rotate, the Android buttons, Power off and the fold controls keep working (device-running). '
             'Only the dev-only mock supplies frames. The screen here is a sketch. The built toolbar and the Planned pills sit under it; the tab row, bar and stage follow the app (#1203, #1215).')

live('device-input-touch', 'iPhone 17 Pro', live_stage(lphone('iPhone 17 Pro', RING)),
     'Planned (H22, H23): touch, swipe and scroll. A press shorter than 2% of the screen is a tap, a longer one a swipe, and the wheel scrolls; each is sent in fractions of the screen, and a ring marks the press for a moment (drawn here at rest on the sketch). '
     'A refusal shows “Touch, swipe and scroll are Planned. The service has no live screen yet.” in red under the stage. Type text sits right-aligned under the screen. On iOS Rotate and Home stay disabled and marked Planned; Android has Back, Home and Recents, Rotate, Screenshot and Power off (device-input-android). '
     'Power off shuts the device down at once, without a confirmation. Orbyn adds none of the Simulator’s own shortcuts.' + LIVE_TAIL)


def kb_fix(t):
    return t


live('device-input-text', 'iPhone 16', live_stage(lphone('iPhone 16', KB, 'user@example.com', True)),
     'Planned (H22, H23): Type text opens a field under the toolbar of the live screen (the button is pressed while it is open): a text box with the placeholder “Text to type” and Send. What is typed goes into the focused field on the device; Return sends Enter. '
     'The device’s own keyboard shows when a field is focused. The button only exists while a screen is live, and a send in production answers “Typing on a device is Planned. The service has no such action yet.” in red.' + LIVE_TAIL, typing=True)

live('device-agent-driving', 'iPhone 16', live_stage(lphone('iPhone 16', CURSOR), agent_bar('Claude Code is using this device', 'Take over')),
     'While an agent drives, the live screen shows its cursor, a bar at the bottom of the screen says “Claude Code is using this device” with Take over, and the toolbar is dimmed. Touching the screen or choosing Take over pauses the agent (device-agent-paused). '
     'The agent’s own screenshots and taps are listed in the thread.' + H27_TAIL, dim=True)

live('device-agent-paused', 'iPhone 16', live_stage(lphone('iPhone 16', ''), agent_bar('Paused. You are in control.', 'Hand back', True)),
     'Touching the device or choosing Take over pauses the agent. The bar at the bottom of the screen says “Paused. You are in control.” with Hand back, and the toolbar is back to full strength. The agent’s next device call waits and the thread shows “Waiting for you to hand the device back”. '
     'While the person is in control the thread header says Waiting for you and its row in the left bar shows no spinner.' + H27_TAIL,
     fix=lambda t: once(t, 'Tapped <span class="t2">Email</span></div></div><div class="say">', 'Tapped <span class="t2">Email</span></div><div class="step">%s<span class="t2">Waiting for you to hand the device back</span></div></div><div class="say">' % svg('i-pause')))

live('device-agent-tools', 'iPhone 16', live_stage(lphone('iPhone 16', '')),
     'An agent drives devices through four tools (N11): device_list, device_open, device_screenshot and device_close. Each is one row in the thread with a short result: how many devices (“2 devices · iPhone 16 running, Pixel 8 shut down”), which one opened and how long it took, the picture’s size (the picture is added to the thread and opens in a viewer from Open), '
     'and that close only releases the device (“Released the device. It keeps running.”). A failed call shows the reason on its row in red.' + H27_TAIL)

# ================================================================ #1215: frozen and crashed, as the code draws them; the numbered versions stay as their own Planned frames
def overlay(title, text, button_style, red):
    return ('<div style="position:relative;min-height:120px;box-sizing:border-box;border:1px solid var(--line);border-radius:8px;overflow:hidden"><div role="alert" style="position:absolute;inset:0;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:12px;'
            'background:var(--main);text-align:center%s"><b style="color:%s">%s</b><p style="margin:0;color:var(--t3);font-size:12px;overflow-wrap:anywhere;line-height:1.4">%s</p><span class="ghost" role="button" style="height:26px;padding:0 11px;font-size:12px%s">%s</span></div></div>'
            % (';border:1px solid var(--red)' if red else '', 'var(--red)' if red else 'var(--t1)', title, text, button_style, 'Start it again' if red else 'Restart device'))


FROZEN_OLD = re.search(r'<div role="alert" style="min-height:120px.*?Restart device</span></div>', sec(src, 'device-frozen').group(0), re.S).group(0)
CRASHED_OLD = re.search(r'<div role="alert" style="min-height:120px.*?Start it again</span></div>', sec(src, 'device-crashed').group(0), re.S).group(0)


def frozen_stage(text):
    return overlay('Not responding', text, '', False)


def crashed_stage(text):
    return overlay('The simulator stopped', text, ';background:var(--red-bg);color:var(--red)', True)


FROZEN_CAP = ('Planned: not in the service contract. The app draws the state word as the code has it: the bar says Not responding and the stage is replaced by “Not responding” over “The simulator has not answered.”, with one action, Restart device. There is no toolbar and no screenshot, only the Planned pills. '
              'No number is drawn because the service contract carries none (device-frozen-numbers keeps the version with seconds). The service never sends a frozen state (it sends booted or shutdown), and Restart device goes through a Planned client with no production implementation, so nothing here can happen yet '
              '(device-shutdown shows what a device that is not running gets today). Input is not built either. The tab row, bar and stage follow the app (#1203, #1215); the state itself stays Planned.')
CRASHED_CAP = ('Planned: not in the service contract. The app draws the state word as the code has it: the bar says Stopped and the stage is replaced by “The simulator stopped” over “The device process exited.”, with one action, Start it again; red is used on the overlay because it failed, '
               'and a device the person shut down gets no red. No exit code or age is drawn because the service contract carries none (device-crashed-numbers keeps the version with them). There is no toolbar and no screenshot, only the Planned pills. '
               'The service never sends a crashed state and the contract has no start action; the action goes through a Planned client with no production implementation, so nothing here can happen yet (device-shutdown). The tab row, bar and stage follow the app (#1203, #1215); the state itself stays Planned.')
edit('device-frozen', lambda t: once(set_p(t, FROZEN_CAP), FROZEN_OLD, frozen_stage('The simulator has not answered.')))
edit('device-crashed', lambda t: once(set_p(t, CRASHED_CAP), CRASHED_OLD, crashed_stage('The device process exited.')))

fn_ = once(sec(out, 'device-frozen').group(0), '<section id="device-frozen"><h2>', '<section id="device-frozen-numbers"><h2>')
fn_ = set_title(fn_, 'Device: not responding, with how long')
fn_ = set_p(fn_, 'Planned: needs seconds from the contract. The service sends no frozen state and no time, so the app cannot draw this today; it draws the state word only (device-frozen). If Engineering 4 adds how long the simulator has been silent, the overlay would say “The simulator has not answered for 12 seconds.” '
            'Everything else is as in device-frozen: no toolbar, no screenshot, one action, Restart device, and a Planned client behind it.')
fn_ = once(fn_, frozen_stage('The simulator has not answered.'), frozen_stage('The simulator has not answered for 12 seconds.'))
new_html['device-frozen-numbers'] = fn_
cn_ = once(sec(out, 'device-crashed').group(0), '<section id="device-crashed"><h2>', '<section id="device-crashed-numbers"><h2>')
cn_ = set_title(cn_, 'Device: the simulator stopped, with the exit code')
cn_ = set_p(cn_, 'Planned: needs the exit code and age from the contract. The service sends no crashed state, no exit code and no time, so the app cannot draw this today; it draws the state word only (device-crashed). If Engineering 4 adds them, the overlay would say “Exit code 9 · 0:04 ago”. '
            'Everything else is as in device-crashed: red because it failed, no toolbar, no screenshot, one action, Start it again, and a Planned client behind it.')
cn_ = once(cn_, crashed_stage('The device process exited.'), crashed_stage('Exit code 9 · 0:04 ago'))
new_html['device-crashed-numbers'] = cn_

# ================================================================ lead rulings on #454: the iOS runtime row and the Failed chip stay as drawn, captions say so
edit('device-setup-tools-ios-missing', lambda t: set_p(t, once(get_p(t), 'The runtime row says “Needs Xcode first” and is drawn Missing here; the app’s mock draws it Ready next to that note (a mock data quirk, Engineering to confirm).',
                                                            'The runtime row says “Needs Xcode first” and is drawn Missing here, the consistent state: with Xcode missing the runtime cannot be Ready. The app’s mock draws it Ready next to that note; that is an inconsistency in the mock for Engineering 1 to fix, not a state this frame follows.')))
edit('device-setup-failed', lambda t: set_p(t, once(get_p(t), 'A failed install keeps the rows before it Ready,',
                                                    'Planned: the app’s mock never sets a Failed state or chip, so nothing in the app can show this yet; the frame stays as drawn. A failed install keeps the rows before it Ready,')))

# ================================================================ place the new frames, TOC links, screen count
PLACE = [('device-frozen', 'device-frozen-numbers'), ('device-crashed', 'device-crashed-numbers'), ('device-tools-accessibility', 'device-tools-accessibility-no-screen'), ('device-tools-platforms', 'device-tools-unavailable')]
NEW = [b for _, b in PLACE]
assert sorted(new_html) == sorted(NEW)
for after, sid in PLACE:
    mm = sec(out, after)
    out = out[:mm.end()] + '\n' + new_html[sid] + out[mm.end():]
TOC = {'device-frozen-numbers': 'Device: not responding, with how long', 'device-crashed-numbers': 'Device: stopped, with the exit code',
       'device-tools-accessibility-no-screen': 'Device tools: accessibility, no live screen', 'device-tools-unavailable': 'Device tools: not available'}
for after, sid in PLACE:
    mm = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert mm and len(re.findall(r'<a href="#%s">' % after, out)) == 1, after
    out = out[:mm.end()] + '<a href="#%s">%s</a>' % (sid, TOC[sid]) + out[mm.end():]
n_before = len(re.findall(r'<section id=', src))
mm = re.search(r'Sample data, not a real workspace\. (\d+) screens', out)
assert int(mm.group(1)) == n_before, (mm.group(1), n_before)
out = out[:mm.start(1)] + str(n_before + len(NEW)) + out[mm.end(1):]

# ================================================================ checks and write
EXPECT_CHANGED = {'device-tools-appearance', 'device-tools-text', 'device-tools-accessibility', 'device-tools-location', 'device-tools-permissions', 'device-tools-push', 'device-tools-push-android', 'device-tools-platforms',
                  'device-agent-permission', 'device-agent-permission-lead', 'device-agent-permission-granted', 'device-agent-permission-revoked', 'device-agent-off',
                  'device-input-touch', 'device-input-text', 'device-agent-driving', 'device-agent-paused', 'device-agent-tools', 'device-frozen', 'device-crashed', 'device-setup-tools-ios-missing', 'device-setup-failed'}
assert changed == EXPECT_CHANGED, sorted(changed ^ EXPECT_CHANGED)


def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
assert len(set(ids(out))) == len(ids(out))
assert [i for i in ids(out) if i not in NEW] == ids(src), 'ids order'
for after, sid in PLACE:
    assert ids(out)[ids(out).index(after) + 1] == sid, sid
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
LABEL = re.compile(r'<span class="sbb-label">([^<]*)</span></h2>')
for sid in sorted(changed | set(NEW)):
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert LABEL.search(s).group(1) == 'Planned', sid
    assert 'mock only' not in get_p(s), sid
for sid in [i for i in EXPECT_CHANGED | set(NEW) if i.startswith('device-tools-')]:
    s = sec(out, sid).group(0)
    body_part = s[s.index('<aside class="panel">'):]
    assert ('aria-label="What each platform can do"' in body_part) == (sid != 'device-tools-platforms'), sid
    assert ('>Back to tools</i>' in body_part) == (sid == 'device-tools-platforms'), sid
# the unchanged parts of a changed frame: the app chrome before the panel head and everything after the aside is untouched, except the five frames whose thread or caption changed on purpose
THREAD_EDIT = {'device-agent-permission-granted', 'device-agent-paused'}
CAPTION_ONLY = {'device-setup-tools-ios-missing', 'device-setup-failed'}
for sid in changed - CAPTION_ONLY:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    ia, ib = a.index('<div class="phd2">'), b.index('<div class="phd2">')
    ca, cb = a.index('<div class="stage">'), b.index('<div class="stage">')
    if sid not in THREAD_EDIT and sid not in {'device-frozen', 'device-crashed'}:
        assert a[ca:ia] == b[cb:ib], sid + ': chrome before the panel changed'
    assert a[a.index('</aside>', ia):] == b[b.index('</aside>', ib):] or sid in THREAD_EDIT, sid + ': after the panel changed'
for sid in CAPTION_ONLY:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert re.sub(r'</h2><p>.*?</p>', '', a, count=1, flags=re.S) == re.sub(r'</h2><p>.*?</p>', '', b, count=1, flags=re.S), sid


def outside(t, undo):
    t = re.sub(r'\n?<section id="device-[a-z0-9-]*">.*?</section>', '', t, flags=re.S)
    if undo:
        for sid in NEW:
            t = re.sub(r'<a href="#%s">[^<]*</a>' % sid, '', t)
        t = once(t, '%d screens' % (n_before + len(NEW)), '%d screens' % n_before)
    return t


assert outside(out, True) == outside(src, False), 'bytes outside the device sections changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place (0 Beta), %d added' % (OUT, len(changed), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place (0 Beta, %d Planned), %d added (Planned)' % (len(changed), len(changed), len(NEW)))
