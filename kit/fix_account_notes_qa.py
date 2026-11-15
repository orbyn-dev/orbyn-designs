#!/usr/bin/env python3
"""QA fixes for Account Designs and Notes Designs found by the strict by-eye pass after PR #159.

Account: avatar initials readable (near-black on the content colours); amber text passes 4.5:1 in Light;
Upgrade button is a plain button (no amber/orange gradient: amber is Needs you only, white text on it failed);
Overview Needs-you card is a real device approval, not the Planned recovery key; remove-device copy makes no
"only" claim about a recovery key; the throttled Confirm-it's-you banner is neutral (red is failed only);
approval request says it expires in 10 minutes; invite hint says case and spaces do not matter.
Notes: empty library sidebar shows no counts; the width pill sits in the empty part of the sidebar edge.
No ids renamed. Idempotent.  Usage: python3 kit/fix_account_notes_qa.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AC = os.path.join(ROOT, 'artifacts', 'account-designs.html')
NT = os.path.join(ROOT, 'artifacts', 'notes-designs.html')


def section(s, sid):
    m = re.search(r'<section id="%s".*?</section>' % re.escape(sid), s, re.S)
    return m


def patch_section(s, sid, fn):
    m = section(s, sid)
    if not m:
        return s
    new = fn(m.group(0))
    return s[:m.start()] + new + s[m.end():] if new != m.group(0) else s


def css(s):
    s = s.replace('place-items:center;font-size:10.5px;font-weight:500;color:#fff;flex:none}', 'place-items:center;font-size:10.5px;font-weight:500;color:#0b0b0b;flex:none}')
    s = s.replace('--amber-text:#9a5705', '--amber-text:#8a4d04')
    # placeholder inside a field: the page-header .ph rule (padding 22px 28px) must not apply
    s = s.replace('.fld .inp .ph{color:var(--t3)}', '.fld .inp .ph{color:var(--t3);padding:0}')
    # red status text on its tint passes 4.5:1 in Light
    if 'ctr-err-fix' not in s:
        s = s.replace('.st.err{background:var(--red-bg);color:var(--red)}',
                      '.st.err{background:var(--red-bg);color:var(--red)}'
                      '.app:not([data-th="dark"]):not([data-th="dim"]) .st.err{color:#b02020}/*ctr-err-fix*/', 1)
    # future days in the heat strip are text: t3, not t4
    s = s.replace('.heat.lg i.fut{background:transparent;color:var(--t4);', '.heat.lg i.fut{background:transparent;color:var(--t3);')
    return s


def account(s):
    s = css(s)
    s = s.replace('<span class="btn accent">Upgrade to Pro</span>', '<span class="btn">Upgrade to Pro</span>')
    s = re.sub(r'<span class="btn (?:accent )?(sm )?(?:accent)?">?(Upgrade[^<]*)</span>', lambda m: '<span class="btn%s">%s</span>' % (' sm' if m.group(1) else '', m.group(2)), s)
    s = s.replace('<span class="btn sm accent">Upgrade</span>', '<span class="btn sm">Upgrade</span>')
    s = s.replace('flex-wrap:wrap;opacity:.9"><span class="ghost dis"><svg class="ic sm" aria-hidden="true"><use href="#i-key"/></svg>Continue with a passkey', 'flex-wrap:wrap"><span class="ghost dis"><svg class="ic sm" aria-hidden="true"><use href="#i-key"/></svg>Continue with a passkey')

    def overview(x):
        x = x.replace('<span class="q">Save a recovery key</span>', '<span class="q">Approve a new sign-in</span>')
        x = x.replace('<span class="why">If you lose every device, a recovery key is the only other way back in.</span>',
                      '<span class="why">Orbyn Engineering on a MacBook Pro is asking to sign in. Check the code matches.</span>')
        x = x.replace('<span class="btn sm">Create recovery key</span>', '<span class="btn sm">Review</span>')
        return x
    s = patch_section(s, 'overview', overview)
    # the Recovery key is Planned: the phone list does not call it "Key not saved" in amber
    s = s.replace('<small><span style="color:var(--amber-text)">Key not saved</span></small>', '<small>Planned</small>')

    # labels in banners never wrap ("Needs / you", "Deletion / scheduled")
    s = s.replace('<span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber-text);font-weight:500">',
                  '<span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber-text);font-weight:500;white-space:nowrap;flex:none">')
    s = re.sub(r'<span class="lab" style="(?![^"]*white-space:nowrap)', '<span class="lab" style="white-space:nowrap;flex:none;', s)
    # two-factor lives under Protection: page title is the page, Protection is the parent
    s = s.replace('<h3>Protection</h3><span class="sub">Two-factor sign-in', '<h3>Two-factor sign-in</h3><span class="sub">Protection')

    def protection(x):
        row = ('<div class="srow"><div class="lab2"><b>Two-factor sign-in</b><small>Off · ask for a code from an authenticator app when you sign in on a new device</small></div><span class="btn sm">Set up</span></div>')
        if 'Set up</span></div>' not in x:
            x = x.replace('<div class="bh" style="padding-top:8px"><b>What each app encrypts</b></div>', row + '<div class="bh" style="padding-top:8px"><b>What each app encrypts</b></div>', 1)
            x = x.replace('<div class="app ">', '<div class="app " style="height:800px">', 1)
        x = x.replace('Memory, threads and settings that sync', 'Personal settings that sync. Threads stay on each device.')
        return x
    s = patch_section(s, 'protection', protection)

    s = patch_section(s, 'recovery', lambda x: x if 'class="st planned">Planned</span><span class="sub">Ways back' in x else x.replace('<h3>Recovery</h3><span class="sub">Ways back', '<h3>Recovery</h3><span class="st planned">Planned</span><span class="sub">Ways back', 1))

    s = s.replace('It can sign in again only with a trusted device or your recovery key.',
                  'It can sign in again with your password and a trusted device’s approval.')

    def throttled(x):
        return x.replace('<div class="banner err" role="alert"', '<div class="banner" role="alert"', 1)
    s = patch_section(s, 'ar-reauth-throttled', throttled)

    def approve(x):
        return x.replace('Check the same code shows on the new device.</span>', 'Check the same code shows on the new device. This request expires in 10 minutes.</span>')
    s = patch_section(s, 'approve-sign-in', approve)

    for sid in ('su-invite-default', 'su-invite-filled', 'su-invite-checking', 'su-invite-error', 'su-invite-limited', 'su-invite-network', 'su-invite-phone'):
        s = patch_section(s, sid, lambda x: x.replace('Paste it with or without dashes.', 'Paste it with or without dashes or spaces. Upper or lower case both work.'))
    return s


def notes(s):
    s = css(s)
    s = s.replace('.sbpill{position:absolute;top:50%;', '.sbpill{position:absolute;top:78%;')

    def empty(x):
        # an empty library has no counts anywhere in the sidebar
        x = re.sub(r'<span class="n">[^<]*</span>', '', x)
        return x
    s = patch_section(s, 'empty-library', empty)
    # text is t1 to t3 only: the linked-task chips used t4 for text
    s = patch_section(s, 'planner-note', lambda x: x.replace('<span class="t4">', '<span class="t3">').replace('style="color:var(--t4)"', 'style="color:var(--t3)"'))
    return s


def main():
    for path, fn in ((AC, account), (NT, notes)):
        s = open(path, encoding='utf-8').read()
        new = fn(s)
        if new != s:
            open(path, 'w', encoding='utf-8').write(new)
            print('changed', os.path.basename(path))


if __name__ == '__main__':
    main()
