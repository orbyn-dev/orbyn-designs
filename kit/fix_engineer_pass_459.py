#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 459: label 14 verified chipless built frames on Page 1 as Beta, citing exact
jsdom tests from orbyn-engineering origin/main (36b1efe77) and honest caveats.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 459 (app origin/main 36b1efe77; thread failures, limits and usage Beta labels)."
DRY = "--dry-run" in sys.argv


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


def mark_beta(s, prefix):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix + " ")
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


t = open(P1, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 459: already applied")
    sys.exit(0)

FRAMES = [
    (
        "thread-run-no-reply",
        "Beta (jsdom-tested; web/src/features/thread/items.test.tsx, "
        "‘thread-run-no-reply, thread-run-no-reply-narrow: the run card says Run failed with the core's no-reply sentence "
        "and Resend, the line above the composer repeats it with Dismiss error, and neither has Retry or an error-code pill’). "
        "Not asserted: layout, pixels and colour (jsdom).",
    ),
    (
        "thread-run-no-reply-narrow",
        "Beta (jsdom-tested; web/src/features/thread/items.test.tsx, "
        "‘thread-run-no-reply, thread-run-no-reply-narrow: the run card says Run failed with the core's no-reply sentence "
        "and Resend, the line above the composer repeats it with Dismiss error, and neither has Retry or an error-code pill’). "
        "Not asserted: layout, narrow column width (420 px), pixels and colour (jsdom).",
    ),
    (
        "thread-run-session-lost",
        "Beta (jsdom-tested; web/src/features/thread/items.test.tsx, "
        "‘thread-run-session-lost, thread-run-session-lost-narrow: the run card says Run failed with the lost-conversation sentence "
        "and Resend, the line above the composer repeats it with Dismiss error, and neither has Retry or an error-code pill’). "
        "Not asserted: layout, pixels and colour (jsdom).",
    ),
    (
        "thread-run-session-lost-narrow",
        "Beta (jsdom-tested; web/src/features/thread/items.test.tsx, "
        "‘thread-run-session-lost, thread-run-session-lost-narrow: the run card says Run failed with the lost-conversation sentence "
        "and Resend, the line above the composer repeats it with Dismiss error, and neither has Retry or an error-code pill’). "
        "Not asserted: layout, narrow column width (420 px), pixels and colour (jsdom).",
    ),
    (
        "thread-background-stopped-many",
        "Beta (jsdom-tested; web/src/features/thread/ThreadStates.test.tsx, "
        "‘thread-background-stopped-many, thread-background-stopped-many-narrow: lists five tasks one row each in the order the "
        "engine reported them, with no grouping or count, and a task with no description shows its type alone’). "
        "Not asserted: layout, pixels and colour (jsdom).",
    ),
    (
        "thread-background-stopped-many-narrow",
        "Beta (jsdom-tested; web/src/features/thread/ThreadStates.test.tsx, "
        "‘thread-background-stopped-many, thread-background-stopped-many-narrow: lists five tasks one row each in the order the "
        "engine reported them, with no grouping or count, and a task with no description shows its type alone’). "
        "Not asserted: layout, narrow column width (420 px), ellipsis truncation, pixels and colour (jsdom).",
    ),
    (
        "thread-details-limit-near",
        "Beta (jsdom-tested; web/src/features/thread/details/DetailsRows.test.tsx, "
        "‘thread-details-limit-near, thread-details-limit-reached: shows every limit window in the same ink: 18% left and 0% left are not amber’). "
        "Not asserted: real-service run, popover geometry, pixels and colour beyond no amber/error class (jsdom).",
    ),
    (
        "thread-details-limit-reached",
        "Beta (jsdom-tested; web/src/features/thread/details/DetailsRows.test.tsx, "
        "‘thread-details-limit-near, thread-details-limit-reached: shows every limit window in the same ink: 18% left and 0% left are not amber’). "
        "Not asserted: real-service run, popover geometry, pixels and colour beyond no amber/error class (jsdom).",
    ),
    (
        "usage-claude-windows-near",
        "Beta (jsdom-tested; web/src/features/usage/UsagePage.test.tsx, "
        "‘usage-claude-windows-near, usage-claude-windows-reached: shows a Codex window with its percentage and reset time, neutral at the cap and never amber’). "
        "Not asserted: real-service run, pixels and colour beyond no amber class (jsdom).",
    ),
    (
        "usage-claude-windows-reached",
        "Beta (jsdom-tested; web/src/features/usage/UsagePage.test.tsx, "
        "‘usage-claude-windows-near, usage-claude-windows-reached: shows a Codex window with its percentage and reset time, neutral at the cap and never amber’). "
        "Not asserted: real-service run, pixels and colour beyond no amber class (jsdom).",
    ),
    (
        "usage-providers",
        "Beta (jsdom-tested; web/src/features/usage/UsagePage.test.tsx, "
        "‘usage-providers, usage-providers-unsupported: gives each provider a Not reported row with its tile and why, under one intro’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "usage-providers-unsupported",
        "Beta (jsdom-tested; web/src/features/usage/UsagePage.test.tsx, "
        "‘usage-providers, usage-providers-unsupported: gives each provider a Not reported row with its tile and why, under one intro’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "usage-env-filter",
        "Beta (jsdom-tested; web/src/features/usage/UsageEnv.test.tsx, "
        "‘usage-env-filter: the environment filter comes first, offers This computer and names Other computers as not in the beta’, "
        "‘usage-env-filter: the provider filter lists only engines found on this computer’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "usage-env-stale",
        "Beta (jsdom-tested; web/src/features/usage/UsageEnv.test.tsx, "
        "‘usage-env-stale: a scan from days ago keeps the figures, dims them and says how old they are’, "
        "‘usage-env-stale: Scan again recomputes the figures and the dimming goes’). "
        "Not asserted: real-service run, pixels and colour beyond data-stale and no amber/warn class (jsdom).",
    ),
]

for fid, prefix in FRAMES:
    t = edit_doc(t, fid, lambda s, p=prefix: mark_beta(s, p))

assert t.count(PIN) == len(FRAMES), (t.count(PIN), len(FRAMES))
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16.6e6, "page 1 size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t)
print("Pass 459 applied", len(t.encode("utf-8")))
