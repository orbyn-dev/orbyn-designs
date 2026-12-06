#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 546: promote conn-defs and conn-compare in artifacts/engineer-designs.html
from Planned to Beta for shipped app PR #2982 (merge b07a9b260, Pass 508).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 546 (app #2982, merge b07a9b260)."

OLD_CHIP = '<span class="sbb-label">Planned</span>'
NEW_CHIP = '<span class="sbb-label">Beta</span>'

REPLACEMENTS = {
    "conn-defs": (
        "<p>Design only: no app test can read this frame. Four different failures, "
        "four different messages. Offline means this device has no network; every "
        "other failure names what can’t be reached and offers its own recovery. "
        "Planned: not built (nothing in web/src draws it). Pass 409 (app "
        "origin/main c4feaa1be). Pass 418 (app origin/main 4d3704e93). Designer "
        "spec: Settings › Connections lists local connection definitions "
        "read-only with status pills (Connected, Disconnected, Unavailable) and "
        "a capability Compare view (conn-compare) without storing remote "
        "credentials. Pass 508.</p>",
        "<p>Beta (app #2982, merge b07a9b260, Pass 508): Settings › Connections "
        "(#/settings/connections, "
        "web/src/features/settings/connections/ConnectionsSection.tsx, "
        "SettingsPage.tsx, settingsSearch.ts) lists read-only local connection "
        "definitions (Device network, Orbyn service, engine hosts via "
        "hostConnectionStatus, installed providers via providerConnectionStatus, "
        "and account sync via accountSyncStatus) with status pills (Connected, "
        "Disconnected, Unavailable) and zero stored remote credentials, "
        "alongside dev-only preview #/preview/connections/conn-defs "
        "(ConnectionsPreview.tsx, assert-no-previews.mjs). Four different "
        "failures, four different messages: offline means this device has no "
        "network; every other failure names what can’t be reached and offers its "
        "own recovery. Verified in "
        "web/src/features/settings/connections/ConnectionsSection.test.tsx "
        "(Settings › Connections routing and search, ConnectionsSection live "
        "status mapping, Connections dev-only preview frames (conn-defs, "
        "conn-compare), structural a11y with single h1). Pass 409 (app "
        "origin/main c4feaa1be). Pass 418 (app origin/main 4d3704e93). "
        f"{PIN}</p>",
    ),
    "conn-compare": (
        "<p>Design only: no app test can read this frame. Offline and a sleeping "
        "paired machine are neutral because nothing is broken. A stopped service "
        "or an unreachable service is red, with a recovery action. Restart "
        "service and Show log are in the desktop app’s menu. Planned: not built "
        "(nothing in web/src draws it). Pass 409 (app origin/main c4feaa1be). "
        "Pass 418 (app origin/main 4d3704e93).</p>",
        "<p>Beta (app #2982, merge b07a9b260, Pass 508): the Compare tab inside "
        "Settings › Connections (ConnectionsSection.tsx, Segmented Definitions / "
        "Compare) renders the four connection definitions side by side (Offline "
        "and Paired machine neutral with no action needed; Orbyn service "
        "unreachable and One service unreachable danger with Check again / Retry "
        "recovery actions) and capability matrix without storing remote "
        "credentials (keeping Restart service and Show log in the desktop app "
        "menu), plus dev-only preview #/preview/connections/conn-compare "
        "(ConnectionsPreview.tsx). Verified in "
        "web/src/features/settings/connections/ConnectionsSection.test.tsx "
        "(ConnectionsSection Compare view (conn-compare): “switches to Compare "
        "and renders the four connection definitions and capability matrix "
        "cleanly”). Pass 409 (app origin/main c4feaa1be). Pass 418 (app "
        f"origin/main 4d3704e93). {PIN}</p>",
    ),
}

TARGET_IDS = list(REPLACEMENTS.keys())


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
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, old_p, new_p):
    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    assert "<" not in inner and ">" not in inner, (i, "raw angle bracket in prose")

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert OLD_CHIP in h2_before, (i, "missing Planned chip")
    assert "sbb-note" not in o, (i, "unexpected sbb-note")
    stage_before = o.split('<div class="stage">', 1)[1]

    s = rep(o, h2_before, rep(h2_before, OLD_CHIP, NEW_CHIP))
    s = rep(s, old_p, new_p)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before.replace(OLD_CHIP, NEW_CHIP), (i, "unexpected h2 change")
    assert NEW_CHIP in h2_after and OLD_CHIP not in h2_after, (i, "chip promotion failed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert PIN in s, (i, "missing PIN")
    assert "Design only:" not in s, (i, "stale Design only")
    assert "Planned: not built" not in s, (i, "stale Planned prose")
    assert "Designer spec:" not in s, (i, "stale Designer spec")
    assert "Pass 508." not in s, (i, "stale Pass 508.")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 546: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        old_p, new_p = REPLACEMENTS[sec_id]
        t1 = edit_doc(t1, sec_id, old_p, new_p)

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
    print(f"Pass 546 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
