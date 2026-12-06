#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 473 (app origin/main 835340110; app #2890): update 13 Page 1 Beta captions
in artifacts/engineer-designs.html for F68 Forgejo templates and non-GitHub issue
writes real-browser E2E citations and honest stand-in caveats.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 473 (app origin/main 835340110; F68 Forgejo templates and non-GitHub issue writes real E2E, app #2890)."
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/issue-pages-non-github-writes.spec.ts"
T_FORGEJO_DOT = (
    "‘#2396 Forgejo .forgejo/issue_template/*.md loads markdown templates, "
    "skips .yml forms, and creates an issue without merging labels’"
)
T_GITEA_FALLBACK = (
    "‘#2396 Forgejo .gitea/issue_template/*.md fallback asks before replacing "
    "user text, and no folder hides Template’"
)
T_TITLE = "‘Edit title pencil saves a title-only update across Forgejo, GitLab, Linear, and Azure DevOps’"
T_REACTIONS = (
    "‘Reaction bar adds reactions on Forgejo, GitLab, and Linear, and refuses "
    "work-item reactions on Azure DevOps without writing’"
)
T_FORGEJO_GITLAB = (
    "‘Description edit, comment, and state close/reopen writes work end-to-end on Forgejo and GitLab pages’"
)
T_LINEAR_AZURE = (
    "‘Description edit, comment, and state transition writes work end-to-end on Linear and Azure DevOps pages’"
)

CAVEAT = (
    "Stand-in caveats: Chromium against a real orbynd with local tracker stand-ins via "
    "ORBYN_E2E_TRACKER_ORIGIN_* (no live hosted tracker), ORBYN_E2E_MEMORY_CREDENTIALS=1 "
    "(no live keychain), and builtUi: false."
)
REACTIONS_CAVEAT = (
    "Stand-in caveats: Chromium against a real orbynd with local tracker stand-ins via "
    "ORBYN_E2E_TRACKER_ORIGIN_* (no live hosted tracker), ORBYN_E2E_MEMORY_CREDENTIALS=1 "
    "(no live keychain), and builtUi: false (comment reactions and removing reactions are not exercised in #2890)."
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


def append_pin(s):
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


def edit_issue_write_new_template(s):
    s = rep(
        s,
        "Forgejo’s files are not read yet and Azure DevOps has no source, so both answer [].",
        "Forgejo reads .forgejo/issue_template/*.md and .gitea/issue_template/*.md "
        "(skipping .yml forms) and hides Template when no folder exists; Azure DevOps "
        "still has no template source and answers [].",
    )
    s = rep(
        s,
        "Not observed against a real tracker.",
        f"Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_DOT} and {T_GITEA_FALLBACK}. {CAVEAT}",
    )
    return append_pin(s)


def edit_issue_create_template_picker(s):
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    s = rep(
        s,
        "Not observed against a real tracker. Not for the beta: templates on Forgejo "
        "(its template files are not read yet) and Azure DevOps (no source); those trackers draw no Template field.",
        f"Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_DOT} and {T_GITEA_FALLBACK} "
        "(Forgejo reads .forgejo/issue_template/*.md and .gitea/issue_template/*.md and hides Template "
        f"when no folder exists; Azure DevOps still has no template source and draws no Template field). {CAVEAT}",
    )
    return append_pin(s)


def edit_issue_create_template_none(s):
    s = rep(
        s,
        "so a person on Forgejo, Azure DevOps or a GitHub repository without a templates folder sees the plain form — "
        "Tracker, Title, Description, and the label and people rows only where the tracker offers them "
        "(Forgejo does not yet, so none here).",
        "so a person on Azure DevOps (which still has no template source) or a Forgejo or GitHub repository "
        "without a templates folder sees the plain form — Tracker, Title, Description, and the label and people "
        "rows only where the tracker offers them.",
    )
    s = rep(
        s,
        "Not observed against a real tracker.",
        f"Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_DOT} and {T_GITEA_FALLBACK} "
        "(Forgejo reads .forgejo/issue_template/*.md and .gitea/issue_template/*.md and hides Template "
        f"when no folder exists; Azure DevOps still has no template source). {CAVEAT}",
    )
    return append_pin(s)


def edit_issue_write_new(s):
    s = rep(
        s,
        "A tracker with no label and people list (GitLab, Forgejo, Azure DevOps and Linear answer 422 "
        "“… issue edits arrive in a later update.”) gets the dialog without the two rows, "
        "as issue-write-new-template draws on GitLab.",
        "A tracker with no label and people list gets the dialog without the two rows, "
        "as issue-write-new-template draws on GitLab (GitLab, Forgejo, Azure DevOps, and Linear "
        "now support issue writes and edits, verified against stand-ins).",
    )
    s = rep(
        s,
        "Not covered: other trackers (they need a keychain token), a refused create, an unknown outcome. "
        "Not observed against a real tracker.",
        f"Also real-browser tested on Forgejo (app #2890, 835340110, {SPEC}): "
        f"{T_FORGEJO_DOT} and {T_GITEA_FALLBACK}. {CAVEAT} "
        "Still not covered: a refused create or an unknown outcome.",
    )
    return append_pin(s)


def edit_issue_write_title(s):
    s = rep(
        s,
        "No screenshot is saved yet.",
        f"Also real-browser tested across non-GitHub trackers (app #2890, 835340110, {SPEC}): "
        f"{T_TITLE}. {CAVEAT} No screenshot is saved yet.",
    )
    return append_pin(s)


def edit_issue_write_reactions(s):
    s = rep(
        s,
        "Pass 259 (app origin/main f1cf0e1f1).",
        f"Real-browser E2E (app #2890, 835340110, {SPEC}): {T_REACTIONS} "
        "(Azure DevOps refuses work-item reactions with 400 without writing). "
        f"{REACTIONS_CAVEAT} Pass 259 (app origin/main f1cf0e1f1).",
    )
    return append_pin(s)


def edit_issue_write_description(s):
    s = rep(
        s,
        '</p><div class="stage">',
        f" Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_GITLAB} and {T_LINEAR_AZURE}. "
        f"{CAVEAT} " + PIN + '</p><div class="stage">',
    )
    return s


def edit_issue_write_comment(s):
    s = rep(
        s,
        "Not observed against a real tracker.",
        f"Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_GITLAB} and {T_LINEAR_AZURE}. {CAVEAT}",
    )
    return append_pin(s)


def edit_t3gap_issue_detail_state_menu(s):
    s = rep(
        s,
        "; GitLab, Forgejo, Azure DevOps and Linear carry no states yet — issue-write-tracker-not-supported",
        "; trackers without a states list fall back to issue-write-tracker-not-supported, "
        "while GitLab, Forgejo, Azure DevOps, and Linear now carry their tracker states",
    )
    s = rep(
        s,
        '</p><div class="stage">',
        f" Real-browser E2E (app #2890, 835340110, {SPEC}): {T_FORGEJO_GITLAB} and {T_LINEAR_AZURE}. "
        f"{CAVEAT} " + PIN + '</p><div class="stage">',
    )
    return s


def edit_issues_gitlab_detail(s):
    s = rep(
        s,
        "Not covered by this spec: edit title on this tracker (the title editor is covered for GitHub only, "
        "issues-title.spec.ts, so its pencil is drawn as the app draws it and is not verified here), "
        "reactions on the page (not drawn here), a failing tracker, the list page’s filters and a real keychain.",
        "Still not covered by that earlier spec: a failing tracker, the list page’s filters, and a real keychain; "
        "edit title, description edit, comment, state close/reopen, and adding reactions on GitLab are now "
        f"real-browser E2E tested (app #2890, 835340110, {SPEC}): {T_TITLE}, {T_REACTIONS}, and {T_FORGEJO_GITLAB}. "
        f"{REACTIONS_CAVEAT}",
    )
    return append_pin(s)


def edit_issues_azure_detail(s):
    s = rep(
        s,
        "Not covered by this spec: edit title on this tracker (the title editor is covered for GitHub only, "
        "issues-title.spec.ts, so its pencil is drawn as the app draws it and is not verified here), "
        "reactions on the page (not drawn here), a failing tracker, a template (Azure DevOps answers none), phone width.",
        "Still not covered by that earlier spec: a failing tracker, a template (Azure DevOps still has no template "
        "source and answers none), and phone width; edit title, description edit, comment, state transition writes, "
        "and Azure DevOps 400 work-item reaction refusal are now real-browser E2E tested "
        f"(app #2890, 835340110, {SPEC}): {T_TITLE}, {T_REACTIONS}, and {T_LINEAR_AZURE}. "
        f"{REACTIONS_CAVEAT}",
    )
    return append_pin(s)


def edit_issues_forgejo_detail(s):
    s = rep(
        s,
        "Not covered by this spec: edit title on this tracker (the title editor is covered for GitHub only, "
        "issues-title.spec.ts, so its pencil is drawn as the app draws it and is not verified here), "
        "reactions on the page (not drawn here), a failing tracker, the list page’s filters and a real keychain.",
        "Still not covered by that earlier spec: a failing tracker, the list page’s filters, and a real keychain; "
        "edit title, description edit, comment, state close/reopen, adding reactions, and Forgejo templates "
        "(.forgejo/issue_template/*.md and .gitea/issue_template/*.md) are now real-browser E2E tested "
        f"(app #2890, 835340110, {SPEC}): {T_TITLE}, {T_REACTIONS}, {T_FORGEJO_GITLAB}, {T_FORGEJO_DOT}, "
        f"and {T_GITEA_FALLBACK}. {REACTIONS_CAVEAT}",
    )
    return append_pin(s)


def edit_issues_linear_detail(s):
    s = rep(
        s,
        "nothing has run the web against the real Linear reader.",
        f"real-browser E2E now runs the web and real orbynd against a local Linear stand-in "
        f"(app #2890, 835340110, {SPEC}): {T_TITLE}, {T_REACTIONS}, and {T_LINEAR_AZURE}. "
        f"{REACTIONS_CAVEAT}",
    )
    s = rep(
        s,
        "no web test opens a Linear issue with events (the Activity list itself is asserted for the GitHub page "
        "in IssueDetail.test.tsx), and nothing has run against the real Linear.",
        "no web test opens a Linear issue with events (the Activity list itself is asserted for the GitHub page "
        "in IssueDetail.test.tsx, and Linear activity events aren’t exercised in #2890), "
        "and no live hosted Linear has been contacted.",
    )
    return append_pin(s)


EDITS = [
    ("issue-write-new-template", edit_issue_write_new_template),
    ("issue-create-template-picker", edit_issue_create_template_picker),
    ("issue-create-template-none", edit_issue_create_template_none),
    ("issue-write-new", edit_issue_write_new),
    ("issue-write-title", edit_issue_write_title),
    ("issue-write-reactions", edit_issue_write_reactions),
    ("issue-write-description", edit_issue_write_description),
    ("issue-write-comment", edit_issue_write_comment),
    ("t3gap-issue-detail-state-menu", edit_t3gap_issue_detail_state_menu),
    ("issues-gitlab-detail", edit_issues_gitlab_detail),
    ("issues-azure-detail", edit_issues_azure_detail),
    ("issues-forgejo-detail", edit_issues_forgejo_detail),
    ("issues-linear-detail", edit_issues_linear_detail),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if PIN in t1:
        print("Pass 473: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    assert t1.count(PIN) == 13, t1.count(PIN)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 473 applied", size_bytes)


if __name__ == "__main__":
    main()
