"""Crew final visual pass, round 2 (2026-11-12): Settings category list, route cards, empty board caption.

Executed by crew.py (exec in its namespace, after fix_crew_final_pass_rest.py) so it reuses SECTIONS and CSS. crew.py rewrites the page, so
this is idempotent: every edit asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

Part 1
- The 28 Crew frames that show the Settings category column drew a nine-item list (General, Threads, Agents, ...) with no Account,
  no group labels and no Secrets. They now carry the Engineer list exactly (General, Account, Appearance, Chat, Diffs & pull requests,
  Keybindings, Agents: Providers, Tools and connectors, Threads, Scheduled tasks, Crew, Code: Projects, Source control, Worktrees,
  then Secrets, Maintenance, Labs, About, Archive), with Crew selected, and start 56 px below the window top (the unified window pads the column itself) like the Engineer
  Settings frames. Windows shorter than the longer column grow to fit it.
- The 9 route frames (.rtc: route-card, route-change, route-none, route-nodata, route-class-blocked, route-class-none, tag-route,
  escape-route-counts, escape-route-shifted) inherited the chat column's 20/22 px padding from the shared .col class, so the left card
  sat 22 px inside the heading and the buttons. .rtc .col now has no padding.
- crew-board-empty: the caption sat at the bottom edge of the window. It now sits in the middle of the empty lanes.
"""
import re

# ---------------------------------------------------------------- CSS (the only head change)
CSS += "\n.rtc .col{padding:0;margin:0;max-width:none}\n.t12tip.arw2::before{left:72px}\n"


def _fp2_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass_2: no section " + id_)


def _fp2_sub(id_, old, new, where="s", count=1):
    i = _fp2_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:90])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


def _fp2_resub(id_, pattern, repl, where="s", flags=re.S):
    i = _fp2_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    new, n = re.subn(pattern, repl, txt, count=1, flags=flags)
    assert n == 1, (id_, pattern[:90])
    SECTIONS[i] = (g, i_, t, d, new) if where == "s" else (g, i_, t, new, s)


# ---------------------------------------------------------------- Settings category column, as in the Engineer frames
def _fp2_nav(name, on=False):
    return f'<div class="nav{" on" if on else ""}" style="height:28px">{name}</div>'


def _fp2_grp(name):
    return f'<div class="grp" style="padding:12px 8px 4px">{name}</div>'


FP2_COLUMN = ('<div class="split"><div class="l">'
              '<div class="search"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Find a setting</div><div style="height:8px"></div>'
              + "".join(_fp2_nav(n) for n in ["General", "Account", "Appearance", "Chat", "Diffs &amp; pull requests", "Keybindings"])
              + _fp2_grp("Agents")
              + "".join(_fp2_nav(n, n == "Crew") for n in ["Providers", "Tools and connectors", "Threads", "Scheduled tasks", "Crew"])
              + _fp2_grp("Code")
              + "".join(_fp2_nav(n) for n in ["Projects", "Source control", "Worktrees"])
              + '<div style="height:8px"></div>'
              + "".join(_fp2_nav(n) for n in ["Secrets", "Maintenance", "Labs", "About", "Archive"])
              + '</div>')

FP2_SETTINGS_IDS = ["settings-crew", "autopilot-setting", "autopilot-on", "autopilot-off", "autopilot-per-crew", "autopilot-hard-denied", "guard-settings",
                    "classes-list", "classes-edit", "classes-error", "classes-test", "classes-readonly", "autonomy-table", "autonomy-tripped",
                    "autonomy-recovering", "autonomy-restored", "autonomy-lowdata", "autonomy-override", "autonomy-override-warning", "autonomy-promoted",
                    "autonomy-thresholds", "escape-settings", "capacity-settings", "capacity-settings-unset", "oracle-settings", "oracle-languages",
                    "backtest-settings-unset", "backtest-settings"]
FP2_MIN_H = 820  # the longer column needs about 44 + 12 + 700 px

_FP2_OLD_COL = (r'<div style="display:grid;grid-template-columns:200px minmax\(0,1fr\);flex:1;min-height:0;padding-top:44px">'
                r'<div style="padding:14px 10px;border-right:1px solid var\(--line\);display:flex;flex-direction:column;gap:2px;font-size:12\.5px">'
                r'.*?(?=<div class="cwsheet")')

for _id in FP2_SETTINGS_IDS:
    _fp2_resub(_id, _FP2_OLD_COL, lambda m: FP2_COLUMN)
    _fp2_sub(_id, '<div class="cwsheet" style="max-width:760px">', '<div class="cwsheet" style="max-width:760px;margin-top:44px">')
    _i = _fp2_idx(_id)
    _g, _i_, _t, _d, _s = SECTIONS[_i]
    _m = re.search(r'<div class="app uni has-side collapsed" style="height:(\d+)px">', _s)
    assert _m, _id
    if int(_m.group(1)) < FP2_MIN_H:
        _s = _s.replace(_m.group(0), '<div class="app uni has-side collapsed" style="height:%dpx">' % FP2_MIN_H, 1)
        SECTIONS[_i] = (_g, _i_, _t, _d, _s)

# ---------------------------------------------------------------- crew-board-empty: caption in the middle of the empty lanes
# the caption was a sibling below the board (margin-top:auto put it on the window's bottom edge); it now sits inside the board, over the
# empty lanes (the two rails on the right stay clear), vertically centred
_fp2_sub("crew-board-empty", '<div class="cwboard">', '<div class="cwboard" style="position:relative">')
_fp2_resub("crew-board-empty",
           r'</div><div class="cwcap" style="padding:0 24px 24px;max-width:520px;margin:auto auto 0;text-align:center">(No tasks yet\..*?once an engine is chosen\.)</div>',
           lambda m: '<div class="cwcap" style="position:absolute;left:20px;right:150px;top:50%;transform:translateY(-50%);text-align:center"><div style="max-width:420px;margin:0 auto">' + m.group(1) + '</div></div></div>')

# ---------------------------------------------------------------- classes-error: the error described a pattern the field did not hold
# the field was empty ("Add a path pattern") while its message said both "add at least one" and "a pattern like **/keys/[ isn't valid";
# the field now holds the invalid pattern and the message says only that
_fp2_sub("classes-error",
         '<div class="t12ip err"><span class=t12ph>Add a path pattern</span></div><span class="t8err"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
         '<span>Add at least one path pattern. A pattern like **/keys/[ isn’t valid: the bracket isn’t closed.</span></span>',
         '<div class="t12ip err">**/keys/[</div><span class="t8err"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
         '<span>This pattern isn’t valid: the bracket isn’t closed.</span></span>')

# ---------------------------------------------------------------- oracle-settings: "never sees" is an isolation claim; the house wording is "not given"
_fp2_sub("oracle-settings",
         "The author never sees the builder’s code, notes, messages or worktree.",
         "The author is not given the builder’s code, notes, messages or worktree.")

# ---------------------------------------------------------------- route-change: the menu hung over the engine list, far from its button
# "Change the engine" opens it, so it now opens directly under that button (the window grows to hold it)
_fp2_sub("route-change", "position:absolute;left:640px;top:326px;z-index:40", "position:absolute;left:21px;top:466px;z-index:40")
_fp2_sub("route-change", '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:840px">')

# ---------------------------------------------------------------- autonomy-override: the menu's right edge cut the first digit of the Escaped column
_fp2_sub("autonomy-override", "width:420px;position:absolute;left:404px;top:350px;z-index:40", "width:408px;position:absolute;left:404px;top:350px;z-index:40")

# ---------------------------------------------------------------- route-none: the "No engine can take this task" block was pinned to the left edge
# (inline margin:0 20px beat the class's margin:auto) with a large gap under it; it is now centred under the heading like the other empty states
# and the engine list follows it
_fp2_sub("route-none", '<div class="cwstate" style="margin:0 20px">', '<div class="cwstate" style="margin:36px auto 28px;flex:none">')

# ---------------------------------------------------------------- route-class-blocked: the tooltip's arrow pointed at nothing
# (the cards moved 22 px left with the column fix; the arrow is now 72 px in so it sits under the auth-paths chip of the OpenCode row)
_fp2_sub("route-class-blocked", '<div class="t12tip" style="left:880px;top:347px">', '<div class="t12tip arw2" style="left:880px;top:347px">')

# ---------------------------------------------------------------- header usage line while Codex is offline or signed out
# these four frames show Codex as not running (its card says "—" for model usage and tokens) but the header still read "Codex 62% of its weekly limit"
# as if it had just been measured; no window is reported for an engine that is offline or signed out
_FP2_USE = "Codex 62% of its weekly limit"
for _id, _new in (("flow-offline", "Codex not reported while offline"), ("crew-map-offline", "Codex not reported while offline"),
                  ("fork-offline", "Codex not reported while offline"), ("crew-map-signedout", "Codex not signed in")):
    _fp2_sub(_id, _FP2_USE, _new)

# ---------------------------------------------------------------- header usage line in one-worker crews
# the crew has only Claude Code (lead and worker); the header named Codex's weekly limit for an engine that is not in the crew
for _id in ("crew-map-one", "crew-map-deep", "crew-board-one"):
    _fp2_sub(_id, " · Codex 62% of its weekly limit", "")

# ---------------------------------------------------------------- crew-board-many / flow-all: counts that did not add up
# the lanes summed to 33 against "All 31", Verifying (3) and Needs you (2) each showed one card and no "+N more", and Flow said Passed 14 where the
# board's Passed rail says 5. The source (kit/crew.py) now has Queued 7 (+4 more), Verifying +2 more, Needs you +1 more: 7+4+8+3+2+5+2 = 31
_fp2_sub("flow-all", "Passed 14", "Passed 5")

# ---------------------------------------------------------------- Add member frames: the header sub-line was cut ("· 4 wo…") by the extra button
# the sub-line drops the lead's task ("Lead: Claude Code" instead of "Lead: Fix login redirect on Claude Code"), so it fits next to Add member
for _id in ("levels-map", "levels-l0-selfreported", "join-create", "join-command", "join-waiting", "join-joined", "join-revoke", "join-tokens",
            "join-expired", "join-revoked", "join-remote", "join-used", "join-command-other"):
    _fp2_sub(_id, "Lead: Fix login redirect on Claude Code", "Lead: Claude Code")

# a crew without a Codex worker names no Codex limit in its header (levels-map, levels-l0-selfreported and join-tokens have members
# Claude Code, OpenCode, Aider and an A2A agent): OpenCode's own figure from its card replaces it
for _id in ("levels-map", "levels-l0-selfreported", "join-tokens"):
    _fp2_sub(_id, "Codex 62% of its weekly limit", "OpenCode 19k tokens")

# ---------------------------------------------------------------- lease frames: the table lists four holders (Claude Code, Codex, OpenCode and the joined harness Aider) under a "3 workers" header
for _id in ("lease-list", "lease-request", "lease-transfer", "lease-conflict"):
    _fp2_sub(_id, "· 3 workers", "· 4 workers")

# ---------------------------------------------------------------- lease-granted: Claude Code released auth/redirect.ts at 14:41 but its card still said it was editing that file
# it keeps its other lease (auth/session.ts, see lease-list), so the card says it is editing that file; the lock line keeps "released" (a longer text does not fit the card)
_fp2_sub("lease-granted", '<div class="stp">Editing auth/redirect.ts</div>', '<div class="stp">Editing auth/session.ts</div>')

# ---------------------------------------------------------------- lease-conflict: the dialog says neither worker holds auth/session.ts, the table behind it showed Claude Code holding it
# that row is not in the table of this moment (the conflicting request would not exist if it were held)
_fp2_sub("lease-conflict",
         '<div class="mono">auth/session.ts</div><div>write</div><div><b>Claude Code · Sonnet 5.5</b></div><div>crew/redirect-impl</div><div class="mono">14:50</div>'
         '<div><span class="st ok"><i class="sd"></i>Granted</span><small></small></div>', '')
