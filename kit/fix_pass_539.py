#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 539: reconcile block-start-crew and block-ask-crew in
artifacts/engineer-designs-2.html with shipped app PR #2975 (merge 227471fcb,
Part of #1024). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

PIN_START = "Pass 539 (app #2975, merge 227471fcb; #1024)."
PIN_ASK = "Pass 539 (app #2975, merge 227471fcb; #1024):"

OLD_START_PROFILE = "Profile starts on No profile."
NEW_START_PROFILE = (
    "Profile opens the Profiles Menu (with a No profile reset option, built-in "
    "profiles sorted before saved profiles, and non-startable profiles disabled "
    "with a reason subline and tooltip “&lt;reason&gt; Edit the profile to pick "
    "another engine.”), pre-selecting a startable default_profile_id when set "
    "and falling back to No profile otherwise."
)

OLD_START_GRANTS = (
    "a profile that raises permissions shows the inline note “This profile allows "
    "more than your current settings. Pick another profile or No profile to "
    "start.” with no extra button;"
)
NEW_START_GRANTS = (
    "a grant-raising profile opens a danger ConfirmDialog (“Start with "
    "&lt;name&gt;?”, “This profile grants:”, “You are asked again the next time "
    "you apply it.”, Cancel focused) and submits { profile, seen_revision, "
    "ack_grants } on confirm (plus a defensive 409 confirm_required fallback), "
    "while a 409 revision_conflict shows “That profile changed. Pick it again "
    "before starting.”, reloads profiles, and clears selection;"
)

OLD_START_ROUTE = (
    "The dialog has no Budget or Autopilot row: the route takes only the goal, "
    "the brief, the evidence and the profile."
)
NEW_START_ROUTE = (
    "The dialog still has no Budget or Autopilot row: the route "
    "(POST /api/crew/tasks, CrewTaskFromBrief) takes goal, brief, optional "
    "evidence, optional profile, seen_revision, and ack_grants."
)

OLD_TAIL = "Pass 234 (app origin/main 56806c22a).</p>"
NEW_START_TAIL = (
    "Pass 234 (app origin/main 56806c22a). Reconciled with app #2975 (merge "
    "227471fcb, Part of #1024; verified in "
    "web/src/features/crew/brief/StartCrewDialog.tsx, "
    "web/src/features/crew/brief/model.ts, "
    "web/src/features/crew/brief/StartCrewDialog.test.tsx, "
    "crates/orbyn-core/src/crew/tests/start_from_brief.rs, and "
    f"crates/orbynd/src/routes/crew_start_from_brief_tests.rs). {PIN_START}</p>"
)

NEW_ASK_TAIL = (
    f"Pass 234 (app origin/main 56806c22a). {PIN_ASK} the opened "
    "StartCrewDialog now uses the Profiles Menu (default_profile_id "
    "pre-selection, availability/disable reasons, and seen_revision / "
    "ack_grants ConfirmDialog; see block-start-crew and profile-picker-crew).</p>"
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
    m_before = re.match(
        r"^(<section id=\"" + re.escape(i) + r"\">)(<h2>.*?</h2>)(<p>.*?</p>)(<div class=\"(?:stage|app)\".*)$",
        o,
        re.S,
    )
    assert m_before is not None, (i, "unexpected section layout")
    h2_before = m_before.group(2)
    assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    visual_before = m_before.group(4)

    s = fn(o)

    m_after = re.match(
        r"^(<section id=\"" + re.escape(i) + r"\">)(<h2>.*?</h2>)(<p>.*?</p>)(<div class=\"(?:stage|app)\".*)$",
        s,
        re.S,
    )
    assert m_after is not None, (i, "unexpected edited section layout")
    assert m_after.group(2) == h2_before, (i, "h2 changed")
    assert m_after.group(4) == visual_before, (i, "visual frame changed")

    p_inner = m_after.group(3)[3:-4]
    assert "<" not in p_inner and ">" not in p_inner, (i, "raw angle bracket in prose")
    assert "&amp;lt;" not in s and "&amp;gt;" not in s and "&amp;amp;" not in s, (i, "double-escaped entity")
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_start_crew(s):
    s = rep(s, OLD_START_PROFILE, NEW_START_PROFILE)
    s = rep(s, OLD_START_GRANTS, NEW_START_GRANTS)
    s = rep(s, OLD_START_ROUTE, NEW_START_ROUTE)
    s = rep(s, OLD_TAIL, NEW_START_TAIL)
    assert OLD_START_PROFILE not in s
    assert OLD_START_GRANTS not in s
    assert OLD_START_ROUTE not in s
    assert PIN_START in s
    return s


def update_ask_crew(s):
    s = rep(s, OLD_TAIL, NEW_ASK_TAIL)
    assert PIN_ASK in s
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if t2.count(PIN_START) == 1 and t2.count(PIN_ASK) == 1:
        print("Pass 539: already applied (0 changes)")
        sys.exit(0)

    assert t2.count(PIN_START) == 0 and t2.count(PIN_ASK) == 0, "partial Pass 539 state"

    t2 = edit_doc(t2, "block-start-crew", update_start_crew)
    t2 = edit_doc(t2, "block-ask-crew", update_ask_crew)

    assert t2.count(PIN_START) == 1, (PIN_START, t2.count(PIN_START))
    assert t2.count(PIN_ASK) == 1, (PIN_ASK, t2.count(PIN_ASK))
    assert "&amp;lt;" not in t2 and "&amp;gt;" not in t2 and "&amp;amp;" not in t2, "double-escaped entity"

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
    print(f"Pass 539 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
