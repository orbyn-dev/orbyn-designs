#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 489: reconcile 11 Batch G unmanaged-thread Beta frames in
artifacts/engineer-designs.html for app #2937 (merge 4856f16c6,
test/frames-unmanaged-thread) and normalise trailing '(Beta)' headings to
'<span class="sbb-label">Beta</span>'.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

APP_REF = "app #2937, merge 4856f16c6"
PIN = f"Pass 489 ({APP_REF}; normalise Beta chip)."
EXPECTED_COUNT = 11

GATE_TEST = "web/src/features/thread/composer/ComposerEngineGate.test.tsx"
DETAILS_TEST = "web/src/app/details.test.tsx"
ENGINE_NOTE_TEST = "web/src/features/cursorthread/EngineNote.test.tsx"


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


def normalise_beta(s, prefix, suffix=""):
    s = rep(s, " (Beta)</h2><p>Beta. ", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    tail = (suffix + " " if suffix else "") + PIN
    return rep(s, '</p><div class="stage">', f' {tail}</p><div class="stage">')


def edit_first_run(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-first-run: draws the notice with Continue and Choose another engine, "
        "dims Send, keeps the draft, and acknowledges on Continue\u2019 \u2014 verifies the "
        "\u201cBefore the first Kiro run\u201d notice (\u201cOrbyn cannot ask before Kiro acts.\u201d, "
        "no /sandbox/i), enabled Continue and Choose another engine (no Cancel), disabled Send, "
        "kept draft \u201cRun the tests.\u201d, unmanaged composer chrome (.composer-context Unmanaged + "
        "note, Auto model button with Unmanaged badge, and no Profile: or Permissions: button for "
        "managed: false), and Continue writing acknowledge and retrying startRun). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api and createCursorThreadMock)."
    return normalise_beta(s, prefix, suffix)


def edit_first_run_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-first-run-narrow: keeps the notice card and unmanaged context row "
        "layout in a 640 px window\u2019 \u2014 verifies at setViewportWidth(640) the "
        "\u201cBefore the first Kiro run\u201d notice, enabled Continue and Choose another engine, "
        "disabled Send, kept draft, unmanaged composer chrome, and expectNarrowNoticeCss() regex "
        "rules in cursorthread.css, composer.css, and base.css). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks stylesheet rules via regex rather than real-browser 640 px layout)."
    )
    return normalise_beta(s, prefix, suffix)


def edit_mode_refused(s):
    prefix = (
        f"Beta (jsdom and real-service E2E tested; jsdom: {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-mode-refused: refuses a saved Supervised mode with Orbyn's words "
        "and sends one turn without changing the saved mode\u2019 \u2014 verifies the "
        "\u201cKiro can\u2019t start in Supervised mode\u201d card, Orbyn\u2019s two refusal "
        "sentences and one-turn note (no /sandbox/i), enabled Run this thread without approvals and "
        "Choose another engine, disabled Send, kept draft, unmanaged composer chrome, and "
        "sendWithoutApprovals clearing the draft without calling patchThread; "
        "real-service E2E: app #2910 below). "
    )
    return normalise_beta(s, prefix)


def edit_mode_refused_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-mode-refused-narrow: keeps the Supervised refusal card layout in a "
        "640 px window\u2019 \u2014 verifies at setViewportWidth(640) the "
        "\u201cKiro can\u2019t start in Supervised mode\u201d card, enabled Run this thread without "
        "approvals and Choose another engine, disabled Send, unmanaged composer chrome, and "
        "expectNarrowNoticeCss()). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks stylesheet rules via regex rather than real-browser 640 px layout)."
    )
    return normalise_beta(s, prefix, suffix)


def edit_mode_refused_auto_edits(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-mode-refused-auto-edits: names Auto edits in the refusal card for a "
        "saved auto_edits mode and sends one turn without changing it\u2019 \u2014 verifies the "
        "\u201cKiro can\u2019t start in Auto edits mode\u201d heading (not \u201cAuto-accept edits\u201d), "
        "Orbyn\u2019s refusal sentences and one-turn note, enabled actions, disabled Send, kept draft, "
        "unmanaged composer chrome, and sendWithoutApprovals without calling patchThread). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api and createCursorThreadMock)."
    return normalise_beta(s, prefix, suffix)


def edit_mode_refused_auto_edits_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-mode-refused-auto-edits-narrow: keeps the Auto edits refusal card "
        "layout in a 640 px window\u2019 \u2014 verifies at setViewportWidth(640) the "
        "\u201cKiro can\u2019t start in Auto edits mode\u201d card, enabled actions, disabled Send, "
        "unmanaged composer chrome, and expectNarrowNoticeCss()). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks stylesheet rules via regex rather than real-browser 640 px layout)."
    )
    return normalise_beta(s, prefix, suffix)


def edit_run_without_failed(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-run-without-approvals-failed: shows the unreachable service alert "
        "above the card, keeps the card and draft, and lets the person press again\u2019 \u2014 "
        "verifies role=\"alert\" (.field-error.composer-error) reading "
        "\u201cCouldn't start the run. Can't reach the Orbyn service. Your message is kept.\u201d "
        "before the refusal card, no Retry button, disabled Send, kept draft, no patchThread call, "
        "and pressing Run this thread without approvals a second time retries sendWithoutApprovals). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api)."
    return normalise_beta(s, prefix, suffix)


def edit_run_without_failed_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-run-without-approvals-failed-narrow: keeps the unreachable error line "
        "above the refusal card in a 640 px window\u2019 \u2014 verifies at setViewportWidth(640) "
        "the .field-error.composer-error alert before the refusal card, enabled Run this thread without "
        "approvals, disabled Send, kept draft, unmanaged composer chrome, and expectNarrowNoticeCss()). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks stylesheet rules via regex rather than real-browser 640 px layout)."
    )
    return normalise_beta(s, prefix, suffix)


def edit_run_without_service_error(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-run-without-approvals-service-error: shows the service's own sentence "
        "above the card and keeps the refusal card and draft\u2019 \u2014 verifies role=\"alert\" "
        "(.field-error.composer-error) reading \u201cCouldn't start the run. kiro is turned off. "
        "Your message is kept.\u201d before the refusal card on 409 engine_disabled, no Retry button, "
        "enabled Run this thread without approvals, disabled Send, kept draft, no patchThread call, "
        "and pressing again retries sendWithoutApprovals). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api)."
    return normalise_beta(s, prefix, suffix)


def edit_run_without_service_error_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {GATE_TEST}, "
        "\u2018unmanaged-thread-run-without-approvals-service-error-narrow: keeps the service error "
        "line above the refusal card in a 640 px window\u2019 \u2014 verifies at setViewportWidth(640) "
        "the .field-error.composer-error alert before the refusal card, enabled Run this thread without "
        "approvals, disabled Send, kept draft, unmanaged composer chrome, and expectNarrowNoticeCss()). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks stylesheet rules via regex rather than real-browser 640 px layout)."
    )
    return normalise_beta(s, prefix, suffix)


def edit_details(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {DETAILS_TEST}, "
        "\u2018unmanaged-thread-details: shows the Engine row with the acknowledged Orbyn sentence "
        "before Open in an outside editor, and no approvals row\u2019, and "
        f"{ENGINE_NOTE_TEST}, "
        "\u2018unmanaged-thread-details: uses Orbyn's own reason for another engine the service has a "
        "notice for\u2019 alongside \u2018lets the safety sentence wrap and keeps its full text as the "
        "title\u2019; built difference: EngineNote.tsx passes subWrap={notice?.acknowledged === true}, "
        "so the acknowledged sentence renders with small.wrap (-webkit-line-clamp: 3; white-space: normal "
        "at 190 px max-width in detailsCard.css) and a title tooltip rather than single-line ellipsis "
        "without tooltip as described below). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; css: false checks detailsCard.css rules via regex)."
    )
    return normalise_beta(s, prefix, suffix)


EDITS = [
    ("unmanaged-thread-first-run", edit_first_run),
    ("unmanaged-thread-first-run-narrow", edit_first_run_narrow),
    ("unmanaged-thread-mode-refused", edit_mode_refused),
    ("unmanaged-thread-mode-refused-narrow", edit_mode_refused_narrow),
    ("unmanaged-thread-mode-refused-auto-edits", edit_mode_refused_auto_edits),
    ("unmanaged-thread-mode-refused-auto-edits-narrow", edit_mode_refused_auto_edits_narrow),
    ("unmanaged-thread-run-without-approvals-failed", edit_run_without_failed),
    ("unmanaged-thread-run-without-approvals-failed-narrow", edit_run_without_failed_narrow),
    ("unmanaged-thread-run-without-approvals-service-error", edit_run_without_service_error),
    ("unmanaged-thread-run-without-approvals-service-error-narrow", edit_run_without_service_error_narrow),
    ("unmanaged-thread-details", edit_details),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == EXPECTED_COUNT:
        print("Pass 489: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    assert t1.count(PIN) == EXPECTED_COUNT, (PIN, t1.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 489 applied", size_bytes)


if __name__ == "__main__":
    main()
