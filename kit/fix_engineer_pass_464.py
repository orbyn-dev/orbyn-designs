#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 464: update device-agent-panel-waiting and device-agent-panel-answered with Eng 4's H27 step 1
real-service browser spec evidence (app #2870, merge 60e01df5c) and record the #2747 / #2867
null-reset ruling and jsdom test on usage-claude-windows-near. Page 1 only.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 464 (app origin/main 60e01df5c; H27 step 1 real spec #2870 and #2747 null-reset ruling #2867)."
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


t = open(P1, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 464: already applied")
    sys.exit(0)

OLD_VITEST = "Vitest only: no real spec exists for the card."

t = edit_doc(
    t,
    "device-agent-panel-waiting",
    lambda s: rep(
        rep(
            s,
            OLD_VITEST,
            "Also real-browser tested on the box (app #2870, merge 60e01df5c, web/e2e/real/agent-access-requests.spec.ts, "
            "‘shows count 1 on the unselected Devices tab, draws the card above devices, and Deny clears both’, "
            "‘keeps the switch off with the service's refusal reason and refuses agent device requests’).",
        ),
        '</p><div class="stage">',
        " " + PIN + '</p><div class="stage">',
    ),
)

t = edit_doc(
    t,
    "device-agent-panel-answered",
    lambda s: rep(
        rep(
            s,
            OLD_VITEST,
            "Also real-browser tested on the box (app #2870, merge 60e01df5c, web/e2e/real/agent-access-requests.spec.ts, "
            "‘shows count 1 on the unselected Devices tab, draws the card above devices, and Deny clears both’, "
            "‘Allow once answers the waiting request, clears the card and tab count, and stores no thread grant’, "
            "‘Allow for this thread answers the waiting request, clears the card and tab count, and stores a thread grant’).",
        ),
        '</p><div class="stage">',
        " " + PIN + '</p><div class="stage">',
    ),
)

t = edit_doc(
    t,
    "usage-claude-windows-near",
    lambda s: rep(
        s,
        '</p><div class="stage">',
        " When resets_at is null, the reset sub-line and clock are omitted with no placeholder text "
        "(Designer ruling #2747; app #2867, merge be7cbbec7, web/src/features/usage/UsagePage.test.tsx, "
        "‘#2747: omits reset sub-line, reset clock, and placeholder text when resets_at is null’). "
        + PIN
        + '</p><div class="stage">',
    ),
)

assert t.count(PIN) == 3, t.count(PIN)
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16.6e6, "page 1 size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t)
print("Pass 464 applied", len(t.encode("utf-8")))
