#!/usr/bin/env python3
"""Engineer page: the Snap Shot frames (snapshot-*) follow the contract in the app docs (Code decides, frames decide look).

Read against the app (read only), origin/main 8c916add0: docs/snapshots.md (#1143, #1144), docs/parity.md rows H33, H34, K49, web/src/features/settings/sections/DesktopApp.tsx,
desktop/src-tauri/src/system.rs, crates/orbyn-contracts/src/shell.rs. No Snap Shot code exists in web, desktop or crates, so every Snap Shot frame is Planned; the Accessibility and Screen Recording rows
that already sit in General > Desktop app are in the app and stay as they are.

What the doc says and the frames now show:
1. Capture the frontmost window of another app, started by the shortcut or the composer's Snap Shot button. No window picker, no region, no overlay (snapshot-capturing was a picker).
2. Off by default (snapshot-settings-off); while off no shortcut and no permission is asked. Include accessibility text is off by default. Default chord Cmd+Shift+9 (Ctrl+Shift+9 on Windows);
   both-Shift and modifier-pair shortcuts are a disabled choice marked Planned. Sound is soft-pop or camera-shutter. Excluded apps: the person extends the list, the built-in part is locked.
3. A draft chip is never sent by itself (the chip says so; toasts do not offer Undo or Open draft: the chip has Remove, and a capture with no thread goes to the new-thread composer).
4. Orbyn's own windows and password managers are never captured (snapshot-excluded, snapshot-settings-excluded). Failure reasons: permission, no_window, too_large, capture_error, timeout (10 s).
5. Setup and permissions: macOS Screen Recording and Accessibility are opened in System Settings and read back, never granted by Orbyn (asked, denied, granted, accessibility-only frames);
   Windows has no permission step, a capture test, and accessible text is Planned there (UI Automation); Linux shows no Snap Shot control at all (supported is false).
6. Accessible text is shown before sending, is sent as untrusted text with secrets masked, and can be removed from the capture (snapshot-details).
Idempotent: does nothing when snapshot-settings-off exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; sections outside the two runs are not touched."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

OLD_SETTINGS = ['snapshot-settings', 'snapshot-settings-shortcut', 'snapshot-settings-conflict', 'snapshot-settings-linux']
OLD_THREAD = ['snapshot-draft', 'snapshot-details', 'snapshot-capturing', 'snapshot-captured', 'snapshot-no-thread', 'snapshot-failed', 'snapshot-setup-mac', 'snapshot-setup-denied',
              'snapshot-setup-windows', 'snapshot-narrow']
SETTINGS_ORDER = ['snapshot-settings-off', 'snapshot-settings', 'snapshot-settings-shortcut', 'snapshot-settings-conflict', 'snapshot-settings-excluded', 'snapshot-settings-accessibility',
                  'snapshot-settings-windows', 'snapshot-settings-linux', 'snapshot-settings-off-narrow', 'snapshot-settings-narrow', 'snapshot-settings-excluded-narrow']
THREAD_ORDER = ['snapshot-composer-button', 'snapshot-composer-button-narrow', 'snapshot-draft', 'snapshot-details', 'snapshot-capturing', 'snapshot-captured', 'snapshot-no-thread',
                'snapshot-excluded', 'snapshot-excluded-narrow', 'snapshot-failed', 'snapshot-failed-no-window', 'snapshot-failed-too-large', 'snapshot-failed-timeout', 'snapshot-failed-error',
                'snapshot-failed-narrow', 'snapshot-setup-mac', 'snapshot-setup-asked', 'snapshot-setup-denied', 'snapshot-setup-accessibility', 'snapshot-setup-granted', 'snapshot-setup-windows',
                'snapshot-setup-narrow', 'snapshot-narrow']
NEW = [i for i in SETTINGS_ORDER + THREAD_ORDER if i not in OLD_SETTINGS + OLD_THREAD]
assert len(NEW) == 20 and len(SETTINGS_ORDER) == 11 and len(THREAD_ORDER) == 23

TOC_LABEL = {
    'snapshot-settings-off': 'Snap Shot: settings, off by default', 'snapshot-settings': 'Snap Shot: settings, on', 'snapshot-settings-shortcut': 'Snap Shot: recording a shortcut',
    'snapshot-settings-conflict': 'Snap Shot: shortcut taken by another app', 'snapshot-settings-excluded': 'Snap Shot: apps never captured', 'snapshot-settings-accessibility': 'Snap Shot: accessibility text needs a permission',
    'snapshot-settings-windows': 'Snap Shot: settings on Windows', 'snapshot-settings-linux': 'Snap Shot: on Linux', 'snapshot-settings-off-narrow': 'Snap Shot: settings off, narrow',
    'snapshot-settings-narrow': 'Snap Shot: settings on, narrow', 'snapshot-settings-excluded-narrow': 'Snap Shot: apps never captured, narrow',
    'snapshot-composer-button': 'Snap Shot: the composer button', 'snapshot-composer-button-narrow': 'Snap Shot: the composer button, narrow', 'snapshot-draft': 'Snap Shot: in the draft',
    'snapshot-details': 'Snap Shot: details', 'snapshot-capturing': 'Snap Shot: capturing', 'snapshot-captured': 'Snap Shot: captured', 'snapshot-no-thread': 'Snap Shot: with no thread open',
    'snapshot-excluded': 'Snap Shot: a window that is never captured', 'snapshot-excluded-narrow': 'Snap Shot: never captured, narrow', 'snapshot-failed': 'Snap Shot: Screen Recording not allowed',
    'snapshot-failed-no-window': 'Snap Shot: no window to capture', 'snapshot-failed-too-large': 'Snap Shot: window too large', 'snapshot-failed-timeout': 'Snap Shot: capture timed out',
    'snapshot-failed-error': 'Snap Shot: capture error', 'snapshot-failed-narrow': 'Snap Shot: could not capture, narrow', 'snapshot-setup-mac': 'Snap Shot: setup on macOS',
    'snapshot-setup-asked': 'Snap Shot: waiting for System Settings', 'snapshot-setup-denied': 'Snap Shot: permission not granted', 'snapshot-setup-accessibility': 'Snap Shot: setup, Accessibility asked',
    'snapshot-setup-granted': 'Snap Shot: setup done', 'snapshot-setup-windows': 'Snap Shot: setup on Windows', 'snapshot-setup-narrow': 'Snap Shot: setup, narrow', 'snapshot-narrow': 'Snap Shot: narrow window',
}
assert set(TOC_LABEL) == set(SETTINGS_ORDER + THREAD_ORDER)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


if 'snapshot-settings-off' in re.findall(r'<section id="([^"]*)">', out):
    for i in SETTINGS_ORDER + THREAD_ORDER:
        sec(out, i)
    assert 'Soft pop' in sec(out, 'snapshot-settings').group(0)
    print('already applied: nothing to do')
    sys.exit(0)
assert 'Shutter' in sec(out, 'snapshot-settings').group(0), 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced(t, i):
    """The balanced <div ...>...</div> block that starts at t[i]."""
    assert t.startswith('<div', i)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[i:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return t[i:i + m.end()]
    raise AssertionError('unbalanced')


# ---- the old sections, read once, are the templates for every new frame
OLD = {i: sec(src, i).group(0) for i in OLD_SETTINGS + OLD_THREAD}
NARROW_TPL = sec(src, 'provider-list-narrow').group(0)


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'
LABEL = '<span class="sbb-label">Planned</span>'


def pill(text, icon=None):
    return '<span class="pillx">%s%s</span>' % (svg(icon) if icon else '', text)


def btn(text, cls='btn', extra=''):
    return '<span class="%s"%s>%s</span>' % (cls, extra, text)


def keys(*ks, rec=False):
    return '<span class="pb-keys%s">%s</span>' % (' rec' if rec else '', ''.join('<kbd>%s</kbd>' % k for k in ks))


def tgl(on, dis=False):
    return '<span class="tgl%s" role="switch" aria-checked="%s"%s></span>' % (' on' if on else '', 'true' if on else 'false', ' aria-disabled="true" style="opacity:.45"' if dis else '')


def sel(text):
    return '<span class="sel">%s%s</span>' % (text, svg('i-down'))


def srow(label, small, right=''):
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (label, small, right)


def row(label, small, right='', icon=None, col=False):
    ic = '<span class="pb-ri">%s</span>' % svg(icon) if icon else ''
    st = ' style="flex-direction:column;align-items:flex-end;gap:6px"' if col else ''
    return '<div class="pb-row">%s<div class="pb-rl"><b>%s</b><small>%s</small></div><div class="pb-rr"%s>%s</div></div>' % (ic, label, small, st, right)


def banner(text, cls='', icon='i-info', end=''):
    return '<div class="banner %s" style="margin:6px 0">%s<div>%s</div>%s</div>' % (cls, svg(icon), text, '<div class="end">%s</div>' % end if end else '')


# ================================================================ settings frames
SCOPE = '<div class="scope">%s%s</div>' % (svg('i-info'), 'Desktop app · applies to this computer')
CLOSE = '<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></span>' % svg('i-x', 'ic')
GRP = '<div class="grp" style="padding:18px 0 4px">Snap Shot<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span></div>'
CLI = srow('Command line tool', 'Not installed. Installs orbyn into /usr/local/bin.', btn('Install'))
AX_OK = srow('Accessibility', 'Granted by macOS', pill('Granted', 'i-check'))
SR_OK = srow('Screen Recording', 'Granted by macOS', pill('Granted', 'i-check'))
AX_NO = srow('Accessibility', 'Not granted.', pill('Not granted') + btn('Open System Settings', 'btn'))
SR_NO = srow('Screen Recording', 'Not granted. Needed to capture the screen for a thread.', pill('Not granted') + btn('Open System Settings', 'btn'))

R_ENABLE_ON = srow('Snap Shot', 'Capture the window in front of Orbyn and add it to a draft. You send it yourself. Off until you turn it on.', tgl(True))
R_ENABLE_OFF = srow('Snap Shot', 'Off. Orbyn registers no shortcut and asks macOS for nothing until you turn this on.', tgl(False))
R_SHORT = srow('Shortcut', 'Press it in any app to capture. At least one modifier key.', keys('⌘', '⇧', '9') + btn('Change', 'ghost'))
R_AX_OFF = srow('Include accessibility text', 'Also read the window’s text and attach it. Off by default: it sends what is in another app’s window. Needs Accessibility.', tgl(False))
R_SOUND = srow('Sound', 'Played when a window is captured.', sel('Soft pop') + btn('Play', 'ghost') + tgl(True))
R_FLASH = srow('Flash', 'Flash the screen once when a window is captured.', tgl(True))
R_ANIM = srow('Animations', 'Animate the capture into the draft. Always off with Reduce motion.', tgl(True))
R_EXCL = srow('Apps never captured', 'Orbyn and password managers are never captured. Add other apps here.', '<span class="t3" style="font-size:12px;white-space:nowrap">2 added</span>' + btn('Edit list…', 'ghost'))
R_SETUP = srow('Set up', 'Screen Recording is allowed. Check the shortcut and try a capture.', btn('Set up Snap Shot…', 'ghost'))


def settings_page(rows, snap, ph='General'):
    return '<div class="ph"><h3 style="font-size:18px">%s</h3>%s</div><div class="pad" style="gap:0px">%s%s%s</div>' % (ph, CLOSE, SCOPE, rows, snap)


def _settings(tpl, tid, sid, title, desc, page, overlay, sbb, fix):
    i = tpl.index('<div class="r">')
    block = balanced(tpl, i)
    after = tpl[i + len(block):]
    pre = tpl[:i]
    pre = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s%s</h2><p>%s</p>' % (title, LABEL if sbb else '', desc), pre, count=1, flags=re.S)
    pre = once(pre, 'id="%s"' % tid, 'id="%s"' % sid)
    pre = fix(pre)
    assert after.endswith('</main></div></div></div></section>')
    return pre + '<div class="r">' + page + '</div>' + after[:-len('</div></div></div></section>')] + overlay + '</div></div></div></section>'


def settings_wide(sid, title, desc, page, overlay='', height=784, sbb=True):
    return _settings(OLD['snapshot-settings'], 'snapshot-settings', sid, title, desc, page, overlay, sbb,
                     lambda p: once(p, 'style="height:784px"', 'style="height:%dpx"' % height))


def settings_narrow(sid, title, desc, page, overlay='', height=860, sbb=True):
    def fix(p):
        p = once(p, '<div class="nav on" style="height:28px">Providers</div>', '<div class="nav" style="height:28px">Providers</div>')
        p = once(p, '<div class="nav" style="height:28px">General</div>', '<div class="nav on" style="height:28px">General</div>')
        return once(p, 'style="width:560px;height:840px"', 'style="width:560px;height:%dpx"' % height)
    return _settings(NARROW_TPL, 'provider-list-narrow', sid, title, desc, page, overlay, sbb, fix)


def dlg(title, intro, body, foot, narrow=False, plan=True):
    w = 'width:min(440px,calc(100% - 32px))' if narrow else 'width:440px'
    return ('<div class="pb-scrim" style="background:color-mix(in srgb,var(--t1) 14%%,transparent)"></div>'
            '<div class="dlg" role="dialog" aria-label="%s" style="position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);%s;z-index:7">'
            '<h3 style="margin:0;font-size:16px;font-weight:600">%s%s</h3><p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">%s</p>%s'
            '<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:4px">%s</div></div>'
            % (title, w, title, '<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span>' if plan else '', intro, body, foot))


BUILT_IN = ['Orbyn (its own windows)', '1Password', 'Bitwarden', 'Dashlane', 'LastPass', 'KeePassXC', 'Keychain Access', 'Passwords']


def excluded_dialog(narrow=False):
    rows = ''.join(row(n, 'Built in. Cannot be removed.', '<span class="t3">%s</span>' % svg('i-lock'), 'i-shield' if i else 'i-app') for i, n in enumerate(BUILT_IN))
    mine = row('com.example.vault', 'You can remove it.', btn('Remove', 'ghost sm'), 'i-app') + row('com.example.notes-secure', 'You can remove it.', btn('Remove', 'ghost sm'), 'i-app')
    add = ('<div style="display:flex;gap:8px;align-items:center"><span class="field" style="height:30px;flex:1;min-width:0">App id, for example com.example.app</span>%s</div>'
           '<p style="margin:0;font-size:11.5px;color:var(--t3)">2 of 64 added. The built-in apps stay on the list.</p>' % btn('Add', 'btn'))
    body = '<div>%s</div><div style="font-size:12px;color:var(--t3);padding-top:4px">Added by you</div>%s%s' % (rows, mine, add)
    return dlg('Apps never captured', 'Snap Shot never captures these apps. It says so and keeps nothing.', body, btn('Done'), narrow, plan=False)


def settings_frames():
    on_rows = CLI + AX_OK + SR_OK
    off_rows = CLI + AX_NO + SR_NO
    full = GRP + R_ENABLE_ON + R_SHORT + R_AX_OFF + R_SOUND + R_FLASH + R_ANIM + R_EXCL + R_SETUP
    offgrp = GRP + R_ENABLE_OFF
    res = {}
    D_ON = ('Snap Shot settings (K49) are a group on General › Desktop app, so they appear only in the desktop app and apply to this computer. This is the page once Snap Shot is on: the shortcut '
            '(⌘⇧9 by default), Include accessibility text (off by default), Sound with soft pop or camera shutter, Flash, Animations, the apps that are never captured, and a button that reopens '
            'the setup dialog. Planned: the app has no capture code yet, so none of these does anything today. The Accessibility and Screen Recording rows above are in the app.')
    D_OFF = ('Snap Shot is off until it is turned on. While it is off the shell registers no shortcut and asks macOS for no permission, which is why Accessibility and Screen Recording above can '
             'still say Not granted. Turning the switch on shows the rest of the group, and the first time it opens the setup dialog. Planned: no capture code exists yet.')
    res['snapshot-settings-off'] = settings_wide('snapshot-settings-off', 'Settings · General: Snap Shot, off by default', D_OFF, settings_page(off_rows, offgrp))
    res['snapshot-settings'] = settings_wide('snapshot-settings', 'Settings · General: Snap Shot', D_ON, settings_page(on_rows, full), height=800)
    rec = GRP + R_ENABLE_ON + srow('Shortcut', 'Press the keys you want, with at least one modifier. Escape cancels.',
                                   keys('⌘', '⇧', '9', rec=True) + '<span class="t3" style="font-size:12px;white-space:nowrap">Press the new shortcut</span>' + btn('Cancel', 'ghost'))
    rec += srow('Other kinds', 'Both Shift keys, or one modifier pair. Planned, after the beta.', btn('Both Shift keys', 'ghost dis', ' aria-disabled="true"') + btn('Modifier pair', 'ghost dis', ' aria-disabled="true"'))
    rec += R_AX_OFF + R_SOUND
    res['snapshot-settings-shortcut'] = settings_wide(
        'snapshot-settings-shortcut', 'Settings · General: Snap Shot, choosing a shortcut',
        'Change starts recording: the keys have a ring and the row says “Press the new shortcut”. The shortcut is a key chord with at least one modifier, ⌘⇧9 by default. Both Shift keys together and one '
        'modifier pair are shown as disabled choices marked Planned: they need a native key tap and their own permission, so they are not in the beta. Escape cancels. The new chord applies when it is accepted.',
        settings_page(on_rows, rec))
    conf = GRP + R_ENABLE_ON + srow('Shortcut', 'Press it in any app to capture. At least one modifier key.', keys('⌘', '⇧', '9') + btn('Try again', 'ghost') + btn('Change', 'ghost'))
    conf += banner('Another app uses ⌘⇧9. Snap Shot cannot start from the keyboard until you choose another shortcut or that app lets go of it. The button in the composer still works.', 'err', 'i-alert')
    conf += R_AX_OFF + R_SOUND
    res['snapshot-settings-conflict'] = settings_wide(
        'snapshot-settings-conflict', 'Settings · General: Snap Shot, shortcut taken by another app',
        'When the shell cannot register the chord (shortcut_registered is false) the row shows the reason the shell gives, “Another app uses ⌘⇧9”, with Try again and Change. Try again asks the shell to '
        'register it once more. Red because the shortcut does not work; the composer’s Snap Shot button is not affected.', settings_page(on_rows, conf))
    res['snapshot-settings-excluded'] = settings_wide(
        'snapshot-settings-excluded', 'Settings · General: apps never captured',
        'Edit list opens the list. Orbyn’s own windows and the built-in password managers (1Password, Bitwarden, Dashlane, LastPass, KeePassXC, Keychain Access, Passwords) are locked: they cannot be removed. '
        'The person adds other apps by app id, up to 64. A window of a listed app is never captured, and the shell keeps nothing.', settings_page(on_rows, full), excluded_dialog(), height=902)
    ax = (GRP + R_ENABLE_ON + R_SHORT + srow('Include accessibility text', 'Also read the window’s text and attach it. Off by default: it sends what is in another app’s window. Needs Accessibility.', tgl(True))
          + banner('Accessibility is not allowed for Orbyn, so no text is read. Captures still work without it.', 'warn', 'i-alert', btn('Allow Accessibility', 'btn'))
          + R_SOUND + R_FLASH)
    res['snapshot-settings-accessibility'] = settings_wide(
        'snapshot-settings-accessibility', 'Settings · General: accessibility text needs a permission',
        'Turning on Include accessibility text while macOS has not allowed Accessibility leaves the switch on and shows what is missing. The button opens System Settings and Orbyn reads the answer back; '
        'it never grants anything itself. Captures keep working without text.', settings_page(CLI + AX_NO + SR_OK, ax), height=750)
    win = (GRP + R_ENABLE_ON + srow('Shortcut', 'Press it in any app to capture. At least one modifier key.', keys('Ctrl', '⇧', '9') + btn('Change', 'ghost'))
           + srow('Include accessibility text', 'Planned on Windows. Reading a window’s text there needs UI Automation, which is not built.', tgl(False, True) + PLANNED)
           + R_SOUND + R_FLASH + R_ANIM + R_EXCL + srow('Set up', 'Windows asks for no permission. Check the shortcut and try a capture.', btn('Set up Snap Shot…', 'ghost')))
    res['snapshot-settings-windows'] = settings_wide(
        'snapshot-settings-windows', 'Settings · General: Snap Shot on Windows',
        'On Windows there is no Accessibility or Screen Recording row: Windows Graphics Capture needs no permission. The shortcut is Ctrl+Shift+9 by default, and Include accessibility text is a disabled '
        'switch marked Planned (UI Automation). Planned, and not verified on a Windows machine: the page is the macOS page minus what Windows does not have.', settings_page('', win), height=800)
    lin = '<div class="ph"><h3 style="font-size:18px">General</h3>%s</div><div class="pad" style="gap:0px">%s%s</div>' % (CLOSE, SCOPE, srow('Command line tool', 'Not installed. Installs orbyn into ~/.local/bin.', btn('Install')))
    res['snapshot-settings-linux'] = settings_wide(
        'snapshot-settings-linux', 'Settings · General on Linux: no Snap Shot',
        'Linux is excluded from Snap Shot (H34 is N/A): each desktop needs its own capture path, and portals, GNOME, KDE, Hyprland and Niri setup are not planned. The shell answers supported: false, and the page '
        'then hides every Snap Shot control, so the page has no Snap Shot group, no Planned label and no disabled row. A plain browser with no desktop shell looks the same.', lin, sbb=False)
    res['snapshot-settings-off-narrow'] = settings_narrow(
        'snapshot-settings-off-narrow', 'Settings · General: Snap Shot off, in a narrow window',
        'In a narrow window the category list folds away and the page is one column. Snap Shot is off: one row with the switch, and no shortcut, no permission asked.', settings_page(off_rows, offgrp), height=620)
    res['snapshot-settings-narrow'] = settings_narrow(
        'snapshot-settings-narrow', 'Settings · General: Snap Shot on, in a narrow window',
        'The same group as the wide page in one column. Rows keep their label and description on the left and the control on the right; long descriptions wrap.', settings_page(on_rows, full), height=1000)
    res['snapshot-settings-excluded-narrow'] = settings_narrow(
        'snapshot-settings-excluded-narrow', 'Settings · General: apps never captured, in a narrow window',
        'The list opens as a dialog that keeps a 16 px margin from the window’s edges.', settings_page(on_rows, full), excluded_dialog(True), height=900)
    return res


# ================================================================ thread frames
DRAFT = OLD['snapshot-draft']
NARROW = OLD['snapshot-narrow']
SNAPBTN = '<span class="icb" role="button" aria-label="Snap Shot" title="Snap Shot · ⌘⇧9">%s</span>' % svg('i-scan', 'ic')
CLIP = '<span class="icb"><svg class="ic"><use href="#i-clip"/></svg></span>'
PRE_W = DRAFT[:DRAFT.index('<div class="ecomp">')]
PRE_N = NARROW[:NARROW.index('<div class="ecomp">')]
assert CLIP not in PRE_W and PRE_W.count('<section id="snapshot-draft">') == 1


def chip(title, small, pill_html=PLANNED, right=None, thumb=''):
    right = right if right is not None else '<span class="icb" role="button" aria-label="Remove attachment" title="Remove">%s</span>' % svg('i-x')
    return ('<div class="pb-snap" style="margin:0 12px 8px"><span class="pbth">%s</span><div class="pbtx"><b>%s<span style="margin-left:8px;display:inline-block;vertical-align:middle">%s</span></b><small>%s</small></div>%s</div>'
            % (thumb, title, pill_html, small, right))


def comp(chip_html='', button=True, hl=False):
    b = SNAPBTN.replace('class="icb"', 'class="icb on"') if hl else SNAPBTN
    return ('<div class="ecomp">' + chip_html + '<span class="phd">Type a reply to decline with feedback</span><div class="r">' + CLIP + (b if button else '')
            + '<span class="pick" style="opacity:.6">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span><span class="pick" style="opacity:.6"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
            '<span class="pick" style="opacity:.6"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span><span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span></div></div>')


def thread(sid, title, desc, narrow=False, chip_html='', main_extra='', after_main='', button=True, hl=False, sbb=True):
    pre = PRE_N if narrow else PRE_W
    pre = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s%s</h2><p>%s</p>' % (title, LABEL if sbb else '', desc), pre, count=1, flags=re.S)
    pre = once(pre, 'id="%s"' % ('snapshot-narrow' if narrow else 'snapshot-draft'), 'id="%s"' % sid)
    return pre + comp(chip_html, button, hl) + '</div>' + main_extra + '</main>' + after_main + '</div></div></div></section>'


def toast(text, title=None, ok=False, red=False, btns='', narrow=False):
    ic = 'i-check' if ok else 'i-alert'
    wid = 'max-width:calc(100% - 28px)' if narrow else 'max-width:440px'
    if not title:
        return '<div class="pb-toast" style="%s">%s<span>%s%s</span>%s</div>' % (wid, svg(ic), text, '<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span>', btns)
    ring = ';box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--red)' if red else ''
    head = '<span><b style="font-weight:500%s">%s</b><span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></span>' % (';color:var(--red)' if red else '', title)
    return ('<div class="pb-toast" style="%s;align-items:flex-start%s"><span%s>%s</span><span style="display:flex;flex-direction:column;gap:6px">%s<span class="t2">%s</span>%s</span></div>'
            % (wid, ring, ' style="color:var(--red)"' if red else '', svg(ic), head, text, ('<span style="display:flex;gap:8px;flex-wrap:wrap">%s</span>' % btns) if btns else ''))


CH = chip('Snap Shot · Safari', 'Not sent yet · Acme · Sign in · 1280 × 800 · 14:32')
CH_N = chip('Snap Shot · Safari', 'Not sent yet · Acme · 14:32')
FLASH = '<div class="pb-flash"></div>'
def tip(left):
    return ('<div style="position:absolute;left:%dpx;bottom:108px;background:var(--btn);color:var(--btnt);border-radius:8px;padding:5px 10px;font-size:12px;z-index:8;display:flex;gap:8px;align-items:center">'
       'Snap Shot <kbd style="background:color-mix(in srgb,var(--btnt) 18%%,transparent);border-radius:5px;padding:1px 6px;font:11px var(--mono)">⌘⇧9</kbd></div>' % left)
SPIN_ROW = '<span style="display:flex;align-items:center;gap:6px;white-space:nowrap"><i class="spin" aria-label="Waiting"></i>Waiting</span>'


def thread_frames():
    res = {}
    res['snapshot-composer-button'] = thread(
        'snapshot-composer-button', 'Snap Shot: the composer button',
        'With Snap Shot on, the composer has a Snap Shot button next to Attach. It starts the same capture as the shortcut, so a capture never starts from anywhere but the person’s own click or key. '
        'With Snap Shot off, in a plain browser and on Linux the button is not there at all, not disabled. The hint names the shortcut.', hl=True, main_extra=tip(31))
    res['snapshot-composer-button-narrow'] = thread(
        'snapshot-composer-button-narrow', 'Snap Shot: the composer button, in a narrow window',
        'The button keeps its place beside Attach in a 640 px window; only the icon shows, with the hint on hover or focus.', narrow=True, hl=True, main_extra=tip(24))
    res['snapshot-draft'] = thread(
        'snapshot-draft', 'Snap Shot: a captured window in the draft',
        'Snap Shot (H33) captures the frontmost window of another app, from the shortcut (⌘⇧9 by default) or the composer’s Snap Shot button, and puts it in the composer as a draft attachment with the app’s '
        'name and the window’s title. It is a draft: it is never sent by itself, the person reads it, may remove it, and sends it. The draft text is untouched. The thumbnail opens the full image and its '
        'details (next frame).', chip_html=CH)
    pop = ('<div class="prpop" role="dialog" aria-label="Snap Shot details" style="left:300px;bottom:150px;width:350px;padding:12px 14px;display:flex;flex-direction:column;gap:6px">'
           '<div class="pb-snap" style="background:var(--bg)"><span class="pbth" style="width:120px;height:78px"></span><div class="pbtx"><b>Safari · Acme · Sign in</b><small>Captured 14:32:08 · Not sent yet</small></div></div>'
           + row('App name', 'Safari') + row('Window title', 'Acme · Sign in') + row('App id', 'com.apple.Safari') + row('Size and time', '1280 × 800 · captured 14:32:08')
           + '<div class="pb-row" style="flex-direction:column;align-items:stretch;gap:6px"><div style="display:flex;align-items:center;gap:8px"><div class="pb-rl"><b>Accessibility text</b><small>14 elements, 2,310 characters</small></div>%s</div>'
             '<div style="background:var(--raise);border-radius:8px;padding:7px 10px;font:11.5px var(--mono);color:var(--t2);line-height:1.5">Sign in · Email · Password<br>Forgot password? · Create account</div>'
             '<small style="font-size:11.5px;color:var(--t3);line-height:1.4">Text read from another app’s window. It goes to the engine as untrusted text, after secrets are masked.</small></div></div>' % btn('Remove text', 'ghost sm'))
    res['snapshot-details'] = thread(
        'snapshot-details', 'Snap Shot: the attachment’s details',
        'A capture carries the window image and where it came from: app name, window title, app id, size and time. Accessibility text appears only when Include accessibility text is on in Settings (off by '
        'default). It is shown here before sending, marked as untrusted text from another app’s window, and Remove text drops it from this capture while the image stays.', chip_html=CH, main_extra=pop)
    cap = chip('Snap Shot · Safari', 'Capturing · gives up after 10 seconds', PLANNED,
               '<span class="icb" role="button" aria-label="Cancel capture" title="Cancel">%s</span>' % svg('i-x'), '<i class="spin" aria-label="Working" style="position:absolute;left:50%;top:50%;margin:-6px 0 0 -6px;width:14px;height:14px;border-color:var(--t3);border-top-color:var(--t1)"></i>')
    res['snapshot-capturing'] = thread(
        'snapshot-capturing', 'Snap Shot: capturing',
        'The shortcut or the composer button starts the capture straight away: there is no window picker, no region and no overlay. The shell captures the frontmost window of another app, so for the moment it '
        'takes the draft shows a chip that says what is being read. It gives up after 10 seconds (the timeout frame). The sound and flash follow Settings. Orbyn’s own windows and password managers are never captured.',
        chip_html=cap)
    res['snapshot-captured'] = thread(
        'snapshot-captured', 'Snap Shot: captured',
        'When the capture is ready the chip becomes the draft attachment, the screen flashes once for 120 ms (not with Reduce motion or when Flash is off), the sound plays when it is on, and a toast says where the '
        'image went and that nothing is sent. The chip’s own Remove undoes it. The toast leaves after 6 seconds.', chip_html=CH,
        main_extra=toast('Captured <b style="font-weight:500">Safari</b> · it is a draft in Fix login redirect. Nothing is sent until you send it.', ok=True), after_main=FLASH)
    nt = OLD['snapshot-no-thread']
    nt = once(nt, '<h2>Snap Shot: no thread is open</h2>', '<h2>Snap Shot: no thread is open%s</h2>' % LABEL)
    nt = re.sub(r'(<h2>.*?</h2><p>).*?(</p>)', lambda m: m.group(1) + 'With no thread in front the capture goes to the new-thread composer, as a draft chip, and the toast says so. It is still only a draft: nothing is sent until the person sends it.' + m.group(2), nt, count=1, flags=re.S)
    nt = once(nt, '<b>Snap Shot · Safari</b><small>Acme · Sign in · 1280 × 800 · 14:32</small>', '<b>Snap Shot · Safari</b><small>Not sent yet · Acme · Sign in · 1280 × 800 · 14:32</small>')
    nt = once(nt, CLIP, CLIP + SNAPBTN)
    nt, k = re.subn(r'<div class="pb-toast">.*?</div></main>', lambda m: toast('Captured <b style="font-weight:500">Safari</b> · no thread is open, so it is a draft in the new-thread composer. Nothing is sent.', ok=True) + '</main>', nt, count=1, flags=re.S)
    assert k == 1
    res['snapshot-no-thread'] = nt
    ex = toast('Snap Shot keeps nothing from a window of a password manager or of Orbyn itself. Add or review apps in Settings.', 'Not captured: 1Password', btns=btn('Open Settings', 'ghost'))
    res['snapshot-excluded'] = thread(
        'snapshot-excluded', 'Snap Shot: a window that is never captured',
        'If the frontmost window is one of Orbyn’s own, or belongs to an app on the exclusion list (1Password, Bitwarden, Dashlane, LastPass, KeePassXC, Keychain Access, Passwords and the apps the person added), the shell answers '
        '“excluded” with the app’s name only and keeps no image. The draft does not change, and nothing turns this off for the built-in part.', main_extra=ex)
    res['snapshot-excluded-narrow'] = thread(
        'snapshot-excluded-narrow', 'Snap Shot: a window that is never captured, in a narrow window',
        'The toast keeps a 14 px margin and wraps in a 640 px window.', narrow=True,
        main_extra=toast('Snap Shot keeps nothing from a window of a password manager or of Orbyn itself. Add or review apps in Settings.', 'Not captured: 1Password', btns=btn('Open Settings', 'ghost'), narrow=True))
    fails = {
        'snapshot-failed': ('Screen Recording is not allowed', 'macOS has not allowed Screen Recording for Orbyn. Allow it in System Settings, then try again.', btn('Allow Screen Recording', 'btn') + btn('Set up Snap Shot…', 'ghost'),
                            'permission. The common cause on macOS. The button opens the System Settings pane and Orbyn reads the answer back; it grants nothing itself.'),
        'snapshot-failed-no-window': ('No window to capture', 'There is no other app’s window in front of Orbyn. Bring the window you want to the front, then try again.', '',
                                      'no_window. Nothing else is open, or every other window is minimised.'),
        'snapshot-failed-too-large': ('That window is too large', 'The window is bigger than a capture can be. Make it smaller, then try again.', '', 'too_large. The capture would be larger than the limit.'),
        'snapshot-failed-timeout': ('The capture timed out', 'The window did not answer within 10 seconds, so the capture was stopped and nothing was kept. Try again.', '', 'timeout. The shell gives up after 10 seconds.'),
        'snapshot-failed-error': ('Could not capture', 'Something went wrong while capturing the window. Try again, or check the setup.', btn('Set up Snap Shot…', 'ghost'), 'capture_error. Any other failure.'),
    }
    for sid, (title, text, btns, why) in fails.items():
        res[sid] = thread(
            sid, 'Snap Shot: ' + ('could not capture, Screen Recording not allowed' if sid == 'snapshot-failed' else TOC_LABEL[sid].replace('Snap Shot: ', '')),
            'A capture that cannot happen says why and what to do, in the toast; the draft does not change. Reason from the shell: ' + why, main_extra=toast(text, title, red=True, btns=btns))
    res['snapshot-failed-narrow'] = thread(
        'snapshot-failed-narrow', 'Snap Shot: could not capture, in a narrow window',
        'The toast wraps inside a 640 px window and keeps its buttons on one line when they fit.', narrow=True,
        main_extra=toast(fails['snapshot-failed'][1], fails['snapshot-failed'][0], red=True, btns=fails['snapshot-failed'][2], narrow=True))
    # ---- setup dialogs
    mac_intro = 'Snap Shot captures the window in front of Orbyn and adds it to your draft. macOS has to allow Screen Recording; Orbyn only opens System Settings and checks the answer.'
    SR_ROW_OK = row('Screen Recording', 'Needed to capture other apps’ windows.', pill('Granted', 'i-check'), 'i-scan')
    AX_ROW_OPT = row('Accessibility', 'Optional. Only for Include accessibility text, which is off.', pill('Not granted') + btn('Allow Accessibility', 'ghost'), 'i-eye', True)
    KEY_OK = row('Shortcut', '⌘⇧9 is registered.', keys('⌘', '⇧', '9'), 'i-keyboard')
    TEST = row('Test capture', 'Captures the window behind Orbyn once to check that it works. The image is dropped, not added to a draft.', btn('Test capture', 'ghost'), 'i-play')
    res['snapshot-setup-mac'] = thread(
        'snapshot-setup-mac', 'Snap Shot: setup on macOS',
        'The setup dialog (H34, macOS part) opens the first time Snap Shot is turned on, and from Settings › Set up. It reads both permissions without asking for them. Screen Recording is required; Accessibility '
        'is optional and only matters for accessibility text. Shown with Screen Recording allowed, Accessibility not, and the shortcut registered. Snap Shot is not offered on Linux, so the dialog does not exist there.',
        after_main=dlg('Set up Snap Shot', mac_intro, SR_ROW_OK + AX_ROW_OPT + KEY_OK + TEST, btn('Not now', 'ghost') + btn('Done')))
    asked = (row('Screen Recording', 'System Settings is open. Turn Orbyn on under Privacy & Security, then come back. Orbyn checks again when you do.', SPIN_ROW, 'i-scan')
             + AX_ROW_OPT + row('Test capture', 'Available once Screen Recording is allowed.', btn('Test capture', 'ghost dis', ' aria-disabled="true"'), 'i-play'))
    res['snapshot-setup-asked'] = thread(
        'snapshot-setup-asked', 'Snap Shot: waiting for System Settings',
        'The person pressed Allow Screen Recording: Orbyn opened the System Settings pane and now waits. The row shows Waiting; it reads the permission again when the window gets focus, so it turns Granted without a '
        'refresh. Orbyn grants nothing itself, and macOS may ask the person to quit and reopen Orbyn.',
        after_main=dlg('Set up Snap Shot', mac_intro, asked, btn('Not now', 'ghost') + btn('Done', 'btn', ' aria-disabled="true" style="opacity:.45"')))
    den = (row('Screen Recording', 'Not granted. Capture does not work until it is allowed. macOS may need Orbyn to restart after you allow it.', pill('Not granted') + btn('Allow Screen Recording', 'btn'), 'i-scan', True)
           + row('Accessibility', 'Optional.', pill('Not granted') + btn('Allow Accessibility', 'ghost'), 'i-eye', True)
           + '<div class="banner" style="margin:6px 0">%s<div>After you allow Screen Recording, macOS may ask to quit and reopen Orbyn.</div></div>' % svg('i-info'))
    res['snapshot-setup-denied'] = thread(
        'snapshot-setup-denied', 'Snap Shot: Screen Recording not granted',
        'If Screen Recording is not granted the dialog says capture does not work yet and makes Allow Screen Recording the primary action. Orbyn reads the permission again when the window gets focus. '
        'The Not granted pill is neutral, as in Settings; the button is the action. The shortcut and the Snap Shot button stay, and a capture that fails says why.',
        after_main=dlg('Set up Snap Shot', 'Snap Shot cannot capture windows until macOS allows Screen Recording.', den, btn('Done')))
    axa = (SR_ROW_OK + row('Accessibility', 'Include accessibility text is on, but macOS has not allowed Accessibility. Without it captures work and carry no text.', SPIN_ROW, 'i-eye')
           + banner('System Settings is open. Turn Orbyn on under Accessibility, then come back.') + KEY_OK)
    res['snapshot-setup-accessibility'] = thread(
        'snapshot-setup-accessibility', 'Snap Shot: setup, Accessibility asked',
        'The dialog opens at Accessibility when Include accessibility text is turned on without the permission (needs_setup is accessibility). The person can leave it: captures work without text, and the setting stays on '
        'until they turn it off. As with Screen Recording, Orbyn opens the pane, waits and reads the answer back.',
        after_main=dlg('Set up Snap Shot', 'Reading a window’s text needs Accessibility. Screen Recording is already allowed.', axa, btn('Not now', 'ghost') + btn('Turn off the text', 'ghost') + btn('Done')))
    done = (SR_ROW_OK + row('Accessibility', 'Optional. Not needed while Include accessibility text is off.', pill('Not needed'), 'i-eye') + KEY_OK
            + row('Test capture', 'Captured Safari once. The image was dropped, not added to a draft.', '<span style="display:flex;align-items:center;gap:6px;white-space:nowrap">%s%s</span>' % (svg('i-check'), 'Works') + btn('Test again', 'ghost'), 'i-play'))
    res['snapshot-setup-granted'] = thread(
        'snapshot-setup-granted', 'Snap Shot: setup done',
        'Everything Snap Shot needs is in place: Screen Recording granted, the shortcut registered, and a test capture that worked. Nothing was added to a draft. Done closes the dialog.',
        after_main=dlg('Set up Snap Shot', 'Snap Shot is ready. Press ⌘⇧9, or use the button in the composer.', done, btn('Done')))
    win_rows = (row('Permission', 'Windows asks for no permission for Snap Shot.', '<span class="st"><i class="sd"></i>Not verified</span>', 'i-shield')
                + row('Capture border', 'Windows may draw a border around the window while it is captured. Orbyn does not hide it.', '<span class="st"><i class="sd"></i>Not verified</span>', 'i-scan')
                + row('Shortcut', 'Ctrl+Shift+9 is registered.', keys('Ctrl', '⇧', '9'), 'i-keyboard')
                + row('Accessibility text', 'Planned on Windows (UI Automation). Captures carry the image only.', PLANNED, 'i-eye')
                + row('Test capture', 'Captures the window behind Orbyn once to check that it works. The image is dropped.', btn('Test capture', 'ghost'), 'i-play'))
    res['snapshot-setup-windows'] = thread(
        'snapshot-setup-windows', 'Snap Shot: setup on Windows',
        'On Windows no permission needs to be granted, so the setup step (H34, Windows part) is the shortcut and a test capture. Capture uses Windows Graphics Capture. Accessibility text is Planned there. The rows that say what '
        'Windows does are marked Not verified: Snap Shot has not been seen on a Windows machine, so each states what is expected and no more.',
        after_main=dlg('Set up Snap Shot', 'Snap Shot captures the window in front of Orbyn and adds it to your draft.', win_rows, btn('Done')))
    res['snapshot-setup-narrow'] = thread(
        'snapshot-setup-narrow', 'Snap Shot: setup, in a narrow window',
        'In a 640 px window the dialog keeps a 16 px margin; each row keeps its text on the left and stacks the pill over the button on the right. Shown with Screen Recording not granted.', narrow=True,
        after_main=dlg('Set up Snap Shot', 'Snap Shot cannot capture windows until macOS allows Screen Recording.', den, btn('Done'), narrow=True))
    res['snapshot-narrow'] = thread(
        'snapshot-narrow', 'Snap Shot: narrow window',
        'In a 640 px window the attachment chip shows the thumbnail and one line, and the details open as a sheet over the composer. The chip still says the draft is not sent.', narrow=True, chip_html=CH_N)
    return res


# ================================================================ assemble
new_settings = settings_frames()
new_thread = thread_frames()
assert set(new_settings) == set(SETTINGS_ORDER) and set(new_thread) == set(THREAD_ORDER), (set(SETTINGS_ORDER) ^ set(new_settings), set(THREAD_ORDER) ^ set(new_thread))


def replace_run(text, old_ids, new_html):
    ms = [sec(text, i) for i in old_ids]
    for a, b in zip(ms, ms[1:]):
        assert a.end() == b.start(), ('run is not contiguous', a.group(0)[:40])
    return text[:ms[0].start()] + new_html + text[ms[-1].end():]


n_before = len(re.findall(r'<section id="', out))
out = replace_run(out, OLD_SETTINGS, ''.join(new_settings[i] for i in SETTINGS_ORDER))
out = replace_run(out, OLD_THREAD, ''.join(new_thread[i] for i in THREAD_ORDER))
n_after = len(re.findall(r'<section id="', out))
assert n_after == n_before + len(NEW), (n_before, n_after)


def toc_run(text, old_ids, order):
    pat = re.compile(''.join(r'<a href="#%s">[^<]*</a>' % re.escape(i) for i in old_ids))
    assert len(pat.findall(text)) == 1, (old_ids[0], len(pat.findall(text)))
    return pat.sub(lambda m: ''.join('<a href="#%s">%s</a>' % (i, TOC_LABEL[i]) for i in order), text, count=1)


out = toc_run(out, OLD_SETTINGS, SETTINGS_ORDER)
out = toc_run(out, OLD_THREAD, THREAD_ORDER)
out = once(out, '%d screens, each drawn at' % n_before, '%d screens, each drawn at' % n_after)
for i in SETTINGS_ORDER + THREAD_ORDER:
    assert out.count('href="#%s"' % i) == 1 and len(re.findall(r'<section id="%s">' % i, out)) == 1, i

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections rebuilt, %d new, %d screens' % (len(OLD_SETTINGS + OLD_THREAD), len(NEW), n_after))
