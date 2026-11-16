#!/usr/bin/env python3
"""Crew approval card matches the app (2026-11-16): the old compact card (a "Run <command>?" question with Deny and Allow) redrawn as the app's own card.
Executed by crew.py (exec in its namespace, after fix_crew_sweep_7.py, before build()), so it reuses _cs_sub (fix_crew_strings_resync.py) and SECTIONS.
Idempotent: crew.py rebuilds the page from its sources; every edit asserts the text it replaces (one copy per section) and a section that already has the new card is skipped.
Engineer artifact is not touched here (engineer-designs.html has its own script).

Read from the app, read only (orbyn-dev/orbyn-engineering origin/main): web/src/features/thread/ApprovalCard.tsx, web/src/styles/thread-ask.css (.approval rules), web/src/features/thread/approvalDetail.ts.
The card: top row = status dot + "Needs you · command" (file change / tool by kind) left, "Waiting for approval" right; a target row (kind icon: terminal, file diff, wrench; the command or
path in mono, in a box on the page background with a 1 px ring); "Why <summary>" only when the summary differs from the target; "Reaches <address>" / "Runs in <folder>" (mono) when the
detail has them; then one action line: More, Always allow this command, Deny, Allow (Allow primary). The More menu has one item, Cancel. No "Run X?" question. A decided approval is one
line, "Approved", "Declined" or "Expired", with an icon (no Crew frame draws one). Amber is the dot, the label, the border and the soft fill, as in the code (warn tokens).
Every part of the card exists in the code, so nothing on it is Planned.
28 frames: every Crew frame that has the old thread card (needs-you inbox rows and the Guard drawer have their own Approve / Deny buttons and are not this card).
"""
import re as _re

_AC_OLD = ('<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Needs you</span>'
           '<span class="q">Run <span class="code">git push origin fix/login</span>?</span><span class="why">Supervised mode asks before network commands.</span></div>'
           '<div class="acts"><span class="ghost">Deny</span><span class="btn">Allow</span></div></div>')
_AC_NEW = ('<div class="ask apv" role="group" aria-label="Supervised mode asks before network commands.">'
           '<div class="apv-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apv-wait">Waiting for approval</span></div>'
           '<div class="apv-tg"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span class="apv-cmd">git push origin fix/login</span></div>'
           '<div class="apv-kv"><span>Why</span><b>Supervised mode asks before network commands.</b></div>'
           '<div class="apv-line"><span class="ghost" aria-haspopup="menu">More</span><span class="ghost apv-always">Always allow this command</span>'
           '<span class="ghost apv-deny">Deny</span><span class="btn">Allow</span></div></div>')
_AC_CSS = """
.ask.apv{flex-direction:column;align-items:stretch;gap:6px;min-width:0}
.ask.apv .apv-top{display:flex;align-items:center;gap:10px;margin-bottom:4px;flex-wrap:wrap}
.ask.apv .apv-wait{margin-left:auto;color:var(--t3);font-size:12px}
.ask.apv .apv-tg{display:flex;align-items:flex-start;gap:8px;padding:8px 12px;border-radius:10px;background:var(--main);box-shadow:0 0 0 1px var(--line2);min-width:0}
.ask.apv .apv-tg .ic{flex:none;color:var(--t3);margin-top:1px}
.ask.apv .apv-cmd{font-family:var(--mono);font-size:12px;color:var(--t1);overflow-wrap:anywhere;min-width:0}
.ask.apv .apv-kv{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;min-height:26px;padding:3px 0;color:var(--t3);font-size:12px}
.ask.apv .apv-kv b{min-width:0;color:var(--t1);font-weight:400;overflow-wrap:anywhere;text-align:right}
.ask.apv .apv-line{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-start;gap:6px;margin-top:6px}
.ask.apv .apv-line .ghost,.ask.apv .apv-line .btn{height:28px;padding:0 13px;border-radius:9px;font-size:12px;max-width:100%;text-align:left}
.ask.apv .apv-line .apv-always{background:transparent;box-shadow:inset 0 0 0 1px var(--line2)}
.ask.apv .apv-line .apv-deny{margin-left:auto}
"""

_AC_DONE = []
for _g, _i, _t, _d, _s in list(SECTIONS):
    if _AC_OLD in _s:
        _cs_sub(_i, _AC_OLD, _AC_NEW)
        _AC_DONE.append(_i)
assert len(_AC_DONE) == 28, (len(_AC_DONE), _AC_DONE)
CSS += _AC_CSS
print("crew approval card:", len(_AC_DONE), "frames")
