#!/usr/bin/env python3
"""Pass 450: repo-choice-turn-many Planned -> Beta (app #2775 merged). Idempotent."""
import re, sys
P = "artifacts/engineer-designs-2.html"
PIN = "app #2775 (b8030a3f4)"
s = open(P, encoding="utf-8").read()
if PIN in s:
    print("already applied"); sys.exit(0)
m = re.search(r'(<section id="repo-choice-turn-many"><h2>[^<]*<span class="sbb-label">)Planned(</span></h2><p>)(.*?)(</p>)', s, re.S)
assert m and len(re.findall(r'<section id="repo-choice-turn-many">', s)) == 1
cap = ("Beta (jsdom-tested; " + PIN + ", web/src/features/panels/diff/DiffPanel.repos.test.tsx, "
       "‘says \"2 repos not counted\" when two repositories were left out’, which asserts the picker row reads "
       "“2 repos not counted”; the singular, “1 repo not counted”, is asserted in the test drawn in repo-choice-turn-one). "
       "Not asserted: pixels, the menu’s width, the caption’s colour. The caption takes its plural from the count: "
       "“1 repo not counted”, “2 repos not counted”. Everything else on the row is as repo-choice-turn-one draws it. "
       "The sample is a thread with four repositories, two of them not trusted (orbyn-docs, orbyn-web). "
       "Names, paths, branches, counts and times are samples. Pass 450 (per-repository choices, orbyn-engineering#1052).")
s = s[:m.start()] + m.group(1) + "Beta" + m.group(2) + cap + m.group(4) + s[m.end():]
if "--dry-run" in sys.argv:
    print("dry run ok"); sys.exit(0)
assert len(s) < 5_000_000
open(P, "w", encoding="utf-8").write(s)
print("applied")
