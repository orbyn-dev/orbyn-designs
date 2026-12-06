#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 466: add real-browser / real-CLI spec evidence to 5 multi-repo PR frames on Page 1
(app #2649, merge 5b22e1556, web/e2e/real/multi-repo-pulls.spec.ts) and 2 Claude plugin skill
frames on Page 2 (app #2848, merge 183004d9f, web/e2e/real/claude-skills-real-cli.spec.ts).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
PIN_P1 = "Pass 466 (app origin/main 5b22e1556; multi-repo pulls real spec, app #2649)."
PIN_P2 = "Pass 466 (app origin/main 183004d9f; Claude CLI plugin skills real spec, app #2848)."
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


def append_tail(s, tail):
    return rep(s, '</p><div class="stage">', " " + tail + '</p><div class="stage">')


t1 = open(P1, encoding="utf-8", newline="").read()
t2 = open(P2, encoding="utf-8", newline="").read()

if PIN_P1 in t1 and PIN_P2 in t2:
    print("Pass 466: already applied")
    sys.exit(0)

REVIEW_TAIL = (
    "Real-browser tested (app #2649, merge 5b22e1556, web/e2e/real/multi-repo-pulls.spec.ts, "
    "‘Review in the second repository's Git menu reviews that repository's pull request with its repo_id’). "
    + PIN_P1
)
CREATE_TAIL = (
    "Real-browser tested (app #2649, merge 5b22e1556, web/e2e/real/multi-repo-pulls.spec.ts, "
    "‘Create pull request in the second repository's Git menu opens one there with its repo_id once its last pull request is merged’). "
    + PIN_P1
)
CLAUDE_SKILLS_TAIL = (
    "Also real-CLI tested (app #2848, merge 183004d9f, web/e2e/real/claude-skills-real-cli.spec.ts, "
    "‘the $ menu offers a skill from a plugin Claude Code itself installed’). "
    + PIN_P2
)

for fid in ["t3gap-repos-git-menu-pr", "t3gap-repos-review-dialog", "multirepo-pr-menu-open"]:
    t1 = edit_doc(t1, fid, lambda s: append_tail(s, REVIEW_TAIL))

for fid in ["t3gap-repos-thread-git-menu", "multirepo-pr-menu-merged"]:
    t1 = edit_doc(t1, fid, lambda s: append_tail(s, CREATE_TAIL))

for fid in ["composer-skill-menu-claude", "composer-skill-picked"]:
    t2 = edit_doc(t2, fid, lambda s: append_tail(s, CLAUDE_SKILLS_TAIL))

assert t1.count(PIN_P1) == 5, t1.count(PIN_P1)
assert t2.count(PIN_P2) == 2, t2.count(PIN_P2)

for label_name, text in [("page 1", t1), ("page 2", t2)]:
    ids = re.findall(r'<section id="([^"]+)"', text)
    assert len(ids) == len(set(ids)), (label_name, "duplicate ids")
    assert len(text.encode("utf-8")) < 16.6e6, (label_name, "size guard")

if DRY:
    print("dry run ok", len(t1.encode("utf-8")), len(t2.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t1)
open(P2, "w", encoding="utf-8", newline="").write(t2)
print("Pass 466 applied", len(t1.encode("utf-8")), len(t2.encode("utf-8")))
