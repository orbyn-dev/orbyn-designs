#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 530: reconcile W8 profile frames in artifacts/engineer-designs.html
with shipped app #2968 (merge 863c0a0fe, Part of #1024).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 530 (app #2968, merge 863c0a0fe, Part of #1024)."

REPLACEMENTS = {
    "profile-list": (
        'Designer spec (#1024): add a "Default" pill on the active default profile and a '
        '"Make default" action in each saved/built-in profile\'s row menu (persisting '
        "default_profile_id so new threads pre-select it; clearing default falls back to "
        "No profile). Pass 498 (#1024).</p>",
        'Built &amp; tested (app #2968, merge 863c0a0fe, Part of #1024): Settings › Crew › '
        'Profiles shows a "Default" pill on the active default profile and offers "Make '
        'default" and "Clear default" on both built-in and saved profiles, persisting '
        "default_profile_id so new drafts pre-select a startable default (skipping "
        "non-startable, unmanaged, or explicit model overrides; verified in "
        "web/src/features/profiles/ProfilesSettings.test.tsx, "
        "web/src/features/onboarding/DraftView/defaultProfile.test.tsx, "
        "crates/orbyn-core/src/profiles/tests.rs, and "
        f"crates/orbynd/src/routes/profiles_tests.rs). {PIN}</p>",
    ),
    "profile-in-use": (
        "Designer spec (#1024): when active threads reference a profile being deleted, "
        'display "Used by N active threads" inside the single confirmation dialog while '
        "still allowing deletion (existing threads keep their resolved engine/model/mode "
        "settings unchanged). Pass 498 (#1024).</p>",
        "Built &amp; tested (app #2968, merge 863c0a0fe, Part of #1024): when "
        "active_threads &gt; 0, the Delete confirmation dialog displays the active thread "
        "usage count while still allowing deletion and leaving existing threads' resolved "
        "engine/model/mode settings unchanged (verified in "
        "web/src/features/profiles/ProfilesSettings.test.tsx and "
        f"crates/orbyn-core/src/profiles/tests.rs). {PIN}</p>",
    ),
    "profile-picker-composer": (
        "; persisting the applied profile chip across page reload from the thread record "
        '(showing "Name, edited" if the model/mode diverged) remains the open Designer '
        "spec (#1024). Pass 524 (app #2960, merge b9a2171ad).</p>",
        "; and thread-reload persistence from Thread.profile_application (restoring the "
        "applied chip across reload, handling deleted profiles, and clearing on Clear "
        "profile) is now built and verified in "
        "web/src/features/profiles/ProfilePicker.test.tsx and "
        "crates/orbyn-core/src/profiles/tests.rs (app #2968, merge 863c0a0fe, Part of "
        f"#1024). Pass 524 (app #2960, merge b9a2171ad). {PIN}</p>",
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
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


def edit_doc(t, i, old_clause, new_clause):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    stage_before = o.split('<div class="stage">', 1)[1]

    s = rep(o, old_clause, new_clause)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert PIN in s, (i, "missing PIN")
    assert "Designer spec (#1024)" not in s, (i, "stale Designer spec")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 530: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        old_clause, new_clause = REPLACEMENTS[sec_id]
        t1 = edit_doc(t1, sec_id, old_clause, new_clause)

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
    print(f"Pass 530 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
