"""Crew by-eye pass 10b (2026-11-17): the 40 worst of the changed-not-re-viewed Crew frames (audit/rank-crew-10.json), opened in Light, Dark and Dim.
Executed by crew.py (exec in its namespace, after fix_crew_pass_9.py, before build()); reuses _cs_sub, _cs_rx and _PLANNED (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the
page from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src/features/crew/map/MapView.tsx and map/model.ts (a node shows one lease line, `leaseWord`: the patterns, "read only" or "no files"; the quiet words are "Quiet · 5 min" and
    "May be stuck", and no action: there is no Nudge, no lease banner, no Renew, no Release);
  web/src/features/settings/secrets/SecretsSection.tsx and ProjectsOffDialog.tsx ("Not applied yet: agents are not protected today in any project"; no Crew header badge and no
    start-dialog notice for "Redaction off" exists anywhere in web/src).

A  raw angle brackets in a description: join-command wrote `<port>` and `<crew-id>` and autonomy-repos `<id>` as tags, so the browser swallowed them ("http://127.0.0.1:/crew//mcp").
   They are escaped. (join-command is in the 40; autonomy-repos is the one extra instance of the class, found by listing every tag name in the Crew sections that is not HTML or SVG.)
B  contract-node-alert: the description quotes “re-reading POST /api/login v2”; the frame draws “re-reading login v2”. The description says what is drawn.
C  join-waiting: the dialog's Level row (L0 · Joined) has no Planned mark; the level chips are Planned everywhere else (no source reports a member's level). The row gets the same small
   Planned pill the detail panel of levels-l0-selfreported uses.
D  crew-node-stuck: Nudge is drawn as a live button next to Cancel and Reassign, which carry a mark; the app has no Nudge. It gets its own mark line and a sentence.
E  Crew header badge “Redaction off” and the start-dialog notice “Redaction is off for this project” (crew-header-redaction-off, crew-start-redaction-off; the same badge in
   crew-header-redaction-off-tabs and crew-header-redaction-off-board): the app draws neither, and the Secrets switch they report is saved but hides nothing yet. Each gets a small
   Planned pill (a caption line above the header frames: a pill beside the badge cut the subtitle and the usage line) and a sentence. (2 extra frames: -tabs with 8 badges and -board.)
F  lease-granted and lease-expired: the banner and its actions (Open leases; Renew for 15 min, Release it) are not in the app, which draws a node's lease as one line; lease-list
   already says so for the table. A small Planned pill on the actions and the same sentence in the description. lease-blocked has the same gap on Open the lease request (1 extra frame).
G  crew-budget-start: the description named the Autopilot mode twice in one sentence.
"""
_P10 = {}


def _p10(item, *ids):
    lst = _P10.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- A. raw angle brackets in a description
_cs_sub("join-command", "http://127.0.0.1:<port>/crew/<crew-id>/mcp and the token", "http://127.0.0.1:&lt;port&gt;/crew/&lt;crew-id&gt;/mcp and the token", where="d")
_cs_sub("autonomy-repos", "?repo=<id>)", "?repo=&lt;id&gt;)", where="d")
_p10("A", "join-command", "autonomy-repos")

# ---- B. contract-node-alert: the description quotes what the frame draws
_cs_sub("contract-node-alert", "(“Contract changed: re-reading POST /api/login v2”)", "(“Contract changed: re-reading login v2”)", where="d")
_p10("B", "contract-node-alert")

# ---- C. join-waiting: the Level row is Planned like every other level mark
_LV_TITLE = "Planned: no source reports a member’s level yet"
_cs_sub("join-waiting", "<span>Level</span><b>L0 · Joined</b>",
        '<span>Level</span><b>L0 · Joined<span class="cwpv" title="%s">Planned</span></b>' % _LV_TITLE)
_p10("C", "join-waiting")

# ---- D. crew-node-stuck: Nudge is not in the app
_cs_sub("crew-node-stuck", '</div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Cancel: Use the Board card</span></div>',
        '</div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Nudge: Planned</span></div>'
        '<div style="margin-top:4px"><span class="cwpv" style="margin-left:0">Cancel: Use the Board card</span></div>')
_cs_sub("crew-node-stuck", "and Reassign is After the beta.", "and Reassign is After the beta. Nudge is Planned: the app draws the Quiet and May be stuck words on a node and has no Nudge.", where="d")
_p10("D", "crew-node-stuck")

# ---- E. “Redaction off” badge and notice: not in the app, the switch hides nothing yet
_RD_TITLE = "Planned: the app does not draw this yet. The Secrets switch is saved, but hiding what agents read is not applied yet."
_RD_SENT = (" Planned: the app draws no such badge or notice yet; in Settings › Secrets the switch is saved and hiding what agents read is “Not applied yet”.")
_BADGE = '<span class="t9rb"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Redaction off</span>'
# the title row has no room for a pill beside the badge (the crew's subtitle and the usage line would be cut), so the badge keeps its own size and the frame
# gets one caption line with the Planned pill as the first child of its stage; the badge's tooltip says the same
_CAP = ('<div style="display:flex;align-items:center;gap:6px;margin:0 0 10px;font-size:12px;line-height:1.35;color:var(--t2)" data-p10="redaction-caption">'
        '<span class="cwpv" style="height:16px;margin-left:0;flex:none" title="%s">Planned</span>'
        '<span>The Redaction off badge is Planned: the app draws none yet, and the Secrets switch is saved but hides nothing yet.</span></div>') % _RD_TITLE
for _i, _n, _where_end in (("crew-header-redaction-off", 1, "so the tree carries a Planned pill."),
                           ("crew-header-redaction-off-board", 1, "It never replaces the tab strip or the usage line."),
                           ("crew-header-redaction-off-tabs", 8, "It goes away when the setting is turned back on.")):
    _txt = _tb_get(_i, "s")
    _APPOPEN = '<div class="stage">' if '<div class="stage">' in _txt else '<div class="app t9app">'
    assert _txt.count(_BADGE) == _n and _txt.count(_APPOPEN) == 1 and "data-p10=" not in _txt, (_i, _txt.count(_BADGE), _txt.count(_APPOPEN))
    _tb_put(_i, "s", _txt.replace(_APPOPEN, _APPOPEN + _CAP))
    _cs_sub(_i, _where_end, _where_end + _RD_SENT, where="d")
    _p10("E", _i)
_cs_sub("crew-start-redaction-off", '<span>Redaction is off for this project.</span>',
        '<span>Redaction is off for this project.</span><span class="cwpv" title="%s">Planned</span>' % _RD_TITLE)
_cs_sub("crew-start-redaction-off", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _RD_SENT, where="d")
_p10("E", "crew-start-redaction-off")

# ---- F. lease banner and its actions: the app draws one lease line per node
_LS_TITLE = "Planned: the app draws a node’s lease as one line on the Map"
_LS_SENT = " The lease banner and its actions are Planned: the app draws a node’s lease as one line on the Map."
_cs_sub("lease-granted", '<span class="acts"><span class="ghost">Open leases</span></span>',
        '<span class="acts"><span class="cwpv" style="height:16px;margin-left:0" title="%s">Planned</span><span class="ghost">Open leases</span></span>' % _LS_TITLE)
_cs_sub("lease-granted", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _LS_SENT, where="d")
_cs_sub("lease-expired", '<span class="acts"><span class="btn">Renew for 15 min</span>',
        '<span class="acts"><span class="cwpv" style="height:16px;margin-left:0" title="%s">Planned</span><span class="btn">Renew for 15 min</span>' % _LS_TITLE)
_cs_sub("lease-expired", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _LS_SENT, where="d")
_cs_sub("lease-blocked", '<span class="btn">Open the lease request</span>',
        '<span class="btn">Open the lease request</span><span class="cwpv" style="height:16px;margin-left:6px" title="%s">Planned</span>' % _LS_TITLE)
_cs_sub("lease-blocked", "so the tree carries a Planned pill.",
        "so the tree carries a Planned pill. Open the lease request is Planned: the app draws a node’s lease as one line on the Map.", where="d")
_p10("F", "lease-granted", "lease-expired", "lease-blocked")

# ---- G. crew-budget-start: the Autopilot mode was named twice
_cs_sub("crew-budget-start",
        "the permission mode and the Autopilot mode (each can be changed here), the budget per engine in its own unit, and the Autopilot mode with Full available and tagged Default.",
        "the permission mode and the Autopilot mode (each can be changed here; Autopilot offers Off, On and Full, with Full tagged Default), and the budget per engine in its own unit.",
        where="d")
_p10("G", "crew-budget-start")

# ---- a raw tag in any Crew section is now an error
_RAW = re.compile(r"</?(?!(?:a|abbr|article|aside|b|blockquote|br|button|circle|code|dd|defs|details|div|dl|dt|ellipse|em|figure|footer|form|g|h[1-6]|header|hr|i|img|input|kbd|label|li|line|main|mark|nav|ol|option|p|path|pre|rect|section|select|small|span|strong|style|sub|summary|sup|svg|symbol|table|tbody|td|textarea|tfoot|th|thead|title|tr|u|ul|use|video|text|tspan|polygon|polyline|clipPath|mask|linearGradient|stop|pattern|script|link)\b)[A-Za-z][\w-]*")
for _g, _i, _t, _d, _s in SECTIONS:
    assert not _RAW.search(_t + _d + _s), ("raw angle bracket text in", _i, _RAW.search(_t + _d + _s).group(0))
print("crew pass 10b:", {k: v for k, v in _P10.items()})
