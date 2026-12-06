#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 461: label the final 19 genuinely unlabelled tested frames on Page 1 as Beta
(secrets, settings, welcome, thread and chat/terminal), citing exact jsdom tests from
orbyn-engineering origin/main (ebcf5f10f).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 461 (app origin/main ebcf5f10f; secrets, settings, welcome, thread and chat/terminal Beta labels)."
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
    print("Pass 461: already applied")
    sys.exit(0)

FRAMES = [
    (
        "redact-manage-projects",
        "Beta (jsdom-tested; web/src/features/settings/secrets/Secrets.test.tsx, "
        "‘redact-manage-projects, redact-off-project: lists projects with their state, warns before turning one off and turns it back on plainly’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "redact-off-project",
        "Beta (jsdom-tested; web/src/features/settings/secrets/Secrets.test.tsx, "
        "‘redact-manage-projects, redact-off-project: lists projects with their state, warns before turning one off and turns it back on plainly’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "redact-pattern-menu",
        "Beta (jsdom-tested; web/src/features/settings/secrets/Secrets.test.tsx, "
        "‘redact-pattern-menu, redact-pattern-remove: edits a pattern from its menu and removes one after asking’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "redact-pattern-remove",
        "Beta (jsdom-tested; web/src/features/settings/secrets/Secrets.test.tsx, "
        "‘redact-pattern-menu, redact-pattern-remove: edits a pattern from its menu and removes one after asking’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-search",
        "Beta (jsdom-tested; web/src/features/settings/settingsSearch.test.tsx, "
        "‘s-search: finds a specific label regardless of word order and excludes desktop controls on web’). "
        "Not asserted: real-service run, highlight colour and pixels (jsdom).",
    ),
    (
        "s-x-acp-registry",
        "Beta (jsdom-tested; web/src/features/settings/providers/ProviderViews.test.tsx, "
        "‘s-x-acp-registry, s-x-acp-states: says in each row what it installs with and what that downloads’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-maint-delete",
        "Beta (jsdom-tested; web/src/features/settings/sections/ReferenceSurfaces.test.tsx, "
        "‘s-x-maint-delete, s-x-worktrees-delete: asks before deleting old files, names what goes with the service's counts and sizes, and runs the cleanup only on confirm’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-worktrees-delete",
        "Beta (jsdom-tested; web/src/features/settings/sections/ReferenceSurfaces.test.tsx, "
        "‘s-x-maint-delete, s-x-worktrees-delete: asks before deleting old files, names what goes with the service's counts and sizes, and runs the cleanup only on confirm’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-maint-processes-empty",
        "Beta (jsdom-tested; web/src/features/settings/maintenance/MaintenanceStates.test.tsx, "
        "‘s-x-maint-stop-confirm, s-x-maint-processes-empty: lists running processes with a red Stop that asks first, and says when there are none’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-maint-stop-confirm",
        "Beta (jsdom-tested; web/src/features/settings/maintenance/MaintenanceStates.test.tsx, "
        "‘s-x-maint-stop-confirm, s-x-maint-processes-empty: lists running processes with a red Stop that asks first, and says when there are none’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-task-webhook",
        "Beta (jsdom-tested; web/src/features/settings/scheduled-tasks/ScheduledTasks.test.tsx, "
        "‘s-x-task-webhook, s-x-task-webhook-created: shows the stored webhook address as configured, and the full address with Copy only right after it is regenerated’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "s-x-task-webhook-created",
        "Beta (jsdom-tested; web/src/features/settings/scheduled-tasks/ScheduledTasks.test.tsx, "
        "‘s-x-task-webhook, s-x-task-webhook-created: shows the stored webhook address as configured, and the full address with Copy only right after it is regenerated’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "thread-details-reading",
        "Beta (jsdom-tested; web/src/app/details.frames.test.tsx, "
        "‘thread-details-reading: in the Reading layout Details opens the card as a popover, filled while open, with the card's rows’). "
        "Not asserted: real-service run, popover geometry, pixels and colour (jsdom).",
    ),
    (
        "thread-prs-focus-closed",
        "Beta (jsdom-tested; web/src/features/thread/PullChip.test.tsx, "
        "‘thread-prs-focus, thread-prs-focus-closed: Enter on the chip puts focus on the first row, Tab reaches its Watch switch, and Escape closes the popover with focus back on the chip, not pressed’). "
        "Not asserted: real-service run, focus-ring pixels and colour (jsdom).",
    ),
    (
        "welcome-add-project",
        "Beta (jsdom-tested; web/src/features/onboarding/WelcomeWizard.test.tsx, "
        "‘welcome-add-project, welcome-add-project-added: keeps Continue off until a project is added, then lists it under Added and drops Skip for now’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "welcome-add-project-added",
        "Beta (jsdom-tested; web/src/features/onboarding/WelcomeWizard.test.tsx, "
        "‘welcome-add-project, welcome-add-project-added: keeps Continue off until a project is added, then lists it under Added and drops Skip for now’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "x-chat-streaming",
        "Beta (jsdom-tested; web/src/features/thread/composer/Composer.test.tsx, "
        "‘x-chat-streaming, x-phone-stream: a running turn shows Stop in place of Send, and Stop cancels that run’). "
        "Not asserted: real-service run, phone layout, offline queue banner, pixels and colour (jsdom).",
    ),
    (
        "x-phone-stream",
        "Beta (jsdom-tested; web/src/features/thread/composer/Composer.test.tsx, "
        "‘x-chat-streaming, x-phone-stream: a running turn shows Stop in place of Send, and Stop cancels that run’). "
        "Not asserted: real-service run, phone layout, offline queue banner, pixels and colour (jsdom).",
    ),
    (
        "x-term-split-menu",
        "Beta (jsdom-tested; web/src/features/panels/terminal/TerminalDrawerBody.test.tsx, "
        "‘x-term-split-menu, x-term-split-max: keeps the direction of a group that is split already and stops at four panes’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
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
print("Pass 461 applied", len(t.encode("utf-8")))
