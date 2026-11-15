#!/usr/bin/env python3
"""Account Designs: Family rows show emails and the Family list is Planned; the whole two-factor flow
on the account-site Protection · Two-factor page (ar-2fa-*); pv-signup-code window fits its content.

Decisions of record (Products Research): sharing is Planned in the Engine; the Engine has TOTP set-up and
turn-off; ten recovery codes XXXXX-XXXXX (plain base32 A-Z 2-7) shown once, only on orbyn.dev; the secret
expires after 10 minutes; turning two-factor off asks for the password (Confirm it's you). No ids renamed.
Idempotent.  Usage: python3 kit/fix_account_2fa_qa.py
"""
import os, re, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fix_reauth as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AC = os.path.join(ROOT, 'artifacts', 'account-designs.html')

B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'


def codes(n=10, seed=11):
    r = random.Random(seed)
    return ['%s-%s' % (''.join(r.choice(B32) for _ in range(5)), ''.join(r.choice(B32) for _ in range(5))) for _ in range(n)]


def qr(size=148):
    r = random.Random(5)
    n = 21
    cell = size / n
    out = []
    def finder(x, y):
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#111"/>' % (x * cell, y * cell, 7 * cell, 7 * cell))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff"/>' % ((x + 1) * cell, (y + 1) * cell, 5 * cell, 5 * cell))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#111"/>' % ((x + 2) * cell, (y + 2) * cell, 3 * cell, 3 * cell))
    for yy in range(n):
        for xx in range(n):
            if (xx < 8 and yy < 8) or (xx > 12 and yy < 8) or (xx < 8 and yy > 12):
                continue
            if r.random() < .5:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#111"/>' % (xx * cell, yy * cell, cell, cell))
    finder(0, 0); finder(14, 0); finder(0, 14)
    return ('<svg width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="QR code for the authenticator app" '
            'style="background:#fff;border-radius:8px;padding:8px;box-sizing:content-box">%s</svg>' % (size, size, size, size, ''.join(out)))


def page(stage_pre, main_inner, height=560, sub='Two-factor sign-in', scrim=''):
    pre = stage_pre.replace('<div class="app ">', '<div class="app " style="height:%dpx">' % height, 1)
    if sub.startswith('Two-factor sign-in'):
        sub = 'Protection' + sub[len('Two-factor sign-in'):]
    return (pre + '<main class="sheet"><div class="ph"><h3>Two-factor sign-in</h3><span class="sub">%s</span></div>'
            '<div class="pad" style="max-width:760px">%s</div>%s</main></div></div></div>' % (sub, main_inner, scrim))


SECRET = 'JBSW Y3DP EHPK 3PXP'


def card(inner, extra=''):
    return '<div class="card" style="gap:14px;padding:18px 20px;align-items:stretch%s">%s</div>' % (extra, inner)


def step_setup(state):
    """state: asking | wrong | expired"""
    dim = ';opacity:.45' if state == 'expired' else ''
    banner = ''
    if state == 'expired':
        banner = ('<div class="banner" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>'
                  'This key has expired. Start again to get a new one.<span style="margin-left:auto" class="btn sm">Start again</span></div>')
    fcls, val, err = 'fld', '<span style="color:var(--t3)">6-digit code</span>', ''
    btn = '<span class="btn dis">Turn on</span>'
    if state == 'wrong':
        fcls = 'fld error'
        val = '<span class="v mono">482 913</span>'
        err = '<small class="err">That code isn’t right. Check the time on your device and try again.</small>'
        btn = '<span class="btn">Turn on</span>'
    if state == 'expired':
        fcls = 'fld disabled'
        btn = '<span class="btn dis">Turn on</span>'
    inner = (banner +
             '<div style="display:flex;gap:20px;align-items:flex-start;flex-wrap:wrap%s">%s'
             '<div style="flex:1;min-width:220px;display:flex;flex-direction:column;gap:8px"><b style="font-weight:500;color:var(--t1)">1. Add Orbyn to your authenticator app</b>'
             '<span class="t3" style="font-size:12.5px">Scan the code, or <span class="link">open it in your authenticator app</span> on this device.</span>'
             '<span class="t3" style="font-size:12px">Can’t scan? Enter this key instead:</span>'
             '<div style="display:flex;gap:8px;align-items:center"><span class="mono" style="font-size:14px;letter-spacing:.08em;color:var(--t1)">%s</span><span class="ghost sm">Copy</span></div>'
             '<span class="t3" style="font-size:12px">This key works for 10 minutes.</span></div></div>' % (dim, qr(), SECRET) +
             '<div class="%s" style="max-width:320px"><label>2. Enter the 6-digit code from the app</label><div class="inp">%s</div>%s</div>' % (fcls, val, err) +
             '<div style="display:flex;gap:8px"><span class="ghost">Cancel</span>%s</div>' % btn)
    return card(inner)


def recovery_codes():
    cs = codes()
    grid = ''.join('<span class="mono" style="font-size:13.5px;letter-spacing:.06em;color:var(--t1)">%s</span>' % c for c in cs)
    return card('<b style="font-weight:500;color:var(--t1)">Save your recovery codes</b>'
                '<span class="t3" style="font-size:12.5px">Each code works once if you lose your authenticator app. They are shown only here, only now. The apps never show them.</span>'
                '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 24px;padding:12px 14px;border-radius:10px;background:var(--raise)">%s</div>' % grid +
                '<div style="display:flex;gap:8px"><span class="ghost sm">Copy</span><span class="ghost sm">Download</span></div>'
                '<div style="display:flex;gap:10px;align-items:center"><span class="check"></span><span style="color:var(--t1)">I saved them</span></div>'
                '<div style="display:flex;gap:8px"><span class="btn dis">Done</span></div>')


def srow(title, small, action):
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (title, small, action)


def account(s):
    # ---- Family: emails and Planned
    fam = R.get_section(s, 'family')
    new = fam
    new = new.replace('<h3>Family</h3><span class="sub">3 of 6 people</span>', '<h3>Family</h3><span class="st planned">Planned</span><span class="sub">3 of 6 people</span>')
    new = new.replace('<span class="avatar" style="background:var(--c2)">MY</span><span><span style="color:var(--t1)">Maya Lin</span><br><small class="t3">maya@example.com</small></span>',
                      '<span class="avatar" style="background:var(--c2)">M</span><span><span style="color:var(--t1)">maya@example.com</span><br><small class="t3">Family member</small></span>')
    new = new.replace('<span class="avatar" style="background:var(--c3)">JA</span><span><span style="color:var(--t1)">Jo Arden</span><br><small class="t3">jo@example.com</small></span>',
                      '<span class="avatar" style="background:var(--c3)">J</span><span><span style="color:var(--t1)">jo@example.com</span><br><small class="t3">Invited</small></span>')
    new = new.replace('<p>The organiser manages people and the plan, never what anyone stores.</p>',
                      '<p>The organiser manages people and the plan, never what anyone stores. Planned, not built: sharing and Family come later, so the beta does not show this page. Each person shows as their email address; an account has no name.</p>')
    if new != fam:
        s = s.replace(fam, new, 1)
    # ---- pv-signup-code window fits its content
    pv = R.get_section(s, 'pv-signup-code')
    npv = pv.replace('<div class="app " style="height:1260px">', '<div class="app " style="height:900px">', 1)
    if npv != pv:
        s = s.replace(pv, npv, 1)
    # ---- the existing 2FA-off frame: no "Make new codes" row (the Engine has set-up and turn-off only)
    old_row = '<div class="srow"><div class="lab2"><b>Recovery codes</b><small>Each works once. Shown only when you make new ones.</small></div><span class="ghost sm">Make new codes</span></div>'
    cur = R.get_section(s, 'ar-reauth-before-2fa-off')
    ncur = cur.replace(old_row, '').replace('On · authenticator app · 9 of 10 recovery codes unused', 'On · authenticator app · 9 recovery codes remaining')
    if ncur != cur:
        s = s.replace(cur, ncur, 1)
    # ---- ar-2fa-* frames: regenerated every run so the script stays the single source
    s = re.sub(r'<section id="ar-2fa-[^"]*">.*?</section>', '', s, flags=re.S)
    s = re.sub(r'<a href="#ar-2fa-[^"]*">[^<]*</a>', '', s)
    dev = R.get_section(s, 'devices')
    stage = R.stage_of(dev)
    j = stage.index('<main class="sheet">')
    pre = stage[:j].replace('<div class="nav on">', '<div class="nav">', 1)
    pre = pre.replace('<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-shield"/></svg>Protection</div>',
                      '<div class="nav on"><svg class="ic" aria-hidden="true"><use href="#i-shield"/></svg>Protection</div>', 1)
    frames = []

    def add(i, t, p, st):
        if 'id="%s"' % i not in s:
            frames.append(R.sec(i, t, p, st))

    add('ar-2fa-off', 'Two-factor: off',
        'Two-factor sign-in is turned on and off on the account site (orbyn.dev), not in the apps. Off shows one row with Turn on. The apps only ask for the code at sign-in. The Engine has authenticator-app (TOTP) set-up and turn-off.',
        page(pre, srow('Two-factor sign-in', 'Off · ask for a code from an authenticator app when you sign in on a new device',
                       '<span class="btn sm">Turn on</span>')))
    add('ar-2fa-setup', 'Two-factor: set up',
        'Turn on shows the secret as a QR code and as a key you can type, with an otpauth link for an authenticator app on the same device, and a field for the 6-digit code. The key works for 10 minutes. Turn on stays off until six digits are typed.',
        page(pre, step_setup('asking'), 640, 'Two-factor sign-in · Turn on'))
    add('ar-2fa-setup-wrong-code', 'Two-factor: wrong code',
        'A code that does not match is said under the field and the field stays so the person can retype it. Red is only the failed field and its message.',
        page(pre, step_setup('wrong'), 640, 'Two-factor sign-in · Turn on'))
    add('ar-2fa-setup-expired', 'Two-factor: key expired',
        'After 10 minutes the key stops working: the page says so, dims the old key, and offers Start again, which makes a new key. Turn on is off until then.',
        page(pre, step_setup('expired'), 640, 'Two-factor sign-in · Turn on'))
    add('ar-2fa-recovery-codes', 'Two-factor: recovery codes',
        'Once the code matches, ten recovery codes are shown once, XXXXX-XXXXX in plain base32 (A to Z and 2 to 7). Each works once. Copy and Download; Done stays off until “I saved them” is ticked. Recovery codes are shown only here on orbyn.dev: no frame in the apps shows them, and the apps accept one at sign-in.',
        page(pre, recovery_codes(), 640, 'Two-factor sign-in · Recovery codes'))
    add('ar-2fa-on', 'Two-factor: on',
        'On shows how many recovery codes remain and offers Turn off. There is no way to make new codes in the beta.',
        page(pre, srow('Two-factor sign-in', 'On · authenticator app · 9 recovery codes remaining', '<span class="ghost sm">Turn off</span>')))
    off_dlg = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Turn off two-factor" style="width:440px"><h4>Turn off two-factor?</h4>'
               '<p>Signing in on a new device will only need your password. Your recovery codes stop working.</p>'
               '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Turn off</span></div></div></div>')
    add('ar-2fa-turn-off', 'Two-factor: turn off',
        'Turn off asks first. Confirming then asks for the password again (Confirm it’s you, see ar-reauth-before-2fa-off) unless the person signed in within the last 10 minutes. Cancel closes it and two-factor stays on.',
        page(pre, srow('Two-factor sign-in', 'On · authenticator app · 9 recovery codes remaining', '<span class="ghost sm">Turn off</span>'), 700, scrim=off_dlg))
    ph_top = '<div class="top"><span>9:41</span><span>●●●</span></div>'
    p1 = ('<div class="phone app ">' + ph_top + '<div class="ttl">Two-factor</div><div class="sub">Turn on</div><div class="list pbody2" style="padding:0 16px 16px;gap:12px">'
          + '<div style="display:flex;justify-content:center;padding-top:6px">%s</div>' % qr(150) +
          '<span class="t3" style="font-size:12.5px;text-align:center">Scan with your authenticator app, or enter the key.</span>'
          '<div style="display:flex;gap:8px;align-items:center;justify-content:center"><span class="mono" style="font-size:13px;letter-spacing:.06em;color:var(--t1)">%s</span><span class="ghost sm">Copy</span></div>' % SECRET +
          '<div class="fld"><label>6-digit code</label><div class="inp"><span style="color:var(--t3)">6-digit code</span></div></div>'
          '<div style="display:flex;gap:8px"><span class="ghost lg" style="flex:1;justify-content:center">Cancel</span><span class="btn lg dis" style="flex:1;justify-content:center">Turn on</span></div></div></div>')
    cs = codes()
    p2 = ('<div class="phone app ">' + ph_top + '<div class="ttl">Recovery codes</div><div class="sub">Shown once</div><div class="list pbody2" style="padding:0 16px 16px;gap:12px">'
          '<span class="t3" style="font-size:12.5px">Each code works once if you lose your authenticator app.</span>'
          '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 12px;padding:12px;border-radius:10px;background:var(--raise)">%s</div>' % ''.join('<span class="mono" style="font-size:12.5px;letter-spacing:.04em;color:var(--t1)">%s</span>' % c for c in cs) +
          '<div style="display:flex;gap:8px"><span class="ghost sm">Copy</span><span class="ghost sm">Download</span></div>'
          '<div style="display:flex;gap:10px;align-items:center"><span class="check done"></span><span style="color:var(--t1)">I saved them</span></div>'
          '<span class="btn lg" style="justify-content:center">Done</span></div></div>')
    add('ar-2fa-narrow', 'Two-factor on a phone',
        'The set-up and the recovery codes at phone width: QR and key stacked, full-width buttons. The codes are still shown only here.',
        '<div class="stage"><div class="phonepair">' + p1 + p2 + '</div></div>')
    if frames:
        anchor = 'ar-reauth-before-2fa-off'
        s = R.nav_after(s, anchor, frames)
        s = R.insert_after(s, anchor, frames)
    return s, [re.search(r'<section id="([^"]+)"', f).group(1) for f in frames]


def main():
    s = open(AC, encoding='utf-8').read()
    new, ids = account(s)
    if new != s:
        open(AC, 'w', encoding='utf-8').write(new)
    print('account-designs added', len(ids), ids)


if __name__ == '__main__':
    main()
