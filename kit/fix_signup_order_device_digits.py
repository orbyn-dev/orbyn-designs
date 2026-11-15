"""Engineer Designs: sign-up order (email, password, emailed code), typed digits on the new device,
Confirm it's you as a full network sign-in, and no "last seen" anywhere.
Idempotent: does nothing once acct-signup-password exists. Run from the repo root.

A. Sign-up is now five steps: invite, email, password with confirm, the emailed code, done. The password comes before
   the code because the Engine needs it before it sends the code. New frames: acct-signup-password (+ -weak, -mismatch,
   -network), acct-signup-code-resent, acct-signup-code-network.
B. New-device approval: a trusted device allows the request, then shows six digits that the person types on the new
   device. New frames: acct-device-enter-digits, acct-device-digits-locked, acct-device-approve-digits.
   acct-device-codes-mismatch becomes "those digits don't match" (same id); acct-device-denied, -approved and -timeout
   cover the other endings.
C. Confirm it's you: acct-reauth / acct-reauth-network say it is a full network sign-in.
D. "Last seen" (a Device has no last_seen field) is removed from the device rows and from the paired-machine text.
"""
import re
import sys

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="acct-signup-password"' in s:
    sys.exit(0)


def sec(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def edit(sid, pairs):
    """Replace exact strings inside one section; every old string must be present exactly once."""
    global s
    m = sec(sid)
    h = m.group(0)
    for old, new in pairs:
        assert h.count(old) == 1, (sid, old[:70], h.count(old))
        h = h.replace(old, new)
    s = s[:m.start()] + h + s[m.end():]


def retitle(sid, old_h2, new_h2):
    global s
    edit(sid, [('<h2>%s</h2>' % old_h2, '<h2>%s</h2>' % new_h2)])
    old = '<a href="#%s">%s</a>' % (sid, old_h2)
    assert s.count(old) == 1, (sid, 'nav', s.count(old))
    s = s.replace(old, '<a href="#%s">%s</a>' % (sid, new_h2))


def add_after(anchor, sid, html, h2):
    global s
    m = sec(anchor)
    s = s[:m.end()] + html + s[m.end():]
    a = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    assert a, anchor
    s = s[:a.end()] + '<a href="#%s">%s</a>' % (sid, h2) + s[a.end():]


def card_span(h, marker='<div class="ac-card'):
    """(start, end) of the first div that begins with marker, found by balanced div counting."""
    a = h.index(marker)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', h[a:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return a, a + m.end()
    raise AssertionError('unbalanced')


def clone(src_sid, new_sid, h2, p, card_html, marker='<div class="ac-card'):
    """New section cloned from an existing one: new id, title, description, and the card replaced."""
    h = sec(src_sid).group(0)
    h = h.replace('<section id="%s">' % src_sid, '<section id="%s">' % new_sid, 1)
    h = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (h2, p), h, count=1, flags=re.S)
    a, b = card_span(h, marker)
    return h[:a] + card_html + h[b:]


def swap_card(sid, card_html, marker='<div class="ac-card'):
    global s
    m = sec(sid)
    h = m.group(0)
    a, b = card_span(h, marker)
    h = h[:a] + card_html + h[b:]
    s = s[:m.start()] + h + s[m.end():]


# ---------------------------------------------------------------- CSS
CSS = """
/* Sign-up order and typed digits (2026-11-12). */
.dgt{display:flex;gap:8px;justify-content:center;margin:2px 0}
.dgt span{width:40px;height:48px;border-radius:10px;border:1px solid var(--line2);background:var(--main);color:var(--t1);font:500 22px var(--mono);display:flex;align-items:center;justify-content:center}
.dgt span.on{box-shadow:inset 0 0 0 1.5px var(--t1);border-color:var(--t1)}
.dgt span.on i{width:1.5px;height:22px;background:var(--t1);display:block}
.dgt.bad span{box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)}
.dgt.bad span.on{box-shadow:inset 0 0 0 1.5px var(--red)}
.dgt-msg{display:flex;flex-direction:column;align-items:center;gap:2px;font-size:12.5px;line-height:1.45;text-align:center}
.dgt-msg .e{color:var(--red)}
.dgt-msg .n{color:var(--t3)}
"""
s = s.replace('</style>', CSS + '</style>', 1)

DOTS = lambda n: '•' * n
EMAIL = 'sam@example.com'
STEP = lambda n, name: '<div class="ac-sub" style="margin-bottom:-6px">Step %d of 5 · %s</div>' % (n, name)
LNK = '<span class="ac-lnk" role="link" tabindex="0">%s</span>'
INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
FIELD = lambda label, val, bad=False, err=None, small=None: (
    '<div class="pd-fld"><span>%s</span><span class="tin%s" style="width:100%%">%s</span>%s%s</div>' % (
        label, ' pd-bad' if bad else '', val,
        '<small class="pd-err">%s</small>' % err if err else '',
        '<small>%s</small>' % small if small else ''))

# ================================================================ A. sign-up
# step labels
edit('acct-signup-invite', [('Step 1 of 4 · Invite code', 'Step 1 of 5 · Invite code')])
retitle('acct-signup-invite', 'Settings › Account: create account, invite code (step 1 of 4)', 'Settings › Account: create account, invite code (step 1 of 5)')

# step 2: email only
retitle('acct-signup-details', 'Create account: email and password (step 2 of 4)', 'Create account: email (step 2 of 5)')
edit('acct-signup-details', [
    ('After an accepted code the form shows “Invite accepted”. An account has only an email address, so there is no name field. '
     'Signing up with an email that already has an account keeps the non-revealing answer: nothing here shows whether an email has an account. '
     'Step 2 and later end at their button, with no sign-in or local-only links.',
     'After an accepted code the form shows “Invite accepted”. An account has only an email address, so there is no name field. '
     'This step sends nothing: Continue goes to the password step, and the code is emailed only after the password is submitted '
     '(acct-signup-password), because the Engine needs the password before it sends the code. Signing up with an email that already has an '
     'account keeps the non-revealing answer: nothing on this step or the next shows whether an email has an account. '
     'Steps 2 and later end at their button, with no sign-in or local-only links.'),
    ('Step 2 of 4 · Email and password', 'Step 2 of 5 · Email'),
    ('<div class="pd-fld"><span>Email</span><span class="tin" style="width:100%">sam@example.com</span></div>'
     '<div class="pd-fld"><span>Password</span><span class="tin" style="width:100%">••••••••••</span>'
     '<small>Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code to confirm your address.</small></div>'
     '<div class="ac-acts"><span class="btn">Continue with a password</span></div>',
     FIELD('Email', EMAIL, small='Next you choose a password. Then we email a code to confirm this address.') +
     '<div class="ac-acts"><span class="btn">Continue</span></div>'),
])

# step 3: password with confirm (new frames) -------------------------------------------------
PW_DESC = ('Step 3 of 5. The password comes before the code because the Engine needs it before it sends the code: submitting this step '
           'creates the account and emails the code. Password and Confirm password use the same look and rule as the other password forms '
           '(acct-password-*): at least 12 characters, nothing else is checked here, and there is no strength meter. Continue turns on when both '
           'fields are filled and nothing is checked until it is pressed. Pressing it can show the device check (acct-signup-check) and then '
           'sends the code (acct-signup-email-code). Change email returns to step 2 with the invite still accepted.')


def pw_card(pw=14, conf=14, pw_bad=False, pw_err=None, conf_bad=False, conf_err=None, btn='<span class="btn">Continue</span>', top=''):
    return ('<div class="ac-card ac-wide">' + STEP(3, 'Password') + '<h4>Choose a password</h4>' +
            '<div class="ac-sub">For ' + EMAIL + ' · ' + LNK % 'Change email' + '</div>' + top +
            FIELD('Password', DOTS(pw), pw_bad, pw_err, None if pw_err else 'Use at least 12 characters.') +
            FIELD('Confirm password', DOTS(conf), conf_bad, conf_err,
                  None if conf_err else 'Your password never leaves this device. Orbyn checks it without ever seeing it. '
                  'We email a code to ' + EMAIL + ' next to confirm your address.') +
            '<div class="ac-acts">' + btn + '</div></div>')


det = 'acct-signup-details'
new = clone(det, 'acct-signup-password', 'Create account: password (step 3 of 5)', PW_DESC, pw_card())
add_after(det, 'acct-signup-password', new, 'Create account: password (step 3 of 5)')

new = clone(det, 'acct-signup-password-weak', 'Create account: password too short',
            'A password under 12 characters says so under its field, in the wording of acct-password-weak; Continue stays off until it is long enough. '
            'The confirm field is not checked until the password is long enough.',
            pw_card(pw=7, conf=7, pw_bad=True, pw_err='Too short. Use at least 12 characters.', btn='<span class="btn dis">Continue</span>'))
add_after('acct-signup-password', 'acct-signup-password-weak', new, 'Create account: password too short')

new = clone(det, 'acct-signup-password-mismatch', 'Create account: passwords don’t match',
            'If the two passwords differ, the confirm field says so, in the wording of acct-password-mismatch. Nothing is sent and both fields keep what was typed.',
            pw_card(pw=14, conf=13, conf_bad=True, conf_err='The two passwords don’t match.'))
add_after('acct-signup-password-weak', 'acct-signup-password-mismatch', new, 'Create account: passwords don’t match')

new = clone(det, 'acct-signup-password-network', 'Create account: couldn’t reach Orbyn',
            'If Orbyn can’t be reached when the password step is submitted, the card says so and nothing was sent: no account is created and no code is emailed. '
            'Both fields keep what was typed and Try again sends the same request. The wording is the one drawn for sign-in (acct-signin-network).',
            pw_card(top='<div class="ac-err" role="alert">' + ALERT + '<span>Couldn’t reach Orbyn. Check your connection and try again. Nothing was sent.</span></div>',
                    btn='<span class="btn">Try again</span>'))
add_after('acct-signup-password-mismatch', 'acct-signup-password-network', new, 'Create account: couldn’t reach Orbyn')

# the device check, its failure and the retry limit now belong to step 3
PWFIELDS_OLD = ('<div class="pd-fld"><span>Email</span><span class="tin" style="width:100%">sam@example.com</span></div>'
                '<div class="pd-fld"><span>Password</span><span class="tin" style="width:100%">••••••••••</span></div>')
PWFIELDS_NEW = (FIELD('Password', DOTS(14)) + FIELD('Confirm password', DOTS(14)))
edit('acct-signup-check', [
    ('Step 2 of 4 · Email and password', 'Step 3 of 5 · Password'),
    ('Cancel returns to the form with everything still typed and nothing sent.',
     'It follows Continue on the password step (acct-signup-password). Cancel returns to that form with everything still typed and nothing sent.'),
])
edit('acct-signup-check-failed', [
    ('Step 2 of 4 · Email and password', 'Step 3 of 5 · Password'),
    (PWFIELDS_OLD, PWFIELDS_NEW),
    ('There is no progress bar: the device client reports no progress, so none is shown. There is no progress bar: the device client reports no progress, so none is shown.',
     'There is no progress bar: the device client reports no progress, so none is shown.'),
])
edit('acct-signup-too-many', [
    ('Step 2 of 4 · Email and password', 'Step 3 of 5 · Password'),
    ('The button stays off until then; the email stays in the field.', 'The button stays off until then; what was typed stays in the fields.'),
    ('<div class="pd-fld"><span>Email</span><span class="tin" style="width:100%">sam@example.com</span></div>'
     '<div class="pd-fld"><span>Password</span><span class="tin" style="width:100%">••••••••••</span></div>',
     PWFIELDS_NEW),
    ('The email stays in the field. The button turns on when the time is up.', 'What you typed stays in the fields. The button turns on when the time is up.'),
])

# step 4: the emailed code
retitle('acct-signup-email-code', 'Create account: the emailed code (step 3 of 4)', 'Create account: the emailed code (step 4 of 5)')
edit('acct-signup-email-code', [
    ('Step 3 of 4 · Check your email', 'Step 4 of 5 · Check your email'),
    ('Change email returns to step 2 with the same invite accepted; the invite is spent only when the code is verified.',
     'The code was sent when the password step was submitted, and nothing here asks for the password again. Change email returns to step 2 with the same '
     'invite accepted; the invite is spent only when the code is verified.'),
])
for sid in ('acct-signup-code-wrong', 'acct-signup-code-expired'):
    edit(sid, [('Step 3 of 4 · Check your email', 'Step 4 of 5 · Check your email')])
edit('acct-signup-code-wrong', [
    ('five wrong codes ask for a new code.', 'five wrong codes ask for a new code. Change email returns to step 2.'),
])



def code_card(notice='', field='<div class="tin ac-code" aria-label="8-character code"><span class="acph">ABCD-EFGH</span></div>',
              btn='<span class="btn dis">Verify</span>',
              links='<span class="ac-lnk" role="link" tabindex="0">Send a new code</span>Wrong address? <span class="ac-lnk" role="link" tabindex="0">Change email</span>'):
    return ('<div class="ac-card ac-wide">' + STEP(4, 'Check your email') + '<h4>Check your inbox</h4>' +
            '<p>Enter the 8-character code we emailed to ' + EMAIL + '. It works for 30 minutes.</p>' + notice +
            '<div class="pd-fld"><span>8-character code</span>' + field + '</div>' +
            '<div class="ac-acts">' + btn + '</div><div class="ac-lnks">' + links + '</div></div>')


new = clone('acct-signup-email-code', 'acct-signup-code-resent', 'Create account: a new code was sent',
            'After Send a new code the card says a new code was sent to the same address and the link is replaced by “Send a new code in 1:00”, '
            'counting down; it turns back into a link at zero. The field is empty and the old code no longer works. Resend is available again after a minute, '
            'so no one can send codes in a stream. Change email is still there.',
            code_card(notice='<div class="ac-note">' + INFO + '<div>We sent a new code to ' + EMAIL + '.</div></div>',
                      links='<span class="t3" style="font-size:12.5px">Send a new code in 1:00</span>Wrong address? ' + LNK % 'Change email'))
add_after('acct-signup-email-code', 'acct-signup-code-resent', new, 'Create account: a new code was sent')

new = clone('acct-signup-email-code', 'acct-signup-code-network', 'Create account: couldn’t reach Orbyn (code)',
            'If Orbyn can’t be reached when the code is verified or a new code is asked for, the card says so and nothing was changed: the code is not used up, and no '
            'new code was sent. The field keeps what was typed and Try again repeats the request. It is not a wrong-code message: a wrong code never reaches this state.',
            code_card(notice='<div class="ac-err" role="alert">' + ALERT + '<span>Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed.</span></div>',
                      field='<div class="tin ac-code" aria-label="8-character code"><span>K7QM-R4TW</span></div>',
                      btn='<span class="btn">Try again</span>'))
add_after('acct-signup-code-resent', 'acct-signup-code-network', new, 'Create account: couldn’t reach Orbyn (code)')

# step 5: done
retitle('acct-signup-done', 'Create account: done (step 4 of 4)', 'Create account: done (step 5 of 5)')
edit('acct-signup-done', [('Step 4 of 4 · Done', 'Step 5 of 5 · Done')])

# ================================================================ B. new-device approval, typed digits
edit('acct-device-waiting', [
    ('A new device asks a trusted device first. This screen shows the matching code and says where to look; it waits, with a spinner after 400 ms, and Cancel stops the request. '
     'The request expires after ten minutes and says how long is left. Approval is a two-way code comparison: both screens show a code and the person confirms they match. '
     'If they differ, They don’t match on this device closes the request; Cancel stops it. A person who can’t reach another trusted device can use a two-factor recovery code if the account has two-factor on.',
     'A new device asks a trusted device first. This screen waits, with a spinner after 400 ms, and Cancel stops the request. The request expires after ten minutes and says how long is left. '
     'It shows no code. When a trusted device allows the request that device shows six digits, and this screen then asks for them (acct-device-enter-digits): approval needs someone at both devices, '
     'there is no skip and nothing is filled in for the person. A person who can’t reach another trusted device can use a two-factor recovery code if the account has two-factor on.'),
    ('<p>We asked your other devices to approve this one. Open Orbyn on a device you trust, compare the codes and allow it.</p>'
     '<div class="ac-pair"><span>Check that this code matches</span><b>418 207</b><span>Your other device shows the same code. Both screens must match.</span></div>',
     '<p>We asked your other devices to approve this one. Open Orbyn on a device you trust and allow it. That device then shows six digits to type here.</p>'),
    ('<div class="ac-acts"><span class="ghost">Cancel</span><span class="ghost">They don’t match</span></div>',
     '<div class="ac-acts"><span class="ghost">Cancel</span></div>'),
])

ENTER_DESC = ('The trusted device has allowed the request and now shows six digits. This device asks for them: six boxes that take digits only, accept a pasted six-digit number '
              '(spaces ignored), move on by themselves and back on delete; on a phone or tablet the numeric keypad opens. Nothing is filled in for the person, there is no skip, and '
              'Continue turns on at six digits. The remaining time shows under the boxes and Cancel stops the request.')


def digits_card(sub, boxes, msg='', btn='<span class="btn dis">Continue</span>', ghost='<span class="ghost">Cancel</span>', foot=''):
    return ('<div class="ac-card ac-wide"><h4>Type the digits from your other device</h4>'
            '<p>Type the six digits shown on your other device.</p>' + boxes + msg +
            '<div class="ac-sub" style="display:flex;gap:8px;align-items:center;justify-content:center">' + sub + '</div>' +
            '<div class="ac-acts">' + btn + ghost + '</div></div>')


BOX = lambda txt, on=False: '<span%s>%s</span>' % (' class="on"' if on else '', txt)
boxes_typing = '<div class="dgt" role="group" aria-label="Six digits">' + BOX('4') + BOX('1') + BOX('8') + BOX('2') + BOX('<i></i>', True) + BOX('') + '</div>'
new = clone('acct-device-waiting', 'acct-device-enter-digits', 'New device: type the six digits', ENTER_DESC,
            digits_card('This request expires in 8:15', boxes_typing))
add_after('acct-device-waiting', 'acct-device-enter-digits', new, 'New device: type the six digits')

# wrong digits: the old "codes didn't match" frame keeps its id and now shows the wrong-digits state
retitle('acct-device-codes-mismatch', 'New device: they don’t match', 'New device: those digits don’t match')
boxes_wrong = '<div class="dgt bad" role="group" aria-label="Six digits">' + BOX('<i></i>', True) + BOX('') * 5 + '</div>'
msg_wrong = '<div class="dgt-msg" role="alert"><span class="e">Those digits don’t match.</span><span class="n">2 tries left.</span></div>'
new = clone('acct-device-waiting', 'acct-device-codes-mismatch', 'New device: those digits don’t match',
            'Wrong digits do not close the request: the boxes clear, the first box is ready for typing and the message says how many tries are left (here 2). The number of tries left is '
            'the Engine’s; the screen never says which digit was wrong. The message is red because the entry failed, not the request. When the tries run out the request closes '
            '(acct-device-digits-locked). The trusted device is not told which digits were typed.',
            digits_card('This request expires in 7:40', boxes_wrong, msg_wrong))
m = sec('acct-device-codes-mismatch')
s = s[:m.start()] + new + s[m.end():]

new = clone('acct-device-waiting', 'acct-device-digits-locked', 'New device: too many tries',
            'When the tries run out the request closes on both devices. This device is not signed in and nothing is kept. Neutral, like every closed request: it is the same closed '
            'state as “Denied or cancelled.” with its own first line, no countdown and no wait time, because nothing is being limited for later. The trusted device’s dialog closes too.',
            '<div class="ac-card ac-wide"><h4>Too many tries. This request is closed.</h4>'
            '<p>No one is signed in on this device. If this was you, try again, or sign in from a device you already trust.</p>'
            '<div class="ac-acts"><span class="btn">Try again</span><span class="ghost">Back to Account</span></div></div>')
add_after('acct-device-codes-mismatch', 'acct-device-digits-locked', new, 'New device: too many tries')

edit('acct-device-denied', [
    ('If a trusted device says no, or the request is cancelled, this device is not signed in and nothing is kept.',
     'If a trusted device says no, or the request is cancelled (Don’t allow, or Cancel on the trusted device’s digits dialog, including while this device is typing the digits), '
     'this device is not signed in and nothing is kept.'),
])

edit('acct-device-approved', [
    ('When a trusted device allows it, the card says so and finishes signing in.',
     'When the trusted device has allowed the request and the right six digits were typed here, the card says so and finishes signing in.'),
])

retitle('acct-device-timeout', 'New device: nobody approved in time', 'New device: the request expired')
edit('acct-device-timeout', [
    ('After ten minutes without an answer the request ends. The card says so and offers Try again, which asks again with a new code.',
     'After ten minutes the request ends, whether no one answered or the digits were not typed in time. The card says so and offers Try again, which asks again with new digits. '
     'Neutral: nothing failed.'),
    ('<h4>No one approved this sign-in in time</h4><p>A request expires after 10 minutes. Open Orbyn on one of your trusted devices and try again. The code on this screen changes each time.</p>',
     '<h4>This request expired</h4><p>A request lasts 10 minutes. Open Orbyn on one of your trusted devices and try again. The digits change each time.</p>'),
])

# trusted device: Allow first, then the digits
edit('acct-device-approve-prompt', [
    ('roughly where and when, and the code to compare with the new device’s screen. The two choices are “Codes match · Allow” and “Don’t allow” (which closes the request: the new device then reads “Denied or cancelled.”, '
     'see acct-device-denied; only the new device offers “They don’t match”); the dialog never auto-allows and expires with the request after ten minutes.',
     'and roughly where and when. The two choices are “Allow” and “Don’t allow” (which closes the request: the new device then reads “Denied or cancelled.”, see acct-device-denied). '
     'Allow does not finish the sign-in: the dialog then shows six digits to type on the new device (acct-device-approve-digits). The dialog never auto-allows and expires with the request after ten minutes.'),
    ('<p>Compare this code with the one on the new device. Only allow it if they match.</p>',
     '<p>Allow it only if you started this sign-in on that device.</p>'),
    ('<div class="ac-pair"><b>418 207</b><span>Check that the iPad shows the same code.</span></div>', ''),
    ('<span class="btn">Codes match · Allow</span>', '<span class="btn">Allow</span>'),
])
ap = sec('acct-device-approve-prompt').group(0)
ap = ap.replace('<section id="acct-device-approve-prompt">', '<section id="acct-device-approve-digits">', 1)
ap = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>Trusted device: type these digits on the new device</h2><p>After Allow the dialog shows six digits and says where to type them. '
            'The sign-in finishes only when the right digits are typed on the new device: until then nothing is signed in. The remaining time shows and Cancel closes the request '
            '(the new device then reads “Denied or cancelled.”). The dialog closes by itself when the digits are accepted, and the request is shown in the device list until then '
            '(devices-waiting-approval). The digits change each time and are never shown on the new device.</p>', ap, count=1, flags=re.S)
a, b = card_span(ap, '<div class="dlg"')
new_dlg = ('<div class="dlg" role="dialog" aria-label="New sign-in" style="width:460px"><h4>Type these digits on the new device</h4>'
           '<p>Type these six digits on the iPad to finish the sign-in. Nothing is signed in until you do.</p>'
           '<div class="ac-pair"><b>418 207</b><span>This request expires in 8:15.</span></div>'
           '<div class="acts"><span class="ghost">Cancel</span></div></div>')
ap = ap[:a] + new_dlg + ap[b:]
add_after('acct-device-approve-prompt', 'acct-device-approve-digits', ap, 'Trusted device: type these digits on the new device')

edit('devices-waiting-approval', [
    ('and Compare codes or Don’t allow (Compare codes opens the same dialog as on trusted devices, acct-device-approve-prompt, where both screens’ codes are compared).',
     'and Review or Don’t allow (Review opens the same dialog as on trusted devices, acct-device-approve-prompt, where Allow leads to the six digits).'),
    ('<span class="btn">Compare codes</span>', '<span class="btn">Review</span>'),
])

# ================================================================ C. Confirm it's you
edit('acct-reauth', [
    ('The dialog asks for the password, says “This confirms one action.”, and has Cancel and Confirm.',
     'Confirming is a full network sign-in to Orbyn: the password is checked with the server each time, so it needs the connection. '
     'The dialog asks for the password, says “This confirms one action.”, and has Cancel and Confirm.'),
])
edit('acct-reauth-network', [
    ('If Orbyn can’t be reached the dialog says nothing was changed and offers Try again. The password stays typed. '
     'Offline, sensitive actions that need the server are off (see Settings › Account: offline).',
     'Confirm it’s you is a full network sign-in, so it fails when Orbyn can’t be reached. The dialog says so, says nothing was changed and offers Try again, which repeats the same sign-in. '
     'Cancel closes the dialog and the action is not done. The password stays typed. A device with no network does not get this far: sensitive actions that need the server are '
     'off (see Settings › Account: offline), so there is nothing to confirm.'),
])

# ================================================================ D. no "last seen"
SEEN = r' · Seen (?:\d+ \w+ ago|yesterday)'
n = len(re.findall(SEEN, s))
assert n == 80, n
s = re.sub(SEEN, '', s)
edit('devices-list', [
    ('“Trusted since” with the date and the relative age after it, and when it was last seen.',
     '“Trusted since” with the date and the relative age after it. The rows give no activity time for other devices: a device has no such field.'),
])
edit('pair-phone', [
    ('<span><span class="t3">Last seen 2m ago</span></span>', '<span><span class="t3">iOS 18 · Trusted since today</span></span>'),
    ('grid-template-columns:28px minmax(0,1fr) 140px 90px', 'grid-template-columns:28px minmax(0,1fr) 190px 90px'),
])
edit('conn-defs', [('“MacBook Pro is offline”, neutral grey, with last seen', '“MacBook Pro is offline”, neutral grey')])
edit('conn-compare', [('MacBook Pro is offline · last seen 09:12', 'MacBook Pro is offline')])
edit('conn-remote', [
    ('the phone names the Mac and when it was last seen.', 'the phone names the Mac and says it is offline.'),
    ('MacBook Pro is offline · last seen 09:12. Threads resume when it’s back.', 'MacBook Pro is offline. Threads resume when it’s back.'),
])
assert not re.search(r'[Ll]ast seen|Seen \d+ \w+ ago|Seen yesterday|last active|Last active', re.sub(r'<style.*?</style>', '', s, flags=re.S)), 'last seen left'

open(P, 'w', encoding='utf-8').write(s)
