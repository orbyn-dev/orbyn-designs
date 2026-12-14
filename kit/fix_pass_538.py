#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 538: reconcile profile-picker-crew for shipped app PR #2975 (merge 227471fcb,
Part of #1024) and cite shipped app PR #2946 (merge 9146911ab) Motion Wave 1 on
palette, toasts, and banners in artifacts/engineer-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_CREW = "Pass 538 (app #2975, merge 227471fcb; #1024)."
PIN_MOTION = "Pass 538 (app #2946, merge 9146911ab)"

CREW_OLD_NATIVE = (
    "Profile is a native select and appears only when the service offers profiles; "
    "once a profile is chosen the dialog adds one line under it describing that "
    "profile. The tests choose a profile and read the request; they do not assert "
    "that the closed select reads No profile when the row is shown."
)

CREW_NEW_TRIGGER = (
    "In app #2975 (merge 227471fcb, Part of #1024), Profile appears only when the "
    "service offers profiles as a single Profile button trigger "
    "(.dialog-field.start-crew-profile-trigger) opening the Profiles Menu (with a "
    "No profile reset option, built-in profiles sorted before saved profiles, and "
    "non-startable profiles disabled with a reason subline and tooltip "
    "“&lt;reason&gt; Edit the profile to pick another engine.”). It pre-selects a "
    "startable default_profile_id when set (falling back to No profile if the "
    "default cannot start) and renders the chosen profile summary hint below the "
    "field. Submitting sends { profile, seen_revision, ack_grants } on POST "
    "/api/crew/tasks (CrewTaskFromBrief), opening a danger ConfirmDialog "
    "(“Start with &lt;name&gt;?”, “This profile grants:”, “You are asked again the "
    "next time you apply it.”, Cancel focused) for grant-raising profiles, with a "
    "defensive 409 confirm_required fallback and 409 revision_conflict profile "
    "reload/clear."
)

CREW_OLD_SPEC = (
    "Designer spec (#1024, aligned with Lead ruling in Pass 523): keep the single "
    "crew Profile Menu picker on StartCrewDialog (matching POST /api/crew/tasks "
    "CrewTaskFromBrief taking a single profile?: string for 1 lead + 1 worker via "
    "router::route, with no inert multi-role dropdowns), pre-selecting the startable "
    "default_profile_id when set, showing availability/disable reasons for "
    "non-startable profiles, and running the ack_grants/seen_revision "
    "grant-confirmation ConfirmDialog when required. Pass 523 (#1024)."
)

CREW_NEW_SHIPPED = (
    "Beta (app #2975, merge 227471fcb, Part of #1024): verified in jsdom "
    "(web/src/features/crew/brief/StartCrewDialog.test.tsx: ‘sends the chosen "
    "profile and its seen_revision from the Profile menu’, ‘sorts built-in "
    "profiles before saved ones, disables non-startable profiles with "
    "reason/title, and clears with No profile’, ‘pre-selects a startable "
    "default_profile_id and sends it with seen_revision’, ‘skips a non-startable "
    "default_profile_id back to No profile’, ‘asks to confirm grant-raising "
    "profiles, writes nothing on Cancel, asks again next time, and sends "
    "ack_grants on confirm’, ‘opens the grant confirm dialog on defensive 409 "
    "confirm_required fallback and retries with ack_grants’, ‘reloads profiles and "
    "clears selection on 409 revision_conflict’, ‘styles the Profile trigger "
    "button like a dialog-field box’) and Rust "
    "(crates/orbyn-core/src/crew/tests/start_from_brief.rs, "
    "crates/orbynd/src/routes/crew_start_from_brief_tests.rs: "
    "a_grant_raising_profile_requires_confirmation_then_succeeds_with_ack_grants, "
    "a_stale_seen_revision_refuses_start_without_consuming_gap, "
    "project_disabled_and_unstartable_profile_engines_refuse_and_whitespace_skips, "
    "ack_grants_and_seen_revision_are_validated_at_the_http_boundary). "
    f"{PIN_CREW}"
)

MOTION_SPECS = [
    (
        "palette",
        "Pass 414 (app origin/main 9733bdd34).</p>",
        f" {PIN_MOTION}: Motion Wave 1 adds .palette and .palette::backdrop "
        "@starting-style (-8px drop and fade via --m-base/--m-out) plus "
        "prefers-reduced-motion: reduce in web/src/styles/base.css "
        "(verified in web/src/styles/motionRules.test.ts).",
    ),
    (
        "toasts",
        "Pass 488 (app #2935, merge 5508c298d).</p>",
        f" {PIN_MOTION}: Motion Wave 1 adds .toast (translate: 0 12px "
        "@starting-style), .dialog and .dialog::backdrop (8px rise, 0.98 scale, "
        "fade), .hover-card (-2px, 0.98 scale), and .btn:active:not(:disabled) "
        "(scale(0.97)) with --m-fast/--m-base/--m-out/--m-io plus "
        "prefers-reduced-motion: reduce in web/src/styles/base.css "
        "(verified in web/src/styles/motionRules.test.ts).",
    ),
    (
        "banners",
        "Pass 416 (app origin/main 640d8d5af).</p>",
        f" {PIN_MOTION}: Motion Wave 1 adds .banner @starting-style "
        "(translate: 0 -8px, opacity fade via --m-base/--m-out) plus "
        "prefers-reduced-motion: reduce in web/src/styles/base.css "
        "(verified in web/src/styles/motionRules.test.ts).",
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
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_profile_picker_crew(s):
    s = rep(s, CREW_OLD_NATIVE, CREW_NEW_TRIGGER)
    s = rep(s, CREW_OLD_SPEC, CREW_NEW_SHIPPED)
    assert "Profile is a native select" not in s
    assert "Designer spec (#1024" not in s
    assert "Pass 523 (#1024)" not in s
    return s


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_CREW) == 1 and t1.count(PIN_MOTION) == len(MOTION_SPECS):
        print("Pass 538: already applied (0 changes)")
        sys.exit(0)

    assert t1.count(PIN_CREW) == 0 and t1.count(PIN_MOTION) == 0, "partial Pass 538 state"

    t1 = edit_doc(t1, "profile-picker-crew", update_profile_picker_crew)
    for sec_id, anchor, tail in MOTION_SPECS:
        t1 = edit_doc(
            t1,
            sec_id,
            lambda s, anchor=anchor, tail=tail: rep(
                s, anchor, anchor[:-4] + tail + "</p>"
            ),
        )

    assert t1.count(PIN_CREW) == 1, (PIN_CREW, t1.count(PIN_CREW))
    assert t1.count(PIN_MOTION) == len(MOTION_SPECS), (PIN_MOTION, t1.count(PIN_MOTION))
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
    print(f"Pass 538 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
