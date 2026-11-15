"""Crew final visual pass, the 64 frames that had no full by-eye look (2026-11-12).

Executed by crew.py (exec in its namespace, after fix_crew_no_dollars.py) so it reuses SECTIONS. crew.py rewrites the page, so this is
idempotent: every edit asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

Defects found by opening every frame in Light, Dark and Dim (frame ids in the comments):
- picker-auto-unavailable: said only Claude Code is signed in, yet listed Codex and OpenCode models as ready to pick
- picker-auto-narrow: two rows looked selected (Auto and Opus 5.5); the description promised an ellipsis the frame does not draw;
  the manual list showed one model where the wide picker shows four
- lanes-message: the message panel said 14:24, the message sits at about 14:12 on the timeline, and nothing marked it as selected
- lanes-acp: header usage line named Codex for a crew that has no Codex worker (the Map frame of the same crew names OpenCode)
- report-narrow-window: header kept the Pause/Stop buttons and a clipped usage line that the other narrow windows leave out
- contract-breaks, contract-breaks-ask: "2 passed · 1 failed" over two rows
- fork-running: a Performance lane row ran while the diagram had no Performance node
"""
import re


def _fpr_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass_rest: no section " + id_)


def _fpr_sub(id_, old, new, where="s", count=1):
    i = _fpr_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:90])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


def _fpr_resub(id_, pattern, repl, where="s", flags=re.S):
    i = _fpr_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    new, n = re.subn(pattern, repl, txt, count=1, flags=flags)
    assert n == 1, (id_, pattern[:90])
    SECTIONS[i] = (g, i_, t, d, new) if where == "s" else (g, i_, t, new, s)


# ---------------------------------------------------------------- picker-auto-unavailable
_fpr_sub("picker-auto-unavailable",
         "<b>GPT-5.5</b><small>Codex · strong at long edits across many files</small>",
         "<b>GPT-5.5</b><small>Codex · not signed in</small>")
_fpr_sub("picker-auto-unavailable",
         "<b>DeepSeek V4</b><small>OpenCode · from your OpenCode setup</small>",
         "<b>DeepSeek V4</b><small>OpenCode · not signed in</small>")

# ---------------------------------------------------------------- picker-auto-narrow
_fpr_sub("picker-auto-narrow",
         '<div class="mpr on" role="option"><span class="mtx"><b>Opus 5.5</b><small>Claude Code · deepest reasoning</small></span>'
         '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></div>',
         '<div class="mpr" role="option"><span class="mtx"><b>Opus 5.5</b><small>Claude Code · deepest reasoning</small></span></div>'
         '<div class="mpr" role="option"><span class="mtx"><b>Sonnet 5.5</b><small>Claude Code · balanced for everyday coding</small></span></div>'
         '<div class="mpr" role="option"><span class="mtx"><b>GPT-5.5</b><small>Codex · strong at long edits across many files</small></span></div>')
_fpr_sub("picker-auto-narrow",
         "and Auto keeps its row at the top with its explanation shortened by an ellipsis if it doesn’t fit.",
         "and Auto keeps its row at the top, selected, with its explanation wrapped onto three lines.", where="d")

# ---------------------------------------------------------------- lanes-message
_fpr_sub("lanes-message", '<span class="rtag">14:24</span>', '<span class="rtag">14:12</span>')
_fpr_sub("lanes-message",
         '<span class="lmk live" style="left:291px;top:154px"><b>live</b> · re-read a41c9e2</span>',
         '<span class="lmk live" style="left:291px;top:154px;box-shadow:0 0 0 2px var(--t1)"><b>live</b> · re-read a41c9e2</span>')

# ---------------------------------------------------------------- lanes-acp
_fpr_sub("lanes-acp",
         "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m",
         "Claude Code 412k of 1M tokens · OpenCode 19k tokens · 2h 14m")

# ---------------------------------------------------------------- report-narrow-window
_fpr_sub("report-narrow-window",
         '<span class="sub">Login redirect crew · Lead: Fix login redirect on Claude Code · 3 workers</span>'
         '<div class="acts"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>Pause crew</span>'
         '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>Stop crew</span></div></div>',
         '<span class="sub">Login redirect crew · 3 workers</span></div>')
_fpr_sub("report-narrow-window",
         '<div class="cwtabs"><span class="segx">',
         '<div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx">')
_fpr_sub("report-narrow-window",
         '<span class="end">Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m</span>', "")

# ---------------------------------------------------------------- contract-breaks, contract-breaks-ask
for _id in ("contract-breaks", "contract-breaks-ask"):
    _fpr_sub(_id, "<b>Consumers</b><span>2 passed · 1 failed</span>", "<b>Consumers</b><span>1 passed · 1 failed</span>")

# ---------------------------------------------------------------- fork-running
_fpr_resub("fork-running",
           r'<div style="display:flex;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var\(--line\)">'
           r'<span class="st info"><i class="spin" aria-label="Working"></i>Running</span>'
           r'<b style="font-weight:500;color:var\(--t1\)">Performance</b>.*?2m 11s</span></div>(?=<div style="display:flex;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var\(--line\)">'
           r'<span class="st info"><i class="spin" aria-label="Working"></i>Running</span><b style="font-weight:500;color:var\(--t1\)">Security)',
           "")
