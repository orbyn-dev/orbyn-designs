#!/usr/bin/env python3
"""Account Designs: change password is Planned; sign-up escape only from an app; Planned plan cards.

Decisions of record (Products Research):
- The Engine has no change-password route, so every change-password element is Planned (Planner PR #162,
  Engineer acct-password-*): in Account Designs that is the email em-password-changed (the account site
  has no Password row; the Password field in the Confirm it's you dialogs and in sign-up is sign-in, not a change).
- “Use without an account” on the account-site sign-up is kept ONLY when sign-up was opened from an app, worded
  “Continue without an account” with a “Back to <app>” link; a standalone visit to the account site does not offer it.
  su-invite-* (standalone) lose it; new su-invite-from-app and su-invite-from-app-phone keep it.
- Recovery page: “Create recovery key” stays, with its Planned mark.
- Plan cards: Pro and Family are Planned: no price and no Upgrade/Switch button; the overview drops “Upgrade to Pro”.
Also: Planner windows inside this file show the weekday (“Saturday 7 November”); the pv-card-loading skeleton bars
use --sel so they show in Light.
No ids renamed.  Idempotent.  Usage: python3 kit/fix_account_password_planned.py
"""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fix_reauth as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AC = os.path.join(ROOT, 'artifacts', 'account-designs.html')
PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'
USE_WITHOUT = '<span class="t3" style="font-size:12px;text-decoration:underline">Use without an account</span>'
FROM_APP = ('<span class="t3" style="font-size:12px;text-decoration:underline">Continue without an account</span>'
            '<span class="link" style="font-size:12px">Back to Planner</span>')


def section(s, sid):
    return re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), s, re.S)


def patch(s, sid, fn):
    m = section(s, sid)
    if not m:
        return s
    new = fn(m.group(0))
    return s[:m.start()] + new + s[m.end():] if new != m.group(0) else s


# ------------------------------------------------------------------ change password: Planned
def password_planned(s):
    def fix(b):
        if 'Engine has no change-password route' in b:
            return b
        b = b.replace('<p>Sent to the account email after every password change,',
                      '<p>Planned: the Engine has no change-password route yet. Sent to the account email after every password change,', 1)
        b = b.replace('<div class="lbl">HTML</div>', '<div class="lbl">HTML %s</div>' % PLANNED, 1)
        b = b.replace('<div class="lbl">Plain text (same message, sent together)</div>',
                      '<div class="lbl">Plain text (same message, sent together) %s</div>' % PLANNED, 1)
        return b
    return patch(s, 'em-password-changed', fix)


# ------------------------------------------------------------------ sign-up escape only from an app
STAND_P = ('Sign in stays. “Continue without an account” is offered only when sign-up was opened from an app (see su-invite-from-app); '
           'a standalone visit to the account site does not offer it.')


def signup_escape(s):
    ids = ['su-invite-default', 'su-invite-filled', 'su-invite-checking', 'su-invite-error',
           'su-invite-limited', 'su-invite-network', 'su-invite-phone']
    new = []
    if not section(s, 'su-invite-from-app'):
        base = section(s, 'su-invite-default').group(0)
        if USE_WITHOUT in base:
            b = base.replace('id="su-invite-default"', 'id="su-invite-from-app"', 1)
            b = b.replace('<h2>Invite code (step 1 of 4)</h2>', '<h2>Invite code, opened from an app</h2>', 1)
            b = re.sub(r'<p>.*?</p>', '<p>Sign-up opened from an app, here Orbyn Planner. Because the person came from an app, the page offers '
                       '“Continue without an account” and a “Back to Planner” link that returns to that app’s local-only mode. '
                       'A standalone visit to the account site does not offer it (see su-invite-default).</p>', b, count=1, flags=re.S)
            b = b.replace(USE_WITHOUT, FROM_APP)
            new.append(b)
        ph = section(s, 'su-invite-phone').group(0)
        if USE_WITHOUT in ph and not section(s, 'su-invite-from-app-phone'):
            p = ph.replace('id="su-invite-phone"', 'id="su-invite-from-app-phone"', 1)
            p = p.replace('<h2>Invite code on a phone</h2>', '<h2>Invite code on a phone, opened from an app</h2>', 1)
            p = re.sub(r'<p>.*?</p>', '<p>The same from-an-app variant at phone width: “Continue without an account” and “Back to Planner” under Continue. '
                       'A standalone visit does not show them.</p>', p, count=1, flags=re.S)
            p = p.replace(USE_WITHOUT, FROM_APP)
            new.append(p)
    for i in ids:
        def fix(b):
            b = b.replace(USE_WITHOUT, '')
            b = b.replace('Sign in and Use without an account stay.', STAND_P)
            return b
        s = patch(s, i, fix)

    def phone_p(b):
        if 'standalone visit' in b:
            return b
        return b.replace('Continue sits under the field.</p>',
                         'Continue sits under the field. A standalone visit to the account site offers Sign in only; see su-invite-from-app-phone for the from-an-app variant.</p>', 1)
    s = patch(s, 'su-invite-phone', phone_p)
    if new:
        s = R.nav_after(s, 'su-invite-phone', new)
        s = R.insert_after(s, 'su-invite-phone', new)
    return s


# ------------------------------------------------------------------ recovery: Create recovery key stays, Planned
def recovery(s):
    def fix(b):
        if 'stays on this page with its Planned mark' in b:
            return b
        # the banner that holds the button already carries the Planned mark; say so in the frame text
        return b.replace('Build this screen only when they exist (data-gated).</p>',
                         'Build this screen only when they exist (data-gated). “Create recovery key” stays on this page inside the banner that carries the Planned mark: it is not built.</p>', 1)
    return patch(s, 'recovery', fix)


# ------------------------------------------------------------------ plan cards
def plans(s):
    def fix(b):
        if 'no price and no button' in b:
            return b
        # Pro: Planned, no price, no Upgrade
        b = b.replace('<h6>Pro</h6><div class="amt">$12<small>/ month</small></div>', '<h6>Pro %s</h6>' % PLANNED, 1)
        b = b.replace('<span class="btn sm">Upgrade</span>', '', 1)
        b = b.replace('Plus, with Engineering remote access and memory sync <span class="st planned"><i class="sd"></i>Planned</span>, and Studio storage and sharing.',
                      'Plus, with Engineering remote access, memory sync, and Studio storage and sharing. Not available yet.', 1)
        # Family: no price, no Switch
        b = b.replace('<div class="amt">$7<small>/ month</small></div>', '', 1)
        b = b.replace('Plus for up to 6 people, with shared family lists and calendar.',
                      'Plus for up to 6 people, with shared family lists and calendar. Not available yet.', 1)
        b = b.replace('<span class="ghost sm">Switch</span>', '', 1)
        b = b.replace('<p>Free, Plus, Pro and Family on one page, with the current plan marked. Teams shows as Planned.</p>',
                      '<p>Free, Plus, Pro and Family on one page, with the current plan marked. Pro, Family and Teams are Planned: they show no price and no button, '
                      'so nothing on this page can be bought or turned on until it ships.</p>', 1)
        if 'no price and no button' not in b:
            b = b.replace('</p>', ' (Pro, Family and Teams are Planned: no price and no button.)</p>', 1)
        return b
    s = patch(s, 'billing', fix)

    def ov(b):
        b = b.replace('<div class="acts"><span class="btn">Upgrade to Pro</span></div>', '', 1)
        b = b.replace('Local only · Pro adds storage and sharing', 'Local only · storage and sharing are Planned', 1)
        b = b.replace('This Mac · Pro adds remote access and sync', 'This Mac · remote access and sync are Planned', 1)
        return b
    s = patch(s, 'overview', ov)
    return s.replace('Prices from the Monetization Plan: Free, Plus $4, Pro $12, Family $7, Teams later.',
                     'Prices from the Monetization Plan: Free and Plus $4. Pro, Family and Teams are Planned and show no price.')


# ------------------------------------------------------------------ skeleton in Light
def skeleton(s):
    def fix(b):
        return b.replace('<span class="skel" style="width:86%"></span><span class="skel" style="width:58%"></span>',
                         '<span class="skel" style="width:86%;background:var(--sel)"></span><span class="skel" style="width:58%;background:var(--sel)"></span>')
    return patch(s, 'pv-card-loading', fix)


# ------------------------------------------------------------------ weekdays on Planner windows
def weekdays(s):
    def wd(day, month):
        mm = {'November': 11}[month]
        return datetime.date(2026, mm, int(day)).strftime('%A')

    def sub(m):
        return '%s%s %s %s<' % (m.group(1), wd(m.group(2), m.group(3)), m.group(2), m.group(3))
    s = re.sub(r'(class="sub">)(\d{1,2}) (November)<', sub, s)
    s = s.replace('so on 7 November, with deletion on Saturday 14 November', 'so on Saturday 7 November, with deletion on Saturday 14 November')
    return s


def main():
    s = open(AC, encoding='utf-8').read()
    o = s
    for fn in (password_planned, signup_escape, recovery, plans, skeleton, weekdays):
        s = fn(s)
    if s != o:
        open(AC, 'w', encoding='utf-8').write(s)
        print('account-designs changed')
    else:
        print('no change')


if __name__ == '__main__':
    main()
