"""Orbyn Crew part 10: the Crew dashboard (W12): autonomy rate, cycle time, cost and revert rate per repo over time, always with the sample size.

Executed by crew.py (exec in its namespace, after crew_part9.py). Reuses cwin(), sub_nav(), add_in(), ic(), sp(), stage(), window(), preview(), panel_crew(), thread_win(), tmeta().
Class names start with t10 so they never collide with the Engineer styles.
Rules: a rate shows only from 10 merges, over a period, per repo, on this device (the trust-scores rule); below that the tile says how many merges it rests on and "too few for a rate".
Cost is per engine in the engine's own unit (tokens or cost), never added into one figure. Sample data is labelled. Amber only for Needs you; red only for failed.
"""

CSS += """
/* part 10: Crew dashboard */
.t10g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;min-width:0}
.t10g.t10two{grid-template-columns:repeat(2,minmax(0,1fr))}
.t10g.t10one{grid-template-columns:minmax(0,1fr);gap:8px}
.t10g.t10one .t10c{padding:9px 12px;gap:1px}
.t10g.t10one .t10b{font-size:21px}
.t10g.t10one .t10f{padding-top:3px}
.t10c{border-radius:12px;background:var(--raise);padding:12px 14px;display:flex;flex-direction:column;gap:4px;min-width:0}
.t10c .t10l{font-size:12px;color:var(--t3)}
.t10c .t10b{font-size:26px;font-weight:500;letter-spacing:-.02em;color:var(--t1);line-height:1.15}
.t10c .t10b small{font-size:13px;font-weight:400;color:var(--t3);letter-spacing:0;margin-left:4px}
.t10c .t10s{font-size:12px;color:var(--t2);line-height:1.4}
.t10c .t10f{font-size:11.5px;color:var(--t3);line-height:1.4;margin-top:auto;padding-top:6px}
.t10c .t10e{display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--t2);margin-top:2px}
.t10c .t10e span{display:flex;gap:8px;justify-content:space-between;min-width:0}
.t10c .t10e span b{font-weight:500;color:var(--t1);white-space:nowrap}
.t10c .t10e span i{font-style:normal;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.t10bars{display:flex;gap:4px;align-items:flex-end;height:54px;margin-top:6px}
.t10bars>div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:2px}
.t10bars>div i{display:block;width:100%;border-radius:3px 3px 0 0;background:var(--line2);min-height:3px;position:relative;overflow:hidden}
.t10bars>div i b{position:absolute;left:0;right:0;bottom:0;background:var(--t2)}
.t10bars>div em{font-style:normal;font-size:10.5px;color:var(--t3);line-height:1}
.t10big .t10bars{height:150px;gap:8px}
.t10big .t10bars>div i{border-radius:4px 4px 0 0}
.t10big .t10bars>div em{font-size:11.5px}
.t10sel{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;white-space:nowrap}
.t10sel .ic{color:var(--t3)}
.t10hd{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0}
.t10hd b{font-size:15px;font-weight:500;color:var(--t1)}
.t10hd .t10sp{margin-left:auto;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.t10pad{padding:12px 20px 18px;display:flex;flex-direction:column;gap:14px;min-width:0;overflow:hidden}
.t10h5{margin:0;font-size:12px;font-weight:500;color:var(--t1);display:flex;align-items:center;gap:8px}
.t10h5 .t10r{margin-left:auto;font-weight:400;color:var(--t2);text-decoration:underline;text-underline-offset:2px}
.t10pop{position:absolute;left:778px;top:226px;width:256px;border-radius:12px;background:var(--main);padding:6px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:1px;z-index:6}
.app[data-th="dark"] .t10pop,.app[data-th="dim"] .t10pop{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.t10pop .t10o{display:flex;align-items:center;gap:8px;height:30px;padding:0 10px;border-radius:8px;font-size:12.5px;color:var(--t1)}
.t10pop .t10o.on{background:var(--sel)}
.t10pop .t10o .t10n{margin-left:auto;color:var(--t3);font-size:11.5px}
.t10pop .t10g2{font-size:11.5px;color:var(--t3);padding:6px 10px 2px}
.t10sk{display:block;height:10px;border-radius:5px;background:var(--sel)}
.t10list{display:flex;flex-direction:column;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden}
.t10list>div{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:10px;align-items:center;padding:8px 12px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t1);min-width:0}
.t10list>div:first-child{border-top:0}
.t10list small{display:block;color:var(--t3);font-size:11.5px}
.t10list .t10t{color:var(--t3);font-size:12px;white-space:nowrap}
"""

GDB = "23. Dashboard"
WEEKS = [(3, 2), (5, 3), (4, 3), (6, 4), (5, 4), (4, 3), (7, 5), (4, 3)]   # merges per week, merged without your action
REVW = [0, 0, 1, 0, 0, 0, 1, 0]


def t10bars(vals):
    """vals: (merges that week, how many of them are highlighted). Bar height is the merges that week; the filled part is the highlighted share."""
    mx = max(n for n, _ in vals) or 1
    out = ""
    for k, (n, h) in enumerate(vals):
        out += (f'<div title="week {k + 1}: {n} merges, {h} highlighted"><i style="height:{max(6, round(n * 100 / mx))}%"><b style="height:{round(h * 100 / n) if n else 0}%"></b></i><em>{n}</em></div>')
    return f'<div class="t10bars" role="img" aria-label="Merges per week">{out}</div>'


def t10tile(label, big, sub, foot, extra=""):
    return f'<div class="t10c"><span class="t10l">{label}</span><span class="t10b">{big}</span><span class="t10s">{sub}</span>{extra}<span class="t10f">{foot}</span></div>'


AUTO_BARS = t10bars(WEEKS)
REV_BARS = t10bars([(n, r) for (n, _), r in zip(WEEKS, REVW)])
COST_LINES = ('<div class="t10e"><span><i>Claude Code</i><b>6.1M tokens</b></span><span><i>Codex</i><b>$38.20</b></span><span><i>OpenCode</i><b>2.3M tokens</b></span></div>')

TILES_FULL = (t10tile("Autonomy", "71%", "merged without your action", "27 of 38 merges · last 60 days. Bars: merges per week, filled = needed nothing from you", AUTO_BARS)
              + t10tile("Cycle time", "41 min<small>median</small>", "from brief to merged", "38 merges · last 60 days", '<div class="t10e"><span><i>90th percentile</i><b>2 h 05 min</b></span><span><i>Fastest</i><b>6 min</b></span><span><i>Slowest</i><b>3 h 40 min</b></span></div>')
              + t10tile("Cost", "Per engine", "each in its own unit, never added up", "38 merges · last 60 days", COST_LINES)
              + t10tile("Revert rate", "5%", "2 of 38 merges reverted", "1 reverted automatically, 1 by you · 38 merges. Bars: merges per week, filled = reverted", REV_BARS))


def t10head(repo="orbyn-engineering", period=60, note=True):
    seg = '<span class="cwseg">' + "".join(f'<span class="{"on" if p == period else ""}">{p} days</span>' for p in (30, 60, 90)) + '</span>'
    n = '<span class="rtag lo">This device only</span>' if note else ""
    return (f'<div class="t10hd"><b>Dashboard</b><span class="rtag lo">Sample data</span>{n}'
            f'<span class="t10sp"><span class="t10sel">{ic("folder")}{repo}{ic("down")}</span>{seg}</span></div>')


def t10body(inner, **kw):
    return '<div class="t10pad">' + inner + '</div>'


def dash_win(body, style="", pop=""):
    return cwin(sub_nav("Dashboard") + body, tab="Review", style=style)


FULL_NOTE = ('<div class="fbx"><h6>How to read this</h6><p>A rate shows from 10 merges, over the period you pick, per repo, on this device: runs made on other devices are not included. '
             'Autonomy counts merges that needed nothing from you after the brief; tasks that were stopped or cancelled are not part of it. Cycle time runs from the brief to the merge, and a median needs 5 merges. Cost is shown per engine in its own unit and is never added into one figure. The numbers are sample data.</p></div>')

add_in(GDB, "dash-default", "Dashboard: autonomy, cycle time, cost and revert rate",
       "One page per repo that answers whether Crew is paying off: autonomy (merges that needed nothing from you after the brief; stopped tasks are not counted), cycle time (brief to merged), cost per engine, and revert rate, over 30, 60 or 90 days. Every tile carries the number of merges it rests on, and the bars show merges per week so a rate is never read without its sample. "
       "Cost is per engine in the engine’s own unit and is never added up. It uses the same data as Trust, per repo, on this device. All numbers are sample data.",
       stage(dash_win(t10body(t10head() + f'<div class="t10g">{TILES_FULL}</div>'
                              + f'<h5 class="t10h5">Over time<span class="t10r">Autonomy, by week</span></h5><div class="t10c t10big" style="padding:14px 16px">{t10bars(WEEKS)}<span class="t10f">Each bar is a week. Its height and the figure under it are the merges that week; the filled part is the merges that needed nothing from you.</span></div>'
                              + FULL_NOTE), style="height:820px")))

metric = ('<div class="t10c t10big" style="padding:14px 16px"><span class="t10l">Reverted merges by week</span>'
          + t10bars([(n, r) for (n, _), r in zip(WEEKS, REVW)])
          + '<span class="t10f">Each bar is a week: its height and the figure under it are the merges that week; the filled part is the merges that were reverted (week 3: 1 of 4, week 7: 1 of 7). Weeks with fewer than 10 merges are not turned into percentages.</span></div>')
add_in(GDB, "dash-metric", "Dashboard: one metric over time, with the sample under every bar",
       "Opening a tile shows that metric by week. The figure under each bar is the number of merges that week, and no week is turned into a percentage on its own because none has 10 merges. The total over the period is the figure that gets a rate. "
       "It says which weeks had a revert and what the total rests on.",
       stage(dash_win(t10body(t10head() + '<div class="frh"><b style="font-size:13px">Revert rate</b><span class="rtag">38 merges · 60 days</span><span style="margin-left:auto;color:var(--t2);text-decoration:underline;text-underline-offset:2px;font-size:12px">All metrics</span></div>'
                              + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)">' + metric
                              + '<div class="t10c"><span class="t10l">The two reverts</span><div class="t10list" style="margin-top:4px"><div><span>Rotate the signing key<small>Reverted by you · week 3</small></span><span class="t10t">3 Nov</span></div>'
                                '<div><span>Rename the legacy returnTo helper<small>Reverted automatically · cause certain · week 7</small></span><span class="t10t">6 Nov</span></div></div><span class="t10f">Both opened as a fix brief and passed again.</span></div></div>'
                              + FULL_NOTE), style="height:690px")))

BR_ENG = tmeta([("<b>Claude Code · Sonnet 5.5</b>", "<b>21 merges</b><small>76% merged without you · 16 of 21</small>", "<b>1 of 21</b><small>reverted · 5%</small>", "<b>6.1M tokens</b><small>Claude Code’s own unit</small>"),
                ("<b>Codex · GPT-5.5</b>", "<b>12 merges</b><small>67% merged without you · 8 of 12</small>", "<b>1 of 12</b><small>reverted · 8%</small>", "<b>$38.20</b><small>Codex’s own unit</small>"),
                ("<b>OpenCode · DeepSeek V4</b>", "<b>5 merges</b><small>3 of 5 merged without you · too few for a rate</small>", "<b>0 of 5</b><small>too few for a rate</small>", "<b>2.3M tokens</b><small>OpenCode’s own unit</small>")],
               ["Engine", "Autonomy", "Reverts", "Cost"], "minmax(0,1.3fr) minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr)")
BR_AREA = tmeta([("<b>docs/</b>", "<b>14 merges</b><small>93% merged without you · 13 of 14</small>", "<b>0 of 14</b><small>reverted · 0%</small>"),
                 ("<b>auth/</b>", "<b>15 merges</b><small>53% merged without you · 8 of 15</small>", "<b>2 of 15</b><small>reverted · 13%</small>"),
                 ("<b>web/</b>", "<b>9 merges</b><small>6 of 9 merged without you · too few for a rate</small>", "<b>0 of 9</b><small>too few for a rate</small>")],
                ["Area", "Autonomy", "Reverts"], "minmax(0,1.3fr) minmax(0,1.4fr) minmax(0,1fr)")
add_in(GDB, "dash-breakdown", "Dashboard: by engine and by area",
       "Below the tiles the same measures by engine and by area, each with its sample. By engine the table also shows cost, each in that engine’s own unit. Cost is not split by area: the work in one area can use engines counted in different units, so one figure per area would mislead. A row with fewer than 10 merges says how many merges it rests on and “too few for a rate”, never a percentage. Stopped tasks are not counted in autonomy. The engine and area rows add up to the 38 merges above. "
       "Open Trust shows revert and rework rate by engine, area and reviewer.",
       stage(dash_win(t10body(t10head() + '<h5 class="t10h5">By engine<span class="t10r">Open Trust</span></h5>' + BR_ENG + '<h5 class="t10h5">By area<span class="t10r">Open Trust</span></h5>' + BR_AREA
                              + '<div class="fbx"><h6>Why some rows have no percentage</h6><p>A rate on a handful of merges mostly says luck. Crew shows the merges themselves until there are 10, over the period, for that repo on this device.</p></div>'), style="height:790px")))

LOW = ('<div class="cwbn" style="margin:0">' + ic("info") + '<span>This repo has 5 merges in the last 60 days. A rate shows from 10 merges, so each tile says what it rests on and Crew lists the merges themselves.</span></div>')
LOW_TILES = (t10tile("Autonomy", "3 of 5", "merged without your action", "5 merges · too few for a rate")
             + t10tile("Cycle time", "55 min<small>median</small>", "from brief to merged", "5 merges · a median needs at least 5")
             + t10tile("Cost", "Per engine", "each in its own unit, never added up", "5 merges · last 60 days", '<div class="t10e"><span><i>Claude Code</i><b>1.4M tokens</b></span><span><i>Codex</i><b>$6.10</b></span></div>')
             + t10tile("Revert rate", "0 of 5", "reverted", "5 merges · too few for a rate"))
LOW_LIST = ('<div class="t10list"><div><span>Update the calendar feed token<small>Claude Code · merged without you</small></span><span>Passed</span><span class="t10t">Fri 6 Nov</span></div>'
            '<div><span>Fix the flaky E2E shard<small>Codex · you answered one question</small></span><span>Passed</span><span class="t10t">Thu 5 Nov</span></div>'
            '<div><span>Bump the date library<small>Claude Code · merged without you</small></span><span>Passed</span><span class="t10t">Wed 4 Nov</span></div>'
            '<div><span>Rename a test helper<small>Claude Code · merged without you</small></span><span>Passed</span><span class="t10t">Tue 3 Nov</span></div>'
            '<div><span>Add a seed script<small>Codex · you approved the request</small></span><span>Passed</span><span class="t10t">Mon 2 Nov</span></div></div>')
add_in(GDB, "dash-low-sample", "Dashboard: a repo with few merges",
       "A new repo has almost no history. Each tile says how many merges it rests on and “too few for a rate” instead of a percentage, and the individual merges are listed below so nothing is hidden. A median is shown from 5 merges and a rate from 10.",
       stage(dash_win(t10body(t10head("orbyn-planner") + LOW + f'<div class="t10g">{LOW_TILES}</div><h5 class="t10h5">The 5 merges</h5>' + LOW_LIST), style="height:800px")))

add_in(GDB, "dash-empty", "Dashboard: no merges yet",
       "Before Crew has merged anything for this repo there is nothing to measure, and the page says so in one line and what will appear. It doesn’t show zeros that look like results.",
       stage(dash_win(t10body(t10head("orbyn-engine", note=True) + '<div class="cwstate" style="margin:48px auto 0;align-items:center;text-align:center"><b>No merges yet</b><p>When Crew merges a change in orbyn-engine, this page shows how often it needed you, how long it took, what it cost per engine and whether it was reverted. Each figure appears with the number of merges it rests on.</p><span class="ghost" style="height:28px">Open the Review queue</span></div>'), style="height:560px")))

MANY = tmeta([("<b>orbyn-engineering</b><small>Claude Code, Codex, OpenCode</small>", "<b>71%</b><small>27 of 38</small>", "<b>41 min</b><small>38 merges</small>", "<b>5%</b><small>2 of 38</small>", "<small>Claude Code 6.1M tokens</small><small>Codex $38.20</small><small>OpenCode 2.3M tokens</small>", "Open"),
              ("<b>orbyn-planner</b><small>Claude Code, Codex</small>", "<b>3 of 5</b><small>too few for a rate</small>", "<b>55 min</b><small>5 merges</small>", "<b>0 of 5</b><small>too few for a rate</small>", "<small>Claude Code 1.4M tokens</small><small>Codex $6.10</small>", "Open"),
              ("<b>orbyn-engine</b><small>Claude Code</small>", "<b>0 merges</b><small>nothing to measure yet</small>", "<b>—</b><small>no merges</small>", "<b>—</b><small>no merges</small>", "<b>—</b><small>no merges</small>", "Open"),
              ("<b>orbyn-designs</b><small>Claude Code, Codex</small>", "<b>86%</b><small>12 of 14</small>", "<b>18 min</b><small>14 merges</small>", "<b>0%</b><small>0 of 14</small>", "<small>Claude Code 0.9M tokens</small><small>Codex $4.30</small>", "Open")],
             ["Repo", "Autonomy", "Cycle time", "Revert rate", "Cost, per engine in its own unit", ""], "minmax(0,1.5fr) minmax(0,.9fr) minmax(0,.9fr) minmax(0,.9fr) minmax(0,1.5fr) 60px")
add_in(GDB, "dash-many-repos", "Dashboard: all projects",
       "With All projects selected, the page groups the repos in one table: autonomy, median cycle time and revert rate, each with its sample, and Open for the repo’s own dashboard. Cost is in the table too, per engine and each in that engine’s own unit. The totals below add up one engine at a time; tokens and dollars are never combined into one figure, because a total across units would mean nothing. "
       "The choice of project is remembered per person.",
       stage(dash_win(t10body(t10head("All projects") + MANY + '<div class="fbx"><h6>All projects, cost per engine</h6><p>Claude Code 8.4M tokens · Codex $48.60 · OpenCode 2.3M tokens. Each total adds up that one engine across the repos above, in its own unit. Tokens and dollars are never added together. Repos with fewer than 10 merges show the merges, not a rate. Repos you have not used Crew in don’t appear.</p></div>'), style="height:760px")))

REPO_POP = ('<div class="t10pop" role="menu" aria-label="Project"><div class="t10g2">Project</div><div class="t10o on">' + ic("ok") + 'orbyn-engineering<span class="t10n">38 merges</span></div><div class="t10o">orbyn-planner<span class="t10n">5 merges</span></div>'
            '<div class="t10o">orbyn-engine<span class="t10n">0 merges</span></div><div class="t10o">orbyn-designs<span class="t10n">14 merges</span></div><div class="t10g2" style="border-top:1px solid var(--line);margin-top:4px">Or</div><div class="t10o">' + ic("grid") + 'All projects</div></div>')
add_in(GDB, "dash-filters", "Dashboard: choosing the project",
       "The project menu lists the repos that have merges, each with its count, and All projects. The period is 30, 60 or 90 days. Both are remembered per person, and both are shown in the header so a screenshot says what it is a screenshot of.",
       stage(cwin(sub_nav("Dashboard") + t10body(t10head() + f'<div class="t10g">{TILES_FULL}</div>') + REPO_POP, tab="Review", style="height:540px")))

SK = '<span class="t10sk" style="width:%s"></span>'
add_in(GDB, "dash-loading", "Dashboard: reading the history",
       "The page reads Crew’s records on this device. If that takes longer than 400 ms it shows the shape of the tiles, and nothing before that, so a quick read doesn’t flash. The header and labels stay.",
       stage(dash_win(t10body(t10head() + '<div class="t10g">' + "".join(f'<div class="t10c"><span class="t10l">{l}</span>{SK % "46%"}{SK % "78%"}{SK % "62%"}</div>' for l in ("Autonomy", "Cycle time", "Cost", "Revert rate")) + '</div>'), style="height:420px")))

add_in(GDB, "dash-error", "Dashboard: couldn’t read the history",
       "If Crew’s records can’t be read on this device the page says so in plain words, that nothing was changed, and offers Try again. The tiles stay empty rather than showing old numbers. Red is only for the failure.",
       stage(dash_win(t10body(t10head() + '<div class="cwbn red" style="margin:0">' + ic("alert") + '<span>Couldn’t read the run history on this device. Nothing was changed.</span><span class="acts"><span class="ghost">Copy the error</span><span class="btn">Try again</span></span></div>'
                              + '<div class="t10g">' + "".join(f'<div class="t10c"><span class="t10l">{l}</span><span class="t10b">—</span><span class="t10f">Not shown while the history can’t be read</span></div>' for l in ("Autonomy", "Cycle time", "Cost", "Revert rate")) + '</div>'), style="height:450px")))

nar_dash = ('<div style="padding:8px 10px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0;flex:1">'
            '<div class="t10hd"><b style="font-size:13px">Dashboard</b><span class="rtag lo">Sample data</span></div>'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t10sel">{ic("folder")}orbyn-engineering{ic("down")}</span><span class="t10sel">60 days{ic("down")}</span></div>'
            '<div class="t10g t10one">' + t10tile("Autonomy", "71%", "merged without your action", "27 of 38 merges · 60 days") + t10tile("Cycle time", "41 min<small>median</small>", "from brief to merged", "38 merges")
            + t10tile("Revert rate", "5%", "2 of 38 merges reverted", "38 merges") + t10tile("Cost", "Per engine", "own unit, never added up", "38 merges", COST_LINES) + '</div></div>')
add_in(GDB, "dash-narrow-panel", "Dashboard in a 320 px panel",
       "In the side panel the dashboard is one column: the project and period first, then each tile with its sample. The trend bars and the engine and area tables are behind Open in Crew. Nothing scrolls sideways.",
       stage(thread_win(panel_crew(nar_dash, width=320, active="Review"))))

add_in(GDB, "dash-narrow-window", "Dashboard in a narrow window (640 px)",
       "Below 640 px the tiles are two across, then one column; the project and period wrap under the title. The sidebar is behind the toggle.",
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0"><div class="t10hd"><b>Dashboard</b><span class="rtag lo">Sample data</span></div>'
                    f'<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t10sel">{ic("folder")}orbyn-engineering{ic("down")}</span><span class="cwseg"><span>30 days</span><span class="on">60 days</span><span>90 days</span></span></div>'
                    '<div class="t10g t10two">' + t10tile("Autonomy", "71%", "merged without your action", "27 of 38 merges") + t10tile("Cycle time", "41 min<small>median</small>", "brief to merged", "38 merges")
                    + t10tile("Revert rate", "5%", "2 of 38 reverted", "38 merges") + t10tile("Cost", "Per engine", "own unit, never added", "38 merges", COST_LINES) + '</div></div></div>', collapsed=True, crew_n="4", style="width:640px;height:600px")))


# ---- progress audit (invented-progress rule): qualifiers for figures the engine only sometimes reports
_QUOTA = " Quota is shown only where the engine reports a window. Codex reports its subscription windows and plan through its own app-server, so Codex shows a window. Claude Code’s windows are partly built (Not verified until a live window is observed), and OpenCode and other ACP engines report none yet. For those the row says “Quota not reported” and Crew counts no headroom for it, instead of showing a percentage. Engineering confirms per engine when building."
for _id in ("route-card", "route-change", "route-nodata", "crew-card-reassign"):
    patch(_id, None, lambda d: d + _QUOTA)
_COV = " Coverage shows only when the repo produces a coverage report. With none, the row says “Not measured” and has no effect on the tier."
for _id in ("risk-reasons", "risk-popover", "risk-high-full", "risk-high-on", "risk-raised", "flow-you-waiting-on", "tag-same-engine-security"):
    patch(_id, None, lambda d: d + _COV)
