#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 528: align Account, Sync, Device, and Connected-App frames in
artifacts/engineer-designs.html with orbyn-engine local staging (docs/account.md).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Local staging contract (Pass 528, docs/account.md):"

SBB_NOTE = '<span class="sbb-note">Target design: the account is off in this beta build.</span>'

NOTES = {
    "acct-settings-signed-out": (
        f"{PIN} CoreConfig account gate supports Off (default beta), "
        "LocalOnly (loopback http://127.0.0.1:8080 via ORBYN_ENGINE_URL \u2014 "
        "parsed 127.0.0.0/8 or ::1 IP literal only, never localhost, no HTTP redirects), "
        "and On (post-cutover); the Engine address is non-secret, shown in status, "
        "and never synced."
    ),
    "acct-signup-invite": (
        f"{PIN} 16-character invite code uses the Engine 32-symbol alphabet "
        "keeping 0 and 1 (mapping typed O to 0 and I/L to 1), minted locally via "
        "./scripts/local.sh invite-code &lt;label&gt;."
    ),
    "acct-signup-email-code": (
        f"{PIN} 8-character email verification code uses the 30-symbol alphabet "
        "excluding 0, O, 1, I, L, and U, read locally via "
        "./scripts/local.sh latest-code &lt;email&gt; under ORBYN_MAIL=log-codes."
    ),
    "acct-signin": (
        f"{PIN} OPAQUE password sign-in plus optional 2FA (6-digit TOTP or "
        "XXXXX-XXXXX base32 recovery code ignoring case, hyphen, and spaces; "
        "5 wrong codes close sign-in; password change and recovery stay Planned)."
    ),
    "acct-device-waiting": (
        f"{PIN} two-way trusted device approval shows 6 digits on the trusted "
        "device for entry on the new device (3 tries, single use, 10-minute expiry)."
    ),
    "acct-connect-workspace": (
        f"{PIN} encrypted settings sync runs through account::engine "
        "(orbyn-device-client engine-v0.2.4) with Sync now, Pause, and Resume; "
        "never escalates permissions across devices and never syncs secrets, "
        "tokens, or ORBYN_ENGINE_URL."
    ),
    "devices-this-device-detail": (
        f"{PIN} device rename is not in orbyn-device-client (engine-v0.2.4) "
        "and stays Planned alongside trust-age enforcement."
    ),
    "connect-planner": (
        f"{PIN} cross-app auth, device trust, and connected-app flows "
        "(Orbyn Engineering, Orbyn Compute, Orbyn Planner) verify against local "
        "staging http://127.0.0.1:8080 before server and Cloudflare cutover "
        "(api-staging.orbyn.dev / account-staging.orbyn.dev), keeping controls "
        "disabled while the account gate is Off."
    ),
}

TARGET_IDS = list(NOTES.keys())


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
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


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


def edit_doc(t, i, note):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert (
        '<span class="sbb-label">Planned</span>' in h2_before
        or '<i class="sd"></i>Planned</span>' in h2_before
    ), (i, "missing Planned chip")
    stage_before = o.split('<div class="stage">', 1)[1]
    has_sbb_note = SBB_NOTE in o

    s = rep(o, '</p><div class="stage">', f' {note}</p><div class="stage">')

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    if has_sbb_note:
        assert s.count(SBB_NOTE) == o.count(SBB_NOTE), (i, "sbb-note changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 528: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, NOTES[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 528 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
