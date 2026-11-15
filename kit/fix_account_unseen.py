#!/usr/bin/env python3
"""Strict by-eye QA fixes for Account Designs (PR #160 left ~70 frames unopened).

Found by looking at every frame in Light, Dark and Dim:
- the spinner inside a disabled button was invisible (ar-reauth-checking, su-invite-checking, del-cancel-busy);
- Advanced protection was not marked Planned in advanced-flow, the two Advanced confirm dialogs and del-frozen,
  and advanced-flow claimed “the only ways back in”;
- Plan and billing promised Advanced protection, Engineering remote access and memory sync and Family sharing
  with no Planned mark;
- account-states drew three tall cards with text floating in the middle and no caption;
- sample recovery codes used 0, 1, 8 or 9 (two-factor recovery codes are plain base32: A-Z and 2-7);
- the “Deletion scheduled” label wrapped to two lines in three banners;
- “confirmed on this browser” and “this Mac” on desktop-app and browser frames that are not that;
- del-frozen-devices showed no device list;
- amber banners that are not Needs you (invite “too many tries”, invite network, “several codes”): neutral/red;
- “After slice 8” (an internal slice name) shown as a status chip: now Planned;
- the Protection details rows were misaligned (label/value flex with a wrapping value);
- the recovery page showed an amber Needs-you for a Planned feature;
- del-banner-tomorrow said “in 23 hours” on a morning frame.
No ids renamed. Idempotent.  Usage: python3 kit/fix_account_unseen.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AC = os.path.join(ROOT, 'artifacts', 'account-designs.html')
PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'
MARK = '/*aq-unseen*/'


def section(s, sid):
    return re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), s, re.S)


def patch(s, sid, fn):
    m = section(s, sid)
    if not m:
        return s
    new = fn(m.group(0))
    return s[:m.start()] + new + s[m.end():] if new != m.group(0) else s


def css(s):
    if MARK in s:
        return s
    add = (
        # spinner visible in a disabled (dimmed) button, any theme
        '.btn.dis .spin{border-color:color-mix(in srgb,currentColor 30%,transparent);border-top-color:currentColor}'
        # details rows: fixed label column, left-aligned values
        '.kv.kvg{display:grid;grid-template-columns:200px minmax(0,1fr);gap:12px;height:auto;min-height:26px;align-items:baseline;padding:2px 0}'
        '.kv.kvg b{text-align:left}'
        # state-grid captions
        '.stcap{font-family:var(--mono);font-size:11px;color:var(--t3);letter-spacing:.02em}'
        '.dlg h4 .st{margin-left:8px;vertical-align:2px}'
        + MARK
    )
    return s.replace('</style>', add + '</style>', 1)


def deletion_label(s):
    # the label in every banner never wraps
    old = 'color:var(--amber-text);font-weight:500;font-size:12px"><span class="dot amber"></span>Deletion scheduled'
    new = 'color:var(--amber-text);font-weight:500;font-size:12px;white-space:nowrap;flex:none"><span class="dot amber"></span>Deletion scheduled'
    return s.replace(old, new)


def codes(s):
    # two-factor recovery codes are plain base32 (A-Z, 2-7): no 0, 1, 8, 9
    for a, b in (('K7QM2-XWH9Q', 'K7QM2-XWH4Q'), ('9QXAL-C2D4T', '4QXAL-C2D4T'), ('PV8RN-E3ZB3', 'PV3RN-E3ZB3'),
                 ('DQS8R-NU3GL', 'DQS3R-NU3GL'), ('C5T7B-X9A4E', 'C5T7B-X5A4E')):
        s = s.replace(a, b)
    return s


def this_device(s):
    def fix(t):
        return t.replace('this browser', 'this device')

    def fix_mac(t):
        return t.replace('this Mac', 'this browser')
    for sid in ('del-entry-planner', 'del-row-grace', 'pv-standard-offer-planner'):
        s = patch(s, sid, fix)
    # browser frames that said “this Mac”
    for sid in ('pv-confirm', 'pv-confirm-failed', 'pv-confirm-conflict'):
        s = patch(s, sid, fix_mac)
    return s


def planned_marks(s):
    def adv_flow(t):
        sub = '<span class="sub">Step 2 of 3</span>'
        t = t.replace(sub + PLANNED, sub)          # collapse any repeats first
        while sub + PLANNED in t:
            t = t.replace(sub + PLANNED, sub)
        t = t.replace(sub, sub + PLANNED, 1)
        t = t.replace('this key and your trusted devices are the only ways back in. Orbyn can’t reset it.',
                      'your trusted devices and this key are how you get back in. Orbyn can’t reset it.')
        return t
    s = patch(s, 'advanced-flow', adv_flow)

    def dlg(t):
        return t.replace('>Turn on Advanced protection?</h4>', '>Turn on Advanced protection?' + PLANNED + '</h4>') \
            if 'Turn on Advanced protection?' + PLANNED not in t else t
    for sid in ('pv-advanced-confirm', 'pv-advanced-confirm-new'):
        s = patch(s, sid, dlg)

    def frozen(t):
        old = '<b>Advanced protection</b><small>Only your devices hold the keys.</small></div></div>'
        new = '<b>Advanced protection</b><small>Only your devices hold the keys.</small></div><span style="margin-left:auto">' + PLANNED + '</span></div>'
        return t.replace(old, new) if old in t else t
    s = patch(s, 'del-frozen', frozen)

    def billing(t):
        t = t.replace('Sync Planner and Notes on every device. Advanced protection.',
                      'Sync Planner and Notes on every device. Advanced protection ' + PLANNED)
        t = t.replace('Plus, with Engineering remote access and memory sync, and Studio storage and sharing.',
                      'Plus, with Engineering remote access and memory sync ' + PLANNED + ', and Studio storage and sharing.')
        t = t.replace('<h6>Family</h6>', '<h6>Family ' + PLANNED + '</h6>')
        return t
    s = patch(s, 'billing', billing)

    def recovery(t):
        t = t.replace('<span class="st warn"><i class="sd"></i>Needs you</span>', PLANNED)
        t = re.sub(r'<div class="banner warn"><span class="lab"[^>]*><span class="dot amber"></span>Needs you</span>'
                   r'(Create a recovery key before you turn on Advanced protection\.)',
                   r'<div class="banner"><span class="lab" style="white-space:nowrap;flex:none;font-weight:500;font-size:12px">Planned</span>\1', t)
        return t
    s = patch(s, 'recovery', recovery)
    s = s.replace('<span class="st neutral">After slice 8</span>', PLANNED)
    return s


def banners(s):
    def neutral(t):
        t = t.replace('<div class="banner warn" style="font-size:12.5px"><svg class="ic sm" style="color:var(--amber-text)" aria-hidden="true"><use href="#i-clock"/></svg>',
                      '<div class="banner" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>')
        return t
    for sid in ('su-invite-limited', 'su-invite-phone', 'pv-signup-code'):
        s = patch(s, sid, neutral)

    def network(t):
        return t.replace('<div class="banner warn" style="font-size:12.5px"><svg class="ic sm" style="color:var(--amber-text)" aria-hidden="true"><use href="#i-alert"/></svg>',
                         '<div class="banner err" style="font-size:12.5px"><svg class="ic sm" style="color:var(--red)" aria-hidden="true"><use href="#i-alert"/></svg>')
    s = patch(s, 'su-invite-network', network)
    return s


def misc(s):
    s = patch(s, 'del-banner-tomorrow', lambda t: t.replace('in 23 hours', 'in 27 hours'))
    # check icon on the same centre line as its label
    s = patch(s, 'pv-standard-offer-done',
              lambda t: t.replace('<b><svg class="ic sm" style="color:var(--green)"', '<b style="display:inline-flex;gap:6px;align-items:center"><svg class="ic sm" style="color:var(--green)"'))

    def details(t):
        t = t.replace('<div class="kv">', '<div class="kv kvg">')
        return t
    for sid in ('pv-details', 'pv-details-unlisted'):
        s = patch(s, sid, details)

    def states(t):
        if 'stcap' in t:
            return t
        t = t.replace('<div class="grid3" style="padding:28px;gap:16px;flex:1">', '<div class="grid3" style="padding:28px;gap:16px;flex:1;align-items:start">')
        caps = ['Connected apps · empty', 'Devices · loading', 'Any page · offline']
        parts = t.split('<div class="card" style="justify-content:center;gap:10px">')
        out = parts[0]
        for i, p in enumerate(parts[1:]):
            out += '<div class="card" style="justify-content:flex-start;gap:10px;min-height:210px"><span class="stcap">%s</span>' % caps[i] + p
        return out
    s = patch(s, 'account-states', states)

    def frozen_dev(t):
        if 'Adding devices is paused' not in t or 'tbl' in t:
            return t
        dev = section(s, 'devices').group(0)
        m = re.search(r'<div class="tbl">.*?</div>\s*(?=<div class="banner"|</div></main>)', dev, re.S)
        if not m:
            return t
        tbl = m.group(0)
        tbl = tbl.replace('<span class="ghost sm">Remove</span>', '<span class="ghost sm dis">Remove</span>')
        k = t.find('<div style="display:flex;gap:10px;align-items:center;margin-top:8px"><span class="tip">')
        return t[:k] + tbl + t[k:] if k > 0 else t
    s = patch(s, 'del-frozen-devices', frozen_dev)
    return s


def main():
    s = open(AC, encoding='utf-8').read()
    o = s
    for fn in (css, deletion_label, codes, this_device, planned_marks, banners, misc):
        s = fn(s)
    if s != o:
        open(AC, 'w', encoding='utf-8').write(s)
        print('account-designs changed')
    else:
        print('no change')


if __name__ == '__main__':
    main()
