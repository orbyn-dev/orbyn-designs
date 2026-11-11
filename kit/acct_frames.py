"""Account and sync frames for Engineer Designs. build(B, s) -> list of (id, label, html). Settings › Account (acct-settings-*), connect (acct-connect-*), sign-in (acct-signin-*),
sign-up (acct-signup-*), two-factor (acct-2fa-*), new-device approval (acct-device-*), change password (acct-password-*), sync line and popover (sync-*),
devices (devices-*) and sign-out (signout-*)."""
from acct_lib import *  # noqa: F401,F403
from parity_d_term import narrowize  # noqa: E402,F401

SP = '<span style="flex:1"></span>'


def build(B, s):
    out = []
    T = Tpl(s)

    def add(sid, label, html):
        out.append((sid, label, html))

    # ------------------------------------------------------------------ frame makers
    def S(sid, title, desc, right, signed=True, state='ok', narrow=False, over='', h=None, settings_on=True, nav_on='Account'):
        t = T.settings(sid, title, desc, right, nav_on=nav_on, width=(640 if narrow else None), over=over)
        if narrow:
            # the template's window already carries a height, so the narrow helper left it full width; make it a 640 px window
            t, k = re.subn(r'<div class="app uni has-side"(?: style="[^"]*")?>', '<div class="app uni has-side collapsed" style="width:640px;height:%dpx">' % (h or 780), t, count=1)
            assert k <= 1
        if narrow and signed:  # below the collapse width the sync status is one icon at the right end of the title bar
            tbs = ('<div class="ac-tbc"><span class="tbi" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Sync: up to date" title="Sync: up to date">%s</span></div>' % ic('i-check2', 'ic'))
            assert t.count('</div><div class="ebody"') >= 1
            t = t.replace('</div><div class="ebody"', '</div>' + tbs + '<div class="ebody"', 1)
        if h and not narrow:
            t = tall(t, max(h, 784))  # the Settings category list needs 784 px; shorter windows cut About and Archive
        if signed and not narrow:
            t = with_footer(t, state, settings_on=settings_on)
        return t

    TL = thread(you('Why does the redirect test fail?'), say('I changed the redirect to use next when it points inside the app. One end-to-end test still expects the old page.'))
    PH = ph_variant(B.ph, False, False)

    def TH(sid, title, desc, over='', state='ok', open_=False, narrow=False):
        side = with_footer(left_bar(project_tree('', False, True)), state, open_)
        return frame(B, sid, title, desc, side, '', over, ph=PH, tl=TL, ecomp=B.ecomp)

    # ================================================================== Settings › Account
    syncs = ('<div class="ac-two"><div><b>What syncs</b><ul><li>Appearance and theme</li><li>Keybindings</li><li>Chat and diff preferences</li><li>Execution profiles</li></ul></div>'
             '<div><b>What never syncs</b><ul><li>Threads and messages</li><li>Your code and files</li><li>Secrets and provider sign-ins</li><li>Terminal history</li></ul></div></div>')
    out_card = ac_card('Use an account to sync your settings',
                       '<p>Sign in to keep your personal settings the same on every computer where you use Orbyn. Everything else stays where it is.</p>',
                       acts('<span class="btn">Sign in</span>', '<span class="ghost">Create account</span>'),
                       '<div class="ac-sub">Creating an account needs an invite code while sign-up is invite-only.</div>', cls='ac-wide ac-full')
    signed_out = (list_ph('Account') + '<div class="pad" style="gap:16px">'
                  + note('<b>Engineering works without an account.</b> Your threads, code and projects stay on this computer, signed in or not.')
                  + out_card + syncs + '</div>')
    add('acct-settings-signed-out', 'Settings › Account: signed out', S(
        'acct-settings-signed-out', 'Settings › Account: signed out',
        'Without an account the Account page says what an account adds (synced settings), what it never moves (threads, code, files, secrets, provider sign-ins) and offers Sign in and Create account. The sidebar footer stays a plain Settings row, as in every other frame. '
        'Create account shows the invite step while sign-up is invite-only; the server decides, and the step disappears when sign-up opens. Account is a new category in the Settings list, after General.',
        signed_out, signed=False))

    def dev_block(rows, extra=''):
        return ''.join(rows) + extra

    DEVS = [dev_row('Anh’s MacBook', 'macOS 15', 'Orbyn Engineering', 'Trusted since 12 Jul 2026 · 4 months ago · Synced now', this=True, menu=False),
            dev_row('iPhone', 'iOS 18', 'Orbyn Planner', 'Trusted since 8 Aug 2026 · 3 months ago · Seen 2 min ago', icon='i-phone'),
            dev_row('Mac mini', 'macOS 15', 'Orbyn Engineering', 'Trusted since 26 Sep 2026 · 6 weeks ago · Seen yesterday')]
    HONEST = note('<b>Every trusted device can open all of your Orbyn data</b>, including the data of other Orbyn apps. Orbyn can’t limit a device to one app yet. Remove a device you no longer trust.', 'i-shield')
    WINNOTE = note('<b>On Windows, any program you run can act as this device.</b> Keep this account protected.', 'i-alert', 'warn')
    WDEVS = [dev_row('Work laptop', 'Windows 11', 'Orbyn Engineering', 'Trusted since 12 Jul 2026 · 4 months ago · Synced now', this=True, menu=False, icon='i-laptop')] + DEVS[1:]

    def account_page(win=False, row_pw='<span class="ghost dis">Change</span><span class="st planned"><i class="sd"></i>Planned</span>', pw_small='Changing it in the app is Planned', sync_right='', extra_top='', disabled=False, state_txt='Up to date · last synced 09:38', toast='', sched=False):
        dis = ' dis' if disabled else ''
        h = list_ph('Account') + '<div class="pad" style="gap:0px">' + extra_top
        h += ('<div class="ac-id"><span class="ac-avb">S</span><div style="flex:1;min-width:0"><b style="font-weight:500;color:var(--t1)">sam@example.com</b><br><span class="t3" style="font-size:12.5px">Signed in on this device · ' + ('Work laptop' if win else 'Anh’s MacBook') + '</span></div></div>')
        h += grp('Sync')
        h += srow('Settings sync', state_txt, sync_right or ('<span class="ghost%s">Sync now</span><span class="ghost%s">Pause</span>' % (dis, dis)))
        h += srow('What syncs', 'Appearance, keybindings, chat and diff preferences, execution profiles. Never threads, code, files or secrets.', '<span class="t3" style="font-size:12px">Settings only</span>')
        h += grp('Security')
        h += srow('Password', pw_small, row_pw)
        h += srow('Two-factor', 'On · authenticator app · 10 recovery codes, each works once. Turning it off asks for your password on orbyn.dev.', '<span class="ghost%s">Manage on orbyn.dev</span>' % dis)
        h += srow('Passkeys', 'Not available yet.', '<span class="st planned"><i class="sd"></i>Planned</span>')
        h += grp('Devices · 3')
        h += ''.join(WDEVS if win else DEVS)
        h += '<div style="padding:10px 0 4px;display:flex;gap:8px;align-items:center"><span class="ghost%s">Manage devices</span></div>' % dis
        h += '<div style="padding:6px 0 10px;display:flex;flex-direction:column;gap:8px">%s%s</div>' % (HONEST, WINNOTE if win else '')
        h += grp('Account')
        h += srow('Sign out', 'Signs out on this computer only.' + (' It needs no connection.' if disabled else ''), '<span class="ghost">Sign out</span>')
        h += srow('Sign out everywhere', ('Off while your account is waiting to be deleted.' if sched else 'Ends every session of your account, this one too. Asks for your password.'), '<span class="ghost%s">Sign out everywhere…</span>' % (' dis' if sched else dis))
        h += (srow('Delete account', 'Scheduled for Sat 14 Nov 2026. Your data on this computer stays.', '<span class="ghost">Cancel deletion…</span>') if sched else srow('Delete account', 'Deletes your account and its synced data. Your data on this computer stays. Asks for your password.', '<span style="color:var(--red)%s">Delete account…</span>' % (';opacity:.45' if disabled else '')))
        h += '</div>'
        return h

    add('acct-settings-signed-in', 'Settings › Account: signed in', S(
        'acct-settings-signed-in', 'Settings › Account: signed in',
        'Signed in, the sidebar footer shows an avatar and a sync status next to Settings (see Sync line). The Account page lists the email (an account has only an email address, so there is no name and no Edit name), Settings sync with Sync now and Pause, Security (password change Planned, two-factor managed on orbyn.dev with its ten recovery codes, passkeys Planned), Devices with each device’s app label and the sign-out and delete rows. '
        'The note under the devices says in plain words that every trusted device can open all of the account’s Orbyn data, including other Orbyn apps, until per-app access exists; it does not suggest each app is walled off. On macOS no other note shows (the Windows-only note is drawn in acct-settings-signed-in-windows). Sign out everywhere asks for the password again (see Confirm it’s you). Delete account follows the Account Designs flow.',
        account_page(), h=1160))

    sk = ('<div class="ac-sk" aria-busy="true" aria-label="Loading account">' + ''.join('<div class="ac-skr"><i style="width:%dpx"></i><i style="width:%dpx;flex:none"></i></div>' % (a, b) for a, b in ((180, 90), (140, 70), (210, 110), (160, 80), (190, 70), (150, 90))) + '</div>')
    add('acct-settings-loading', 'Settings › Account: loading', S(
        'acct-settings-loading', 'Settings › Account: loading',
        'Labels stay and values load. The skeleton appears only if loading takes longer than 400 ms. While it shows, the sidebar footer keeps the last status it knew.',
        list_ph('Account') + '<div class="pad" style="gap:0px">' + grp('Sync') + sk + grp('Security') + sk + '</div>'))

    add('acct-settings-error', 'Settings › Account: couldn’t load', S(
        'acct-settings-error', 'Settings › Account: couldn’t load',
        'If the account can’t be read, the page says so in one compact row with a reason and Try again, and keeps what it last knew dimmed. Red is only for this failure. The sidebar footer reads “Couldn’t sync” while the server refuses requests.',
        account_page(disabled=True, state_txt='Couldn’t check · last synced 09:38',
                     extra_top='<div class="ac-note" style="margin:0 0 8px;box-shadow:0 0 0 1px color-mix(in srgb,var(--red) 40%%,transparent)"><span style="color:var(--red);display:inline-flex">%s</span><div><b>Couldn’t load your account.</b> Orbyn didn’t answer. Your settings on this computer are unchanged.<div style="margin-top:6px"><span class="ghost">Try again</span></div></div></div>' % ic('i-alert', 'ic sm')),
        state='error', h=1220))

    add('acct-settings-offline', 'Settings › Account: offline', S(
        'acct-settings-offline', 'Settings › Account: offline',
        'Offline, the page shows the last account details this computer saw. Changes that need the server (password, devices, sign-out of another device) are off and say why; Sync now becomes “Waiting for a connection”. Settings changes are kept here and sync later.',
        account_page(disabled=True, state_txt='Offline · 3 changes waiting · last synced 09:38', sync_right='<span class="t3" style="font-size:12px">Waiting for a connection</span>',
                     row_pw='<span class="ghost dis">Change</span><span class="st planned"><i class="sd"></i>Planned</span>',
                     extra_top='<div class="ac-note" style="margin:0 0 8px">%s<div><b>You’re offline.</b> Password, device and sign-out changes need a connection. Your settings changes stay on this computer and sync when you’re back.</div></div>' % ic('i-cloudoff', 'ic sm')),
        state='offline', h=1220))

    narrow_page = (list_ph('Account') + '<div class="pad" style="gap:0px"><div class="ac-id"><span class="ac-avb">S</span><div style="flex:1;min-width:0"><b style="font-weight:500;color:var(--t1)">sam@example.com</b><br><span class="t3" style="font-size:12.5px">Signed in on this device · Anh’s MacBook</span></div></div>'
                   + grp('Sync') + srow('Settings sync', 'Up to date · 09:38', '<span class="ghost">Sync now</span>')
                   + grp('Security') + srow('Password', 'Changing it in the app is Planned', '<span class="st planned"><i class="sd"></i>Planned</span>') + srow('Two-factor', 'On · manage on orbyn.dev', '')
                   + grp('Devices · 3') + DEVS[0] + DEVS[1] + '<div style="padding:8px 0">' + HONEST + '</div></div>')
    add('acct-settings-narrow', 'Settings › Account: narrow window', S(
        'acct-settings-narrow', 'Settings › Account in a narrow window',
        'In a narrow window the category list folds away and the page is one column. The sync status moves to the title bar (see Sync line, narrow). Device rows keep the name, app label and the menu; the trust age wraps under the name.',
        narrow_page, narrow=True, h=900))

    # ------------------------------------------------------------------ connect settings to the account
    base_in = account_page()
    cont = ('<div style="display:flex;flex-direction:column;gap:12px">'
            '<div class="ac-two"><div><b>Will sync</b><ul><li>Appearance and theme</li><li>Keybindings</li><li>Chat and diff preferences</li><li>Execution profiles</li></ul></div>'
            '<div><b>Stays on this device</b><ul><li>Threads and messages</li><li>Code and files</li><li>Secrets and provider sign-ins</li><li>Terminal history</li></ul></div></div>'
            '<div style="display:flex;flex-direction:column;gap:8px"><div class="ac-opt on"><span class="ac-rad"></span><div><b>Combine them</b>Settings on both sides are merged one setting at a time. If the same setting differs, the newer change wins and you can review it.</div></div>'
            '<div class="ac-opt"><span class="ac-rad"></span><div><b>Use this device’s settings</b>Replace the account’s settings with the ones on this device.</div></div>'
            '<div class="ac-opt"><span class="ac-rad"></span><div><b>Use the account’s settings</b>Replace the settings on this device with the account’s. Your current ones are kept as a backup.</div></div></div></div>')
    add('acct-connect-workspace', 'Connect this computer’s settings', S(
        'acct-connect-workspace', 'Account: connect this computer’s settings',
        'After the first sign-in on a computer that already has settings, Orbyn asks once how to connect them: what will sync, what stays here, and how to combine them with the account’s settings (default “Combine them”, one setting at a time; the others are “Use this device’s settings” and “Use the account’s settings”). '
        'Not now leaves the computer local-only; Account › Settings sync can connect later. Phase 1 syncs settings only, never threads.',
        account_page(), h=1160, over=dlg('Sync your settings?', cont, '<span class="ghost">Not now</span><span class="btn">Connect</span>', w=540,
                                       sub='This device has settings of its own. Choose how to connect them to your account.')))
    prog = ('<div style="display:flex;flex-direction:column;gap:12px">' + bar(46, 'Combining settings…', '11 of 24') +
            '<div class="ac-sub" style="font-size:12px;color:var(--t3)">Nothing on this computer is deleted. You can keep using Orbyn while this runs.</div></div>')
    add('acct-connect-progress', 'Connect settings: in progress', S(
        'acct-connect-progress', 'Account: connecting settings, in progress',
        'The first sync shows its progress in a small dialog and can be dismissed; it keeps going in the background and the sidebar footer reads “Syncing…”. Cancel stops after the current setting and keeps the computer local-only.',
        account_page(state_txt='Syncing · 11 of 24 settings'), state='syncing', h=1160,
        over=dlg('Connecting your settings', prog, '<span class="ghost">Cancel</span><span class="btn">Keep working</span>', w=460)))
    add('acct-connect-done', 'Connect settings: done', S(
        'acct-connect-done', 'Account: settings connected',
        'The first sync of a local-only workspace ends with a summary: how many settings were synced, how many were combined, and that nothing was deleted. Review changes opens the list of settings where this computer and the account differed.',
        account_page(), h=1160,
        over=dlg('Settings connected', '<div class="ac-note">%s<div><b>24 settings synced.</b> 2 were different on both sides; the newer change was kept. Nothing was deleted.</div></div>' % ic('i-check2', 'ic sm'),
                 '<span class="ghost">Review changes</span><span class="btn">Done</span>', w=460)))

    # ================================================================== sign-in
    def signin_card(email='sam@example.com', pwd=pw(9), btn_html='<span class="btn">Sign in</span>', e_err='', p_err='', top='', foot=None, dis=False, bad_pw=False):
        c = (field('Email', tin(email, w='100%')) + field('Password', tin(pwd, w='100%', bad=bad_pw), errtxt=p_err) + top)
        a = acts(btn_html)
        passkey = '<div class="ac-sub" style="display:flex;gap:8px;align-items:center">%s<span class="st planned"><i class="sd"></i>Planned</span><span>Not available yet.</span></div>' % ('<span class="ghost dis">Sign in with a passkey</span>')
        foot = foot if foot is not None else lnks('New here? ' + lnk('Create an account'), lnk('Forgot your password?'))
        return ac_card('Sign in', '<p>One Orbyn account for Engineering, Planner and every Orbyn app.</p>', c, a, passkey, foot)

    def signin_page(card, nav_sub='Sign in'):
        return back_ph('Account', nav_sub) + '<div class="pad" style="gap:14px">' + card + '</div>'

    DESC_SI = 'The sign-in card inside Settings › Account, the same fields and wording as Planner’s sign-in. '
    add('acct-signin', 'Sign in', S('acct-signin', 'Settings › Account: sign in', DESC_SI + 'Email and password; a passkey is Planned. “Forgot your password?” opens Can’t sign in, which says plainly that signing in needs the password today (recovery is Planned). The back arrow returns to the Account page without signing in.',
                                    signin_page(signin_card()), signed=False))
    add('acct-signin-checking', 'Sign in: checking', S('acct-signin-checking', 'Sign in: checking', 'After Sign in the button shows a spinner and “Signing in…” and the fields are disabled. The spinner appears only after 400 ms; with reduced motion it is a still ring.',
                                                       signin_page(signin_card(btn_html='<span class="btn dis"><i class="spin" aria-label="Working" style="border-color:var(--btnt);border-top-color:transparent"></i>&nbsp;Signing in…</span>')), signed=False))
    add('acct-signin-wrong-password', 'Sign in: wrong password', S('acct-signin-wrong-password', 'Sign in: wrong email or password',
                                                                   'One message for a wrong password and an unknown email, on purpose: the answer never shows whether an account exists. The password field keeps focus and is cleared; the email stays. Red is only the failed field and its message.',
                                                                   signin_page(signin_card(pwd='', bad_pw=True, p_err='That email and password don’t match. Check them and try again.')), signed=False))
    add('acct-signin-invite-required', 'Sign in: invite required', S('acct-signin-invite-required', 'Sign in: creating an account needs an invite',
                                                                    'While sign-up is invite-only the sign-in card says so beside Create an account, so no one types a password for an account they can’t make yet. Create an account opens the invite step (acct-signup-invite). Shown while sign-up is invite-only; the server decides.',
                                                                    signin_page(signin_card(top=note('<b>Orbyn is invite-only for now.</b> Creating an account needs an invite code. Signing in with an existing account works as usual.', 'i-key'),
                                                                                            foot=lnks('New here? ' + lnk('Create an account with an invite'), lnk('Forgot your password?')))), signed=False))
    add('acct-signin-network', 'Sign in: couldn’t reach Orbyn', S('acct-signin-network', 'Sign in: couldn’t reach Orbyn',
                                                                  'The check could not reach Orbyn: “Couldn’t reach Orbyn. Nothing was changed.” with Try again. The fields keep what was typed. Engineering stays fully usable without an account.',
                                                                  signin_page(signin_card(top=err('Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed.'), btn_html='<span class="btn">Try again</span>')), signed=False))
    add('acct-signin-throttled', 'Sign in: too many attempts', S('acct-signin-throttled', 'Sign in: too many attempts',
                                                                'After too many tries in an hour the card says so with a retry time that counts down live (minutes, then “in under a minute”). Sign in stays off until then; the email stays in the field and the password is cleared.',
                                                                signin_page(signin_card(pwd='', top=err('Too many attempts. Try again in 12 minutes.'), btn_html='<span class="btn dis">Sign in</span>')), signed=False))
    add('acct-signin-narrow', 'Sign in: narrow window', S('acct-signin-narrow', 'Sign in in a narrow window',
                                                          'In a narrow window the card fills the width and the actions stack; nothing else changes.',
                                                          signin_page(signin_card()), narrow=True, signed=False))

    # ================================================================== sign-up (invite-only), in Engineering
    def step_card(step, title, *parts, sub='', cls='ac-wide'):
        return ac_card(title, *parts, sub=sub, cls=cls, ) .replace('<h4>', '<div class="ac-sub" style="margin-bottom:-6px">%s</div><h4>' % step, 1)

    def su(page_card):
        return back_ph('Account', 'Create account') + '<div class="pad" style="gap:14px">' + page_card + '</div>'

    inv = step_card('Step 1 of 4 · Invite code', 'Orbyn is invite-only for now',
                    field('Invite code', tin('K7QM-2XWH-9QXA-3C2D', mono=True, w='100%'), small='Capitals or lowercase, with or without dashes or spaces.'),
                    acts('<span class="btn">Continue</span>'),
                    lnks('Already have an account? ' + lnk('Sign in'), lnk('Use without an account')))
    add('acct-signup-invite', 'Sign up: invite code', S(
        'acct-signup-invite', 'Settings › Account: create account, invite code (step 1 of 4)',
        'Shown while sign-up is invite-only; the server decides, and the step disappears when sign-up opens. The code is its own first step, before the email, so an error can never show anything about an email. Format XXXX-XXXX-XXXX-XXXX, 16 characters from the letters and digits Orbyn issues (never I, L, O or U). The field takes upper or lower case, ignores hyphens and spaces, and reads lookalikes as one (O as 0, I and L as 1); it shows capitals and adds the hyphens as you type. '
        'Continue is off until the code is complete. The code is checked here without being spent; it is used when the account is created. The error, too-many-tries and network states are the ones drawn for Planner (p-signup-invite-error, -limited, -network) with the same wording.',
        su(inv), signed=False))
    det = step_card('Step 2 of 4 · Email and password', 'Create your account',
                    '<div class="ac-sub" style="display:flex;gap:6px;align-items:center"><span class="st beta">Invite accepted</span></div>',
                    field('Email', tin('sam@example.com', w='100%')),
                    field('Password', tin(pw(10), w='100%'), small='Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code to confirm your address.'),
                    acts('<span class="btn">Continue with a password</span>'),
                    '<div class="ac-sub" style="display:flex;gap:8px;align-items:center"><span class="ghost dis">Continue with a passkey</span><span class="st planned"><i class="sd"></i>Planned</span><span>Not available yet.</span></div>')
    add('acct-signup-details', 'Sign up: email and password', S(
        'acct-signup-details', 'Create account: email and password (step 2 of 4)',
        'After an accepted code the form shows “Invite accepted”. An account has only an email address, so there is no name field. Signing up with an email that already has an account keeps the non-revealing answer: nothing here shows whether an email has an account. Step 2 and later end at their button, with no sign-in or local-only links.',
        su(det), signed=False))
    chk = step_card('Step 2 of 4 · Email and password', 'Checking this device',
                    '<p>Orbyn does a short check on this device before it sends your code. This takes a moment, sometimes a few seconds.</p>',
                    bar(62, 'Checking this device…', ''), acts('<span class="ghost">Cancel</span>'))
    add('acct-signup-check', 'Sign up: checking this device', S(
        'acct-signup-check', 'Create account: checking this device (a visible wait)',
        'When the server asks for proof of work (it answers 428), the desktop app does the work itself and shows it as a wait: a progress bar and Cancel. The helper line and bar appear only if it takes longer than 400 ms; the form behind is off. No technical terms. '
        'Cancel returns to the form with everything still typed and nothing sent.', su(chk), signed=False))
    chk_f = step_card('Step 2 of 4 · Email and password', 'We couldn’t finish checking this device',
                      err('The check could not complete. Nothing was sent, and what you typed is kept.'), field('Email', tin('sam@example.com', w='100%')), field('Password', tin(pw(10), w='100%')), acts('<span class="btn">Try again</span>', '<span class="ghost">Cancel</span>'))
    add('acct-signup-check-failed', 'Sign up: check failed', S(
        'acct-signup-check-failed', 'Create account: couldn’t finish checking this device',
        'If the check can’t complete the card says so plainly and offers Try again. Nothing was sent; the form stays filled in. Red is only the failure message.', su(chk_f), signed=False))
    chk_t = step_card('Step 2 of 4 · Email and password', 'Too many attempts',
                      err('Too many attempts. Try again in 42 minutes.'), field('Email', tin('sam@example.com', w='100%')), field('Password', tin(pw(10), w='100%')), '<div class="ac-sub">The email stays in the field. The button turns on when the time is up.</div>', acts('<span class="btn dis">Try again</span>'))
    add('acct-signup-too-many', 'Sign up: too many attempts', S(
        'acct-signup-too-many', 'Create account: too many attempts',
        'After too many tries in an hour. The message gives a retry time that counts down live: minutes, then “in under a minute”. The button stays off until then; the email stays in the field.', su(chk_t), signed=False))

    def code_card(code='ABCD-EFGH', bad=False, errtxt='', top='', foot=None, send='<span class="ac-lnk" role="link" tabindex="0">Send a new code</span>'):
        c = ('<div class="pd-fld"><span>8-character code</span><div class="tin ac-code%s" aria-label="8-character code"><span%s>%s</span></div>%s</div>'
             % (' bad' if bad else '', ' class="acph"' if code == 'ABCD-EFGH' else '', code, ('<small class="pd-err">%s</small>' % errtxt) if errtxt else ''))
        return step_card('Step 3 of 4 · Check your email', 'Check your inbox', '<p>Enter the 8-character code we emailed to sam@example.com. It works for 30 minutes.</p>', top, c,
                         acts('<span class="btn%s">Verify</span>' % ('' if code != 'ABCD-EFGH' else ' dis')),
                         lnks(send, 'Wrong address? ' + lnk('Change email')) if foot is None else foot)

    add('acct-signup-email-code', 'Sign up: email code', S(
        'acct-signup-email-code', 'Create account: the emailed code (step 3 of 4)',
        'An emailed 8-character code in one field, grouped like K7QM-R4TW. It accepts paste with or without the hyphen or spaces, adds the hyphen after four characters, shows capitals and ignores case; the code has 8 characters from a 30-symbol alphabet that never has 0, O, 1, I, L or U. Verify turns on at eight characters. '
        'Resend waits a minute (“Send a new code in 1:00”). Change email returns to step 2 with the same invite accepted; the invite is spent only when the code is verified. The pending sign-up expires after 30 minutes.',
        su(code_card()), signed=False))
    add('acct-signup-code-wrong', 'Sign up: wrong code', S(
        'acct-signup-code-wrong', 'Create account: wrong code',
        'A wrong code turns the field red and says “That code isn’t right. Use the code in the newest email.” The field keeps what was typed so a typo can be fixed; five wrong codes ask for a new code.',
        su(code_card(code='K7QM-R4TX', bad=True, errtxt='That code isn’t right. Use the code in the newest email.')), signed=False))
    add('acct-signup-code-expired', 'Sign up: expired code', S(
        'acct-signup-code-expired', 'Create account: expired code',
        'A code is valid for 30 minutes. After that the card says it expired and makes Send a new code the main action; the typed code is cleared.',
        su(code_card(code='ABCD-EFGH', top=err('That code has expired. Send a new code to continue.'),
                     foot=acts('<span class="btn">Send a new code</span>') + lnks('Wrong address? ' + lnk('Change email')))), signed=False))
    done = step_card('Step 4 of 4 · Done', 'Your account is ready', '<p>You’re signed in as sam@example.com on this computer.</p>',
                     note('Next, Orbyn asks how to connect this computer’s settings to your account. You can skip it and do it later in Account.', 'i-info'),
                     acts('<span class="btn">Continue</span>'))
    add('acct-signup-done', 'Sign up: done', S(
        'acct-signup-done', 'Create account: done (step 4 of 4)',
        'The last step confirms the account and leads to Connect this computer’s settings (acct-connect-workspace) when this computer already has settings. The person is signed in now, so the sidebar footer shows the sync status.', su(done), signed=True))

    # ================================================================== two-factor
    def tf_card(title, body, code, bad=False, errtxt='', foot=None, label='6-digit code'):
        c = ('<div class="pd-fld"><span>%s</span><div class="tin ac-code%s">%s</div>%s</div>' % (label, ' bad' if bad else '', code, ('<small class="pd-err">%s</small>' % errtxt) if errtxt else ''))
        return ac_card(title, '<p>%s</p>' % body, c, acts('<span class="btn">Verify</span>', '<span class="ghost">Cancel</span>'), foot or '', cls='ac-wide')

    def tfp(card):
        return back_ph('Account', 'Sign in · two-factor') + '<div class="pad" style="gap:14px">' + card + '</div>'

    add('acct-2fa-code', 'Two-factor: code', S('acct-2fa-code', 'Sign in: two-factor code',
                                              'When the account has two-factor on, sign-in asks for the 6-digit authenticator code (it changes every 30 seconds) after the password. The field takes digits only and Verify turns on at six. “Use a recovery code” switches to the recovery field. Turning two-factor on or off is done on orbyn.dev in the beta.',
                                              tfp(tf_card('Enter your two-factor code', 'Open your authenticator app and enter the 6-digit code for Orbyn.', '482 913', foot=lnks(lnk('Use a recovery code')))), signed=False))
    add('acct-2fa-wrong', 'Two-factor: wrong code', S('acct-2fa-wrong', 'Sign in: wrong two-factor code',
                                                      'A wrong code turns the field red and says codes change every 30 seconds and how many tries are left. The field keeps the digits so a typo can be fixed. Five wrong codes close the sign-in (acct-2fa-closed).',
                                                      tfp(tf_card('Enter your two-factor code', 'Open your authenticator app and enter the 6-digit code for Orbyn.', '482 914', bad=True,
                                                                  errtxt='That code isn’t right. Codes change every 30 seconds, so try the current one. 3 tries left.', foot=lnks(lnk('Use a recovery code')))), signed=False))
    closed = ac_card('Sign-in closed', err('Five codes in a row didn’t work, so this sign-in was closed. Nothing was changed on your account.'), '<p>Start again with your email and password. If you can’t use your authenticator, use one of your recovery codes.</p>',
                     acts('<span class="btn">Start again</span>', '<span class="ghost">Back to Account</span>'), cls='ac-wide')
    add('acct-2fa-closed', 'Two-factor: sign-in closed', S('acct-2fa-closed', 'Sign in: closed after five wrong codes',
                                                           'The closed state of acct-2fa-wrong. After five wrong codes in a row the sign-in closes: the card says so plainly, nothing on the account changed, and Start again returns to the email and password step. Red is only the failure message.',
                                                           tfp(closed), signed=False))
    add('acct-2fa-recovery', 'Two-factor: recovery code', S('acct-2fa-recovery', 'Sign in: recovery code',
                                                            'A recovery code replaces the authenticator code once. A recovery code is XXXXX-XXXXX, ten plain letters and digits (A–Z and 2–7) with a hyphen after five. Ten are made when two-factor is set up on orbyn.dev, each works once and is shown once. The field takes upper or lower case and ignores the hyphen and spaces. After signing in with one, Orbyn says how many are left and offers to make new ones on orbyn.dev.',
                                                            tfp(tf_card('Enter a recovery code', 'Use one of the ten recovery codes you saved when you set up two-factor on orbyn.dev. Each code works once.', 'KJQMR-4WXTP', label='Recovery code',
                                                                        foot=lnks(lnk('Use an authenticator code instead')))), signed=False))
    add('acct-2fa-recovery-wrong', 'Two-factor: wrong recovery code', S('acct-2fa-recovery-wrong', 'Sign in: wrong recovery code',
                                                                        'A recovery code that isn’t accepted says so and does not say whether it was used before. The field keeps the text. Red is only the failed field.',
                                                                        tfp(tf_card('Enter a recovery code', 'Use one of the ten recovery codes you saved when you set up two-factor on orbyn.dev. Each code works once.', 'KJQMR-4WXTQ', bad=True, label='Recovery code',
                                                                                    errtxt='That recovery code didn’t work. Check it, or use a code you haven’t used.', foot=lnks(lnk('Use an authenticator code instead')))), signed=False))

    # ================================================================== new-device approval, new device side and trusted side
    def dv(card):
        return back_ph('Account', 'Sign in · approve this device') + '<div class="pad" style="gap:14px">' + card + '</div>'

    pair = '<div class="ac-pair"><span>Check that this code matches</span><b>418 207</b><span>Your other device shows the same code. Both screens must match.</span></div>'
    add('acct-device-waiting', 'New device: waiting for approval', S(
        'acct-device-waiting', 'New device: waiting for approval',
        'A new device asks a trusted device first. This screen shows the matching code and says where to look; it waits, with a spinner after 400 ms, and Cancel stops the request. The request expires after ten minutes and says how long is left. '
        'Approval is a two-way code comparison: both screens show a code and the person confirms they match. A person who can’t reach another trusted device can use a two-factor recovery code if the account has two-factor on.',
        dv(ac_card('Approve this sign-in on another device', '<p>We asked your other devices to approve this one. Open Orbyn on a device you trust, compare the codes and allow it.</p>', pair,
                   '<div class="ac-sub" style="display:flex;gap:8px;align-items:center"><i class="spin" aria-label="Waiting"></i>Waiting for approval · this request expires in 9:32</div>', acts('<span class="ghost">Cancel</span>'), cls='ac-wide')), signed=False))
    add('acct-device-approved', 'New device: approved', S(
        'acct-device-approved', 'New device: approved',
        'When a trusted device allows it, the card says so and finishes signing in. This lasts a moment, then the Account page shows the signed-in state and Connect this computer’s settings if this computer has settings.',
        dv(ac_card('Approved', '<p>Mac mini allowed this sign-in. Finishing up…</p>', bar(80, 'Signing you in…', ''), cls='ac-wide')), signed=False))
    add('acct-device-denied', 'New device: not allowed', S(
        'acct-device-denied', 'New device: not allowed',
        'If a trusted device says no, this device is not signed in and nothing is kept. The message says what to do next without blaming anyone. Red is only the failure message.',
        dv(ac_card('This sign-in wasn’t allowed', err('A device you trust said no. If this was you, try again, or sign in from a device you already trust.'), acts('<span class="btn">Try again</span>', '<span class="ghost">Back to Account</span>'), cls='ac-wide')), signed=False))
    add('acct-device-timeout', 'New device: timed out', S(
        'acct-device-timeout', 'New device: nobody approved in time',
        'After ten minutes without an answer the request ends. The card says so and offers Try again, which asks again with a new code.',
        dv(ac_card('No one approved this sign-in in time', '<p>A request expires after 10 minutes. Open Orbyn on one of your trusted devices and try again. The code on this screen changes each time.</p>', acts('<span class="btn">Try again</span>', '<span class="ghost">Back to Account</span>'), cls='ac-wide')), signed=False))
    mism = ac_card('The codes didn’t match', err('The code on the other device wasn’t the same as the one on this screen, so this sign-in was closed. No one is signed in.'), '<p>If you started this sign-in, try again and compare the codes carefully. If you didn’t, you don’t need to do anything.</p>',
                   acts('<span class="btn">Try again</span>', '<span class="ghost">Back to Account</span>'), cls='ac-wide')
    add('acct-device-codes-mismatch', 'New device: codes don’t match', S('acct-device-codes-mismatch', 'New device: the codes didn’t match',
                                                                        'When the person on a trusted device says the codes don’t match, the request is closed on both screens. This device is not signed in and nothing is kept. The message says what happened and what to do without blaming anyone. Red is only the failure message.',
                                                                        dv(mism), signed=False))
    appr = ('<div style="display:flex;flex-direction:column;gap:8px"><div class="ac-two" style="grid-template-columns:auto minmax(0,1fr);gap:4px 14px;background:var(--raise);padding:10px 12px;border-radius:12px;font-size:12.5px;color:var(--t2)">'
            '<span class="t3">Device</span><span>Orbyn Planner on iPad</span><span class="t3">Where</span><span>Near Melbourne</span><span class="t3">When</span><span>Just now</span></div>'
            '<div class="ac-pair"><b>418 207</b><span>Check that the iPad shows the same code.</span></div></div>')
    add('acct-device-approve-prompt', 'Trusted device: approve a sign-in', TH(
        'acct-device-approve-prompt', 'Trusted device: approve a new sign-in',
        'A trusted device gets a dialog when another device asks to sign in: the device name the person chose and its app (“Orbyn Planner on iPad”), roughly where and when, and the code to compare with the new device’s screen. The two choices are “Codes match · Allow” and “Codes don’t match” (which closes the request, see acct-device-codes-mismatch); the dialog never auto-allows and expires with the request after ten minutes. '
        'If this device was trusted less than an hour ago it can’t approve; the dialog then says how long is left (see devices-remove-too-new for the wording).',
        dlg('New sign-in', appr, '<span class="ghost">Codes don’t match</span><span class="btn">Codes match · Allow</span>', w=460, sub='Compare this code with the one on the new device. Only allow it if they match.')))

    # ================================================================== change password
    def pwp(card, desc_nav='Change password', extra=''):
        return back_ph('Account', desc_nav) + '<div class="pad" style="gap:14px">' + card + extra + '</div>'

    def pwcard(cur=pw(10), new=pw(14), conf=pw(14), cur_bad=False, new_bad=False, conf_bad=False, cur_err='', new_err='', conf_err='', top='', btn_html='<span class="btn">Change password</span>', dis=False):
        c = (top + field('Current password', tin(cur, w='100%', bad=cur_bad), errtxt=cur_err) + field('New password', tin(new, w='100%', bad=new_bad), small='' if new_err else 'Use at least 12 characters.', errtxt=new_err)
             + field('Confirm new password', tin(conf, w='100%', bad=conf_bad), errtxt=conf_err))
        return ac_card('Change password <span class="st planned"><i class="sd"></i>Planned</span>', c, acts(btn_html, '<span class="ghost">Cancel</span>'), cls='ac-wide')

    PWD = 'Planned: changing the password is not in the Engine yet, so the app does not offer it in the beta. Settings › Account › Password. '
    add('acct-password-form', 'Change password: form', S('acct-password-form', 'Account › Password: change',
                                                        PWD + 'Current, new and confirm. The button stays Change password; nothing is checked until it is pressed. After a successful change this device stays signed in and other devices are asked to sign in again. '
                                                        'A silent re-register at sign-in, after the account setup is updated, shows no copy at all.', pwp(pwcard()), signed=True))
    add('acct-password-checking', 'Change password: checking', S('acct-password-checking', 'Account › Password: checking',
                                                                PWD + 'The button reads “Changing…” and the fields are off. The spinner appears only after 400 ms.',
                                                                pwp(pwcard(btn_html='<span class="btn dis"><i class="spin" aria-label="Working" style="border-color:var(--btnt);border-top-color:transparent"></i>&nbsp;Changing…</span>')), signed=True))
    add('acct-password-wrong', 'Change password: wrong current password', S('acct-password-wrong', 'Account › Password: wrong current password',
                                                                           PWD + 'A wrong current password is said under that field; the new and confirm fields keep what was typed.',
                                                                           pwp(pwcard(cur=pw(8), cur_bad=True, cur_err='That isn’t your current password.')), signed=True))
    add('acct-password-weak', 'Change password: too short', S('acct-password-weak', 'Account › Password: too short',
                                                             PWD + 'A new password under 12 characters says so under its field; Change password stays off until it is long enough.',
                                                             pwp(pwcard(new=pw(7), conf=pw(7), new_bad=True, new_err='Too short. Use at least 12 characters.', btn_html='<span class="btn dis">Change password</span>')), signed=True))
    add('acct-password-mismatch', 'Change password: passwords don’t match', S('acct-password-mismatch', 'Account › Password: passwords don’t match',
                                                                             PWD + 'If the two new passwords differ, the confirm field says so.',
                                                                             pwp(pwcard(conf=pw(13), conf_bad=True, conf_err='The two passwords don’t match.')), signed=True))
    add('acct-password-error', 'Change password: couldn’t change', S('acct-password-error', 'Account › Password: couldn’t change',
                                                                   PWD + 'If Orbyn can’t be reached the form stays filled in and says nothing changed, with Try again. Red is only the failure message.',
                                                                   pwp(pwcard(top=err('Couldn’t change your password. Nothing changed. Check your connection and try again.'), btn_html='<span class="btn">Try again</span>')), signed=True))
    add('acct-password-done', 'Change password: done', S('acct-password-done', 'Account › Password: changed',
                                                        PWD + 'The form closes, the Password row reads “Changed just now” and a quiet note says this device stays signed in and other devices will ask for the new password. The owner is also emailed (the notice email is drawn in Account Designs, em-password-changed).',
                                                        account_page(pw_small='Changed just now', row_pw='<span class="ghost">Change</span><span class="st planned"><i class="sd"></i>Planned</span>', extra_top='<div class="ac-note" style="margin:0 0 8px">%s<div><b>Password changed.</b> You’re still signed in here. Your other devices will ask you to sign in again.</div></div>' % ic('i-check2', 'ic sm')), signed=True, h=1220))
    add('acct-password-too-new', 'Change password: device too new', S('acct-password-too-new', 'Account › Password: this device is too new',
                                                                      PWD + 'A device trusted less than an hour ago can’t change the password. The form is filled in and Change password is off; the message says how long is left and counts down live (minutes, then “in under a minute”). The account’s very first device is exempt, because there is no older device to wait for.',
                                                                      pwp(pwcard(top=err('This device was just added. You can change your password from it in 38 minutes.'), btn_html='<span class="btn dis">Change password</span>')), signed=True))
    other = (back_ph('Account', 'Sign in') + '<div class="pad" style="gap:14px">' +
             ac_card('Sign in <span class="st planned"><i class="sd"></i>Planned</span>', note('<b>Your password was changed on another device.</b> Sign in with the new one.', 'i-info'), field('Email', tin('sam@example.com', w='100%')), field('Password', tin('', w='100%')),
                     acts('<span class="btn">Sign in</span>'), lnks(lnk('Forgot your password?')), cls='ac-wide') + '</div>')
    add('acct-password-other-device', 'Change password: seen on another device', S('acct-password-other-device', 'Another device after a password change',
                                                                                  'Planned, with the rest of password change. Every other device is signed out after a password change. The next time one opens Orbyn it shows the sign-in card with a quiet line saying why. No sign-in is attempted with the old password.', other, signed=False))

    # ================================================================== sync line, popover and states
    def zone_row(name, small, right='', later=False):
        return '<div class="ac-zone%s"><b>%s</b><span class="t3" style="font-size:12px">%s</span><small>%s</small></div>' % (' later' if later else '', name, right, small)

    def pop(title, big_icon, big, sub, zones, acts_html, tag=''):
        return popover('<h5>%s</h5><div class="ac-big">%s%s</div><div class="ac-sub">%s</div>%s%s<div class="ac-acts">%s</div><span class="ac-lnk" role="link" style="font-size:12px">Account settings</span>'
                       % (title, big_icon, big, sub, tag, zones, acts_html))

    z_ok = zone_row('Settings', 'Last synced 09:38', '0 waiting')
    P_OK = pop('Sync', ic('i-check2', 'ic sm'), 'Up to date', 'Your settings are the same on every signed-in computer.', z_ok, '<span class="ghost">Sync now</span><span class="ghost">Pause sync</span>')
    add('sync-line', 'Sync line: sidebar footer', frame(
        B, 'sync-line', 'Sync line: the sidebar footer',
        'Signed in, the bottom of the left bar shows the avatar and a compact sync status beside Settings. Clicking the status opens the popover. The status is quiet when everything is fine (a check and “Synced”), and says what is wrong in words otherwise: Syncing…, Offline · 3 waiting, Paused, Review changes (amber, because it asks you to look) and Couldn’t sync (red, only when the server refused a change). '
        'Signed out or local-only, the footer is just the Settings row. Phase 1 syncs personal settings only; the status never mentions threads.',
        with_footer(left_bar(project_tree('', False, True)), 'ok'), '',
        '<div class="ac-pop" style="left:auto;right:24px;top:110px;width:360px"><h5>Sync line states</h5>' + ''.join(
            '<div class="ac-zone"><span style="display:flex;gap:8px;align-items:center;color:var(--t1)">%s%s</span><span class="t3" style="font-size:12px">%s</span></div>'
            % (foot_state(k)[0], foot_state(k)[1], m) for k, m in
            (('ok', 'Nothing waiting'), ('syncing', 'Sending or receiving'), ('offline', 'No connection; changes kept here'), ('paused', 'Paused by you'), ('conflict', 'Changed on two devices'), ('error', 'The server refused a change'))) + '</div>',
        ph=PH, tl=TL, ecomp=B.ecomp))
    add('sync-popover', 'Sync popover: up to date', TH(
        'sync-popover', 'Sync popover: up to date',
        'The popover lists only the zones that exist. Today that is one row, Settings, with the number of changes waiting and when it last synced. Sync now sends and fetches at once; Pause sync stops it until Resume. Account settings opens Settings › Account. '
        'Unbuilt zones are never shown as rows here; the sample frame (sync-popover-sample-later) shows how more rows will look.', P_OK, open_=True))
    P_OFF = pop('Sync', ic('i-cloudoff', 'ic sm'), 'Offline', 'No connection. 3 changes are saved on this computer and will send when you’re back online.',
                zone_row('Settings', 'Last synced 09:38', '3 waiting'), '<span class="ghost dis">Sync now</span><span class="ghost">Pause sync</span>')
    add('sync-popover-offline', 'Sync popover: offline', TH('sync-popover-offline', 'Sync popover: offline',
                                                            'Offline, the popover says so and counts what is waiting; Sync now is off until a connection returns. Nothing is lost; the changes sit on this computer.', P_OFF, state='offline', open_=True))
    P_ERR = pop('Sync', ic('i-alert', 'ic sm'), 'Couldn’t sync', 'The server didn’t accept 1 change. Nothing was lost; it is kept here.',
                zone_row('Settings', '1 change couldn’t be sent · last synced 09:38', '1 waiting'), '<span class="btn">Try again</span><span class="ghost">Pause sync</span>')
    add('sync-popover-failed', 'Sync popover: couldn’t sync', TH('sync-popover-failed', 'Sync popover: couldn’t sync',
                                                                'Red appears only when the server refused a change. The popover says how many changes are kept, offers Try again, and links to Account settings for the details. The footer reads “Couldn’t sync”.', P_ERR, state='error', open_=True))
    laters = ''.join(zone_row(n, d, r, later=True) for n, d, r in (('Settings', 'Last synced 09:38', '0 waiting'), ('Profiles', 'Last synced 09:38', '0 waiting'), ('Workflows and prompts', 'Syncing…', '2 waiting'),
                                                                    ('Trust data', 'Paused for this zone', 'Paused')))
    P_LATER = pop('Sync', ic('i-check2', 'ic sm'), 'Up to date', 'Sample for later: the pattern for when more kinds of data sync. These rows do not exist yet.', laters,
                  '<span class="ghost">Sync now</span><span class="ghost">Pause sync</span>', tag='<div class="ac-sub"><span class="st planned"><i class="sd"></i>Sample for later</span></div>')
    add('sync-popover-sample-later', 'Sync popover: sample for later', TH('sync-popover-sample-later', 'Sync popover: sample for later',
                                                                         'A sample of the multi-row pattern, marked “Sample for later”: each kind of data that syncs gets a row with its own state, so one can be paused or waiting without the others. Profiles, workflows, prompts and trust data are not synced yet and never appear as rows in a real state.', P_LATER, open_=True))
    P_PAUSED = pop('Sync', ic('i-pause', 'ic sm'), 'Paused', 'You paused sync. Changes are kept on this computer and don’t send or arrive until you resume.',
                   zone_row('Settings', 'Last synced 09:38', '2 waiting'), '<span class="btn">Resume sync</span>')
    add('sync-paused', 'Sync: paused', TH('sync-paused', 'Sync: paused by the person',
                                         'Paused is a choice, so it is neutral, not an error. The footer reads “Paused”, the popover says what that means and Resume sync is the one action. Pausing survives a restart.', P_PAUSED, state='paused', open_=True))
    P_CONF = pop('Sync', '<i class="ac-d amber"></i>', 'Kept the newer change', '2 settings changed on this device and on Mac mini while one was offline. Orbyn kept the newer change in each case.',
                 zone_row('Settings', 'Last synced 09:38', '2 to review'), '<span class="btn">Review changes</span><span class="ghost">Dismiss</span>')
    add('sync-conflict', 'Sync: changed on two devices', S(
        'sync-conflict', 'Sync: changed on two devices',
        'The Engine merges settings one setting at a time and the newer change wins automatically. A conflict is shown only when the same setting changed on two devices while one of them was offline: the popover and this page say “Kept the newer change” and list each setting with both values and what was kept. “Use the other value” switches a row afterwards. Amber marks it as something to look at; nothing is blocked and nothing is lost.',
        list_ph('Account') .replace('<h3 style="font-size:18px">Account</h3>', '<h3 style="font-size:18px">Changes on two devices</h3>') +
        '<div class="pad" style="gap:12px"><div class="t3" style="font-size:12.5px;line-height:1.5">These settings changed on this device and on Mac mini while one was offline. Orbyn kept the newer change.</div>'
        '<div class="ac-merge h"><span>Setting</span><span>This device</span><span>Mac mini</span><span></span></div>'
        '<div class="ac-merge"><span><b>Color theme</b><small>Appearance</small></span><span>Dim<small>14:02</small></span><span><b>Dark</b><small>Kept the newer change · 14:09</small></span><span class="ghost">Use the other value</span></div>'
        '<div class="ac-merge"><span><b>Default profile</b><small>Crew</small></span><span><b>Careful</b><small>Kept the newer change · 14:20</small></span><span>Fast<small>13:55</small></span><span class="ghost">Use the other value</span></div>'
        '<div style="display:flex;gap:8px;padding-top:6px"><span class="btn">Done</span></div></div>', state='conflict', h=700, nav_on='Account',
        over=popover(P_CONF[P_CONF.index('>') + 1:P_CONF.rindex('</div>')], left=10, bottom=48)))
    add('sync-conflict-resolved', 'Sync: conflict resolved', S(
        'sync-conflict-resolved', 'Sync: conflict reviewed',
        'After “Use the other value”, the row says which value is now in use and when, and the sidebar footer returns to “Synced”. A short message says what changed. Nothing here needs undoing; changing it again is a normal setting change that syncs.',
        list_ph('Account').replace('<h3 style="font-size:18px">Account</h3>', '<h3 style="font-size:18px">Changes on two devices</h3>') +
        '<div class="pad" style="gap:12px"><div class="ac-note">%s<div><b>Color theme is now Dim.</b> You chose the other value; it will reach your other devices.</div></div>'
        '<div class="ac-merge h"><span>Setting</span><span>This device</span><span>Mac mini</span><span></span></div>'
        '<div class="ac-merge"><span><b>Color theme</b><small>Appearance</small></span><span><b>Dim</b><small>In use · just now</small></span><span>Dark<small>14:09</small></span><span class="ghost">Undo</span></div>'
        '<div class="ac-merge"><span><b>Default profile</b><small>Crew</small></span><span><b>Careful</b><small>Kept the newer change · 14:20</small></span><span>Fast<small>13:55</small></span><span class="ghost">Use the other value</span></div></div>' % ic('i-check2', 'ic sm'),
        state='ok', h=700))
    add('sync-first-sync', 'Sync: first sync', S(
        'sync-first-sync', 'Sync: the first sync',
        'Right after connecting a local-only workspace (default “Combine them”), the footer reads “Syncing…” and the Settings row counts up. The first sync can take a little longer; it can be paused, and it never blocks work. When it ends the row reads Up to date and the footer returns to Synced.',
        account_page(state_txt='Syncing · 11 of 24 settings', sync_right='<span class="ghost">Pause</span>'), state='syncing', h=1160))
    # narrow: the status moves to the title bar
    nar = Tpl(s).chat('sync-line-narrow', 'Sync line: narrow window',
                       'Below the width where the left bar folds away its footer is hidden too, so the sync status moves to the right end of the title bar as one icon button in the same state colour. It opens the same popover. Signed out, nothing shows there.',
                       TL, width=640)
    chipb = ('<div class="ac-tbc"><span class="tbi on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Sync: up to date" title="Sync: up to date">%s</span></div>' % ic('i-check2', 'ic'))
    nar = nar.replace('</div><div class="ebody"', '</div>' + chipb + '<div class="ebody"', 1)
    nar = nar.replace('</main></div></div></div></section>', popover(P_OK[P_OK.index('>') + 1:P_OK.rindex('</div>')], left=0, bottom=0).replace('left:0px;bottom:0px', 'right:14px;top:44px;left:auto;bottom:auto') + '</main></div></div></div></section>', 1)
    add('sync-line-narrow', 'Sync line: narrow window', nar)

    # ================================================================== devices
    def dpage(rows, title='Devices', extra='', n=None, tail='', win=False):
        h = back_ph('Account', title, '') + '<div class="pad" style="gap:0px">' + extra
        h += '<div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:4px">Devices signed in to your account. Each one shows the Orbyn app it signs in to.</div>' + rows
        h += '<div style="padding:12px 0 6px;display:flex;flex-direction:column;gap:8px">%s%s</div>%s</div>' % (HONEST, WINNOTE if win else '', tail)
        return h

    NEWDEV = dev_row('Work laptop', 'Windows 11', 'Orbyn Engineering', 'Trusted since today 13:20 · Too new for some actions until 14:20', icon='i-laptop')
    FULL = (DEVS[0] + DEVS[1] + DEVS[2] + NEWDEV + dev_row('Firefox on the work PC', 'Web', 'Orbyn Planner', 'Trusted since 6 Nov 2026 · 1 day ago · Seen 3 hours ago', icon='i-globe'))
    add('devices-list', 'Devices: list', S(
        'devices-list', 'Account › Devices',
        'Each trusted device shows the name the person chose, its platform, the Orbyn app it signs in to (“Orbyn Engineering” or “Orbyn Planner”), “Trusted since” with the date and the relative age after it, and when it was last seen. A device trusted less than an hour ago says “Too new for some actions until 14:20”. This device is marked and has no menu entry for Remove. Each other device’s menu has Rename and Remove. '
        'The note under the list says every trusted device can open all of the account’s Orbyn data, including other Orbyn apps, until per-app access exists; it does not imply each app is walled off. macOS shows no other note; on Windows a second note is added (devices-list-windows).',
        dpage(FULL), h=760))
    wait = dev_row('iPad', 'iPadOS 18 · asks to sign in', 'Orbyn Planner', 'Waiting for approval · Near Melbourne · Just now', icon='i-phone', wait=True, actions='<span class="ghost">Don’t allow</span><span class="btn">Compare codes</span>')
    add('devices-waiting-approval', 'Devices: waiting for approval', S(
        'devices-waiting-approval', 'Account › Devices: a device waiting for approval',
        'A device that asked to sign in appears at the top with its app, where and when, and Compare codes or Don’t allow (Compare codes opens the same dialog as on trusted devices, acct-device-approve-prompt, where both screens’ codes are compared). It disappears when it is answered or the request expires.',
        dpage(FULL, extra=wait), h=800))
    add('devices-empty', 'Devices: only this device', S(
        'devices-empty', 'Account › Devices: only this device',
        'With no other device the list shows this one and a line saying how to add another: sign in to Orbyn on it and approve it here.',
        dpage(DEVS[0], tail='<div class="ac-note" style="margin-top:6px">%s<div><b>This is the only device signed in.</b> To add another, sign in to Orbyn on it, then approve it from here or any trusted device.</div></div>' % ic('i-info', 'ic sm')), h=640))
    dsk = '<div class="ac-sk" aria-busy="true" aria-label="Loading devices">' + ''.join('<div class="ac-skr"><i style="width:28px;height:28px;border-radius:8px;flex:none"></i><i style="width:%dpx"></i><i style="width:80px;flex:none"></i></div>' % w for w in (160, 190, 140)) + '</div>'
    add('devices-loading', 'Devices: loading', S('devices-loading', 'Account › Devices: loading', 'Labels stay and rows load; the skeleton appears only after 400 ms.', dpage(dsk), h=640))
    add('devices-error', 'Devices: couldn’t load', S(
        'devices-error', 'Account › Devices: couldn’t load',
        'If the list can’t be read the page says so in a compact row with Try again and keeps the last list dimmed. Red is only this failure.',
        dpage('<div style="opacity:.55;pointer-events:none">%s</div>' % FULL, extra='<div class="ac-note" style="margin:0 0 8px;box-shadow:0 0 0 1px color-mix(in srgb,var(--red) 40%%,transparent)"><span style="color:var(--red);display:inline-flex">%s</span><div><b>Couldn’t load your devices.</b> Orbyn didn’t answer.<div style="margin-top:6px"><span class="ghost">Try again</span></div></div></div>' % ic('i-alert', 'ic sm')), h=800))
    add('devices-narrow', 'Devices: narrow window', S(
        'devices-narrow', 'Account › Devices in a narrow window',
        'In a narrow window each device row keeps its name, app label and menu; the platform and trust age wrap under the name and the tags sit on their own line.',
        dpage(DEVS[0] + DEVS[1] + DEVS[2]), narrow=True))
    ren = DEVS[2].replace('<b>Mac mini</b>', '<b><span class="tin" style="height:26px;width:170px;box-shadow:inset 0 0 0 1.5px var(--t1)">Mac mini<span class="pd-caret"></span></span></b>')
    add('devices-rename', 'Devices: rename', S(
        'devices-rename', 'Account › Devices: rename a device',
        'Rename turns the name into a field in place. Return saves, Escape cancels. The name is a label the person chooses, 1 to 100 characters; it is shown in the approval dialog and in the list.',
        dpage(DEVS[0] + DEVS[1] + ren), h=640))
    add('devices-remove-confirm', 'Devices: remove, confirm', S(
        'devices-remove-confirm', 'Account › Devices: remove Mac mini?',
        'Remove asks once and says what happens: the device is signed out, stops syncing, and keeps its own data on it. The default button is Cancel; the red button is the destructive one.',
        dpage(FULL), h=800, over=dlg('Remove Mac mini?', '', '<span class="ghost">Cancel</span><span class="danger">Remove device</span>', w=440,
                                      sub='It will be signed out of your account and stop syncing. Threads, code and settings already on it stay on that computer.')))
    add('devices-removed', 'Devices: removed', S(
        'devices-removed', 'Account › Devices: removed',
        'After removing, the row leaves the list and a short message says what happened. The removed device sees signout-other-device-removed the next time it opens Orbyn.',
        dpage(DEVS[0] + DEVS[1] + dev_row('Firefox on the work PC', 'Web', 'Orbyn Planner', 'Trusted since 6 Nov 2026 · 1 day ago · Seen 3 hours ago', icon='i-globe'),
              extra='<div class="ac-note" style="margin:0 0 8px">%s<div><b>Mac mini was removed.</b> It was signed out and stopped syncing.</div></div>' % ic('i-check2', 'ic sm')), h=760))
    add('devices-remove-too-new', 'Devices: remove, device too new', S(
        'devices-remove-too-new', 'Account › Devices: this device is too new to remove devices',
        'A device trusted less than an hour ago can’t remove other devices or approve sign-ins, and changing the password (Planned) is off too. The device row says “Too new for some actions until 14:20”, and Remove is off with the reason. The account’s very first device is exempt.',
        dpage(dev_row('Anh’s MacBook', 'macOS 15', 'Orbyn Engineering', 'Trusted since today 13:42 · Too new for some actions until 14:20', this=True, menu=False) + DEVS[1].replace('<span class="icb"', '<span class="icb" style="opacity:.4"', 1) + DEVS[2].replace('<span class="icb"', '<span class="icb" style="opacity:.4"', 1),
              extra='<div class="ac-note" style="margin:0 0 8px">%s<div><b>This device is too new for some actions until 14:20.</b> You can’t remove other devices, approve sign-ins or change the password from it yet. A device you trusted earlier can do it now.</div></div>' % ic('i-info', 'ic sm')), h=784))
    this = (back_ph('Devices', 'Anh’s MacBook') + '<div class="pad" style="gap:0px">' + field('Device name', tin('Anh’s MacBook', w='260px')) + '<div style="height:10px"></div>'
            + srow('Signs in as', 'The Orbyn app this computer uses', '<span class="ac-tag">Orbyn Engineering</span>') + srow('Platform', 'macOS 15 · Orbyn Engineering 0.1.0 (1)', '')
            + srow('Trusted since', '12 Jul 2026 · 4 months ago', '') + srow('Last synced', 'Just now', '')
            + srow('Sign-in stored in', 'The macOS Keychain on this computer. It is never sent anywhere.', '')
            + '<div style="padding:12px 0 6px">%s</div>' % HONEST + '</div>')
    add('devices-this-device-detail', 'Devices: this device', S(
        'devices-this-device-detail', 'Account › Devices: this device',
        'This device’s own page: its name (editable, 1 to 100 characters), the app it registers as (“Orbyn Engineering”), platform and app version, “Trusted since” with the date and relative age, last-synced time and where its sign-in is kept. A device under an hour old would add “Too new for some actions until 14:20” under Trusted since. Remove isn’t offered here; Sign out is on the Account page.',
        this, h=700))

    # ================================================================== sign-out
    def so_body(sub, items_stay, items_leave, h1='Stays on this computer'):
        return ('<div class="ac-two"><div><b>%s</b><ul>%s</ul></div><div><b>Stops</b><ul>%s</ul></div></div>'
                % (h1, ''.join('<li>%s</li>' % i for i in items_stay), ''.join('<li>%s</li>' % i for i in items_leave)))

    STAY = ['Threads, projects and the Crew ledger', 'Your settings (kept as they are)', 'Provider sign-ins']
    LEAVE = ['Settings sync', 'Access to your account on this computer', 'This device’s keys, removed from the macOS Keychain']
    KEEPCH = ('<div style="display:flex;flex-direction:column;gap:8px"><div class="ac-opt on"><span class="ac-rad"></span><div><b>Keep unsynced changes on this device</b>They stay here and sync the next time you sign in.</div></div>'
              '<div class="ac-opt"><span class="ac-rad"></span><div><b>Discard them</b>They are deleted from this device and never reach your other devices.</div></div></div>')
    add('signout-confirm', 'Sign out: confirm', S(
        'signout-confirm', 'Account: sign out of this computer?',
        'Sign out asks once and says what stays on this computer (threads, projects, the Crew ledger, settings, provider sign-ins) and what it removes: settings sync, account access and this device’s keys, which are deleted from the macOS Keychain. Other devices stay signed in. If settings changes haven’t synced the dialog adds the choice drawn in signout-with-unsynced (keep them on this device, or discard them). The default button is Cancel. Engineering keeps working without an account.',
        account_page(), h=1160, over=dlg('Sign out of this computer?', so_body('', STAY, LEAVE), '<span class="ghost">Cancel</span><span class="btn">Sign out</span>', w=480,
                                        sub='Signing out removes this device’s keys from the Keychain. Orbyn keeps working here without an account. Other devices stay signed in.')))
    add('signout-offline', 'Sign out: offline', S(
        'signout-offline', 'Account: sign out while offline',
        'Signing out needs no connection: this device’s keys are removed from the Keychain and the account is forgotten here, and the dialog says that other devices will still list it until you remove it from Account › Devices. Settings changes made offline are kept or discarded by the same choice as in signout-with-unsynced; kept ones sync the next time this device signs in.',
        account_page(state_txt='Offline · 3 changes waiting · last synced 09:38', sync_right='<span class="t3" style="font-size:12px">Waiting for a connection</span>'), state='offline', h=1160,
        over=dlg('Sign out while offline?', so_body('', STAY, LEAVE) + '<div class="ac-sub" style="margin-top:10px">3 settings changes haven’t synced.</div><div style="margin-top:6px">' + KEEPCH + '</div>', '<span class="ghost">Cancel</span><span class="btn">Sign out</span>', w=500,
                 sub='You’re offline. This computer will sign out now; its entry in your device list stays until you remove it from another device.')))
    add('signout-with-unsynced', 'Sign out: unsynced changes', S(
        'signout-with-unsynced', 'Account: sign out with changes that haven’t synced',
        'If settings changes haven’t synced the dialog says how many and asks what to do with them: “Keep unsynced changes on this device” (the default: they stay here and sync the next time it signs in) or “Discard them” (they are deleted and never reach other devices). Sync now, then sign out is also offered when there is a connection. Signing out removes this device’s keys from the Keychain either way. Nothing is dropped unless the person chooses Discard.',
        account_page(state_txt='Syncing · 3 changes waiting'), state='syncing', h=1160,
        over=dlg('Sign out with 3 changes not synced?', '<div class="ac-note">%s<div><b>3 settings changes haven’t reached your other devices yet.</b> Choose what happens to them. Signing out also removes this device’s keys from the Keychain.</div></div>%s' % (ic('i-info', 'ic sm'), KEEPCH),
                 '<span class="ghost">Cancel</span><span class="ghost">Sync now, then sign out</span><span class="btn">Sign out</span>', w=520)))
    add('signout-done', 'Sign out: done', S(
        'signout-done', 'Account: signed out',
        'After signing out the Account page returns to its signed-out state, the footer returns to a plain Settings row and a message says what stayed: threads, settings and projects are still here.',
        signed_out.replace('<div class="pad" style="gap:16px">', '<div class="pad" style="gap:16px"><div class="ac-note">%s<div><b>Signed out.</b> Your threads, projects and settings are still on this computer.</div></div>' % ic('i-check2', 'ic sm'), 1), signed=False))
    gone = ('<div style="display:flex;flex-direction:column;gap:10px"><div class="ac-note">%s<div><b>Your threads, projects and settings are still on this computer.</b> Orbyn keeps working without an account. Sign in again to sync your settings.</div></div></div>' % ic('i-info', 'ic sm'))
    add('signout-other-device-removed', 'Sign out: this device was removed', TH(
        'signout-other-device-removed', 'This device was removed from the account',
        'A device removed from another device finds out the next time it opens Orbyn: a dialog says it was signed out and what stayed. It offers Sign in; it can also be dismissed and Orbyn keeps working locally. Shown once.',
        dlg('This computer was removed from your account', gone, '<span class="ghost">Not now</span><span class="btn">Sign in</span>', w=460,
            sub='Someone with a trusted device removed it in Account › Devices, so you’re signed out here.')))

    # ================================================================== Confirm it's you (re-ask for the password before sensitive actions)
    def reauth(state='ask', action='', w=440):
        pwd = pw(0) if state in ('ask', 'wrong') else pw(10)
        c = field('Password', tin('' if state in ('ask', 'wrong') else pw(10), w='100%', bad=(state == 'wrong')),
                  errtxt='That isn’t your password. Check it and try again.' if state == 'wrong' else '')
        top = ''
        if action:
            top = '<div class="ac-note">%s<div><b>%s</b></div></div>' % (ic('i-shield', 'ic sm'), action)
        if state == 'throttled':
            top += err('Too many attempts. Try again in 12 minutes.')
        if state == 'network':
            top += err('Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed.')
        sub10 = '<div class="ac-sub">You won’t be asked again if you signed in within the last 10 minutes.</div>'
        confirm = {'ask': '<span class="btn dis">Confirm</span>',
                   'checking': '<span class="btn dis"><i class="spin" aria-label="Working" style="border-color:var(--btnt);border-top-color:transparent"></i>&nbsp;Checking…</span>',
                   'wrong': '<span class="btn dis">Confirm</span>', 'throttled': '<span class="btn dis">Confirm</span>', 'network': '<span class="btn">Try again</span>'}[state]
        return dlg('Confirm it’s you', top + c + sub10, '<span class="ghost">Cancel</span>' + confirm, w=w,
                   sub='Enter your password to continue.')

    RE_ACTIONS = ('Orbyn asks for your password again before exactly these actions: removing a device, signing out every session, turning two-factor off (that happens on orbyn.dev, so the app shows this only where it links there), changing protection (Planned) and deleting the account. Nothing else in Phase 1 asks; signing out of this device only does not. '
                  'It is not asked if you signed in within the last 10 minutes. ')
    add('acct-reauth', 'Confirm it’s you', S('acct-reauth', 'Confirm it’s you: asking for the password',
                                           RE_ACTIONS + 'The dialog asks for the password, says it won’t ask again for ten minutes after a sign-in, and has Cancel and Confirm. Confirm turns on once something is typed. Same fields and wording as the sign-in card.',
                                           account_page(), h=1160, over=reauth('ask')))
    add('acct-reauth-checking', 'Confirm it’s you: checking', S('acct-reauth-checking', 'Confirm it’s you: checking',
                                                               'After Confirm the button shows a spinner and “Checking…” and the field is off. The spinner appears only after 400 ms; with reduced motion it is a still ring.',
                                                               account_page(), h=1160, over=reauth('checking')))
    add('acct-reauth-wrong-password', 'Confirm it’s you: wrong password', S('acct-reauth-wrong-password', 'Confirm it’s you: wrong password',
                                                                           'A wrong password is said under the field and the field is cleared; the action is not done. Red is only the failed field and its message.',
                                                                           account_page(), h=1160, over=reauth('wrong')))
    add('acct-reauth-throttled', 'Confirm it’s you: too many attempts', S('acct-reauth-throttled', 'Confirm it’s you: too many attempts',
                                                                         'After too many tries in an hour the dialog says so with a retry time that counts down live (minutes, then “in under a minute”). Confirm stays off until then; Cancel closes the dialog and the action is not done.',
                                                                         account_page(), h=1160, over=reauth('throttled')))
    add('acct-reauth-network', 'Confirm it’s you: couldn’t reach Orbyn', S('acct-reauth-network', 'Confirm it’s you: couldn’t reach Orbyn',
                                                                          'If Orbyn can’t be reached the dialog says nothing was changed and offers Try again. The password stays typed. Offline, sensitive actions that need the server are off (see Settings › Account: offline).',
                                                                          account_page(), h=1160, over=reauth('network')))
    add('acct-reauth-narrow', 'Confirm it’s you: narrow window', S('acct-reauth-narrow', 'Confirm it’s you in a narrow window',
                                                                  'In a narrow window the dialog keeps its width up to the window and the buttons stay on one line.',
                                                                  narrow_page, narrow=True, over=reauth('ask', w=420)))
    def shift(html, dx, dy):
        assert html.find('style="width:') > 0 and html.find('class="dlg"') < html.find('style="width:')
        return html.replace('style="width:', 'style="transform:translate(%dpx,%dpx);width:' % (dx, dy), 1)

    def dimback(html):
        return html.replace('style="transform:', 'style="filter:brightness(.93);transform:', 1)

    def front(html):
        assert html.startswith('<div class="scrim">')
        return html.replace('<div class="scrim">', '<div class="scrim" style="background:transparent">', 1)

    rm_dlg = dlg('Remove Mac mini?', '', '<span class="ghost">Cancel</span><span class="danger">Remove device</span>', w=440,
                 sub='It will be signed out of your account and stop syncing. Threads, code and settings already on it stay on that computer.')
    add('acct-reauth-before-remove', 'Confirm it’s you before removing a device', S(
        'acct-reauth-before-remove', 'Confirm it’s you: before removing a device',
        'Pressing Remove device in devices-remove-confirm asks for the password again before anything is removed (unless the person signed in within the last 10 minutes). The remove dialog stays behind it; Cancel returns to it and nothing is removed.',
        dpage(FULL), h=800, over=dimback(shift(rm_dlg, -40, -70)) + front(shift(reauth('ask', action='To remove Mac mini'), 40, 60))))
    so_all = dlg('Sign out everywhere?', so_body('', ['Threads, projects and settings on each device', 'Provider sign-ins', 'Each device in your device list, until someone removes it'], ['Every session of your account, this one too', 'Settings sync on all 4 devices'], h1='Stays'),
                 '<span class="ghost">Cancel</span><span class="btn">Sign out everywhere</span>', w=520,
                 sub='Every session of your account ends, this one too, and this computer goes back to the signed-out state. Each device keeps its own data and works without an account.')
    add('signout-everywhere', 'Sign out everywhere', S(
        'signout-everywhere', 'Account: sign out everywhere?',
        'Sign out everywhere ends every session of the account, this device’s too, and the device lands on the signed-out state (signout-everywhere-done). Each device keeps its threads, projects and settings and works without an account, and stays in the account’s device list until someone removes it from Account › Devices. It asks for the password again (acct-reauth-before-signout-everywhere). A device that is still waiting for approval can’t use it. During the 7 days between asking for deletion and the deletion it is refused (signout-everywhere-blocked). The default button is Cancel.',
        account_page(), h=1160, over=so_all))
    add('acct-reauth-before-signout-everywhere', 'Confirm it’s you before signing out everywhere', S(
        'acct-reauth-before-signout-everywhere', 'Confirm it’s you: before signing out everywhere',
        'Pressing Sign out everywhere asks for the password again (unless the person signed in within the last 10 minutes). The confirmation stays behind it; Cancel returns to it and no one is signed out.',
        account_page(), h=1160, over=dimback(shift(so_all, -50, -120)) + front(shift(reauth('ask', action='To sign out every device'), 50, 90))))

    add('signout-everywhere-blocked', 'Sign out everywhere: deletion scheduled', S(
        'signout-everywhere-blocked', 'Account: sign out everywhere is off while deletion is scheduled',
        'While an account is waiting to be deleted (the 7 days after deletion was asked for) the server refuses Sign out everywhere. The row is off and says why, and the dialog explains: “Deletion is scheduled”. Signing out of this computer only still works. Cancelling the deletion follows the Account Designs flow (del-*). Pressing Sign out everywhere here shows this dialog instead of the confirmation.',
        account_page(sched=True, extra_top='<div class="ac-note" style="margin:0 0 8px">%s<div><b>Deletion is scheduled for Sat 14 Nov 2026.</b> Your account and its synced data are deleted then. Until then you can cancel the deletion.</div></div>' % ic('i-alert', 'ic sm')), h=1160,
        over=dlg('Deletion is scheduled', '<div class="ac-note">%s<div><b>Sign out everywhere is off while your account is waiting to be deleted.</b> The deletion is scheduled for Sat 14 Nov 2026. Signing out of this computer only still works.</div></div>' % ic('i-info', 'ic sm'),
                 '<span class="ghost">Sign out of this computer only</span><span class="btn">OK</span>', w=500, sub='Orbyn can’t sign out every session right now.')))
    sdone = signed_out.replace('<div class="pad" style="gap:16px">', '<div class="pad" style="gap:16px"><div class="ac-note">%s<div><b>Signed out everywhere.</b> Every session of your account ended, this one too. Your threads, projects and settings are still on this computer. This device stays in your device list until someone removes it from another device.</div></div>' % ic('i-check2', 'ic sm'), 1)
    add('signout-everywhere-done', 'Sign out everywhere: done', S(
        'signout-everywhere-done', 'Account: signed out everywhere',
        'After Sign out everywhere the account refuses this device’s next request (a 401 the app doesn’t show), so the device lands on the signed-out state, as after signing out of one computer: the footer is a plain Settings row, local data is kept, and a message says what happened. The device stays in the account’s device list until someone removes it.',
        sdone, signed=False))
    add('acct-reauth-before-delete-account', 'Confirm it’s you before deleting the account', S(
        'acct-reauth-before-delete-account', 'Confirm it’s you: before deleting the account',
        'Delete account asks for the password again (unless the person signed in within the last 10 minutes) before the Account Designs delete flow (del-*) continues. The Engineering page only has the row; the deletion screens are drawn in Account Designs. Cancel returns to the Account page and nothing is scheduled.',
        account_page(), h=1160, over=reauth('ask', action='To delete your account')))

    # ================================================================== Windows variants (the macOS frames show no such note; the Windows build draws Windows window controls)
    def winchrome(h):
        """Windows build: no traffic lights; the sidebar toggle and arrows start at the left edge and the window controls (minimize, maximize, close) sit at the right end of the 44 px bar."""
        h, k = re.subn(r'<div class="app uni has-side"', '<div class="app uni has-side win"', h, count=1)
        assert k == 1
        ctl = ('<div class="winc" aria-label="Window controls">%s%s%s</div>' % (
            '<span class="wcb" aria-label="Minimize">' + ic('i-minus', 'ic sm') + '</span>', '<span class="wcb" aria-label="Maximize">' + ic('i-max', 'ic sm') + '</span>',
            '<span class="wcb" aria-label="Close">' + ic('i-x', 'ic sm') + '</span>'))
        assert h.count('</div><div class="ebody"') >= 1
        return h.replace('</div><div class="ebody"', '</div>' + ctl + '<div class="ebody"', 1)

    WIN_DESC = ('The same page as acct-settings-signed-in with one more note beside the all-devices note: “On Windows, any program you run can act as this device. Keep this account protected.” The note shows only on Windows; macOS shows no such note. '
                'The Windows build has no traffic lights: the sidebar toggle and the arrows start at the left edge of the 44 px bar and Minimize, Maximize and Close sit at its right end. The line under the email names this computer.')
    add('acct-settings-signed-in-windows', 'Settings › Account: signed in, Windows', winchrome(S(
        'acct-settings-signed-in-windows', 'Settings › Account: signed in, on Windows', WIN_DESC, account_page(win=True), h=1160)))
    add('devices-list-windows', 'Devices: list, Windows', winchrome(S(
        'devices-list-windows', 'Account › Devices: on Windows',
        'The same list as devices-list with the Windows-only note under the all-devices note: “On Windows, any program you run can act as this device. Keep this account protected.” macOS shows no such note. This device is the Windows computer. '
        'The Windows build has no traffic lights; Minimize, Maximize and Close sit at the right end of the title bar.',
        dpage(WDEVS[0] + DEVS[1] + DEVS[2] + NEWDEV.replace('Work laptop', 'Studio PC') + dev_row('Firefox on the work PC', 'Web', 'Orbyn Planner', 'Trusted since 6 Nov 2026 · 1 day ago · Seen 3 hours ago', icon='i-globe'), win=True), h=820)))
    return out
