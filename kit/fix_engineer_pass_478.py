#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 478: update 10 frames in artifacts/engineer-designs.html with real-service
Playwright E2E citations against orbynd for:
- app #2914 (merge 228b612ae, web/e2e/real/theme-editor.spec.ts, K15 Theme Element Inspector — 6 frames),
- app #2910 (merge ba98148f7, web/e2e/real/permission-modes.spec.ts, I45 per-provider permission modes — 1 frame),
- app #2912 (merge 658705158, web/e2e/real/background-intervals.spec.ts, K26 background intervals — 3 frames).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2914 = "Pass 478 (app #2914, merge 228b612ae, real-service E2E for K15 Theme Element Inspector)."
PIN_2910 = "Pass 478 (app #2910, merge ba98148f7, real-service E2E for I45 per-provider permission modes)."
PIN_2912 = "Pass 478 (app #2912, merge 658705158, real-service E2E for K26 background intervals)."

SPEC_2914 = "web/e2e/real/theme-editor.spec.ts"
T_2914_INSPECT_CANCEL = "'Inspect reveals the app behind Settings and cancels cleanly via Escape and Cancel'"
T_2914_PICK_PERSIST_RESET = (
    "'picking a themed shell element selects its token, edits persist across reload, "
    "and Reset this colour restores it'"
)
T_2914_UNMAPPED = (
    "'clicking inside a thread terminal during Inspect refuses content colours without closing inspection'"
)

SPEC_2910 = "web/e2e/real/permission-modes.spec.ts"
T_2910_FX_REFUSED = (
    "'notice-acknowledged fx thread saved as supervised refuses run start and sends one turn "
    "without changing saved mode'"
)
T_2910_OFFERED = "'per-provider offered permission modes in the composer menu'"
T_2910_CLAMP = (
    "'saved unsupported mode displays Supervised and switching draft engine from codex Auto "
    "to opencode clamps to Supervised'"
)
T_2910_RUNTIME = "'opencode thread saved as auto runs supervised over real HTTP while keeping auto saved'"

SPEC_2912 = "web/e2e/real/background-intervals.spec.ts"
T_2912_PROFILE = (
    "'choosing Activity profile shows the cadence hint, reveals Reset, reports through /api/shell, "
    "and persists across reload'"
)
T_2912_TYPED = (
    "'typed Git fetch and Provider health intervals write once per row, keep stored values under Saver, "
    "persist, and Reset restores defaults'"
)
T_2912_CLAMP = (
    "'0 and below-minimum inputs clamp to 1 before writing, while non-number and emptied fields "
    "send nothing and restore stored values'"
)
T_2912_REFUSE = (
    "'the service refuses below-minimum intervals and surfaces a failed write on the failing row "
    "without overwriting'"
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


def append_pin(s, pin):
    return rep(s, '</p><div class="stage">', " " + pin + '</p><div class="stage">')


K15_OLD_TAIL = (
    "Beta (element inspector built, K15; app #2880 merge 92adfeede, "
    "web/e2e/theme-inspector.spec.ts ‘K15 element inspector reveals .main-view and .terminal-drawer-body .xterm while Settings is hidden’, "
    "web/src/app/App.test.tsx ‘toggles data-inspecting while keeping the covered thread mounted in .main-view’, "
    "web/src/features/settings/pages/ThemeEditor.test.tsx ‘reveals .main-view[hidden] with display: contents !important while inspecting (#2877)’). "
    "The token names and labels are the app’s (THEME_TOKENS). Sample: values and the elements shown are examples. "
    "Pass 467 (app origin/main 2731070d6; runpage plan export #2878, prove-head #2881, and K15 inspector #2880).</p>"
)


def edit_k15(s, real_detail):
    replacement = (
        "Beta (element inspector built, K15; real-service Playwright E2E against orbynd: app #2914, merge 228b612ae, "
        f"{SPEC_2914}, {real_detail}; also earlier mocked E2E and unit checks: "
        "app #2880 merge 92adfeede, web/e2e/theme-inspector.spec.ts "
        "‘K15 element inspector reveals .main-view and .terminal-drawer-body .xterm while Settings is hidden’, "
        "web/src/app/App.test.tsx ‘toggles data-inspecting while keeping the covered thread mounted in .main-view’, "
        "web/src/features/settings/pages/ThemeEditor.test.tsx "
        "‘reveals .main-view[hidden] with display: contents !important while inspecting (#2877)’). "
        "The token names and labels are the app’s (THEME_TOKENS). "
        "Not asserted: pixels, colours, motion. "
        "Sample: values and the elements shown are examples. "
        "Pass 467 (app origin/main 2731070d6; runpage plan export #2878, prove-head #2881, and K15 inspector #2880). "
        f"{PIN_2914}</p>"
    )
    return rep(s, K15_OLD_TAIL, replacement)


K15_DETAILS = {
    "pb-k15-start": (
        f"{T_2914_INSPECT_CANCEL} (verifying Inspect is visible on #/settings/appearance/theme-editor and clicking it "
        f"sets html[data-inspecting=\"true\"] and hides Settings), also entered by {T_2914_PICK_PERSIST_RESET} "
        f"and {T_2914_UNMAPPED}"
    ),
    "pb-k15-picking": (
        f"{T_2914_INSPECT_CANCEL} and {T_2914_PICK_PERSIST_RESET} (verifying Settings hides behind the "
        f"\"Pick a colour\" region showing \"Click a part of the app to find its colour.\" and Cancel while "
        f"clicking a themed shell element such as nav.sidebar picks its token)"
    ),
    "pb-k15-selected": (
        f"{T_2914_PICK_PERSIST_RESET} (verifying the Picked colour status card with Window / --color-sidebar, "
        f"enabled Pick again and initially disabled Reset this colour, selected .tkn[data-picked=\"true\"] row, "
        f"live CSS variable and sidebar background update on edit, reload persistence, and Reset this colour restoration)"
    ),
    "pb-k15-shared": (
        f"{T_2914_PICK_PERSIST_RESET} (verifying picking and editing the shared shell token Window / --color-sidebar "
        f"updates computed sidebar colour, persists across reload, and restores via Reset this colour; the shared-usage "
        f"count text itself is not asserted)"
    ),
    "pb-k15-unmapped": (
        f"{T_2914_UNMAPPED} (verifying clicking .terminal-drawer-body .xterm during Inspect keeps "
        f"html[data-inspecting=\"true\"], shows \"This colour belongs to the content, not the theme. "
        f"A project’s colour is set on the project.\" in Pick a colour, and creates no Picked colour card or .tkn[data-picked])"
    ),
    "pb-k15-cancelled": (
        f"{T_2914_INSPECT_CANCEL} (verifying both Escape and Cancel clear data-inspecting, restore Settings, "
        f"show \"Nothing picked. The colours are as they were.\" with Dismiss, and leave Picked colour absent)"
    ),
}


def edit_unmanaged_thread_mode_refused(s):
    citation = (
        f"Real-service Playwright E2E (app #2910, merge ba98148f7, {SPEC_2910}): "
        f"{T_2910_FX_REFUSED} verifies against real orbynd (with fakeEngines: true and orbyn-fake-engine linked as fx) "
        f"that a notice-acknowledged fx thread saved as supervised gets 409 engine_mode_refused (allowed=[\"no_approvals\"]), "
        f"renders ModeRefusedCard (\"fx can’t start in Supervised mode\", \"Orbyn cannot ask before fx acts. "
        f"It can’t run where approvals are required.\", \"Running without approvals applies to this thread only. "
        f"Orbyn does not remember it.\"), disables Send while keeping the draft, sends one turn via "
        f"POST /api/threads/{{id}}/send-without-approvals with x-orbyn-person, and keeps saved permission_mode=\"supervised\"; "
        f"the spec also verifies {T_2910_OFFERED}, {T_2910_CLAMP}, and {T_2910_RUNTIME}. "
        f"Not asserted: pixels, colours, motion. {PIN_2910}"
    )
    return append_pin(s, citation)


def edit_s_x_general_background(s):
    s = rep(
        s,
        "Tests (vitest, jsdom only; no layout or colour is measured):",
        "Tests (vitest jsdom + real-service Playwright E2E):",
    )
    s = rep(
        s,
        "Caveats: Not asserted: interval values.",
        f"Real-service Playwright E2E against orbynd (app #2912, merge 658705158, {SPEC_2912}): "
        f"{T_2912_TYPED} (single PUT /api/settings/preferences per row, stored values kept under Saver, reload persistence, "
        f"and Reset restoring default 5), {T_2912_CLAMP} (-5 and 0 clamp to 1 before writing while \"e\" and empty restore 5 "
        f"with zero writes), and {T_2912_REFUSE} (400 refusal on 0 and -5, and 409 stale-revision alert on the failing row only "
        f"without overwriting stored 8). "
        "Caveats: SettingsSubFrames.test.tsx (jsdom) did not assert interval values; real-service E2E uses startProject({ fakeEngines: true }) "
        "and does not wait out the 1-minute minimum background loop period or exercise Base directory, provider-update, keep-awake, or confirmations. "
        "Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2912)


def edit_pb_k26_profile(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2912, merge 658705158, {SPEC_2912}): "
        f"{T_2912_PROFILE} (verifying Balanced/Saver/Performance selection, cadence hint visibility, Reset button reveal "
        f"and default restoration, PUT /api/settings/preferences, GET /api/shell .background.profile reporting, "
        f"stored interval retention at 5, and persistence across reload; 1-minute background loop period not waited out). "
        f"Not asserted: pixels, colours, motion. {PIN_2912}"
    )
    return append_pin(s, citation)


def edit_pb_k26_cadence(s):
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "Tests (vitest, jsdom only; no layout or colour is measured):",
        "Tests (vitest jsdom + real-service Playwright E2E):",
    )
    s = rep(
        s,
        "asserted by “prints the cadence sentence and the fixed pause rules verbatim”.",
        f"asserted by “prints the cadence sentence and the fixed pause rules verbatim”; "
        f"real-service Playwright E2E against orbynd (app #2912, merge 658705158, {SPEC_2912}): "
        f"{T_2912_PROFILE} and {T_2912_TYPED} (verifying the cadence sentence stays visible across Saver/Performance/Balanced "
        f"and reload while Git fetch and Provider health rows retain stored 5, 12, and 30 minutes rather than multiplying in the UI; "
        f"1-minute minimum background loop period not waited out). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2912)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if (
        t1.count(PIN_2914) == 6
        and t1.count(PIN_2910) == 1
        and t1.count(PIN_2912) == 3
    ):
        print("Pass 478: already applied")
        sys.exit(0)

    for fid, detail in K15_DETAILS.items():
        t1 = edit_doc(t1, fid, lambda s, d=detail: edit_k15(s, d))

    t1 = edit_doc(t1, "unmanaged-thread-mode-refused", edit_unmanaged_thread_mode_refused)
    t1 = edit_doc(t1, "s-x-general-background", edit_s_x_general_background)
    t1 = edit_doc(t1, "pb-k26-profile", edit_pb_k26_profile)
    t1 = edit_doc(t1, "pb-k26-cadence", edit_pb_k26_cadence)

    assert t1.count(PIN_2914) == 6, t1.count(PIN_2914)
    assert t1.count(PIN_2910) == 1, t1.count(PIN_2910)
    assert t1.count(PIN_2912) == 3, t1.count(PIN_2912)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 478 applied", size_bytes)


if __name__ == "__main__":
    main()
