#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 487: update 19 frames in artifacts/engineer-designs.html for:
- app #2932 (merge ad8b4b506, web/e2e/real/narrow-ui.spec.ts, 12 real-browser narrow-UI frames),
- app #2933 (merge f1e9696fa, Batch E test/frames-profiles, 7 profile-* Beta frames).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

SPEC_2932 = "web/e2e/real/narrow-ui.spec.ts"
PIN_2932 = "Pass 487 (app #2932, merge ad8b4b506, real-browser E2E for narrow UI)."
PIN_2933 = "Pass 487 (app #2933, merge f1e9696fa)."

PROFILES_SETTINGS_TEST = "web/src/features/profiles/ProfilesSettings.test.tsx"
PROFILE_PICKER_TEST = "web/src/features/profiles/ProfilePicker.test.tsx"

EXPECTED_COUNTS = {
    PIN_2932: 12,
    PIN_2933: 7,
}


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


def edit_welcome_agents_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018welcome-agents-narrow: renders Step 1 agents with Ready, Copy command and ACP registry, "
        "and declares the 640 px layout rules in onboarding.css\u2019). "
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion "
        "(jsdom css: false checks stylesheet rules in onboarding.css via regex).",
        f"\u2018welcome-agents-narrow: renders Step 1 agents with Ready, Copy command and ACP registry, "
        f"and declares the 640 px layout rules in onboarding.css\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018welcome-agents-narrow: at 640 px agents and recent projects fit without horizontal overflow "
        f"and hide status and thread counts\u2019, verifying at 640\u00d7900 against real orbynd zero horizontal "
        f"overflow, 3-column agent rows with hidden .welcome-agent-status, nowrap/ellipsis .welcome-agent-name "
        f"small without overflow, .welcome-agent-act within row bounds, and .welcome-project-row fitting with "
        f"hidden thread count). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_redact_settings_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018redact-settings-narrow: stacks the settings shell below 600 px and declares single-line ellipsis "
        "on switch descriptions\u2019). Not asserted: real-browser layout, visual ellipsis truncation, pixels, "
        "colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in pages.css and "
        "Secrets.css via regex).",
        f"\u2018redact-settings-narrow: stacks the settings shell below 600 px and declares single-line ellipsis "
        f"on switch descriptions\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018redact-settings-narrow: secrets rows, formats, and pattern columns adapt cleanly across 640, "
        f"520, and 320 px\u2019, verifying against real orbynd zero horizontal overflow at 640, 520, and 320 px, "
        f"2-column .settings-page at 640 px, 1-column .settings-page with row .settings-nav, hidden "
        f"Type/Applies to columns, and stacked .secrets-two in Add a pattern at 520 px, and all .setting-line "
        f"rows, pattern table, and Add pattern fitting inside 320 px). "
        f"Not asserted: visual ellipsis truncation on switch descriptions, pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_usage_env_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018usage-env-narrow: wraps filters and scan status and stacks chart above providers in usage.css\u2019). "
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion "
        "(jsdom css: false checks stylesheet rules in usage.css via regex).",
        f"\u2018usage-env-narrow: wraps filters and scan status and stacks chart above providers in usage.css\u2019; "
        f"app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018usage-env-narrow: environment filter, scan line, details list, and menu fit 640 px without "
        f"horizontal overflow\u2019, verifying at 640\u00d7900 against real orbynd zero horizontal overflow with "
        f".usage-filters, Scan status group and Scan again button, Scan details list, and open Environment menu "
        f"all fitting inside 640 px). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_usage_claude_windows_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018usage-claude-windows-narrow: narrows the limit grid and bar minimum below 700 px in usage.css\u2019). "
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion "
        "(jsdom css: false checks stylesheet rules in usage.css via regex).",
        f"\u2018usage-claude-windows-narrow: narrows the limit grid and bar minimum below 700 px in usage.css\u2019; "
        f"app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018usage-claude-windows-narrow: Claude non-reported note and Codex quota bars fit 640 px without "
        f"clipping or overflow\u2019, verifying at 640\u00d7900 against real orbynd zero horizontal overflow, "
        f"Claude non-reported note, Codex meters, and every .limit-win row with its bar, percentage, reset, or "
        f"status fitting inside 640 px). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_usage_providers_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018usage-providers-narrow: hides the Reported by each engine intro below 700 px and keeps the "
        "provider row grid in usage.css\u2019). Not asserted: real-browser 640 px layout, pixels, colours, "
        "rendered CSS layout/motion (jsdom css: false checks stylesheet rules in usage.css via regex).",
        f"\u2018usage-providers-narrow: hides the Reported by each engine intro below 700 px and keeps the "
        f"provider row grid in usage.css\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018usage-providers-narrow: provider limits rows fit 640 px without clipping and hide the wide intro\u2019, "
        f"verifying at 640\u00d7900 against real orbynd hidden .limit-intro below 700 px, zero horizontal "
        f"overflow, and every .limit-prow and .limit-pend fitting inside 640 px). "
        f"Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_details_popover_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018details-popover-narrow: keeps a popover with Branch tooltip at 640 px, becomes a bottom sheet "
        "with grabber below 600 px, and closes on drag-down, Escape, or outside press\u2019). "
        "Not asserted: real-browser 640 px layout, right-edge anchoring or visual ellipsis truncation "
        "(jsdom css: false checks stylesheet rules via regex).",
        f"\u2018details-popover-narrow: keeps a popover with Branch tooltip at 640 px, becomes a bottom sheet "
        f"with grabber below 600 px, and closes on drag-down, Escape, or outside press\u2019; app #2932, "
        f"merge ad8b4b506, {SPEC_2932}, "
        f"\u2018details-popover-narrow: opens as a 320 px popover with ellipsized values at 640 px and as a "
        f"bottom sheet below 600 px\u2019, verifying against real orbynd at 640\u00d7900 a <= 322 px popover "
        f"with nowrap/ellipsis/overflow-x: hidden on .drow .dv .mono inside popover bounds and zero page "
        f"overflow, and at 500\u00d7844 switching to data-sheet=\"true\" with visible .details-grab spanning "
        f"the full 500 px viewport width, alongside real fixes in DetailsPopover.tsx, detailsCard.css, and "
        f"thread-panels.css). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_question_rich_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018question-rich-narrow: keeps the same rich card content at 640 px and pairs it with wrapping and "
        "diagram-scroll CSS rules (real 640 px layout needs a browser spec)\u2019). "
        "Not asserted: real 640 px browser box layout or surrounding shell drawer "
        "(jsdom css: false checks stylesheet rules).",
        f"\u2018question-rich-narrow: keeps the same rich card content at 640 px and pairs it with wrapping and "
        f"diagram-scroll CSS rules (real 640 px layout needs a browser spec)\u2019; app #2932, merge ad8b4b506, "
        f"{SPEC_2932}, \u2018question-rich-narrow: rich markdown question, diagram, table, options, and actions "
        f"fit 640 px without overflow\u2019, verifying at 640\u00d7900 against real orbynd that rich markdown, "
        f".md-table-wrap table, Mermaid .md-diagram, options, Other answer, Attach a file, Dismiss, and "
        f"Submit answers fit inside the card and 640 px viewport with zero horizontal overflow). "
        f"Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_input_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018input-narrow: opens the full-width completions listbox for a command and declares wrap and popup "
        "width rules in CSS at 640 px\u2019). Not asserted: real-browser 640 px layout, pixels, colours, "
        "rendered CSS layout/motion (jsdom css: false checks stylesheet rules in terminalInput.css via regex).",
        f"\u2018input-narrow: opens the full-width completions listbox for a command and declares wrap and popup "
        f"width rules in CSS at 640 px\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018input-narrow: terminal input head, editor, hints, and history popup fit 640 px without "
        f"horizontal overflow\u2019, verifying at 640\u00d7900 against real orbynd and a real shell that "
        f".term-input head, editor, note (scrollWidth <= clientWidth + 1), hints, and Ctrl+R Search history "
        f"dialog fit inside 640 px with zero horizontal overflow). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_english_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018english-narrow: detects a sentence in Suggest mode, routes to the engine, lets Esc keep it in the "
        "shell, and declares wrap CSS at 640 px\u2019). Not asserted: real-browser 640 px layout, pixels, "
        "colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in terminalInput.css via regex).",
        f"\u2018english-narrow: detects a sentence in Suggest mode, routes to the engine, lets Esc keep it in the "
        f"shell, and declares wrap CSS at 640 px\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018english-narrow: plain-English prompt detection, chip, note, and undo bar wrap cleanly at 640 px\u2019, "
        f"verifying at 640\u00d7900 against real orbynd that .term-input-chip, .term-input-note, .term-input-undo, "
        f"and Engine mode editor wrap and fit inside .term-input and 640 px with zero horizontal overflow). "
        f"Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_x_term_split_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018x-term-split-narrow: keeps two horizontal panes with Split pane, Maximise and Collapse controls and "
        "equal-share CSS at 640 px\u2019). Not asserted: real-browser 640 px layout, xterm line clipping, pixels, "
        "colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in panelTabs.css and "
        "thread-home.css via regex).",
        f"\u2018x-term-split-narrow: keeps two horizontal panes with Split pane, Maximise and Collapse controls and "
        f"equal-share CSS at 640 px\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018x-term-split-narrow: horizontal split panes and close controls fit 640 px side by side without "
        f"overflow\u2019, verifying at 640\u00d7900 against real orbynd that two side-by-side .term-view panes "
        f"(> 200 px each) with .term-view-title and Close pane controls fit inside 640 px with zero horizontal "
        f"overflow). Not asserted: xterm line clipping, pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_preview_more_narrow(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018preview-more-narrow: opens the More menu and Appearance submenu in a 320 px viewport with "
        "viewport-clamped CSS\u2019). Not asserted: real-browser 320 px layout, anchoring geometry, pixels, "
        "colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in base.css via regex).",
        f"\u2018preview-more-narrow: opens the More menu and Appearance submenu in a 320 px viewport with "
        f"viewport-clamped CSS\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018preview-more-narrow: browser toolbar wraps and Page actions menu clamps inside a 320 px viewport\u2019, "
        f"verifying at 320\u00d7844 against real orbynd that .browser-bar, URL combobox, and More page actions fit "
        f"inside 320 px with zero horizontal overflow and the Page actions menu clamps inside [7, 313] \u00d7 "
        f"[0, 844] via Menu.tsx placed() clamping). Not asserted: pixels, colours, motion.",
    )
    return append_pin(s, PIN_2932)


def edit_t3gap_family_phone(s):
    assert '<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "\u2018t3gap-family-phone: on a phone renders the relation line and opens the family as a bottom sheet "
        "with Close and current-thread mark\u2019). Caveats: mocked client.request (not live orbynd); stage heading "
        "reads \u201cLinked threads \u00b7 5\u201d where app reads \u201cLinked threads \u00b7 5 in this family\u201d; "
        "jsdom css: false does not measure bottom-sheet geometry.",
        f"\u2018t3gap-family-phone: on a phone renders the relation line and opens the family as a bottom sheet "
        f"with Close and current-thread mark\u2019; app #2932, merge ad8b4b506, {SPEC_2932}, "
        f"\u2018t3gap-family-phone: fork relation line ellipsizes and Linked threads opens as a full-width sheet "
        f"at 390x844\u2019, verifying at 390\u00d7844 against real orbynd nowrap/ellipsis/overflow-x: hidden on "
        f".fam-line a (via family.css and thread-panels.css fixes), zero horizontal overflow, and full-width "
        f"390 px modal bottom sheet with [data-sheet-handle] and family rows inside sheet bounds). "
        f"Caveats: jsdom test mocked client.request while real-browser E2E runs against live orbynd; stage heading "
        f"reads \u201cLinked threads \u00b7 5\u201d where app reads \u201cLinked threads \u00b7 5 in this family\u201d.",
    )
    s = rep(s, "; not yet walked against a real orbynd (parity A48).", ".")
    return append_pin(s, f"Not asserted: pixels, colours, motion. {PIN_2932}")


def edit_chipless_2933(s, prefix, extra_end=""):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s, (extra_end + " " if extra_end else "") + PIN_2933)


def edit_profile_list(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-list: lists the built-ins first, each as read-only, then saved profiles with preset lines, "
        f"Add profile, and the Planned boundary\u2019 and "
        f"\u2018profile-list: offers Edit and Delete only on a saved profile, and only Duplicate on a built-in\u2019; "
        f"Planned, not drawn in ProfilesSettings.tsx: Default profile badge, Make default menu item, and "
        f"thread/crew usage count on delete, while the page renders \u201cDefault profile \u00b7 Planned\u201d). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_duplicate(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-duplicate: duplicates a built-in into an editable copy with a free numbered name, and saves it once\u2019, "
        f"\u2018profile-duplicate: keeps what was typed and turns Save off when the name is already used, ignoring case\u2019, and "
        f"\u2018profile-duplicate: shows the service's name_taken under the name and keeps the text, when the list was stale\u2019; "
        f"Planned, not drawn in ProfileEditor.tsx: the \u201cUse for new threads\u201d Default profile toggle). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_editor(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-editor: edits a saved profile with engine, tier, permission mode and Autopilot, and saves changes\u2019, "
        f"\u2018profile-editor: offers a Sign in link to Providers when the edited profile's engine is signed out\u2019, "
        f"\u2018profile-editor: draws no Sign in link for an engine that is signed in\u2019, "
        f"\u2018profile-editor: offers no read-only permission mode and no effort or model field\u2019, and "
        f"\u2018profile-editor: says the profile changed and offers Reload on a revision conflict, keeping the edits\u2019; "
        f"Planned, not drawn in ProfileEditor.tsx: \u201cUse for new threads\u201d toggle (Default profile) and "
        f"Delete\u2026 in the editor footer). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_invalid(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-invalid: keeps profiles whose engine is missing or cannot start in the list with their "
        f"warn pill and fix text, without an error alert\u2019; note: the top summary banner and row-level Sign in "
        f"link from the frame are not drawn in ProfilesSettings.tsx (Sign in lives in ProfileEditor)). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_in_use(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-in-use: deletes a saved profile after one confirm, with Cancel focused, danger Delete button, "
        f"and says nothing else changes\u2019 and "
        f"\u2018profile-in-use: treats a profile that is already gone as done, with the list read again\u2019; "
        f"Planned, not drawn in ProfilesSettings.tsx: count of threads/crews using the profile and moving Default "
        f"to the next profile). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILES_SETTINGS_TEST}, "
        f"\u2018profile-narrow: renders stacked profile rows without horizontal overflow at 560 px and stacks the "
        f"header below 600 px in CSS\u2019; note: the outer Settings navigation strip (.sn-narrow) belongs to the "
        f"Settings shell while ProfilesSettings owns the stacked row grid and 600 px header breakpoint in "
        f"profiles.css, and Default badge remains Planned). "
        f"Not asserted: real-browser 560 px layout, pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


def edit_profile_picker_composer(s):
    prefix = (
        f"Beta (jsdom-tested; app #2933, merge f1e9696fa, {PROFILE_PICKER_TEST}, "
        f"\u2018profile-picker-composer: reads No profile on a thread that has none, and lists the profiles with their settings\u2019, "
        f"\u2018profile-picker-composer: applies a profile that grants nothing directly, with no ack_grants and no confirm, marks it current, and reads the thread again\u2019, "
        f"\u2018profile-picker-composer: asks for one confirm listing the grants of a full-access profile, and sends them acknowledged\u2019, "
        f"\u2018profile-picker-composer: disables a profile whose engine is not startable, with its reason, and never applies it\u2019, "
        f"\u2018profile-picker-composer: is off while a turn runs\u2019, and "
        f"\u2018profile-picker-composer: reads Name, edited once the thread's model differs from what the profile set\u2019; "
        f"Planned / unbuilt in ProfilePicker.tsx: \u201cManage profiles\u2026\u201d menu item is not drawn, "
        f"post-reload chip persistence and narrow-bar placement are Planned, and the edited chip reads \u201c, edited\u201d). "
        f"Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only). "
    )
    return edit_chipless_2933(s, prefix)


EDITS = [
    ("welcome-agents-narrow", edit_welcome_agents_narrow),
    ("redact-settings-narrow", edit_redact_settings_narrow),
    ("usage-env-narrow", edit_usage_env_narrow),
    ("usage-claude-windows-narrow", edit_usage_claude_windows_narrow),
    ("usage-providers-narrow", edit_usage_providers_narrow),
    ("details-popover-narrow", edit_details_popover_narrow),
    ("question-rich-narrow", edit_question_rich_narrow),
    ("input-narrow", edit_input_narrow),
    ("english-narrow", edit_english_narrow),
    ("x-term-split-narrow", edit_x_term_split_narrow),
    ("preview-more-narrow", edit_preview_more_narrow),
    ("t3gap-family-phone", edit_t3gap_family_phone),
    ("profile-list", edit_profile_list),
    ("profile-duplicate", edit_profile_duplicate),
    ("profile-editor", edit_profile_editor),
    ("profile-invalid", edit_profile_invalid),
    ("profile-in-use", edit_profile_in_use),
    ("profile-narrow", edit_profile_narrow),
    ("profile-picker-composer", edit_profile_picker_composer),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if all(t1.count(pin) == count for pin, count in EXPECTED_COUNTS.items()):
        print("Pass 487: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    for pin, count in EXPECTED_COUNTS.items():
        assert t1.count(pin) == count, (pin, t1.count(pin))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 487 applied", size_bytes)


if __name__ == "__main__":
    main()
