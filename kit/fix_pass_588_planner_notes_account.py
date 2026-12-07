#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 588: In-Place Audit & Sync of planner-designs.html, account-designs.html, and notes-designs.html.

Syncs existing frames and tokens in place against:
- briefs/orbyn-house-rules.md (Sections 1-7)
- orbyn-planner (#227 account.orbyn.dev handoff, #229 Less-Text empty states)
- orbyn-account (#2 Light --red #c22020, 224px rail, 28px nav rows, sticky Sign out hairline, Devices header, canonical routes)
- orbyn-notes (#239 Light --red #c22020, 44px topbar, 28px nav rows, Less-Text empty states)

Idempotent; supports --dry-run.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANNER_PATH = os.path.join(ROOT, "artifacts", "planner-designs.html")
ACCOUNT_PATH = os.path.join(ROOT, "artifacts", "account-designs.html")
NOTES_PATH = os.path.join(ROOT, "artifacts", "notes-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000


class Bal(HTMLParser):
    V = {
        "area", "base", "br", "col", "embed", "hr", "img",
        "input", "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def extract_sections(src):
    out = []
    for m in re.finditer(r'<section\b[^>]*\bid="([^"]+)"[^>]*>', src):
        start = m.start()
        depth = 0
        for t in re.finditer(r'<(/?)section\b[^>]*>', src[start:]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                out.append((m.group(1), start, start + t.end(), src[start:start + t.end()]))
                break
        else:
            raise AssertionError(f"unclosed section {m.group(1)}")
    return out


def check_html_file(label, orig, out):
    assert len(out.encode("utf-8")) < MAX_BYTES, f"{label}: exceeded size guard: {len(out)}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    orig_secs = {sid: sec_html for sid, _, _, sec_html in extract_sections(orig)}
    secs = extract_sections(out)
    all_ids = [sid for sid, _, _, _ in secs]
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid, _, _, sec_html in secs:
        b = bal(sec_html)
        b_orig = bal(orig_secs[sid]) if sid in orig_secs else 0
        assert b == b_orig, (label, sid, "HTML balance changed", b_orig, b)
    return len(all_ids)


def rep_all_exact(src, old, new, expected_count, counts, key):
    """Replace exact occurrences idempotently; asserts either expected_count matches or already applied."""
    n = src.count(old)
    if n == 0:
        assert new in src, f"Missing both old and new for {key}: {old[:80]!r}"
        counts[key] = 0
        return src
    assert n == expected_count, f"{key}: expected {expected_count} occurrences, found {n}"
    counts[key] = n
    return src.replace(old, new)


def rep_in_section(src, sid, old, new, counts, key):
    """Replace exact substring inside a single <section id='sid'> idempotently."""
    secs = {s: (a, b, h) for s, a, b, h in extract_sections(src)}
    assert sid in secs, f"missing section #{sid}"
    a, b, sec_html = secs[sid]
    if old not in sec_html:
        assert new in sec_html, f"#{sid} ({key}): missing both old and new"
        counts[key] = counts.get(key, 0)
        return src
    assert sec_html.count(old) == 1, f"#{sid} ({key}): expected 1 match, got {sec_html.count(old)}"
    counts[key] = counts.get(key, 0) + 1
    return src[:a] + sec_html.replace(old, new) + src[b:]


# ---------------------------------------------------------------------------
# Shared Pass 581 Planner HTML blocks
# ---------------------------------------------------------------------------

PL_PRIVACY_OLD_PREFIX = (
    '<div class="bh"><b>Data protection</b><span></span></div>'
    '<div class="card" style="gap:4px;box-shadow:inset 0 0 0 1.5px var(--t1)">'
    '<div style="display:flex;align-items:center;gap:10px">'
    '<span style="width:14px;height:14px;border-radius:50%;border:1.5px solid var(--t1);display:inline-grid;place-items:center">'
    '<i style="width:7px;height:7px;border-radius:50%;background:var(--t1)"></i></span>'
    '<b style="font-weight:500">Standard protection</b>'
    '<span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Verified</span></span></div>'
    '<span class="t3" style="font-size:13px;padding-left:24px">'
    '<span class="t2" style="display:block;margin-bottom:2px">Confirmed by your devices. '
)

PL_PRIVACY_OLD_SUFFIX = (
    '</span>Your planner is encrypted on your devices. Right now only your trusted devices hold your keys, and Orbyn holds no copy of them. '
    'Standard’s recovery copy, account recovery and server push and email reminders are <span class="st planned"><i class="sd"></i>Planned</span>, '
    'and so is Advanced protection.</span></div>'
    '<div class="card" style="gap:4px;box-shadow:inset 0 0 0 1px var(--line2)">'
    '<div style="display:flex;align-items:center;gap:10px">'
    '<span style="width:14px;height:14px;border-radius:50%;border:1.5px solid var(--t1);display:inline-grid;place-items:center"></span>'
    '<b style="font-weight:500">Advanced protection</b></div>'
    '<span class="t3" style="font-size:13px;padding-left:24px">'
    'Advanced is <span class="st planned"><i class="sd"></i>Planned</span>. When it ships: switching from Standard deletes Orbyn’s copy of your keys at once; '
    'server backups made before the switch may keep a copy until the keys are rotated, which is Planned. '
    'An account that starts on Advanced never had one.</span></div>'
    '<div class="bh"><b>Your data</b><span></span></div>'
    '<div class="card" style="gap:0;padding:0 14px">'
    '<div class="kv" style="min-height:52px;padding:6px 0;border-bottom:1px solid var(--line)">'
    '<span style="display:flex;flex-direction:column;gap:1px">Export your data<small class="t3" style="font-size:12px">Planner as open files</small></span>'
    '<b>Export…</b></div>'
    '<div class="kv" style="height:44px;"><span>Delete account</span><b><span style="color:var(--red)">Delete account…</span></b></div></div>'
)


def make_pl_privacy_new(last_change_line):
    return (
        '<div class="bh"><b>Data protection</b><span>Read-only summary</span></div>'
        '<div class="card" style="gap:4px;box-shadow:inset 0 0 0 1px var(--line2)">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
        '<b style="font-weight:500">Standard protection</b>'
        '<span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Verified</span></span></div>'
        '<span class="t3" style="font-size:13px;padding-left:24px">'
        f'<span class="t2" style="display:block;margin-bottom:2px">Confirmed by your devices. {last_change_line}</span>'
        'Your planner is encrypted on your devices. Right now only your trusted devices hold your keys, and Orbyn holds no copy of them. '
        'Standard’s recovery copy, account recovery and server push and email reminders are <span class="st planned"><i class="sd"></i>Planned</span>, '
        'and so is Advanced protection.</span></div>'
        '<div class="card" style="gap:4px;box-shadow:inset 0 0 0 1px var(--line2)">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<svg class="ic sm" style="color:var(--t3)" aria-hidden="true"><use href="#i-lock"/></svg>'
        '<b style="font-weight:500">Advanced protection</b>'
        '<span style="margin-left:auto"><span class="st planned"><i class="sd"></i>Planned</span></span></div>'
        '<span class="t3" style="font-size:13px;padding-left:24px">'
        'When it ships: switching from Standard deletes Orbyn’s copy of your keys at once; '
        'server backups made before the switch may keep a copy until the keys are rotated, which is Planned. '
        'An account that starts on Advanced never had one.</span></div>'
        '<div style="display:flex;justify-content:flex-end">'
        '<a class="ghost" href="https://account.orbyn.dev/protection" target="_blank" rel="noopener noreferrer" style="color:var(--t1);text-decoration:none">'
        'Manage protection in Orbyn Account ↗</a></div>'
        '<div class="bh"><b>Your data</b><span></span></div>'
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="min-height:52px;padding:6px 0;border-bottom:1px solid var(--line)">'
        '<span style="display:flex;flex-direction:column;gap:1px">Export your data<small class="t3" style="font-size:12px">Planner as open files</small></span>'
        '<b>Export…</b></div>'
        '<div class="kv" style="min-height:52px;padding:6px 0">'
        '<span style="display:flex;flex-direction:column;gap:1px">Delete account<small class="t3" style="font-size:12px">Deletes your Orbyn account across every app</small></span>'
        '<b><a href="https://account.orbyn.dev/delete-account" target="_blank" rel="noopener noreferrer" style="color:var(--red);text-decoration:none">'
        'Delete account ↗</a></b></div></div>'
    )


PL_ACCOUNT_PAD_NEW = (
    '<div class="card" style="gap:0;padding:0 14px">'
    '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Name</span><b>Sam Arden</b></div>'
    '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Email</span><b>sam@example.com</b></div>'
    '<div class="kv" style="min-height:52px;padding:6px 0"><span>This device<small class="t3" style="display:block;font-size:11.5px;margin-top:2px">'
    'Synced now · local planner copy stays on this device.</small></span><b><span class="ghost sm">Sign out</span></b></div></div>'
    '<div class="bh"><b>Orbyn Account</b><span>account.orbyn.dev</span></div>'
    '<div class="card" style="gap:0;padding:0 14px">'
    '<div class="kv" style="min-height:52px;padding:6px 0;border-bottom:1px solid var(--line)">'
    '<span>Devices<small class="t3" style="display:block;font-size:11.5px;margin-top:2px">3 trusted devices across Orbyn</small></span>'
    '<b><a href="https://account.orbyn.dev/devices" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:none">Manage in Orbyn Account ↗</a></b></div>'
    '<div class="kv" style="min-height:52px;padding:6px 0">'
    '<span>Two-factor authentication<small class="t3" style="display:block;font-size:11.5px;margin-top:2px">Authenticator app, passkeys and recovery codes</small></span>'
    '<b><a href="https://account.orbyn.dev/protection/two-factor" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:none">Manage in Orbyn Account ↗</a></b></div></div>'
    '<p class="t3" style="font-size:12px;margin:0;line-height:1.5">Orbyn Account handles sign-in ('
    '<a href="https://account.orbyn.dev/sign-in" target="_blank" rel="noopener noreferrer" style="color:var(--t2);text-decoration:none">account.orbyn.dev/sign-in ↗</a>'
    ') and creating an account ('
    '<a href="https://account.orbyn.dev/sign-up" target="_blank" rel="noopener noreferrer" style="color:var(--t2);text-decoration:none">account.orbyn.dev/sign-up ↗</a>).</p>'
)


def make_pl_account_old(signout_dis=False):
    cls = "ghost sm dis" if signout_dis else "ghost sm"
    return (
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Email</span><b>sam@example.com</b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Passkeys <span class="st planned"><i class="sd"></i>Planned</span></span><b><span class="pln-note">Not available yet.</span></b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Password <span class="st planned"><i class="sd"></i>Planned</span></span><b>Change</b></div>'
        '<div class="kv" style="height:44px;"><span>Data protection</span><b>Standard · Change</b></div></div>'
        '<div class="bh"><b>Devices</b><span>3</span></div>'
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>MacBook Air · this device</span><b>Synced now</b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>iPhone</span><b>Synced 2 min ago</b></div>'
        '<div class="kv" style="height:44px;"><span>Firefox on the work PC</span><b>Synced yesterday · <span style="color:var(--red)">Remove</span></b></div></div>'
        '<div style="display:flex;justify-content:flex-end"><span class="ghost"><svg class="ic sm"><use href="#i-plus"/></svg>Add a device</span></div>'
        f'<div class="card" style="gap:0;padding:0 14px"><div class="kv" style="height:56px"><span>Sessions<small class="t3" style="display:block;font-size:11.5px;margin-top:2px">Ends every session, including this one.</small></span><b><span class="{cls}">Sign out everywhere</span></b></div></div>'
    )


def update_planner(src):
    out = src
    counts = {}

    # 1. Tokens & shell CSS in <style>
    out = rep_all_exact(
        out,
        "--red:#d42a2a;--red-bg:rgba(239,68,68,.07);",
        "--red:#c22020;--red-bg:rgba(239,68,68,.07);",
        1, counts, "planner.css.light_red",
    )
    out = rep_all_exact(
        out,
        "display:grid;grid-template-rows:40px minmax(0,1fr);",
        "display:grid;grid-template-rows:44px minmax(0,1fr);",
        1, counts, "planner.css.topbar_44px",
    )
    out = rep_all_exact(
        out,
        ".side .nav{height:29px}",
        ".side .nav{height:28px;border-radius:6px}",
        1, counts, "planner.css.nav_28px",
    )

    # 2. Empty states with "appear here" / "appears here" filler -> Less-Text <= 6 words
    out = rep_in_section(
        out, "connected-apps",
        '<span class="t3">No other apps yet. New Orbyn apps appear here when you sign in to them.</span>',
        '<span class="t3">No other apps</span>',
        counts, "planner.empty.connected_apps",
    )
    out = rep_in_section(
        out, "p-set-tags-empty",
        '<div class="card" style="gap:6px;padding:18px 14px;align-items:flex-start"><b style="font-weight:500">No tags yet.</b><span class="t3" style="font-size:12.5px">Add one above, or from a task. It appears here, where you can rename it, change its colour or delete it.</span></div>',
        '<div class="card" style="gap:6px;padding:18px 14px;align-items:flex-start"><b style="font-weight:500">No tags yet</b></div>',
        counts, "planner.empty.tags",
    )

    # 3. Privacy & Export frames contradicting Pass 581
    out = rep_all_exact(
        out,
        PL_PRIVACY_OLD_PREFIX + "Last change 3 Nov." + PL_PRIVACY_OLD_SUFFIX,
        make_pl_privacy_new("Last change 3 Nov."),
        5, counts, "planner.privacy.readonly_summary_5frames",
    )
    out = rep_all_exact(
        out,
        PL_PRIVACY_OLD_PREFIX + "Last change 3 Nov on this device." + PL_PRIVACY_OLD_SUFFIX,
        make_pl_privacy_new("Last change 3 Nov on this device."),
        1, counts, "planner.privacy.readonly_summary_this_device",
    )
    out = rep_in_section(
        out, "p-set-privacy-error",
        '<p>Privacy: a save that fails says what didn’t change, and keeps the edit visible. Not shown today: preferences are read and saved on this device only, so loading never happens and a save never fails. These states apply once preferences sync to the server (data-gated).</p>',
        '<p>Privacy: when reading your protection summary fails, Planner shows the error card and keeps the last confirmed setting, while protection management and account deletion hand off to account.orbyn.dev.</p>',
        counts, "planner.privacy.error_lede",
    )
    out = rep_in_section(
        out, "p-set-privacy-error",
        '<div class="banner err"><svg class="ic sm"><use href="#i-alert"/></svg>Couldn’t turn on Advanced protection. Nothing changed, so your account is as it was.<span class="end"><span class="ghost sm">Discard</span><span class="btn sm">Try again</span></span></div>'
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Data protection</span><b>Advanced <span class="pillx red">Not saved</span></b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Export your data</span><b>Export…</b></div>'
        '<div class="kv" style="height:44px;"><span>Delete account</span><b>Delete account…</b></div></div>',
        '<div class="bh"><b>Data protection</b><span>Read-only summary</span></div>'
        '<div class="card" style="gap:6px;box-shadow:inset 0 0 0 1px var(--red-bg)">'
        '<div style="display:flex;align-items:center;gap:8px"><svg class="ic sm" style="color:var(--red)" aria-hidden="true"><use href="#i-alert"/></svg><b style="font-weight:500">Couldn’t check protection</b></div>'
        '<span class="t2" style="font-size:13px">Orbyn didn’t answer. This device keeps the setting it last confirmed.</span>'
        '<div><span class="btn sm">Try again</span></div></div>'
        '<div style="display:flex;justify-content:flex-end"><a class="ghost" href="https://account.orbyn.dev/protection" target="_blank" rel="noopener noreferrer" style="color:var(--t1);text-decoration:none">Manage protection in Orbyn Account ↗</a></div>'
        '<div class="bh"><b>Your data</b><span></span></div>'
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="min-height:52px;padding:6px 0;border-bottom:1px solid var(--line)"><span style="display:flex;flex-direction:column;gap:1px">Export your data<small class="t3" style="font-size:12px">Planner as open files</small></span><b>Export…</b></div>'
        '<div class="kv" style="min-height:52px;padding:6px 0"><span style="display:flex;flex-direction:column;gap:1px">Delete account<small class="t3" style="font-size:12px">Deletes your Orbyn account across every app</small></span><b><a href="https://account.orbyn.dev/delete-account" target="_blank" rel="noopener noreferrer" style="color:var(--red);text-decoration:none">Delete account ↗</a></b></div></div>',
        counts, "planner.privacy.error_body",
    )

    # 4. Settings · Account loading/error & background sheets contradicting Pass 581
    out = rep_in_section(
        out, "p-set-account-loading",
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Passkeys</span><span class="skel" style="width:110px;height:12px"></span></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Password</span><span class="skel" style="width:110px;height:12px"></span></div>'
        '<div class="kv" style="height:44px;"><span>Data protection</span><span class="skel" style="width:110px;height:12px"></span></div>',
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>This device</span><span class="skel" style="width:110px;height:12px"></span></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Devices</span><span class="skel" style="width:110px;height:12px"></span></div>'
        '<div class="kv" style="height:44px;"><span>Two-factor authentication</span><span class="skel" style="width:110px;height:12px"></span></div>',
        counts, "planner.account.loading_rows",
    )
    out = rep_in_section(
        out, "p-set-account-error",
        '<div class="card" style="gap:0;padding:0 14px">'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Email</span><b>sam@example.com</b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Passkeys <span class="st planned"><i class="sd"></i>Planned</span></span><b><span class="pln-note">Not available yet.</span></b></div>'
        '<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Password <span class="st planned"><i class="sd"></i>Planned</span></span><b>Change</b></div>'
        '<div class="kv" style="height:44px;"><span>Data protection</span><b>Standard · Change</b></div></div>',
        PL_ACCOUNT_PAD_NEW,
        counts, "planner.account.error_handoff",
    )

    # Background Account sheet in the 10 reauth / signout-everywhere modal frames
    out = rep_all_exact(
        out,
        make_pl_account_old(signout_dis=False),
        PL_ACCOUNT_PAD_NEW,
        9, counts, "planner.account.modal_bg_9frames",
    )
    out = rep_all_exact(
        out,
        make_pl_account_old(signout_dis=True),
        PL_ACCOUNT_PAD_NEW,
        1, counts, "planner.account.modal_bg_blocked",
    )

    # Remaining 9 frames with inline "Data protection: Standard · Change" (8 password + 1 recovery-cancel-refused)
    out = rep_all_exact(
        out,
        '<div class="kv" style="height:44px;"><span>Data protection</span><b>Standard · Change</b></div>',
        '<div class="kv" style="height:44px;"><span>Protection</span><b><a href="https://account.orbyn.dev/protection" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:none">Manage in Orbyn Account ↗</a></b></div>',
        9, counts, "planner.account.protection_handoff_row",
    )

    # Stale "account site, orbyn.dev" & "Settings › Account" references in #p-reauth & #p-recovery-push
    out = rep_in_section(
        out, "p-reauth",
        "turning two-factor off (that happens on the account site, orbyn.dev)",
        "turning two-factor off (on account.orbyn.dev/protection/two-factor)",
        counts, "planner.reauth.account_url",
    )
    out = rep_in_section(
        out, "p-recovery-push",
        "Opening it goes to Settings › Account.",
        "Opening it goes to account.orbyn.dev/protection.",
        counts, "planner.recovery_push.account_url",
    )

    return out, counts


# ---------------------------------------------------------------------------
# Part 2: account-designs.html
# ---------------------------------------------------------------------------

def update_account(src):
    out = src
    counts = {}

    # 1. Tokens & shell CSS in <style> matching orbyn-account#2 and house rules
    out = rep_all_exact(
        out,
        "--red:#d42a2a;--red-bg:rgba(239,68,68,.07);",
        "--red:#c22020;--red-bg:rgba(239,68,68,.07);",
        1, counts, "account.css.light_red",
    )
    out = rep_all_exact(
        out,
        "display:grid;grid-template-rows:40px minmax(0,1fr);",
        "display:grid;grid-template-rows:44px minmax(0,1fr);",
        1, counts, "account.css.topbar_44px",
    )
    out = rep_all_exact(
        out,
        ".side .nav{height:29px}",
        ".side .nav{height:28px;border-radius:6px;white-space:nowrap}",
        1, counts, "account.css.nav_28px",
    )

    # 2. Sticky Sign out bottom hairline across all 62 sidebar frames
    out = rep_all_exact(
        out,
        '<div style="margin-top:auto"><div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>Sign out</div></div>',
        '<div style="margin-top:auto;border-top:1px solid var(--line);padding-top:6px"><div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>Sign out</div></div>',
        62, counts, "account.sidebar.signout_hairline",
    )

    # 3. Trimmed redundant Devices subtitle across 10 frames (matches orbyn-account#2 DevicesPage.tsx)
    out = rep_all_exact(
        out,
        '<div class="ph"><h3>Devices</h3><span class="sub">3 trusted devices</span>',
        '<div class="ph"><h3>Devices</h3>',
        10, counts, "account.devices.trimmed_subtitle",
    )

    # 4. Canonical account.orbyn.dev routes in browser address bar (.urlb)
    route_groups = {
        "devices": [
            "devices", "remove-device", "ar-reauth", "ar-reauth-checking",
            "ar-reauth-wrong-password", "ar-reauth-throttled", "ar-reauth-network",
            "ar-reauth-before-remove-device", "ar-reauth-before-signout-everywhere",
            "del-frozen-devices",
        ],
        "protection": [
            "protection", "advanced-flow", "del-frozen",
            "pv-standard-planned", "pv-standard-offer", "pv-standard-offer-untrusted",
            "pv-standard-offer-busy", "pv-standard-offer-done", "pv-standard-offer-failed",
            "pv-advanced-confirm", "pv-advanced-confirm-new", "pv-card-loading",
            "pv-card-error", "pv-verified", "pv-rollback", "pv-details",
            "pv-details-unlisted", "pv-confirm", "pv-confirm-unset",
            "pv-confirm-failed", "pv-confirm-conflict", "pv-notice",
        ],
        "protection/two-factor": [
            "ar-reauth-before-2fa-off", "ar-2fa-off", "ar-2fa-setup",
            "ar-2fa-setup-wrong-code", "ar-2fa-setup-expired", "ar-2fa-recovery-codes",
            "ar-2fa-on", "ar-2fa-turn-off",
        ],
        "delete-account": [
            "del-entry", "del-dialog", "del-dialog-ready", "del-dialog-recovery",
            "del-dialog-stale", "del-dialog-untrusted", "del-scheduled",
            "del-dialog-wrong", "del-dialog-recovery-wrong", "del-dialog-busy",
            "del-dialog-check-failed", "del-cancel-busy", "del-cancel-error",
        ],
    }
    for route, sids in route_groups.items():
        for sid in sids:
            out = rep_in_section(
                out, sid,
                '<span class="mono">account.orbyn.dev</span>',
                f'<span class="mono">account.orbyn.dev/{route}</span>',
                counts, f"account.route.{route}",
            )

    # 5. Stale pre-portal copy & DeleteUnusedPage / Planner handoff copy
    out = rep_in_section(
        out, "so-landing",
        "To delete it, sign in and use Settings › Account › Delete account, or email hello@orbyn.dev.",
        "To delete it, sign in and use Delete account at account.orbyn.dev, or email hello@orbyn.dev.",
        counts, "account.so_landing.canonical_route",
    )
    out = rep_in_section(
        out, "del-entry",
        "<p>account.orbyn.dev › Overview and every app’s Settings › Account end with a Delete account… row in red text. It opens the same dialog everywhere, because deletion covers every Orbyn app.</p>",
        "<p>account.orbyn.dev/delete-account and every app’s Settings › Privacy end with a Delete account row in red text (apps hand off to account.orbyn.dev/delete-account).</p>",
        counts, "account.del_entry.canonical_route",
    )
    out = rep_in_section(
        out, "del-entry-planner",
        "<p>In Orbyn Planner the row sits in Settings › Privacy, under Export your data, because that is where Planner keeps its data controls; export comes first. It opens the same dialog. The Planner windows shown in Account use Planner’s resizable sidebar (see Planner Designs, p-sidebar-dragging); the Account site itself has no sidebar rail.</p>",
        "<p>In Orbyn Planner the row sits in Settings › Privacy, under Export your data, and hands off to account.orbyn.dev/delete-account (with Data protection linking to account.orbyn.dev/protection). The Planner windows shown use Planner’s 224 px resizable sidebar; the Account portal uses its pinned 224 px rail.</p>",
        counts, "account.del_entry_planner.handoff_and_rail",
    )
    out = rep_in_section(
        out, "del-entry-planner",
        '<div class="srow"><div class="lab2"><b>Data protection</b><small>Standard · confirmed on this device</small></div><span class="ghost sm">Manage</span></div>\n'
        '<div class="srow"><div class="lab2"><b>Web access</b><small>Sign-ins on the web</small></div><span class="ghost sm">Manage</span></div>\n'
        '<div class="srow"><div class="lab2"><b>Export your data</b><small>Everything in Planner as JSON and calendar files</small></div><span class="ghost sm">Export</span></div>\n'
        '<div class="srow"><div class="lab2"><b>Delete account</b><small>Deletes your Orbyn account and its data in every Orbyn app, after 7 days.</small></div><span class="ghost sm" style="color:var(--red)">Delete account…</span></div>',
        '<div class="srow"><div class="lab2"><b>Data protection</b><small>Standard · confirmed on this device</small></div><span class="ghost sm">Manage in Orbyn Account ↗</span></div>\n'
        '<div class="srow"><div class="lab2"><b>Export your data</b><small>Everything in Planner as JSON and calendar files</small></div><span class="ghost sm">Export</span></div>\n'
        '<div class="srow"><div class="lab2"><b>Delete account</b><small>Deletes your Orbyn account across every app</small></div><span class="ghost sm" style="color:var(--red)">Delete account ↗</span></div>',
        counts, "account.del_entry_planner.rows",
    )
    for sid, old, new in [
        ("ar-reauth-before-2fa-off", "account site (orbyn.dev)", "account.orbyn.dev/protection/two-factor"),
        ("ar-2fa-off", "account site (orbyn.dev)", "account.orbyn.dev/protection/two-factor"),
        ("ar-2fa-recovery-codes", "here on orbyn.dev", "here on account.orbyn.dev/protection/two-factor"),
    ]:
        out = rep_in_section(out, sid, old, new, counts, "account.2fa.canonical_host")

    # 6. Less-Text Policy in #account-states Connected apps empty card
    out = rep_in_section(
        out, "account-states",
        '<span class="t3">When an app or agent asks to use your account, it shows here with what it can see.</span>',
        '',
        counts, "account.states.connected_empty",
    )

    return out, counts


# ---------------------------------------------------------------------------
# Part 3: notes-designs.html
# ---------------------------------------------------------------------------

def update_notes(src):
    out = src
    counts = {}

    # 1. Tokens & shell CSS in <style> matching orbyn-notes#239 and house rules
    out = rep_all_exact(
        out,
        "--red:#d42a2a;--red-bg:rgba(239,68,68,.07);",
        "--red:#c22020;--red-bg:rgba(239,68,68,.07);",
        1, counts, "notes.css.light_red",
    )
    out = rep_all_exact(
        out,
        "display:grid;grid-template-rows:40px minmax(0,1fr);",
        "display:grid;grid-template-rows:44px minmax(0,1fr);",
        1, counts, "notes.css.topbar_44px",
    )
    out = rep_all_exact(
        out,
        ".side .nav{height:29px}",
        ".side .nav{height:28px;border-radius:6px}",
        1, counts, "notes.css.nav_28px",
    )

    # 2. Less-Text Policy empty states matching orbyn-notes#239
    # 2a. Empty library (4 frames: #empty-library, #logo-blank-state, #sidebar-zero-tags, #sidebar-unused-tag)
    out = rep_in_section(
        out, "empty-library",
        "<p>The first screen after setup with no notes. One primary action and one way to bring notes in.</p>",
        "<p>The first screen after setup with no notes. One primary action.</p>",
        counts, "notes.empty.library_lede",
    )
    out = rep_all_exact(
        out,
        '<h4>No notes yet</h4><p>Write a note, or bring in what you already have. Notes are encrypted on this device.</p>\n'
        '<div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>New note</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-download"/></svg>Import notes</span></div>',
        '<h4>No notes yet</h4>\n'
        '<div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>New note</span></div>',
        2, counts, "notes.empty.no_notes_2frames",
    )
    out = rep_all_exact(
        out,
        '<h4>No notes yet</h4><p>Write a note, or bring in what you already have. Notes are encrypted on this device.</p>\n'
        '<div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"></use></svg>New note</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-download"></use></svg>Import notes</span></div>',
        '<h4>No notes yet</h4>\n'
        '<div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"></use></svg>New note</span></div>',
        2, counts, "notes.empty.no_notes_sidebar_2frames",
    )

    # 2b. Clips empty states (#clip-empty-read-later, #clip-empty-archived)
    out = rep_all_exact(
        out,
        '<h4>Nothing in Read later</h4><p class="t3">Mark a clip Read later to keep it here.</p>',
        '<h4>Nothing in Read later</h4>',
        2, counts, "notes.empty.clips_read_later",
    )
    out = rep_all_exact(
        out,
        '<h4>No archived clips</h4><p class="t3">Clips you archive appear here.</p>',
        '<h4>No archived clips</h4>',
        2, counts, "notes.empty.clips_archived",
    )

    # 2c. Search empty (#search-empty)
    out = rep_in_section(
        out, "search-empty",
        '<h4>No results for “lisbon hostel prices”</h4><p>Nothing in your notes, clips or cards. Try fewer words.</p>',
        '<h4>No results for “lisbon hostel prices”</h4>',
        counts, "notes.empty.search",
    )

    # 2d. Trash empty (#library-trash-more)
    out = rep_in_section(
        out, "library-trash-more",
        '<h4>Trash is empty</h4><p>Notes you delete wait here for 30 days, then they are deleted for good.</p>',
        '<h4>Trash is empty</h4>',
        counts, "notes.empty.trash",
    )

    # 2e. Study empty states (#st-home-empty, #st-deck-empty, #st-review-done)
    out = rep_in_section(
        out, "st-home-empty",
        '<h4>Make a card from a note</h4><p style="max-width:460px">Select words in any note and choose Make a card. Cards come back just before you would forget them, so there is nothing to catch up on.</p><div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-note"/></svg>Open a note</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-download"/></svg>Import from Anki or CSV</span></div>',
        '<h4>No cards yet</h4><div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>New deck</span></div>',
        counts, "notes.empty.study_home",
    )
    out = rep_in_section(
        out, "st-deck-empty",
        '<h4>No cards in this deck yet</h4><p style="max-width:440px">Select words in the note and choose Make a card, or add one by hand.</p><div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-note"/></svg>Open the note</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add card</span></div>',
        '<h4>No cards in this deck</h4><div style="display:flex;gap:6px"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add card</span></div>',
        counts, "notes.empty.study_deck",
    )
    out = rep_in_section(
        out, "st-review-done",
        '<p class="t3" style="margin:0">That is everything due. Nothing is waiting for you.</p>',
        '',
        counts, "notes.empty.study_review_done_p",
    )
    out = rep_in_section(
        out, "st-review-done",
        '<span class="cap">Study more shows cards that are not due yet. It never changes your schedule beyond normal grading.</span>',
        '',
        counts, "notes.empty.study_review_done_cap",
    )

    # 2f. Journal phone habits empty state (#journal-phone-more)
    out = rep_in_section(
        out, "journal-phone-more",
        '<span class="t3">No habits yet. Add one and it shows here and on the month.</span>',
        '<span class="t3">No habits yet</span>',
        counts, "notes.empty.journal_habits",
    )

    return out, counts


def run_target(label, path, fn):
    src = open(path, encoding="utf-8").read()
    out, counts = fn(src)
    total_sections = check_html_file(label, src, out)
    changed_count = sum(counts.values())
    if not DRY and out != src:
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
    mode = "DRY RUN" if DRY else "APPLIED"
    print(f"[{mode}] {label}: {total_sections} sections checked, 0 duplicates, balanced HTML, {changed_count} replacements")
    for k, v in counts.items():
        print(f"  - {k}: {v}")
    return out


def main():
    run_target("planner-designs.html", PLANNER_PATH, update_planner)
    run_target("account-designs.html", ACCOUNT_PATH, update_account)
    run_target("notes-designs.html", NOTES_PATH, update_notes)


if __name__ == "__main__":
    main()
