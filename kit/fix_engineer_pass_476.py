#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 476: update 24 frames in artifacts/engineer-designs.html for
app #2900 (merge 4589ed798, Batch C jsdom + CSS rule tests),
app #2902 (merge 398e0457f, narrow-forge Playwright E2E), and
app #2907 (merge d6d08a5fa, diff-staging E17 Playwright E2E).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2900 = "Pass 476 (app #2900, merge 4589ed798)."
PIN_2902 = "Pass 476 (app #2902, merge 398e0457f)."
PIN_2907_STAGED = "Pass 476 (app #2907, merge d6d08a5fa, real E2E for staged hunk controls)."
PIN_2907_PARTIAL = "Pass 476 (app #2907, merge d6d08a5fa, real E2E for partly staged hunk controls)."


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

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
    m = re.findall(r'<section id="%s">.*?</section>' % i, t, re.S)
    assert len(m) == 1, (i, len(m))
    return m[0]


def edit_doc(t, i, fn):
    o = sec(t, i)
    s = fn(o)
    assert bal(s) == 0, i
    return t.replace(o, s)


def append_pin(s, pin):
    return rep(s, '</p><div class="stage">', " " + pin + '</p><div class="stage">')


def edit_chipless_2900(s, prefix):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s, PIN_2900)


BATCH_C_FRAMES = [
    (
        "install-running",
        "web/src/features/settings/providers/ProviderInstalls.test.tsx",
        "‘install-running: shows the running installer's command and lines, says it cannot be stopped and offers no cancel’",
        "Not asserted: real-service run, update timeout, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "install-done",
        "web/src/features/settings/providers/ProviderInstalls.test.tsx",
        "‘install-done: says the new version and how long it took, with the installer's lines, when the update finished’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "install-failed",
        "web/src/features/settings/providers/ProviderInstalls.test.tsx",
        "‘install-failed: names the failure and the old version, marks the installer's last line, and offers Try again and Copy details’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom; red failure styling checked only via .bad class).",
    ),
    (
        "install-vendor",
        "web/src/features/settings/providers/ProviderInstalls.test.tsx",
        "‘install-vendor: sends an engine that is not installed to the vendor's own page and installs nothing’",
        "Not asserted: real-service run, external browser navigation, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "install-remove-blocked",
        "web/src/features/settings/providers/ProviderModels.test.tsx",
        "‘install-remove-blocked: says which thread runs on the engine and offers it, instead of a Remove that would fail’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "install-remove",
        "web/src/features/settings/providers/ProviderModels.test.tsx",
        "‘install-remove: asks once, in the design's words, before removing an engine’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "install-registry",
        "web/src/features/settings/providers/ProviderViews.test.tsx",
        "‘install-registry: lists binary, npx, and uvx registry agents, installs only the row's method, and refuses removal while a thread runs’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "redact-settings-narrow",
        "web/src/features/settings/narrowFrames.test.tsx",
        "‘redact-settings-narrow: keeps every Secrets row, switch and Manage reachable at 320/520/640 px’ and "
        "‘redact-settings-narrow: stacks the settings shell below 600 px and declares single-line ellipsis on switch descriptions’",
        "Not asserted: real-browser layout, visual ellipsis truncation, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in pages.css and Secrets.css via regex).",
    ),
    (
        "usage-env-details",
        "web/src/features/usage/UsageEnv.test.tsx",
        "‘usage-env-details: Details lists each engine's folder, read count, unreadable count and no-history status while excluding no-history engines from totals’",
        "Not asserted: real-service run, pixels, colours, rendered CSS layout/motion (jsdom; Copy details button is not rendered in the built component).",
    ),
    (
        "usage-env-narrow",
        "web/src/features/usage/narrowFrames.test.tsx",
        "‘usage-env-narrow: keeps the environment filter, periods, scan line, totals, chart and model table reachable at 640 px’ and "
        "‘usage-env-narrow: wraps filters and scan status and stacks chart above providers in usage.css’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in usage.css via regex).",
    ),
    (
        "usage-claude-windows-narrow",
        "web/src/features/usage/narrowFrames.test.tsx",
        "‘usage-claude-windows-narrow: shows Claude Code Not reported and Codex Weekly limit at 640 px’ and "
        "‘usage-claude-windows-narrow: narrows the limit grid and bar minimum below 700 px in usage.css’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in usage.css via regex).",
    ),
    (
        "usage-providers-narrow",
        "web/src/features/usage/narrowFrames.test.tsx",
        "‘usage-providers-narrow: lists other providers with tiles, No supported route yet and Not reported at 640 px’ and "
        "‘usage-providers-narrow: hides the Reported by each engine intro below 700 px and keeps the provider row grid in usage.css’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in usage.css via regex).",
    ),
    (
        "settings-account-gate-off",
        "web/src/features/settings/accountEntry.test.tsx",
        "‘settings-account-gate-off: hides Account from the Settings list while accounts are off and shows General with no disabled item’",
        "Not asserted: sidebar footer, real-service run, pixels, colours, rendered CSS layout/motion (jsdom).",
    ),
    (
        "preview-more-narrow",
        "web/src/features/panels/browser/BrowserPanel.more.test.tsx",
        "‘preview-more-narrow: opens the More menu and Appearance submenu in a 320 px viewport with viewport-clamped CSS’",
        "Not asserted: real-browser 320 px layout, anchoring geometry, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in base.css via regex).",
    ),
    (
        "runpage-narrow",
        "web/src/features/crew/runpage/RunPageFrames.test.tsx",
        "‘runpage-narrow: renders the single-column Run page with Save as file and Copy PR comment, Checks, Signed proof and Findings at 640 px, and declares column stacking in CSS’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in runpage.css via regex).",
    ),
    (
        "english-narrow",
        "web/src/features/panels/terminal/input/TerminalInput.test.tsx",
        "‘english-narrow: detects a sentence in Suggest mode, routes to the engine, lets Esc keep it in the shell, and declares wrap CSS at 640 px’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in terminalInput.css via regex).",
    ),
    (
        "input-narrow",
        "web/src/features/panels/terminal/input/TerminalInput.test.tsx",
        "‘input-narrow: opens the full-width completions listbox for a command and declares wrap and popup width rules in CSS at 640 px’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in terminalInput.css via regex).",
    ),
    (
        "x-term-split-narrow",
        "web/src/features/panels/terminal/TerminalDrawerBody.test.tsx",
        "‘x-term-split-narrow: keeps two horizontal panes with Split pane, Maximise and Collapse controls and equal-share CSS at 640 px’",
        "Not asserted: real-browser 640 px layout, xterm line clipping, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in panelTabs.css and thread-home.css via regex).",
    ),
    (
        "welcome-agents-narrow",
        "web/src/features/onboarding/WelcomeWizard.test.tsx",
        "‘welcome-agents-narrow: renders Step 1 agents with Ready, Copy command and ACP registry, and declares the 640 px layout rules in onboarding.css’",
        "Not asserted: real-browser 640 px layout, pixels, colours, rendered CSS layout/motion (jsdom css: false checks stylesheet rules in onboarding.css via regex).",
    ),
]


def format_2900_prefix(test_file, titles, caveat):
    return f"Beta (jsdom-tested; app #2900, merge 4589ed798, {test_file}, {titles}). {caveat} "


def edit_preview_more_window(s):
    s = rep(s, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>')
    prefix = format_2900_prefix(
        "web/src/features/panels/browser/BrowserPanel.menu.test.tsx",
        "‘preview-more-window: offers Open in separate window in the More menu and strip when a shell is attached, posts popout, and renders the tab in PreviewWindow with no Planned placeholder tab’",
        "Not asserted: real desktop window popout/close, pixels, colours, rendered CSS layout/motion (jsdom).",
    )
    s = rep(
        s,
        "<p>Waits on an app PR (the browser panel’s separate-window item): ",
        "<p>" + prefix,
    )
    return append_pin(s, PIN_2900)


def edit_palette_prs_narrow(s):
    prefix = (
        "Beta (real-browser tested; app #2902, merge 398e0457f, web/e2e/real/narrow-forge.spec.ts, "
        "‘palette-prs-narrow: command palette width, truncated PR title, whole #number at row end, "
        "and no horizontal overflow at 640 px’, verifying 576 px .palette width at 640×700 vs the design’s 560 px, "
        "ellipsis truncation on the long PR title, whole #142 on one line at row end, and zero horizontal overflow "
        "against real orbynd and stand-in gh). Not asserted: pixels, colours, motion. "
    )
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s, PIN_2902)


def edit_t3gap_linked_pr_phone(s):
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "‘t3gap-linked-pr-phone: renders Change breakdown and Linked threads below the tabs for both linked and unlinked pull requests’).",
        "‘t3gap-linked-pr-phone: renders Change breakdown and Linked threads below the tabs for both linked and unlinked pull requests’; "
        "app #2902, merge 398e0457f, web/e2e/real/narrow-forge.spec.ts, "
        "‘t3gap-linked-pr-phone: Change breakdown and Linked threads stack in a single column below tabs with no horizontal overflow at 390×844’, "
        "verifying single-column .pull-cols, stacked Change breakdown and Linked threads cards below the tabs, and zero horizontal overflow "
        "at 390×844 against real orbynd and stand-in gh).",
    )
    s = rep(
        s,
        "Caveats: mocked pullsApi.* (not live orbynd); jsdom with css: false checks DOM order only, not single-column CSS stacking or overflow.",
        "Caveats: jsdom test mocked pullsApi.*; real E2E runs against real orbynd with stand-in gh; pixels, colours and motion not asserted.",
    )
    return append_pin(s, PIN_2902)


def edit_hunk_revert_staged(s):
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "‘hunk-revert-staged: a line editor opened before the hunk was staged closes when the staging update arrives and saves nothing’).",
        "‘hunk-revert-staged: a line editor opened before the hunk was staged closes when the staging update arrives and saves nothing’; "
        "app #2907, merge d6d08a5fa, web/e2e/real/diff-staging.spec.ts, "
        "‘E17: staged and partly staged hunks disable hunk edits with tooltips while unstaged hunks stay editable’, "
        "verifying hunk_staging: [\"staged\", \"none\"] from real orbynd, Revert hunk and Edit a line disabled with staged tooltip/aria-description, "
        "Copy hunk enabled, no Edit this line buttons or PUT writes on the staged hunk, and the unstaged hunk staying editable).",
    )
    return append_pin(s, PIN_2907_STAGED)


def edit_hunk_revert_partial(s):
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "‘hunk-revert-staged: two hunks of one file each take their own state’).",
        "‘hunk-revert-staged: two hunks of one file each take their own state’; "
        "app #2907, merge d6d08a5fa, web/e2e/real/diff-staging.spec.ts, "
        "‘E17: staged and partly staged hunks disable hunk edits with tooltips while unstaged hunks stay editable’, "
        "verifying hunk_staging: [\"partial\"] from real orbynd disables Revert hunk and Edit a line with partly-staged tooltip/aria-description "
        "and omits Edit this line while Copy hunk stays enabled and zero PUT writes occur).",
    )
    return append_pin(s, PIN_2907_PARTIAL)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if (
        PIN_2900 in t1
        and PIN_2902 in t1
        and PIN_2907_STAGED in t1
        and PIN_2907_PARTIAL in t1
    ):
        print("Pass 476: already applied")
        sys.exit(0)

    for fid, test_file, titles, caveat in BATCH_C_FRAMES:
        prefix = format_2900_prefix(test_file, titles, caveat)
        t1 = edit_doc(t1, fid, lambda s, p=prefix: edit_chipless_2900(s, p))

    t1 = edit_doc(t1, "preview-more-window", edit_preview_more_window)
    t1 = edit_doc(t1, "palette-prs-narrow", edit_palette_prs_narrow)
    t1 = edit_doc(t1, "t3gap-linked-pr-phone", edit_t3gap_linked_pr_phone)
    t1 = edit_doc(t1, "hunk-revert-staged", edit_hunk_revert_staged)
    t1 = edit_doc(t1, "hunk-revert-partial", edit_hunk_revert_partial)

    assert t1.count(PIN_2900) == 20, t1.count(PIN_2900)
    assert t1.count(PIN_2902) == 2, t1.count(PIN_2902)
    assert t1.count(PIN_2907_STAGED) == 1, t1.count(PIN_2907_STAGED)
    assert t1.count(PIN_2907_PARTIAL) == 1, t1.count(PIN_2907_PARTIAL)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 476 applied", size_bytes)


if __name__ == "__main__":
    main()
