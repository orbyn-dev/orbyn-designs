#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 514: replace the stale Designer-worded open clause across the 7
P28/P29 Planned sections in artifacts/engineer-designs-2.html and lock down
concrete Designer specs (shortcut, tray icon/tooltip, popover groups/rows/
click action/usage). Keeps Planned chips and Not for the beta status intact.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 514."

LEAD_PREFIX = (
    "Not for the beta (Lead ruling): after the beta it waits on an app PR "
    "(P28 and P29 have no UI yet; both are native desktop-shell work: a tray "
    "icon and a global shortcut; desktop/src-tauri/src/activity.rs already "
    "feeds the tray count). "
)

STALE_CLAUSE = (
    "Designer-worded where marked: the per-row fields, the click action "
    "and the default shortcut are not specified yet. "
)

SECTIONS = [
    (
        "menubar-icon-count",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "The tray icon is the one-colour mark (logo-mono-tray). On macOS the tray title is the number of running threads, beside the icon, and only while more than none are running (the app sets it with set_title); at zero there is no number. Windows has no badge, so it keeps the mark alone and puts a summary in the tooltip: how many threads are running, how many need the person and how many finished unseen. The tooltip sentence is designer-worded. Linux is not a target. Pass 440.",
        LEAD_PREFIX
        + "The tray icon is the one-colour mark (logo-mono-tray). On macOS the tray title is the number of running threads beside the icon, set via set_title only when running threads > 0 (at 0 there is no number). Windows has no badge, keeping the mark alone with a tooltip reading \"N running · N needs you · N finished unseen\" (omitting zero segments, or \"Orbyn — idle\" when all three are 0). Linux is not a target. Default quick-launcher shortcut: ⌥ Space on macOS (Alt+Space on Windows), user-configurable under Settings › General › Quick launcher; unregistered fallback displays \"No shortcut\" in the popover plus an inline amber error sentence (\"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\") linking directly to Settings. Pass 440. "
        + PIN,
    ),
    (
        "menubar-popover",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "Clicking the tray icon opens a small popover under it with the person’s threads in three groups: Needs you first (amber dot), Running (the working spinner) and Finished (a check, the last few only). Each row shows the thread, its project and one state sentence, and when it last changed. A row opens that thread in the app and brings the window forward. The footer has Open Orbyn, New thread and Quit Orbyn. Plan usage is read when the popover opens (the usage sentence is designer-worded). A row opens that thread in the main window; that click action is designer-worded. The popover holds no controls for a thread itself: approving and answering happen in the app. Pass 440.",
        LEAD_PREFIX
        + "Clicking the tray icon opens a popover under it with threads in three ordered groups: Needs you (amber dot), Running (working spinner), and Finished (check, today only, capped at last 3). Each row shows thread title (single-line truncated), project name, 1-line state summary, and relative time. Clicking a row focuses the main window and opens that thread directly; the popover holds no in-popover approve/answer controls. The footer reads plan usage on open (\"<plan> · <pct>% of weekly limit\", or \"Free / local engines\" when local-only) above Open Orbyn, New thread, and Quit Orbyn (plus Open quick launcher showing \"No shortcut\" when the global shortcut ⌥ Space on macOS / Alt+Space on Windows, configurable under Settings › General › Quick launcher, is unregistered, with Settings showing the inline amber error \"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\" linking directly to Settings). Pass 440. "
        + PIN,
    ),
    (
        "menubar-popover-empty",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "With no thread running or waiting the popover says so in one muted line and keeps the footer, so New thread and Open Orbyn are one click away. Finished threads from today stay listed under Finished when there are any; this frame has none. Plan usage is read when the popover opens, so it is shown here too. Pass 440.",
        LEAD_PREFIX
        + "With no thread running or waiting the popover says so in one muted line while keeping Finished (today only, capped at last 3) when present and the footer actions (Open Orbyn, New thread, Quit Orbyn). Clicking any row focuses the main window and opens that thread directly (no in-popover approve/answer controls); each thread row shows thread title (single-line truncated), project name, 1-line state summary, and relative time. Footer reads plan usage on open (\"<plan> · <pct>% of weekly limit\", or \"Free / local engines\" when local-only). If the default global shortcut (⌥ Space on macOS, Alt+Space on Windows, configurable under Settings › General › Quick launcher) is unregistered, the footer adds Open quick launcher displaying \"No shortcut\", while Settings displays the inline amber error (\"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\") linking directly to Settings. Pass 440. "
        + PIN,
    ),
    (
        "quick-launcher",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "A global shortcut (default ⌥ Space, designer-worded) opens a small window over whatever the person is doing, even when Orbyn is in the background. The field says “Start a thread, or find one”. Below it, New rows start a thread in a project (the last used project first, selected), then Running and Needs you threads to jump to. ↵ opens the selected row, ↑ ↓ move, Esc closes it. Choosing a thread brings the app forward on it; choosing New opens the new-thread composer in that project. The window is one column and never scrolls sideways. Pass 440.",
        LEAD_PREFIX
        + "A global shortcut — default ⌥ Space on macOS (Alt+Space on Windows), user-configurable under Settings › General › Quick launcher — opens a small single-column window over whatever the person is doing, even when Orbyn is in the background (never scrolls sideways). The field says “Start a thread, or find one”. Below it, New rows start a thread in a project (the last used project first, selected), followed by Running (working spinner) and Needs you (amber dot) thread rows showing thread title (single-line truncated), project name, 1-line state summary, and relative time. ↵ opens the selected row, ↑ ↓ move, Esc closes it; clicking or pressing ↵ on a thread row focuses the main window and opens that thread directly, while choosing New opens the new-thread composer in that project. If registration fails, the menu-bar popover displays \"No shortcut\" and Settings displays an inline amber error sentence (\"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\") linking directly to Settings. Pass 440. "
        + PIN,
    ),
    (
        "quick-launcher-results",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "Typing filters the threads by title and keeps one New row that carries the typed text, so ↵ on it starts a thread from what was typed. The matching thread is first and selected. Matching is on the thread title and its project name. Pass 440.",
        LEAD_PREFIX
        + "Triggered via the global shortcut (default ⌥ Space on macOS, Alt+Space on Windows, user-configurable under Settings › General › Quick launcher; unregistered fallback displays \"No shortcut\" plus the inline amber error \"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\" linking directly to Settings). Typing filters threads on thread title and project name, selecting the first matching thread row (showing single-line truncated thread title, project name, 1-line state summary, and relative time) above one New row carrying the typed text. Clicking or pressing ↵ on a thread focuses the main window and opens that thread directly; ↵ on the New row starts a thread from the typed text. Pass 440. "
        + PIN,
    ),
    (
        "quick-launcher-empty",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "With no thread running or waiting the Running and Needs you groups are left out and one muted line says so; the New rows stay. Pass 440.",
        LEAD_PREFIX
        + "Triggered via the global shortcut (default ⌥ Space on macOS, Alt+Space on Windows, user-configurable under Settings › General › Quick launcher; unregistered fallback displays \"No shortcut\" plus the inline amber error \"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\" linking directly to Settings). With no thread running or waiting, the Running and Needs you groups are omitted and one muted line says so while the New rows stay (clicking or pressing ↵ opens the new-thread composer in that project). Pass 440. "
        + PIN,
    ),
    (
        "quick-launcher-shortcut-failed",
        LEAD_PREFIX
        + STALE_CLAUSE
        + "When the global shortcut cannot be registered (another app holds it) the launcher is not lost: the menu-bar popover gets an Open quick launcher row, and Settings shows the shortcut field with an amber sentence naming the cause and the way out. The shortcut is configurable in Settings; the default key (⌥ Space) and both sentences are designer-worded. The row says no shortcut while it is unregistered. Pass 440.",
        LEAD_PREFIX
        + "Default shortcut is ⌥ Space on macOS (Alt+Space on Windows), user-configurable under Settings › General › Quick launcher. When the global shortcut cannot be registered because another app holds it, the launcher stays reachable via an Open quick launcher row in the menu-bar popover displaying \"No shortcut\", and Settings › General › Quick launcher displays an inline amber error sentence (\"Global shortcut ⌥ Space is held by another app — choose a new key in Settings.\") linking directly to Settings. Pass 440. "
        + PIN,
    ),
]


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


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert '<span class="sbb-label">Planned</span>' in h2_before, (i, "missing Planned chip")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_section(s, old_text, new_text):
    old_p = f"<p>{html.escape(old_text, quote=False)}</p>"
    new_p = f"<p>{html.escape(new_text, quote=False)}</p>"
    s = rep(s, old_p, new_p)
    assert '<span class="sbb-label">Planned</span>' in s
    assert "Not for the beta (Lead ruling)" in s
    assert "designer-worded" not in s.lower()
    assert STALE_CLAUSE.strip() not in s
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if t2.count(PIN) == len(SECTIONS):
        print("Pass 514: already applied (0 changes)")
        sys.exit(0)

    for sec_id, old_text, new_text in SECTIONS:
        t2 = edit_doc(
            t2,
            sec_id,
            lambda s, o=old_text, n=new_text: update_section(s, o, n),
        )

    assert t2.count(PIN) == len(SECTIONS), (PIN, t2.count(PIN))
    assert STALE_CLAUSE.strip() not in t2, "stale clause still present"

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate section ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t2)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t2) == 0, ("document tag imbalance", bal(t2))

    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 514 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
