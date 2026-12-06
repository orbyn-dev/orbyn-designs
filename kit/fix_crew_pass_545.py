#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 545: reconcile kc10-notify-what-notifies, kc10-notify-digest, and the
6 kc10-notify-settings* sections in artifacts/crew-designs.html with shipped
orbyn-engineering#2980 (merge 914b230e6). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2980 = "Pass 545 (app #2980, merge 914b230e6)"

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]

SETTINGS_NOTE = (
    "Built &amp; tested (app #2980, merge 914b230e6): DeviceNotifications.tsx "
    '(ul.dn-triggers, aria-label="Notification triggers") now renders the 5 per-trigger switches '
    "(Questions, Approvals, Blocked merges, Failing watch, Daily digest, defaulting On, persisted via "
    'crewNotificationTriggers, disabled with data-disabled="true" when master Device notifications is '
    "Off while keeping saved per-trigger prefs; verified in DeviceNotifications.test.tsx and "
    "savedPrefs.test.ts), superseding the older \u201cthe pill on the Digest notification row "
    f"stays\u201d caveat. {PIN_2980}."
)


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


def tag_seq(x):
    return re.findall(r"</?[a-zA-Z0-9]+\b[^>]*>", x)


def rep(s, a, b, count=1):
    assert s.count(a) == count, ("mismatch", a[:90], s.count(a), count)
    return s.replace(a, b)


def sec(t, i):
    marker = '<section id="%s">' % i
    assert t.count(marker) == 1, (i, t.count(marker))
    start = t.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", t[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return t[start : start + m.end()]
    raise AssertionError((i, "unclosed section"))


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    tags_before = tag_seq(o)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    assert tag_seq(s) == tags_before, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        text_only = re.sub(r"<[^>]+>", "", p_match.group(1))
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
    return rep(t, o, s)


def edit_kc10_notify_what_notifies(s):
    return rep(
        s,
        "Designer spec: Settings \u203a Crew notifications lists each trigger "
        "(questions, approvals, blocked merges, failing watch, daily digest) "
        "with a per-trigger switch and an OS-permission state line. Pass 510.</p>",
        "Built &amp; tested (app #2980, merge 914b230e6): DeviceNotifications.tsx "
        '(ul.dn-triggers, aria-label="Notification triggers") renders 5 per-trigger switches '
        "(Questions, Approvals, Blocked merges, Failing watch, Daily digest) defaulting On, "
        "persisted via crewNotificationTriggers (savedPrefs.test.ts), disabled when master "
        "Device notifications is Off while preserving saved preferences "
        "(DeviceNotifications.test.tsx); triggers.ts / useCrewNotifications.ts / "
        "useCrewDigestNotification.ts map every NeedsYouKind to its trigger switch "
        "(or master-only fallback), skip POST /api/crew/needs-you/notify and "
        "POST /api/crew/autopilot/digest/claim when a trigger is off, filter disabled triggers "
        "out of mixed bursts, and verify the one-card-per-wait timeline (notify.test.tsx "
        "\u201cfollows the kc10-notify-what-notifies timeline: one card per wait, silent on "
        "same-wait updates, new card on a later wait\u201d; useCrewDigestNotification.test.tsx). "
        f"{PIN_2980}.</p>",
    )


def edit_kc10_notify_digest(s):
    return rep(
        s,
        'Settings \u203a Crew still draws no "Digest notification" switch.',
        "Settings \u203a Crew \u203a Device notifications now includes the "
        "\u201cDaily digest\u201d per-trigger switch (DeviceNotifications.tsx, "
        "DeviceNotifications.test.tsx) and useCrewDigestNotification.ts skips "
        "POST /api/crew/autopilot/digest/claim while dailyDigest is off "
        f"(useCrewDigestNotification.test.tsx). {PIN_2980}.",
    )


def edit_kc10_notify_settings(s):
    return rep(
        s,
        "says notifications are allowed when the computer grants them and General is on\u201d.</p>",
        "says notifications are allowed when the computer grants them and General is on\u201d. "
        f"{SETTINGS_NOTE}</p>",
    )


def edit_kc10_notify_settings_off(s):
    return rep(
        s,
        "says nothing is raised and what still shows when the switch is off\u201d.</p>",
        "says nothing is raised and what still shows when the switch is off\u201d. "
        f"{SETTINGS_NOTE}</p>",
    )


def edit_kc10_notify_settings_denied(s):
    return rep(
        s,
        "asserts both. The picture stays as drawn.</p>",
        f"asserts both. The picture stays as drawn. {SETTINGS_NOTE}</p>",
    )


def edit_kc10_notify_settings_system_off(s):
    return rep(
        s,
        "points at General when Thread notifications is off, and leaves its own switch on\u201d.</p>",
        "points at General when Thread notifications is off, and leaves its own switch on\u201d. "
        f"{SETTINGS_NOTE}</p>",
    )


def edit_kc10_notify_settings_not_asked(s):
    return rep(
        s,
        "says where to allow notifications while the permission is not asked yet, with no button and no prompt\u201d.</p>",
        "says where to allow notifications while the permission is not asked yet, with no button and no prompt\u201d. "
        f"{SETTINGS_NOTE}</p>",
    )


def edit_kc10_notify_settings_denied_narrow(s):
    return rep(
        s,
        "so this frame stays Planned until it is measured. "
        "Pass 259 (app origin/main f1cf0e1f1). Pass 368 (app origin/main 3f649bebe).</p>",
        "so this frame stays Planned until it is measured. "
        "Pass 259 (app origin/main f1cf0e1f1). Pass 368 (app origin/main 3f649bebe). "
        "Built &amp; tested (app #2980, merge 914b230e6): DeviceNotifications.tsx "
        '(ul.dn-triggers, aria-label="Notification triggers") now renders the 5 per-trigger switches '
        "(Questions, Approvals, Blocked merges, Failing watch, Daily digest, defaulting On, persisted via "
        'crewNotificationTriggers, disabled with data-disabled="true" when master Device notifications is '
        "Off while keeping saved per-trigger prefs; verified in DeviceNotifications.test.tsx and "
        "savedPrefs.test.ts) and autopilot.css stacks .dn-trigger single-column at max-width: 640px, "
        "superseding the older \u201cthe pill on the Digest notification row stays\u201d / missing row "
        "caveat; the 640 px layout remains unmeasured in a live browser, so this narrow frame stays "
        f"Planned until measured. {PIN_2980}.</p>",
    )


EDITS = [
    ("kc10-notify-what-notifies", edit_kc10_notify_what_notifies),
    ("kc10-notify-digest", edit_kc10_notify_digest),
    ("kc10-notify-settings", edit_kc10_notify_settings),
    ("kc10-notify-settings-off", edit_kc10_notify_settings_off),
    ("kc10-notify-settings-denied", edit_kc10_notify_settings_denied),
    ("kc10-notify-settings-system-off", edit_kc10_notify_settings_system_off),
    ("kc10-notify-settings-not-asked", edit_kc10_notify_settings_not_asked),
    ("kc10-notify-settings-denied-narrow", edit_kc10_notify_settings_denied_narrow),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2980) == len(EDITS):
        print("Pass 545: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2980) == len(EDITS), t.count(PIN_2980)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 545 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
