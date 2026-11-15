"""Crew final visual pass, round 3 (2026-11-12): 45 frames opened full size in Light, Dark and Dim (15 header frames of #208 plus 30 more).

Executed by crew.py (exec in its namespace, after fix_crew_final_pass_2.py). crew.py rewrites the page, so this is idempotent: every edit
asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

- crew-map-one: Codex is a worker of this crew and is running, so its weekly limit is named in the header like the other frames with a Codex worker.
- fork-offline: the dialog says Codex isn't signed in, so the header says "Codex not signed in" (it said "not reported while offline").
- lane-same-engine-full: the drawer says nobody else is signed in, but the lane graph showed a Codex review lane and the header a Codex limit. The Correctness lane now runs on
  the author's engine and the header names Codex as not signed in.
- flow-artifact-pruned: the log was "pruned Mon 9 Nov 2026, after 30 days" in a replay from 41 days ago (a date after the sample "today"); now Wed 28 Oct 2026.
- flow-you-waiting-on: "coverage 71%" had no sample; it now reads "coverage 54 of 76 changed lines (71%)".
- lane-add: "Against the frames in orbyn-designs" named the private design repo; it now reads "Against the design frames in this repo".
- crew-budget-exhausted: the Stopped · Cancelled lane said 2 and held one card; it says 1.
- flow-you-rule: "Set by Anh" named a person; it says "you".
"""
import re


def _fp3_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass_3: no section " + id_)


def _fp3_sub(id_, old, new, where="s", count=1):
    i = _fp3_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:90])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


_fp3_sub("crew-map-one", "Claude Code 96k of 1M tokens · 14m", "Claude Code 96k of 1M tokens · Codex 62% of its weekly limit · 14m")
_fp3_sub("fork-offline", "Codex not reported while offline", "Codex not signed in")
_fp3_sub("lane-same-engine-full", '<b>Correctness</b><span class="s">Codex</span><span class="s">GPT-5.5</span>',
         '<b>Correctness</b><span class="s">Claude Code</span><span class="s">Sonnet 5.5</span>')
_fp3_sub("lane-same-engine-full", "Codex 62% of its weekly limit", "Codex not signed in")
_fp3_sub("flow-artifact-pruned", "Mon 9 Nov 2026, after 30 days", "Wed 28 Oct 2026, after 30 days")
_fp3_sub("flow-you-waiting-on", "2 files · +64 −12 · coverage 71%", "2 files · +64 −12 · coverage 54 of 76 changed lines (71%)")
_fp3_sub("lane-add", "Against the frames in orbyn-designs", "Against the design frames in this repo")
_fp3_sub("crew-budget-exhausted", '<div class="cwch"><b>Stopped · Cancelled</b><span class="n">2</span></div>',
         '<div class="cwch"><b>Stopped · Cancelled</b><span class="n">1</span></div>')
_fp3_sub("flow-you-rule", "<b>Anh, in .orbyn/crew.json</b>", "<b>You, in .orbyn/crew.json</b>")
