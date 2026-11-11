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
        if h and not narrow:
            t = tall(t, h)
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
                       '<div class="ac-sub">Creating an account needs an invite code while sign-up is invite-only.</div>', cls='ac-wide')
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

    DEVS = [dev_row('MacBook Air', 'macOS 15', 'Orbyn Engineering', 'Trusted 4 months · Synced now', this=True, menu=False),
            dev_row('iPhone', 'iOS 18', 'Orbyn Planner', 'Trusted 3 months · Seen 2 min ago', icon='i-phone'),
            dev_row('Mac mini', 'macOS 15', 'Orbyn Engineering', 'Trusted 6 weeks · Seen yesterday')]
    HONEST = note('<b>Every trusted device can open all of your Orbyn data</b>, including the data of other Orbyn apps. Orbyn can’t limit a device to one app yet. Remove a device you no longer trust.', 'i-shield')

    def account_page(row_pw='<span class="ghost">Change</span>', pw_small='Changed 3 Nov', sync_right='', extra_top='', disabled=False, state_txt='Up to date · last synced 09:38', toast=''):
        dis = ' dis' if disabled else ''
        h = list_ph('Account') + '<div class="pad" style="gap:0px">' + extra_top
        h += ('<div class="ac-id"><span class="ac-avb">SR</span><div style="flex:1;min-width:0"><b style="font-weight:500;color:var(--t1)">Sam Rivera</b><br><span class="t3" style="font-size:12.5px">sam@example.com</span></div>'
              '<span class="ghost%s">Edit name</span></div>' % dis)
        h += grp('Sync')
        h += srow('Settings sync', state_txt, sync_right or ('<span class="ghost%s">Sync now</span><span class="ghost%s">Pause</span>' % (dis, dis)))
        h += srow('What syncs', 'Appearance, keybindings, chat and diff preferences, execution profiles. Never threads, code, files or secrets.', '<span class="t3" style="font-size:12px">Settings only</span>')
        h += grp('Security')
        h += srow('Password', pw_small, row_pw)
        h += srow('Two-factor', 'On · authenticator app', '<span class="ghost%s">Manage on orbyn.dev</span>' % dis)
        h += srow('Passkeys', 'Not available yet.', '<span class="st planned"><i class="sd"></i>Planned</span>')
        h += grp('Devices · 3')
        h += ''.join(DEVS)
        h += '<div style="padding:10px 0 4px;display:flex;gap:8px;align-items:center"><span class="ghost%s">Manage devices</span></div>' % dis
        h += '<div style="padding:6px 0 10px">%s</div>' % HONEST
        h += grp('Account')
        h += srow('Sign out', 'Signs out on this computer only.', '<span class="ghost%s">Sign out</span>' % dis)
        h += srow('Delete account', 'Deletes your account and its synced data. Your data on this computer stays.', '<span style="color:var(--red)">Delete account…</span>')
        h += '</div>'
        return h

    add('acct-settings-signed-in', 'Settings › Account: signed in', S(
        'acct-settings-signed-in', 'Settings › Account: signed in',
        'Signed in, the sidebar footer shows an avatar and a sync status next to Settings (see Sync line). The Account page lists the name and email, Settings sync with Sync now and Pause, Security (password, two-factor, passkeys Planned), Devices with each device’s app label and the sign-out and delete rows. '
        'The note under the devices says in plain words that every trusted device can open all of the account’s Orbyn data, including other Orbyn apps, until per-app access exists; it does not suggest each app is walled off. Delete account follows the Account Designs flow.',
        account_page(), h=1080))

    sk = ('<div class="ac-sk" aria-busy="true" aria-label="Loading account">' + ''.join('<div class="ac-skr"><i style="width:%dpx"></i><i style="width:%dpx;flex:none"></i></div>' % (a, b) for a, b in ((180, 90), (140, 70), (210, 110), (160, 80), (190, 70), (150, 90))) + '</div>')
    add('acct-settings-loading', 'Settings › Account: loading', S(
        'acct-settings-loading', 'Settings › Account: loading',
        'Labels stay and values load. The skeleton appears only if loading takes longer than 400 ms. While it shows, the sidebar footer keeps the last status it knew.',
        list_ph('Account') + '<div class="pad" style="gap:0px">' + grp('Sync') + sk + grp('Security') + sk + '</div>'))

    add('acct-settings-error', 'Settings › Account: couldn’t load', S(
        'acct-settings-error', 'Settings › Account: couldn’t load',
        'If the account can’t be read, the page says so in one compact row with a reason and Try again, and keeps what it last knew dimmed. Red is only for this failure. The sidebar footer reads “Couldn’t sync” while the server refuses requests.',
        account_page(disabled=True, state_txt='Couldn’t check · last synced 09:38',
                     extra_top='<div class="ac-note" style="margin:0 0 8px;box-shadow:inset 2px 0 var(--red)"><span style="color:var(--red);display:inline-flex">%s</span><div><b>Couldn’t load your account.</b> Orbyn didn’t answer. Your settings on this computer are unchanged.<div style="margin-top:6px"><span class="ghost">Try again</span></div></div></div>' % ic('i-alert', 'ic sm')),
        state='error', h=1140))

    add('acct-settings-offline', 'Settings › Account: offline', S(
        'acct-settings-offline', 'Settings › Account: offline',
        'Offline, the page shows the last account details this computer saw. Changes that need the server (password, devices, sign-out of another device) are off and say why; Sync now becomes “Waiting for a connection”. Settings changes are kept here and sync later.',
        account_page(disabled=True, state_txt='Offline · 3 changes waiting · last synced 09:38', sync_right='<span class="t3" style="font-size:12px">Waiting for a connection</span>',
                     row_pw='<span class="ghost dis">Change</span>',
                     extra_top='<div class="ac-note" style="margin:0 0 8px">%s<div><b>You’re offline.</b> Password, device and sign-out changes need a connection. Your settings changes stay on this computer and sync when you’re back.</div></div>' % ic('i-cloudoff', 'ic sm')),
        state='offline', h=1140))

    narrow_page = (list_ph('Account') + '<div class="pad" style="gap:0px"><div class="ac-id"><span class="ac-avb">SR</span><div style="flex:1;min-width:0"><b style="font-weight:500;color:var(--t1)">Sam Rivera</b><br><span class="t3" style="font-size:12.5px">sam@example.com</span></div></div>'
                   + grp('Sync') + srow('Settings sync', 'Up to date · 09:38', '<span class="ghost">Sync now</span>')
                   + grp('Security') + srow('Password', 'Changed 3 Nov', '<span class="ghost">Change</span>') + srow('Two-factor', 'On', '')
                   + grp('Devices · 3') + DEVS[0] + DEVS[1] + '<div style="padding:8px 0">' + HONEST + '</div></div>')
    add('acct-settings-narrow', 'Settings › Account: narrow window', S(
        'acct-settings-narrow', 'Settings › Account in a narrow window',
        'In a narrow window the category list folds away and the page is one column. The sync status moves to the title bar (see Sync line, narrow). Device rows keep the name, app label and the menu; the trust age wraps under the name.',
        narrow_page, narrow=True))

    # ------------------------------------------------------------------ connect settings to the account
    base_in = account_page()
    cont = ('<div style="display:flex;flex-direction:column;gap:12px">'
            '<div class="ac-two"><div><b>Will sync</b><ul><li>Appearance and theme</li><li>Keybindings</li><li>Chat and diff preferences</li><li>Execution profiles</li></ul></div>'
            '<div><b>Stays on this computer</b><ul><li>Threads and messages</li><li>Code and files</li><li>Secrets and provider sign-ins</li><li>Terminal history</li></ul></div></div>'
            '<div style="display:flex;flex-direction:column;gap:8px"><div class="ac-opt on"><span class="ac-rad"></span><div><b>Combine them</b>Settings on both sides are merged one setting at a time. If the same setting differs, the newer change wins and you can review it.</div></div>'
            '<div class="ac-opt"><span class="ac-rad"></span><div><b>Use this computer’s settings</b>Replace the account’s settings with the ones here.</div></div>'
            '<div class="ac-opt"><span class="ac-rad"></span><div><b>Use the account’s settings</b>Replace the settings here with the account’s. Your current ones are kept as a backup.</div></div></div></div>')
    add('acct-connect-workspace', 'Connect this computer’s settings', S(
        'acct-connect-workspace', 'Account: connect this computer’s settings',
        'After the first sign-in on a computer that already has settings, Orbyn asks once how to connect them: what will sync, what stays here, and how to combine them with the account’s settings (default: combine, one setting at a time). '
        'Not now leaves the computer local-only; Account › Settings sync can connect later. Phase 1 syncs settings only, never threads.',
        account_page(), h=1080, over=dlg('Sync your settings?', cont, '<span class="ghost">Not now</span><span class="btn">Connect</span>', w=540,
                                       sub='This computer has settings of its own. Choose how to connect them to Sam’s account.')))
    prog = ('<div style="display:flex;flex-direction:column;gap:12px">' + bar(46, 'Combining settings…', '11 of 24') +
            '<div class="ac-sub" style="font-size:12px;color:var(--t3)">Nothing on this computer is deleted. You can keep using Orbyn while this runs.</div></div>')
    add('acct-connect-progress', 'Connect settings: in progress', S(
        'acct-connect-progress', 'Account: connecting settings, in progress',
        'The first sync shows its progress in a small dialog and can be dismissed; it keeps going in the background and the sidebar footer reads “Syncing…”. Cancel stops after the current setting and keeps the computer local-only.',
        account_page(state_txt='Syncing · 11 of 24 settings'), state='syncing', h=1080,
        over=dlg('Connecting your settings', prog, '<span class="ghost">Cancel</span><span class="btn">Keep working</span>', w=460)))
    add('acct-connect-done', 'Connect settings: done', S(
        'acct-connect-done', 'Account: settings connected',
        'The first sync ends with a summary: how many settings were synced, how many were combined, and that nothing was deleted. Review changes opens the list of settings where this computer and the account differed.',
        account_page(), h=1080,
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
                    field('Invite code', tin('K7QM-2XWH-9QXA-LC2D', mono=True, w='100%'), small='Paste it with or without dashes.'),
                    acts('<span class="btn">Continue</span>'),
                    lnks('Already have an account? ' + lnk('Sign in'), lnk('Use without an account')))
    add('acct-signup-invite', 'Sign up: invite code', S(
        'acct-signup-invite', 'Settings › Account: create account, invite code (step 1 of 4)',
        'Shown while sign-up is invite-only; the server decides, and the step disappears when sign-up opens. The code is its own first step, before the email, so an error can never show anything about an email. Format XXXX-XXXX-XXXX-XXXX; paste works with or without dashes, in any case. '
        'Continue is off until the code is complete. The code is checked here without being spent; it is used when the account is created. The error, too-many-tries and network states are the ones drawn for Planner (p-signup-invite-error, -limited, -network) with the same wording.',
        su(inv), signed=False))
    det = step_card('Step 2 of 4 · Email and password', 'Create your account',
                    '<div class="ac-sub" style="display:flex;gap:6px;align-items:center"><span class="st beta">Invite accepted</span></div>',
                    field('Name (optional)', tin('What should we call you?', w='100%', ph=True)), field('Email', tin('sam@example.com', w='100%')),
                    field('Password', tin(pw(10), w='100%'), small='Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code to confirm your address.'),
                    acts('<span class="btn">Continue with a password</span>'),
                    '<div class="ac-sub" style="display:flex;gap:8px;align-items:center"><span class="ghost dis">Continue with a passkey</span><span class="st planned"><i class="sd"></i>Planned</span><span>Not available yet.</span></div>')
    add('acct-signup-details', 'Sign up: email and password', S(
        'acct-signup-details', 'Create account: email and password (step 2 of 4)',
        'After an accepted code the form shows “Invite accepted”. Signing up with an email that already has an account keeps the non-revealing answer: nothing here shows whether an email has an account. Step 2 and later end at their button, with no sign-in or local-only links.',
        su(det), signed=False))
    chk = step_card('Step 2 of 4 · Email and password', 'Checking this device',
                    '<p>Orbyn does a short check on this device before it sends your code. This takes a moment, sometimes a few seconds.</p>',
                    bar(62, 'Checking this device…', ''), acts('<span class="ghost">Cancel</span>'))
    add('acct-signup-check', 'Sign up: checking this device', S(
        'acct-signup-check', 'Create account: checking this device (a visible wait)',
        'When the server asks for proof of work (it answers 428), the desktop app does the work itself and shows it as a wait: a progress bar and Cancel. The helper line and bar appear only if it takes longer than 400 ms; the form behind is off. No technical terms. '
        'Cancel returns to the form with everything still typed and nothing sent.', su(chk), signed=False))
    chk_f = step_card('Step 2 of 4 · Email and password', 'We couldn’t finish checking this device',
                      err('The check could not complete. Nothing was sent, and what you typed is kept.'), acts('<span class="btn">Try again</span>', '<span class="ghost">Cancel</span>'))
    add('acct-signup-check-failed', 'Sign up: check failed', S(
        'acct-signup-check-failed', 'Create account: couldn’t finish checking this device',
        'If the check can’t complete the card says so plainly and offers Try again. Nothing was sent; the form stays filled in. Red is only the failure message.', su(chk_f), signed=False))
    chk_t = step_card('Step 2 of 4 · Email and password', 'Too many attempts',
                      err('Too many attempts. Try again in 42 minutes.'), '<div class="ac-sub">The email stays in the field. The button turns on when the time is up.</div>', acts('<span class="btn dis">Try again</span>'))
    add('acct-signup-too-many', 'Sign up: too many attempts', S(
        'acct-signup-too-many', 'Create account: too many attempts',
        'After too many tries in an hour. The message gives a retry time that counts down live: minutes, then “in under a minute”. The button stays off until then; the email stays in the field.', su(chk_t), signed=False))

    def code_card(code='ABCD-EFGH', bad=False, errtxt='', top='', foot=None, send='<span class="ac-lnk" role="link" tabindex="0">Send a new code</span>'):
        c = ('<div class="pd-fld"><span>8-character code</span><div class="tin ac-code%s" aria-label="8-character code"><span%s>%s</span></div>%s</div>'
             % (' bad' if bad else '', ' class="ph"' if code == 'ABCD-EFGH' else '', code, ('<small class="pd-err">%s</small>' % errtxt) if errtxt else ''))
        return step_card('Step 3 of 4 · Check your email', 'Check your inbox', '<p>Enter the 8-character code we emailed to sam@example.com. It works for 30 minutes.</p>', top, c,
                         acts('<span class="btn%s">Verify</span>' % ('' if code != 'ABCD-EFGH' else ' dis')),
                         lnks(send, 'Wrong address? ' + lnk('Change email')) if foot is None else foot)

    add('acct-signup-email-code', 'Sign up: email code', S(
        'acct-signup-email-code', 'Create account: the emailed code (step 3 of 4)',
        'An emailed 8-character code in one field, grouped like K7QM-R4TW. It accepts paste with or without the hyphen or spaces, adds the hyphen after four characters, shows capitals and ignores case; the code never has 0, O, 1 or I. Verify turns on at eight characters. '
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
        'The last step confirms the account and leads to Connect this computer’s settings (acct-connect-workspace) when this computer already has settings.', su(done), signed=False))

    # ================================================================== two-factor
    def tf_card(title, body, code, bad=False, errtxt='', foot=None, label='6-digit code'):
        c = ('<div class="pd-fld"><span>%s</span><div class="tin ac-code%s">%s</div>%s</div>' % (label, ' bad' if bad else '', code, ('<small class="pd-err">%s</small>' % errtxt) if errtxt else ''))
        return ac_card(title, '<p>%s</p>' % body, c, acts('<span class="btn">Verify</span>', '<span class="ghost">Cancel</span>'), foot or '', cls='ac-wide')

    def tfp(card):
        return back_ph('Account', 'Sign in · two-factor') + '<div class="pad" style="gap:14px">' + card + '</div>'

    add('acct-2fa-code', 'Two-factor: code', S('acct-2fa-code', 'Sign in: two-factor code',
                                              'When the account has two-factor on, sign-in asks for the 6-digit code from the authenticator app after the password. The field takes digits only and Verify turns on at six. “Use a recovery code” switches to the recovery field.',
                                              tfp(tf_card('Enter your two-factor code', 'Open your authenticator app and enter the 6-digit code for Orbyn.', '482 913', foot=lnks(lnk('Use a recovery code')))), signed=False))
    add('acct-2fa-wrong', 'Two-factor: wrong code', S('acct-2fa-wrong', 'Sign in: wrong two-factor code',
                                                      'A wrong code turns the field red and says codes change every 30 seconds. The field keeps the digits so a typo can be fixed; after several wrong codes sign-in is paused for a while (same retry-time wording as Too many attempts).',
                                                      tfp(tf_card('Enter your two-factor code', 'Open your authenticator app and enter the 6-digit code for Orbyn.', '482 914', bad=True,
                                                                  errtxt='That code isn’t right. Codes change every 30 seconds, so try the current one.', foot=lnks(lnk('Use a recovery code')))), signed=False))
    add('acct-2fa-recovery', 'Two-factor: recovery code', S('acct-2fa-recovery', 'Sign in: recovery code',
                                                            'A recovery code replaces the authenticator code once. Each recovery code works one time. After signing in with one, Orbyn says how many are left and offers to make new ones on orbyn.dev.',
                                                            tfp(tf_card('Enter a recovery code', 'Use one of the recovery codes you saved when you turned on two-factor. Each code works once.', 'x7k2-9mqa-4fw8', label='Recovery code',
                                                                        foot=lnks(lnk('Use an authenticator code instead')))), signed=False))
    add('acct-2fa-recovery-wrong', 'Two-factor: wrong recovery code', S('acct-2fa-recovery-wrong', 'Sign in: wrong recovery code',
                                                                        'A recovery code that isn’t accepted says so and does not say whether it was used before. The field keeps the text. Red is only the failed field.',
                                                                        tfp(tf_card('Enter a recovery code', 'Use one of the recovery codes you saved when you turned on two-factor. Each code works once.', 'x7k2-9mqa-4fw9', bad=True, label='Recovery code',
                                                                                    errtxt='That recovery code didn’t work. Check it, or use a code you haven’t used.', foot=lnks(lnk('Use an authenticator code instead')))), signed=False))

    # ================================================================== new-device approval, new device side and trusted side
    def dv(card):
        return back_ph('Account', 'Sign in · approve this device') + '<div class="pad" style="gap:14px">' + card + '</div>'

    pair = '<div class="ac-pair"><span>Check that this code matches</span><b>418 207</b><span>It is shown on your other device too.</span></div>'
    add('acct-device-waiting', 'New device: waiting for approval', S(
        'acct-device-waiting', 'New device: waiting for approval',
        'A new device asks a trusted device first. This screen shows the matching code and says where to look; it waits, with a spinner after 400 ms, and Cancel stops the request. The request expires after five minutes and says how long is left. '
        'A person who can’t reach another trusted device can use a recovery code (Planned beyond two-factor recovery codes).',
        dv(ac_card('Approve this sign-in on another device', '<p>We asked your other devices to approve this one. Open Orbyn on a device you trust and choose Allow.</p>', pair,
                   '<div class="ac-sub" style="display:flex;gap:8px;align-items:center"><i class="spin" aria-label="Waiting"></i>Waiting for approval · asks expire in 4:32</div>', acts('<span class="ghost">Cancel</span>'), cls='ac-wide')), signed=False))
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
        'After five minutes without an answer the request ends. The card says so and offers Try again, which asks again with a new code.',
        dv(ac_card('No one approved this sign-in in time', '<p>Open Orbyn on one of your trusted devices and try again. The code on this screen changes each time.</p>', acts('<span class="btn">Try again</span>', '<span class="ghost">Back to Account</span>'), cls='ac-wide')), signed=False))
    appr = ('<div style="display:flex;flex-direction:column;gap:8px"><div class="ac-two" style="grid-template-columns:auto minmax(0,1fr);gap:4px 14px;background:var(--raise);padding:10px 12px;border-radius:12px;font-size:12.5px;color:var(--t2)">'
            '<span class="t3">Device</span><span>Orbyn Planner on iPad</span><span class="t3">Where</span><span>Near Melbourne</span><span class="t3">When</span><span>Just now</span></div>'
            '<div class="ac-pair"><b>418 207</b><span>Type this code on the iPad.</span></div></div>')
    add('acct-device-approve-prompt', 'Trusted device: approve a sign-in', TH(
        'acct-device-approve-prompt', 'Trusted device: approve a new sign-in',
        'A trusted device gets a dialog when another device asks to sign in: the device and its app (“Orbyn Planner on iPad”), roughly where and when, and the code to type on the new device. Allow and Don’t allow are the two choices; the dialog never auto-allows and expires with the request. '
        'If this device was trusted less than an hour ago it can’t approve; the dialog then says how long is left (see devices-remove-too-new for the wording).',
        dlg('New sign-in', appr, '<span class="ghost">Don’t allow</span><span class="btn">Allow</span>', w=420, sub='If this was you, allow it and type the code on the new device.')))

    # ================================================================== change password
    def pwp(card, desc_nav='Change password', extra=''):
        return back_ph('Account', desc_nav) + '<div class="pad" style="gap:14px">' + card + extra + '</div>'

    def pwcard(cur=pw(10), new=pw(14), conf=pw(14), cur_bad=False, new_bad=False, conf_bad=False, cur_err='', new_err='', conf_err='', top='', btn_html='<span class="btn">Change password</span>', dis=False):
        c = (top + field('Current password', tin(cur, w='100%', bad=cur_bad), errtxt=cur_err) + field('New password', tin(new, w='100%', bad=new_bad), small='' if new_err else 'Use at least 12 characters.', errtxt=new_err)
             + field('Confirm new password', tin(conf, w='100%', bad=conf_bad), errtxt=conf_err))
        return ac_card('Change password', c, acts(btn_html, '<span class="ghost">Cancel</span>'), cls='ac-wide')

    PWD = 'Settings › Account › Password. '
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
                                                        account_page(pw_small='Changed just now', extra_top='<div class="ac-note" style="margin:0 0 8px">%s<div><b>Password changed.</b> You’re still signed in here. Your other devices will ask you to sign in again.</div></div>' % ic('i-check2', 'ic sm')), signed=True, h=1140))
    add('acct-password-too-new', 'Change password: device too new', S('acct-password-too-new', 'Account › Password: this device is too new',
                                                                      PWD + 'A device trusted less than an hour ago can’t change the password. The form is filled in and Change password is off; the message says how long is left and counts down live (minutes, then “in under a minute”). The account’s very first device is exempt, because there is no older device to wait for.',
                                                                      pwp(pwcard(top=err('This device was just added. You can change your password from it in 38 minutes.'), btn_html='<span class="btn dis">Change password</span>')), signed=True))
    other = (back_ph('Account', 'Sign in') + '<div class="pad" style="gap:14px">' +
             ac_card('Sign in', note('<b>Your password was changed on another device.</b> Sign in with the new one.', 'i-info'), field('Email', tin('sam@example.com', w='100%')), field('Password', tin('', w='100%')),
                     acts('<span class="btn">Sign in</span>'), lnks(lnk('Forgot your password?')), cls='ac-wide') + '</div>')
    add('acct-password-other-device', 'Change password: seen on another device', S('acct-password-other-device', 'Another device after a password change',
                                                                                  'Every other device is signed out after a password change. The next time one opens Orbyn it shows the sign-in card with a quiet line saying why. No sign-in is attempted with the old password.', other, signed=False))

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
    P_CONF = pop('Sync', '<i class="ac-d amber"></i>', 'Changed on two devices', '2 settings were different on this computer and on Mac mini. Orbyn kept the newer change in each case.',
                 zone_row('Settings', 'Last synced 09:38', '2 to review'), '<span class="btn">Review changes</span><span class="ghost">Dismiss</span>')
    add('sync-conflict', 'Sync: changed on two devices', S(
        'sync-conflict', 'Sync: changed on two devices',
        'Settings are merged one setting at a time, and the newer change wins. When the same setting changed on two devices the popover and this page say so, and list each one with both values and what was kept. Use mine switches a row to this computer’s value. Amber marks it as something to look at; nothing is blocked and nothing is lost.',
        list_ph('Account') .replace('<h3 style="font-size:18px">Account</h3>', '<h3 style="font-size:18px">Changes on two devices</h3>') +
        '<div class="pad" style="gap:12px"><div class="t3" style="font-size:12.5px;line-height:1.5">These settings were different on this computer and on Mac mini. The newer change was kept.</div>'
        '<div class="ac-merge h"><span>Setting</span><span>This computer</span><span>Mac mini</span><span></span></div>'
        '<div class="ac-merge"><span><b>Color theme</b><small>Appearance</small></span><span>Dim<small>14:02</small></span><span><b>Dark</b><small>Kept · 14:09</small></span><span class="ghost">Use mine</span></div>'
        '<div class="ac-merge"><span><b>Default profile</b><small>Crew</small></span><span><b>Careful</b><small>Kept · 14:20</small></span><span>Fast<small>13:55</small></span><span class="ghost">Use theirs</span></div>'
        '<div style="display:flex;gap:8px;padding-top:6px"><span class="btn">Keep what Orbyn chose</span></div></div>', state='conflict', h=700, nav_on='Account',
        over=popover(P_CONF[P_CONF.index('>') + 1:P_CONF.rindex('</div>')], left=10, bottom=48)))
    add('sync-conflict-resolved', 'Sync: conflict resolved', S(
        'sync-conflict-resolved', 'Sync: conflict reviewed',
        'After Use mine, the row says which value is now in use and when, and the sidebar footer returns to “Synced”. A short message says what changed. Nothing here needs undoing; changing it again is a normal setting change that syncs.',
        list_ph('Account').replace('<h3 style="font-size:18px">Account</h3>', '<h3 style="font-size:18px">Changes on two devices</h3>') +
        '<div class="pad" style="gap:12px"><div class="ac-note">%s<div><b>Color theme is now Dim.</b> This computer’s value was kept and will reach your other devices.</div></div>'
        '<div class="ac-merge h"><span>Setting</span><span>This computer</span><span>Mac mini</span><span></span></div>'
        '<div class="ac-merge"><span><b>Color theme</b><small>Appearance</small></span><span><b>Dim</b><small>Kept · just now</small></span><span>Dark<small>14:09</small></span><span class="t3" style="font-size:12px">Reviewed</span></div>'
        '<div class="ac-merge"><span><b>Default profile</b><small>Crew</small></span><span><b>Careful</b><small>Kept · 14:20</small></span><span>Fast<small>13:55</small></span><span class="t3" style="font-size:12px">Reviewed</span></div></div>' % ic('i-check2', 'ic sm'),
        state='ok', h=700))
    add('sync-first-sync', 'Sync: first sync', S(
        'sync-first-sync', 'Sync: the first sync',
        'Right after connecting, the footer reads “Syncing…” and the Settings row counts up. The first sync can take a little longer; it can be paused, and it never blocks work. When it ends the row reads Up to date and the footer returns to Synced.',
        account_page(state_txt='Syncing · 11 of 24 settings', sync_right='<span class="ghost">Pause</span>'), state='syncing', h=1080))
    # narrow: the status moves to the title bar
    nar = Tpl(s).chat('sync-line-narrow', 'Sync line: narrow window',
                       'Below the width where the left bar folds away its footer is hidden too, so the sync status moves to the right end of the title bar as one icon button in the same state colour. It opens the same popover. Signed out, nothing shows there.',
                       TL, width=640)
    chipb = ('<div class="ac-tbc"><span class="tbi on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Sync: up to date" title="Sync: up to date">%s</span></div>' % ic('i-check2', 'ic'))
    nar = nar.replace('</div><div class="ebody"', chipb + '</div><div class="ebody"', 1)
    nar = nar.replace('</main></div></div></div></section>', popover(P_OK[P_OK.index('>') + 1:P_OK.rindex('</div>')], left=0, bottom=0).replace('left:0px;bottom:0px', 'right:14px;top:44px;left:auto;bottom:auto') + '</main></div></div></div></section>', 1)
    add('sync-line-narrow', 'Sync line: narrow window', nar)

    # ================================================================== devices
    def dpage(rows, title='Devices', extra='', n=None, tail=''):
        h = back_ph('Account', title, '') + '<div class="pad" style="gap:0px">' + extra
        h += '<div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:4px">Devices signed in to Sam’s account. Each one shows the Orbyn app it signs in to.</div>' + rows
        h += '<div style="padding:12px 0 6px">%s</div>%s</div>' % (HONEST, tail)
        return h

    FULL = (DEVS[0] + DEVS[1] + DEVS[2] + dev_row('Firefox on the work PC', 'Web', 'Orbyn Planner', 'Trusted 1 day · Seen 3 hours ago', icon='i-globe'))
    add('devices-list', 'Devices: list', S(
        'devices-list', 'Account › Devices',
        'Each trusted device shows its name, platform, the Orbyn app it signs in to (“Orbyn Engineering” or “Orbyn Planner”), how long it has been trusted and when it was last seen. This device is marked and has no menu entry for Remove. Each other device’s menu has Rename and Remove. '
        'The note under the list says every trusted device can open all of the account’s Orbyn data, including other Orbyn apps, until per-app access exists; it does not imply each app is walled off.',
        dpage(FULL), h=760))
    wait = dev_row('iPad', 'iPadOS 18 · asks to sign in', 'Orbyn Planner', 'Waiting for approval · Near Melbourne · Just now', icon='i-phone', wait=True, actions='<span class="ghost">Don’t allow</span><span class="btn">Allow</span>')
    add('devices-waiting-approval', 'Devices: waiting for approval', S(
        'devices-waiting-approval', 'Account › Devices: a device waiting for approval',
        'A device that asked to sign in appears at the top with its app, where and when, and Allow or Don’t allow, in addition to the dialog on trusted devices (acct-device-approve-prompt). It disappears when it is answered or the request expires.',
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
        dpage('<div style="opacity:.55;pointer-events:none">%s</div>' % FULL, extra='<div class="ac-note" style="margin:0 0 8px;box-shadow:inset 2px 0 var(--red)"><span style="color:var(--red);display:inline-flex">%s</span><div><b>Couldn’t load your devices.</b> Orbyn didn’t answer.<div style="margin-top:6px"><span class="ghost">Try again</span></div></div></div>' % ic('i-alert', 'ic sm')), h=800))
    add('devices-narrow', 'Devices: narrow window', S(
        'devices-narrow', 'Account › Devices in a narrow window',
        'In a narrow window each device row keeps its name, app label and menu; the platform and trust age wrap under the name and the tags sit on their own line.',
        dpage(DEVS[0] + DEVS[1] + DEVS[2]), narrow=True))
    ren = DEVS[2].replace('<b>Mac mini</b>', '<b><span class="tin" style="height:26px;width:170px;box-shadow:inset 0 0 0 1.5px var(--t1)">Mac mini<span class="pd-caret"></span></span></b>')
    add('devices-rename', 'Devices: rename', S(
        'devices-rename', 'Account › Devices: rename a device',
        'Rename turns the name into a field in place. Return saves, Escape cancels. The name is only a label for you; it is shown in the approval dialog and in the list. Names can be up to 40 characters.',
        dpage(DEVS[0] + DEVS[1] + ren), h=640))
    add('devices-remove-confirm', 'Devices: remove, confirm', S(
        'devices-remove-confirm', 'Account › Devices: remove Mac mini?',
        'Remove asks once and says what happens: the device is signed out, stops syncing, and keeps its own data on it. The default button is Cancel; the red button is the destructive one.',
        dpage(FULL), h=800, over=dlg('Remove Mac mini?', '', '<span class="ghost">Cancel</span><span class="danger">Remove device</span>', w=440,
                                      sub='It will be signed out of Sam’s account and stop syncing. Threads, code and settings already on it stay on that computer.')))
    add('devices-removed', 'Devices: removed', S(
        'devices-removed', 'Account › Devices: removed',
        'After removing, the row leaves the list and a short message says what happened. The removed device sees signout-other-device-removed the next time it opens Orbyn.',
        dpage(DEVS[0] + DEVS[1] + dev_row('Firefox on the work PC', 'Web', 'Orbyn Planner', 'Trusted 1 day · Seen 3 hours ago', icon='i-globe'),
              extra='<div class="ac-note" style="margin:0 0 8px">%s<div><b>Mac mini was removed.</b> It was signed out and stopped syncing.</div></div>' % ic('i-check2', 'ic sm')), h=760))
    add('devices-remove-too-new', 'Devices: remove, device too new', S(
        'devices-remove-too-new', 'Account › Devices: this device is too new to remove devices',
        'A device trusted less than an hour ago can’t remove other devices, approve sign-ins or change the password. Remove is off with the reason and a live countdown (minutes, then “in under a minute”). The account’s very first device is exempt.',
        dpage(DEVS[0] + DEVS[1].replace('<span class="icb"', '<span class="icb" style="opacity:.4"', 1) + DEVS[2].replace('<span class="icb"', '<span class="icb" style="opacity:.4"', 1),
              extra='<div class="ac-note" style="margin:0 0 8px">%s<div><b>This device was just added.</b> You can remove other devices from it in 38 minutes. A device you trusted earlier can do it now.</div></div>' % ic('i-info', 'ic sm')), h=700))
    this = (back_ph('Devices', 'MacBook Air') + '<div class="pad" style="gap:0px">' + field('Device name', tin('MacBook Air', w='260px')) + '<div style="height:10px"></div>'
            + srow('Signs in as', 'The Orbyn app this computer uses', '<span class="ac-tag">Orbyn Engineering</span>') + srow('Platform', 'macOS 15 · Orbyn Engineering 0.1.0 (1)', '')
            + srow('Trusted since', '4 months ago · 3 Jul', '') + srow('Last synced', 'Just now', '')
            + srow('Sign-in stored in', 'The macOS Keychain on this computer. It is never sent anywhere.', '')
            + '<div style="padding:12px 0 6px">%s</div>' % HONEST + '</div>')
    add('devices-this-device-detail', 'Devices: this device', S(
        'devices-this-device-detail', 'Account › Devices: this device',
        'This device’s own page: its name (editable), the app it registers as (“Orbyn Engineering”), platform and app version, trusted-since and last-synced times, and where its sign-in is kept. Remove isn’t offered here; Sign out is on the Account page.',
        this, h=700))

    # ================================================================== sign-out
    def so_body(sub, items_stay, items_leave):
        return ('<div class="ac-two"><div><b>Stays on this computer</b><ul>%s</ul></div><div><b>Stops</b><ul>%s</ul></div></div>'
                % (''.join('<li>%s</li>' % i for i in items_stay), ''.join('<li>%s</li>' % i for i in items_leave)))

    STAY = ['Threads, projects and the Crew ledger', 'Your settings (kept as they are)', 'Provider sign-ins']
    LEAVE = ['Settings sync', 'Access to your account on this computer']
    add('signout-confirm', 'Sign out: confirm', S(
        'signout-confirm', 'Account: sign out of this computer?',
        'Sign out asks once and says what stays on this computer (threads, projects, the Crew ledger, settings, provider sign-ins) and what stops (settings sync, account access). Other devices stay signed in. The default button is Cancel. Engineering keeps working without an account.',
        account_page(), h=1080, over=dlg('Sign out of this computer?', so_body('', STAY, LEAVE), '<span class="ghost">Cancel</span><span class="btn">Sign out</span>', w=480,
                                        sub='Orbyn keeps working here without an account. Other devices stay signed in.')))
    add('signout-offline', 'Sign out: offline', S(
        'signout-offline', 'Account: sign out while offline',
        'Signing out needs no connection: this computer forgets the account, and the dialog says that other devices will still list it until they or you remove it from Account › Devices later. Settings changes made offline stay here and sync the next time this computer signs in.',
        account_page(state_txt='Offline · 3 changes waiting · last synced 09:38', sync_right='<span class="t3" style="font-size:12px">Waiting for a connection</span>'), state='offline', h=1080,
        over=dlg('Sign out while offline?', so_body('', STAY + ['3 settings changes waiting to sync'], LEAVE), '<span class="ghost">Cancel</span><span class="btn">Sign out</span>', w=480,
                 sub='You’re offline. This computer will sign out now; its entry in your device list stays until you remove it from another device.')))
    add('signout-with-unsynced', 'Sign out: unsynced changes', S(
        'signout-with-unsynced', 'Account: sign out with changes that haven’t synced',
        'If settings changes haven’t synced the dialog says how many and offers Sync now and sign out, Sign out anyway (they stay on this computer and sync the next time it signs in) and Cancel. Nothing is dropped either way.',
        account_page(state_txt='Syncing · 3 changes waiting'), state='syncing', h=1080,
        over=dlg('Sign out with 3 changes not synced?', '<div class="ac-note">%s<div><b>3 settings changes haven’t reached your other devices yet.</b> They stay on this computer and sync the next time you sign in.</div></div>' % ic('i-info', 'ic sm'),
                 '<span class="ghost">Cancel</span><span class="ghost">Sign out anyway</span><span class="btn">Sync now, then sign out</span>', w=500)))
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
    return out
