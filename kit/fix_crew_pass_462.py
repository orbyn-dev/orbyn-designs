#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 462: label 10 verified built+tested frames in artifacts/crew-designs.html as Beta
(crew-map-many, route-log, route-log-none, approval-expired, approval-decided, review-overdue,
review-comment, review-revert, review-reverted, review-revert-dependents), following crew-designs.html's
caption-prefix convention and citing exact tests from orbyn-engineering origin/main (225675373).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
PIN = "Pass 462 (app origin/main 225675373; Crew map-many, route-log, held approvals and M31 review actions Beta)."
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


def mark_crew_beta(s, prefix):
    s = rep(s, "</h2><p>", "</h2><p>" + prefix + " ")
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


t = open(CD, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 462: already applied")
    sys.exit(0)

FRAMES = [
    (
        "crew-map-many",
        "Beta for the nested list past eight workers (jsdom-tested; web/src/features/crew/map/map.test.tsx, "
        "‘is a list past eight workers even in a wide panel (crew-map-many)’). Grouping, search, filters and the Map/List toggle stay Planned. "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "route-log",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/approvals/route.frames.test.tsx, "
        "‘lists a routed task with the engine chosen, three sample paths and the class that allowed it (route-log)’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "route-log-none",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/approvals/route.frames.test.tsx, "
        "‘lists a routing with no engine allowed in amber, with the version of crew.json that made it (route-log-none)’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "approval-expired",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/approvals/held.test.tsx, "
        "‘expired: neutral, nothing ran, only Close, and the counts drop (approval-expired)’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "approval-decided",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/approvals/held.test.tsx, "
        "‘already decided: says who and what, neutral, only Close, and the counts drop (approval-decided)’, "
        "‘sends what the shell returned in x-orbyn-confirm, once, and shows it nowhere (approval-decided)’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "review-overdue",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/review/reviewActions.test.tsx, "
        "‘M31: review-overdue: an overdue merge carries the same three actions as the others’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "review-comment",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/review/reviewActions.test.tsx, "
        "‘M31: review-comment: the text becomes a fix brief, sent with the merge commit, and the dialog closes on the result’, "
        "‘M31: review-comment: a refused comment stays in the dialog with the service's sentence and the text kept, and can be sent again’, "
        "‘M31: review-comment: Cancel sends nothing’; web/src/features/crew/autopilot/review/reviewFields.test.tsx, "
        "‘M31: review-comment: the brief Crew will write is the service's own preview of the text, and the comment is sent unchanged’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "review-revert",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/review/reviewActions.test.tsx, "
        "‘M31: review-revert: names what it reverts and what sits on top, then opens the revert with the merge commit’, "
        "‘M31: review-revert: a revert the service refuses stays in the dialog with its sentence’; "
        "web/src/features/crew/autopilot/review/reviewFields.test.tsx, "
        "‘M31: review-revert: the reason is optional, trimmed and sent in the revert body’, "
        "‘M31: review-revert: the cost row reads Not measured while the revert check has no estimate, and never the task's own cost’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "review-reverted",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/review/reviewFields.test.tsx, "
        "‘M31: review-reverted: a reverted merge stays below what waits, with who reverted it, why, and a link to the revert’, "
        "‘M31: review-reverted: Propose a check stays Planned and nothing offers a second answer on a merge that is already reverted’, "
        "‘M31: review-reverted: the Reverted filter lists only the reverted merges’). Propose a check stays Planned. "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "review-revert-dependents",
        "Beta (jsdom-tested; web/src/features/crew/autopilot/review/reviewFields.test.tsx, "
        "‘M31: review-revert-dependents: while a later merge depends, Revert this one alone is held with the reason and Revert both together sends the scope’, "
        "‘M31: review-revert-dependents: a refusal of the together revert stays in the dialog with its sentence’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
]

for fid, prefix in FRAMES:
    t = edit_doc(t, fid, lambda s, p=prefix: mark_crew_beta(s, p))

assert t.count(PIN) == len(FRAMES), (t.count(PIN), len(FRAMES))
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16.6e6, "crew-designs size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(CD, "w", encoding="utf-8", newline="").write(t)
print("Pass 462 applied", len(t.encode("utf-8")))
