#!/usr/bin/env python3
"""Confirm it's you (reauthentication) frames for Planner Designs and Account Designs.

Engine D12 (engine#121): remove device, sign out everywhere, turn off two-factor and a protection
change answer 401 reauthentication_required, so the apps ask for the password again.
Re-skins Engineer Designs' acct-reauth-* for the Planner and the account site.
New ids (none renamed):
  Planner: p-reauth, -checking, -wrong-password, -throttled, -network, -before-remove-device,
           -before-signout-everywhere, -before-protection-change;
           p-signout-everywhere, p-signout-everywhere-blocked, p-signout-everywhere-done
  Account: ar-reauth, -checking, -wrong-password, -throttled, -network, -before-2fa-off,
           -before-remove-device, -before-signout-everywhere
Idempotent: skips any id that already exists.
"""
import re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(ROOT, 'artifacts', 'planner-designs.html')
AC = os.path.join(ROOT, 'artifacts', 'account-designs.html')

DOTS = '••••••••••'
SEC_RE = re.compile(r'<section id="%s".*?</section>', re.S)


def get_section(s, sid):
    m = re.search(r'<section id="%s".*?</section>' % re.escape(sid), s, re.S)
    return m.group(0)


def sec(i, t, p, stage):
    return '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>' % (i, t, p, stage)


def stage_of(section):
    a = section.index('<div class="stage"')
    return section[a:section.rindex('</section>')]


def insert_after(s, sid, items):
    m = re.search(r'<section id="%s".*?</section>' % re.escape(sid), s, re.S)
    return s[:m.end()] + ''.join(items) + s[m.end():]


def nav_after(s, sid, items):
    m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(sid), s)
    links = ''.join('<a href="#%s">%s</a>' % (re.search(r'<section id="([^"]+)"', x).group(1), re.search(r'<h2>(.*?)</h2>', x).group(1)) for x in items)
    return s[:m.end()] + links + s[m.end():]


def with_scrim(stage, dlg):
    k = stage.rindex('</main>')
    return stage[:k] + '<div class="scrim">' + dlg + '</div>' + stage[k:]


EXEMPT = ('Not asked if you signed in within the last 10 minutes. Standard protection that Orbyn sets by itself the first time is exempt: '
          'it shows no prompt, and only a later protection change asks.')
NOTE10 = 'You won’t be asked again if you signed in within the last 10 minutes.'


# ------------------------------------------------------------------ Planner
def pl_dialog(state, note=''):
    banner = ''
    field_style = 'color:var(--t1)'
    err = ''
    val = ''
    btn = '<span class="btn dis">Confirm</span>'
    if state == 'checking':
        val = DOTS
        btn = '<span class="btn dis"><i class="spin" aria-label="Working"></i>&nbsp;Checking…</span>'
    elif state == 'wrong':
        field_style += ';border-color:var(--red)'
        err = '<span style="font-size:12px;color:var(--red)">That isn’t your password. Check it and try again.</span>'
    elif state == 'throttled':
        val = DOTS
        banner = '<div class="banner err" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>Too many attempts. Try again in 12 minutes.</div>'
    elif state == 'network':
        val = DOTS
        banner = '<div class="banner err" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed.</div>'
        btn = '<span class="btn">Try again</span>'
    note_html = ''
    if note:
        note_html = ('<div style="display:flex;gap:8px;align-items:center;padding:8px 10px;border-radius:10px;background:var(--raise);font-size:12.5px;color:var(--t1)">'
                     '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg><b style="font-weight:500">%s</b></div>' % note)
    return ('<div class="dlg" role="dialog" aria-label="Confirm it’s you" style="width:440px"><h4>Confirm it’s you</h4><p>Enter your password to continue.</p>'
            + banner + note_html +
            '<div class="form" style="width:auto"><label>Password</label><div class="field" style="%s">%s</div>%s</div>' % (field_style, val, err) +
            '<span class="t3" style="font-size:12px">%s</span>' % NOTE10 +
            '<div class="acts"><span class="ghost">Cancel</span>%s</div></div>' % btn)


SIGNOUT_CARD = ('<div class="card" style="gap:0;padding:0 14px"><div class="kv" style="height:44px"><span>Sign out everywhere</span>'
                '<b><span class="ghost sm">Sign out everywhere</span></b></div></div>')
ADD_DEVICE_TAIL = 'Add a device</span></div>'


def pl_base_with_signout(sec_html):
    """settings-account stage with a Sign out everywhere row under the device list."""
    st = stage_of(sec_html)
    if 'Sign out everywhere' not in st:
        k = st.index(ADD_DEVICE_TAIL) + len(ADD_DEVICE_TAIL)
        st = st[:k] + SIGNOUT_CARD + st[k:]
    return st


def planner(s):
    base_sec = get_section(s, 'settings-account')
    # make the existing frame carry the same row
    new_base_stage = pl_base_with_signout(base_sec)
    old_stage = stage_of(base_sec)
    if new_base_stage != old_stage:
        s = s.replace(old_stage, new_base_stage, 1)
        base_sec = get_section(s, 'settings-account')
    stage = stage_of(base_sec)
    frames = []

    def add(i, t, p, st):
        if 'id="%s"' % i not in s:
            frames.append(sec(i, t, p, st))

    h = 'Confirm it’s you'
    add('p-reauth', h + ': asking for the password',
        'Orbyn asks for your password again before exactly these actions: removing a device, signing out every session, turning two-factor off (that happens on the account site, orbyn.dev) and changing data protection (Planned). Nothing else asks; signing out of this device only does not. ' + EXEMPT + ' The dialog asks for the password and has Cancel and Confirm; Confirm turns on once something is typed. Same field and wording as the sign-in card.',
        with_scrim(stage, pl_dialog('asking')))
    add('p-reauth-checking', h + ': checking',
        'After Confirm the button shows a spinner and “Checking…” and the field is off. The spinner appears only after 400 ms; with reduced motion it is a still ring.',
        with_scrim(stage, pl_dialog('checking')))
    add('p-reauth-wrong-password', h + ': wrong password',
        'A wrong password is said under the field and the field is cleared; the action is not done. Red is only the failed field and its message.',
        with_scrim(stage, pl_dialog('wrong')))
    add('p-reauth-throttled', h + ': too many attempts',
        'After too many tries in an hour the dialog says so with a retry time that counts down live (minutes, then “in under a minute”). Confirm stays off until then; Cancel closes the dialog and the action is not done.',
        with_scrim(stage, pl_dialog('throttled')))
    add('p-reauth-network', h + ': couldn’t reach Orbyn',
        'If Orbyn can’t be reached the dialog says nothing was changed and offers Try again. The password stays typed. Offline, actions that need the server are off.',
        with_scrim(stage, pl_dialog('network')))
    add('p-reauth-before-remove-device', h + ': before removing a device',
        'Pressing Remove on a device asks for the password again before anything is removed (unless the person signed in within the last 10 minutes). The dialog names the device; Cancel closes it and nothing is removed.',
        with_scrim(stage, pl_dialog('asking', 'To remove Firefox on the work PC')))
    add('p-reauth-before-signout-everywhere', h + ': before signing out everywhere',
        'Pressing Sign out everywhere asks for the password again (unless the person signed in within the last 10 minutes). The confirmation (p-signout-everywhere) hands over to this one; Cancel closes it and no one is signed out.',
        with_scrim(stage, pl_dialog('asking', 'To sign out every device')))
    d = pl_dialog('asking', 'To change data protection')
    d = d.replace('<h4>Confirm it’s you</h4>', '<h4>Confirm it’s you <span class="st planned"><i class="sd"></i>Planned</span></h4>', 1)
    add('p-reauth-before-protection-change', h + ': before changing data protection',
        'Planned: changing data protection beyond Standard is not built yet; when it is, it asks for the password again (unless the person signed in within the last 10 minutes). Standard protection that Orbyn sets automatically at first use is exempt and shows no prompt at all.',
        with_scrim(stage, d))

    # sign out everywhere confirmation, blocked, done
    two = ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;font-size:12.5px"><div><b style="font-weight:500;color:var(--t1)">Stays</b>'
           '<ul style="margin:6px 0 0;padding-left:16px;color:var(--t3);display:flex;flex-direction:column;gap:4px"><li>Tasks, lists and calendars on each device</li><li>Each device in your device list, until someone removes it</li></ul></div>'
           '<div><b style="font-weight:500;color:var(--t1)">Stops</b><ul style="margin:6px 0 0;padding-left:16px;color:var(--t3);display:flex;flex-direction:column;gap:4px">'
           '<li>Every session of your account, this one too</li><li>Sync on all 3 devices</li></ul></div></div>')
    dlg1 = ('<div class="dlg" role="dialog" aria-label="Sign out everywhere?" style="width:520px"><h4>Sign out everywhere?</h4>'
            '<p>Every session of your account ends, this one too, and this device goes back to the signed-out state. Each device keeps its own data and works without an account.</p>'
            + two + '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Sign out everywhere</span></div></div>')
    add('p-signout-everywhere', 'Account: sign out everywhere?',
        'Sign out everywhere ends every session of the account, this device’s too, and the device lands on the signed-out state (p-signout-everywhere-done). Each device keeps its tasks, lists and calendars and works without an account, and stays in the device list until someone removes it. It asks for the password again (p-reauth-before-signout-everywhere). A device that is still waiting for approval can’t use it. During the 7 days between asking for deletion and the deletion it is refused (p-signout-everywhere-blocked). The default button is Cancel.',
        with_scrim(stage, dlg1))
    dlg2 = ('<div class="dlg" role="dialog" aria-label="Deletion is scheduled" style="width:500px"><h4>Deletion is scheduled</h4><p>Orbyn can’t sign out every session right now.</p>'
            '<div style="display:flex;gap:8px;align-items:flex-start;padding:8px 10px;border-radius:10px;background:var(--raise);font-size:12.5px;color:var(--t1)">'
            '<svg class="ic sm" aria-hidden="true" style="margin-top:2px"><use href="#i-shield"/></svg><div><b style="font-weight:500">Sign out everywhere is off while your account is waiting to be deleted.</b> The deletion is scheduled for Sat 14 Nov 2026. Signing out of this device only still works.</div></div>'
            '<div class="acts"><span class="ghost">Sign out of this device only</span><span class="btn">OK</span></div></div>')
    add('p-signout-everywhere-blocked', 'Account: sign out everywhere is off while deletion is scheduled',
        'While an account is waiting to be deleted (the 7 days after deletion was asked for) the server refuses Sign out everywhere. The dialog explains: “Deletion is scheduled”. Signing out of this device only still works. Cancelling the deletion follows the Account Designs flow (del-*). Pressing Sign out everywhere here shows this dialog instead of the confirmation.',
        with_scrim(stage, dlg2))
    # done: signed-out state of Settings > Account
    pad = stage.index('<div class="pad">')
    done_pad = ('<div class="pad"><div class="banner" role="status"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'
                '<span><b style="font-weight:500">Signed out everywhere.</b> Every session of your account ended, this one too. Your tasks, lists and calendars are still on this device. '
                'This device stays in your device list until someone removes it from another device.</span></div>'
                '<div class="card" style="gap:0;padding:0 14px"><div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Account</span><b class="t3">Not signed in</b></div>'
                '<div class="kv" style="height:44px"><span>Sync</span><b class="t3">Off on this device</b></div></div>'
                '<div style="display:flex;gap:8px"><span class="btn">Sign in</span><span class="ghost">Use without an account</span></div>')
    done_stage = stage[:pad] + done_pad + '</div></div></div></main></div></div></div>'
    add('p-signout-everywhere-done', 'Account: signed out everywhere',
        'After Sign out everywhere the account refuses this device’s next request (a 401 the app doesn’t show), so the device lands on the signed-out state, as after signing out of one device: the sidebar shows “On this device”, local data is kept, and a message says what happened. The device stays in the account’s device list until someone removes it.',
        done_stage)
    if not frames:
        return s, []
    anchor = 'p-set-account-password-other-device'
    s = nav_after(s, anchor, frames)
    s = insert_after(s, anchor, frames)
    n = len(re.findall(r'<section id=', s))
    s = re.sub(r'\b\d{3} screens, each drawn', '%d screens, each drawn' % n, s, 1)
    return s, [re.search(r'<section id="([^"]+)"', f).group(1) for f in frames]


# ------------------------------------------------------------------ Account site
def ac_dialog(state, note=''):
    banner = ''
    fcls = 'fld'
    err = ''
    val = ''
    btn = '<span class="btn dis">Confirm</span>'
    if state == 'checking':
        val = DOTS
        btn = '<span class="btn dis"><i class="spin" aria-label="Working"></i>&nbsp;Checking…</span>'
    elif state == 'wrong':
        fcls = 'fld error'
        err = '<small class="err">That isn’t your password. Check it and try again.</small>'
    elif state == 'throttled':
        val = DOTS
        banner = '<div class="banner err" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>Too many attempts. Try again in 12 minutes.</div>'
    elif state == 'network':
        val = DOTS
        banner = '<div class="banner err" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed.</div>'
        btn = '<span class="btn">Try again</span>'
    note_html = ''
    if note:
        note_html = ('<div style="display:flex;gap:8px;align-items:center;padding:8px 10px;border-radius:10px;background:var(--raise);font-size:12.5px;color:var(--t1)">'
                     '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg><b style="font-weight:500">%s</b></div>' % note)
    return ('<div class="dlg" role="dialog" aria-label="Confirm it’s you" style="width:440px"><h4>Confirm it’s you</h4><p>Enter your password to continue.</p>'
            + banner + note_html +
            '<div class="%s"><label>Password</label><div class="inp"><span class="v">%s</span></div>%s</div>' % (fcls, val, err) +
            '<small class="hint" style="font-size:12px">%s</small>' % NOTE10 +
            '<div class="acts"><span class="ghost">Cancel</span>%s</div></div>' % btn)


ADD_BTN = '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add a device</span>'
SIGNOUT_BTN = '<span class="ghost">Sign out everywhere</span>'


def account(s):
    # the Devices page gets the Sign out everywhere action
    dev = get_section(s, 'devices')
    if SIGNOUT_BTN not in dev:
        s = s.replace(dev, dev.replace('<div class="acts">' + ADD_BTN, '<div class="acts">' + SIGNOUT_BTN + ADD_BTN, 1), 1)
        dev = get_section(s, 'devices')
    stage = stage_of(dev)
    frames = []

    def add(i, t, p, st):
        if 'id="%s"' % i not in s:
            frames.append(sec(i, t, p, st))

    h = 'Confirm it’s you'
    add('ar-reauth', h + ': asking for the password',
        'The account site asks for your password again before exactly these actions: removing a device, signing out every session, turning two-factor off and changing data protection (Planned). Nothing else asks. ' + EXEMPT + ' The dialog asks for the password and has Cancel and Confirm; Confirm turns on once something is typed. Same wording as the apps.',
        with_scrim(stage, ac_dialog('asking')))
    add('ar-reauth-checking', h + ': checking',
        'After Confirm the button shows a spinner and “Checking…” and the field is off. The spinner appears only after 400 ms; with reduced motion it is a still ring.',
        with_scrim(stage, ac_dialog('checking')))
    add('ar-reauth-wrong-password', h + ': wrong password',
        'A wrong password is said under the field and the field is cleared; the action is not done. Red is only the failed field and its message.',
        with_scrim(stage, ac_dialog('wrong')))
    add('ar-reauth-throttled', h + ': too many attempts',
        'After too many tries in an hour the dialog says so with a retry time that counts down live (minutes, then “in under a minute”). Confirm stays off until then; Cancel closes the dialog and the action is not done.',
        with_scrim(stage, ac_dialog('throttled')))
    add('ar-reauth-network', h + ': couldn’t reach Orbyn',
        'If Orbyn can’t be reached the dialog says nothing was changed and offers Try again. The password stays typed.',
        with_scrim(stage, ac_dialog('network')))
    # two-factor page: Protection nav on, Two-factor rows
    j = stage.index('<main class="sheet">')
    pre = stage[:j].replace('<div class="nav on">', '<div class="nav">', 1)
    pre = pre.replace('<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-shield"/></svg>Protection</div>',
                      '<div class="nav on"><svg class="ic" aria-hidden="true"><use href="#i-shield"/></svg>Protection</div>', 1)
    tf_main = ('<main class="sheet"><div class="ph"><h3>Protection</h3><span class="sub">Two-factor sign-in</span></div>'
               '<div class="pad" style="max-width:760px"><div class="srow"><div class="lab2"><b>Two-factor sign-in</b><small>On · authenticator app · 9 of 10 recovery codes unused</small></div>'
               '<span class="ghost sm">Turn off</span></div><div class="srow"><div class="lab2"><b>Recovery codes</b><small>Each works once. Shown only when you make new ones.</small></div>'
               '<span class="ghost sm">Make new codes</span></div></div></main></div></div></div>')
    add('ar-reauth-before-2fa-off', h + ': before turning two-factor off',
        'Turning two-factor off happens on the account site (orbyn.dev), not in the apps, so this is where the prompt shows. Pressing Turn off asks for the password again (unless the person signed in within the last 10 minutes). Cancel closes it and two-factor stays on.',
        pre + tf_main[:tf_main.rindex('</main>')] + '<div class="scrim">' + ac_dialog('asking', 'To turn two-factor off') + '</div></main></div></div></div>')
    add('ar-reauth-before-remove-device', h + ': before removing a device',
        'Pressing Remove on a device asks for the password again before anything is removed (unless the person signed in within the last 10 minutes). The dialog names the device; Cancel closes it and nothing is removed.',
        with_scrim(stage, ac_dialog('asking', 'To remove Pixel 8')))
    add('ar-reauth-before-signout-everywhere', h + ': before signing out everywhere',
        'Pressing Sign out everywhere asks for the password again (unless the person signed in within the last 10 minutes). Cancel closes it and no one is signed out.',
        with_scrim(stage, ac_dialog('asking', 'To sign out every device')))
    if not frames:
        return s, []
    anchor = 'remove-device'
    s = nav_after(s, anchor, frames)
    s = insert_after(s, anchor, frames)
    return s, [re.search(r'<section id="([^"]+)"', f).group(1) for f in frames]


def main():
    out = {}
    for path, fn, name in ((PL, planner, 'planner-designs'), (AC, account, 'account-designs')):
        s = open(path, encoding='utf-8').read()
        new, ids = fn(s)
        if new != s:
            open(path, 'w', encoding='utf-8').write(new)
        out[name] = ids
        print(name, 'added', len(ids), ids)
    return out


if __name__ == '__main__':
    main()
