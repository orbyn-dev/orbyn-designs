#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 481: promote kc10-notify-digest to Beta in artifacts/crew-designs.html,
citing app #2919 (merge 4c0208cd4, web/e2e/real/crew-notify.spec.ts) real-browser
and HTTP E2E coverage for M30/KC10 daily digest notification.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 481 (app #2919, merge 4c0208cd4, real-browser E2E for M30/KC10 daily digest notification)."

OLD_H2 = "<h2>Device notification: the daily digest (Planned)</h2>"
NEW_H2 = "<h2>Device notification: the daily digest</h2>"

OLD_PLANNED_PILL = (
    '<span class="cwpv" title="Planned: not built in the beta" '
    'style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
)

OLD_P = (
    '<p>Planned, not built: the digest card. The hook raises cards for needs-you items only; no web or service code '
    'raises a digest notification (git grep of web/ and desktop/ at origin/main 844c6c079 finds the Settings › Crew '
    '“Digest notification” row, web/src/features/crew/settings/crew.tsx, which is static, and nothing else), and '
    'nothing in it is Beta. Pass 175 re-read at origin/main 844c6c079: the web now calls POST /api/crew/needs-you/notify '
    '(web/src/features/crew/notify/useCrewNotifications.ts, mounted once in web/src/app/shell/Shell.tsx; merged web PR '
    '20b775547), so the older sentence of this frame, that nothing under web/ or desktop/ calls the route, no longer '
    'holds. The service side is crates/orbynd/src/routes/crew.rs with crew_notify_tests.rs (KC10, migration 83). The web '
    'raises one system card per claimed item, only while Thread notifications in Settings › General is on, the window '
    'is in the background and the permission already reads granted; it never asks for the permission and raises no '
    'in-app toast. The existing daily digest (digest-daily; Settings › Crew › Daily digest, 17:00 by default) gets its '
    'notification: the title is “Crew digest”, the line says what the day held in the person’s words, “3 things waited, '
    '2 are still open”. “Waited” is meant to count the items that needed the person during the day (one each, however '
    'often they changed) and “still open” the ones still waiting when the digest is made; the digest page itself lists '
    'merged, waiting for review and reverted (digest-daily), so what the service counts for this line is an open '
    'question for Engineering 3. One digest notification a day, at the digest time, and none on a day when nothing '
    'happened (the Settings row says so today); it is a day’s summary, not an item, so the one-per-item rule does not '
    'apply to it, and it does not list or re-raise the items’ own cards. Its click opens the digest page. The row '
    '“Digest notification” exists in Settings › Crew today (static, On); no code raises the notification. Sample data: '
    'tasks, engines, times and counts are examples. The card is drawn here in our neutral style to show the words; '
    'macOS and Windows draw their own, with the app’s name and icon, and the click is all the card offers (no buttons '
    'of its own). Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC10 (docs/crew.md “Kiro Crew '
    'features”) and parity row M30 (docs/parity.md). App read: web/src/features/crew/notify/useCrewNotifications.ts, '
    'text.ts, text.test.ts and notify.test.tsx, web/mock/needsyou.ts (the notify scenarios), '
    'web/src/app/shell/Shell.tsx, web/src/product/state/ui/defaults.ts (crewNotifications, on by default), '
    'crates/orbyn-core/src/crew/needs_you.rs (the ten kinds, their fixed reasons and the told claim) and '
    'crates/orbyn-core/src/store/crew_needs_you_notified.sql. The pattern it follows is '
    'web/src/features/panels/terminal/attention/useAttention.ts and web/src/app/shell/notifications.tsx. The desktop '
    'shell (desktop/) has no notification code: the card comes from the web Notification API in the window. Pass 175 '
    'note. Pass 190 note. Re-read at origin/main 8eff3a58b: still Planned. web/src/features/crew/notify has no digest '
    'card (git grep of digest under it finds only the Settings test that the row sits above the Daily digest row), '
    'and useCrewNotifications.ts raises cards for needs-you items only.</p>'
)

NEW_P = (
    "<p>Beta: built in the web and the service, and tested in a real browser and over real HTTP "
    "(app #2919, merge 4c0208cd4, web/e2e/real/crew-notify.spec.ts; jsdom hook suite in "
    "web/src/features/crew/notify/useCrewDigestNotification.test.tsx). "
    "The web hook web/src/features/crew/notify/useCrewDigestNotification.ts is mounted once by "
    "web/src/app/shell/Shell.tsx and polls POST /api/crew/autopilot/digest/claim (5 s after mount, "
    "then every 5 min) while Crew notifications and Crew Preview are on. When the service claims today’s "
    "digest, and Thread notifications in Settings › General is on, the window is in the background "
    "(document.hidden or !document.hasFocus()), and Notification.permission is granted, it raises "
    "new Notification(\"Crew digest\", { body: \"N thing(s) waited, M is/are still open\", tag: \"crew-digest\" }); "
    "Crew never asks for notification permission and raises no in-app toast. "
    "Real-service Playwright E2E (web/e2e/real/crew-notify.spec.ts against orbynd): "
    "'useCrewDigestNotification claims the digest in a real browser and clicking the card opens Crew home' "
    "verifies that a browser boot with an announced merge and a saved digest schedule claims "
    "POST /api/crew/autopilot/digest/claim with 200 ({ claimed: true, digest: { quiet: false, merged_count: 1, "
    "waited: 1, still_open: 1 } }), raises the \"Crew digest\" notification with body "
    "\"1 thing waited, 1 is still open\" and tag \"crew-digest\", and clicking the card focuses the window, "
    "opens Crew home (#/crew/approvals, Approvals tab), and closes the notification. "
    "HTTP route tests in web/e2e/real/crew-notify.spec.ts verify waited and still-open counts and the "
    "once-per-local-day claim gate: 'the digest read counts the announced item as waited and still open' "
    "(GET /api/crew/autopilot/digest reports quiet: false, waited: 1, still_open: 1, merged_count: 1), "
    "'the digest claim waits for a saved send time, then goes to the first ask of the local day only' "
    "(POST /api/crew/autopilot/digest/claim returns claimed: false and null digest before "
    "POST /api/crew/autopilot/digest/schedule/set, then claims once for the day and refuses repeats), and "
    "'Looks good takes the item off the list while the thing that waited stays counted'. "
    "Caveats and scope limits: the waiting merge item in crew-notify.spec.ts is seeded via the debug-only "
    "seam POST /api/crew/dev/seed-merges (ORBYN_DEV_SEED_MERGES=1) on Linux rather than produced by a macOS "
    "Crew worker; the OS notification card itself in the packaged desktop app is not run (observed via "
    "window.Notification in headless Chromium with document.hidden = true); clicking the built card opens "
    "Crew home (#/crew/approvals) because the digest page (digest-daily) has no live screen yet, and the "
    "drawn \"Sat 7 Nov\" line and sample counts (\"3 things waited, 2 are still open\") in the stage are "
    "design-only (Notification receives only title, body, and tag \"crew-digest\"); Settings › Crew still draws "
    "no \"Digest notification\" switch. Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row "
    "KC10 (docs/crew.md “Kiro Crew features”) and parity row M30 (docs/parity.md). "
    f"Not asserted: pixels, colours, motion. {PIN}</p>"
)


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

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
    s = fn(o)
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_digest(s):
    s = rep(s, OLD_H2, NEW_H2)
    s = rep(s, OLD_P, NEW_P)
    s = rep(s, OLD_PLANNED_PILL, "")
    return s


def main():
    t = open(CD, encoding="utf-8", newline="").read()
    if PIN in t:
        print("Pass 481: already applied")
        sys.exit(0)

    t = edit_doc(t, "kc10-notify-digest", update_digest)

    assert t.count(PIN) == 1, t.count(PIN)
    updated_sec = sec(t, "kc10-notify-digest")
    assert "(Planned)" not in updated_sec, "Planned label left in kc10-notify-digest"
    assert ">Planned<" not in updated_sec, "Planned pill left in kc10-notify-digest"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print("Pass 481 applied", size_bytes)


if __name__ == "__main__":
    main()
