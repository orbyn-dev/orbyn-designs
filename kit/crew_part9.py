"""Orbyn Crew part 9: decisions of record on the Start a crew dialog and the crew header.

Executed by crew.py (exec in its namespace, after crew_part8.py). Reuses start_dlg's pieces from part 8 (PROFILES, seg3, mk, patch), page(), page_head(), window(),
modal(), stage(), add_in(), btn(), ic(), preview(), canvas(), std_nodes(), std_edges(), std_labels(), legend(), board_cols.
Idempotent: crew.py rewrites the page. Class names start with t9 so they never collide with the Engineer styles.
Decisions: a profile may carry a default budget that prefills the dialog (changeable per crew); with no profile budget the Settings default applies; with neither the dialog says
"No budget set" and the header shows raw usage per engine; permission mode and Autopilot are independent ("Hard limits apply in every mode."); redaction off shows a notice row
in the dialog and a small badge on the crew header. Amber only for needs-you; red only for failed.
"""

CSS += """
/* part 9: Start a crew dialog decisions and the redaction badge */
.t9v{display:flex !important;flex-direction:column;align-items:stretch !important;gap:3px !important}
.t9v .t9m{display:flex;align-items:center;gap:6px;min-height:22px}
.t9v .t9m .ch{margin-left:auto;color:var(--t3);display:inline-flex}
.t9v small{color:var(--t3);font-size:11.5px;line-height:1.4;display:block}
.t9v small.t9hl{display:flex;gap:5px;align-items:flex-start;color:var(--t2)}
.t9v small.t9hl .ic{flex:none;margin-top:1px}
.t8tbl>.t8l{align-self:start;padding-top:12px}
.t8tbl>.t8f{align-self:start;padding-top:12px}
.t9bud{display:grid;grid-template-columns:minmax(0,1fr) 150px 170px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden}
.t9bud>div{padding:6px 10px;border-top:1px solid var(--line);color:var(--t1);min-width:0;display:flex;flex-direction:column;justify-content:center}
.t9bud>div:nth-child(-n+3){border-top:0;color:var(--t3);font-size:11.5px}
.t9bud small{display:block;color:var(--t3);font-size:11px}
.t9bud>.t9s{color:var(--t3);font-size:11.5px;justify-content:center}
.t9bud>.t9s.chg{color:var(--t1)}
.t9note{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:9px;background:var(--raise);color:var(--t1);font-size:12.5px}
.t9note .ic{flex:none;color:var(--t3)}
.t9note .lnk{margin-left:auto;color:var(--t1);text-decoration:underline;text-underline-offset:2px;white-space:nowrap}
.t9nobud{display:flex;flex-direction:column;gap:4px;padding:10px 12px;border-radius:10px;background:var(--raise);color:var(--t1)}
.t9nobud b{font-weight:500}
.t9nobud span{color:var(--t3);font-size:12px;line-height:1.45}
.cwcard .ln.t9q{color:var(--t2)}
.t9rb{display:inline-flex;align-items:center;gap:5px;height:18px;padding:0 7px;border-radius:999px;font-size:11px;font-weight:500;color:var(--t2);box-shadow:inset 0 0 0 1px var(--line2);margin-left:6px;white-space:nowrap}
.t9rb .ic{width:12px;height:12px}
"""

G9 = G8
PROFILE_BUDGETS = {"Careful": {"Claude Code": "1,000,000 tokens", "Codex": "$10.00"}}
SETTINGS_BUDGET = {"Claude Code": "1,000,000 tokens", "Codex": "$10.00"}
BUD_ENGINES = (("Claude Code", "Counted in tokens"), ("Codex", "Counted in cost"), ("OpenCode", "Counted in tokens"))
RB = f'<span class="t9rb">{ic("eye")}Redaction off</span>'


def rows9(profile, ap=None, changed=()):
    eng, perm, ap0 = PROFILES[profile]
    ap = ap or ap0
    def frm(k):
        return "Changed here" if k in changed else f"From {profile}"
    def tag(k):
        return f'<div class="t8f{" chg" if k in changed else ""}">{frm(k)}</div>'
    return (f'<div class="t8l">Lead engine and tier</div><div class="t9v"><span class="t9m">{eng}<span class="ch">{ic("down")}</span></span></div>{tag("eng")}'
            f'<div class="t8l">Permission mode</div><div class="t9v"><span class="t9m">{perm}<span class="ch">{ic("down")}</span></span>'
            f'<small>Decides what engines do without asking.</small></div>{tag("perm")}'
            f'<div class="t8l">Autopilot mode</div><div class="t9v"><span class="t9m">{seg3(ap)}</span>'
            f'<small>Decides who answers requests that reach a gate, and what merges by itself.</small>'
            f'<small class="t9hl">{ic("lock")}Hard limits apply in every mode.</small></div>{tag("ap")}')


def bud9(mode, profile="Default", changed=()):
    if mode == "none":
        return ('<div class="t8lab">Budget</div><div class="t9nobud"><b>No budget set</b>'
                '<span>Neither this profile nor Settings › Crew has a default budget. The crew can run without a limit, and the crew header shows raw usage per engine, each in its own unit, with no percentage.</span>'
                f'<span class="ghost" style="align-self:flex-start;margin-top:2px">Set a budget</span></div>')
    src = SETTINGS_BUDGET if mode == "settings" else PROFILE_BUDGETS[profile]
    rows = '<div>Engine</div><div>Limit</div><div>Where it comes from</div>'
    for name, unit in BUD_ENGINES:
        val = src.get(name)
        if name in changed:
            val, tg, cl = "$20.00" if name == "Codex" else "1,500,000 tokens", "Changed here", " chg"
        elif val is None:
            tg, cl = "Not limited", ""
        else:
            tg, cl = (f"From profile {profile}" if mode == "profile" else "From Settings default"), ""
        v = f'<span class="t8mono">{val}</span>' if val else '<span class="t8mono" style="color:var(--t3)">No limit</span>'
        rows += f'<div><b style="font-weight:500">{name}</b><small>{unit}</small></div><div>{v}</div><div class="t9s{cl}">{tg}</div>'
    lead = {"profile": f"The profile {profile} carries a default budget, so the dialog is prefilled with it. Change any line for this crew.",
            "settings": "This profile has no budget of its own, so your default from Settings › Crew applies. Change any line for this crew."}[mode]
    return (f'<div class="t8lab">Budget, in each engine’s own unit</div><div class="t9bud">{rows}</div>'
            f'<div class="t8lab" style="font-size:11.5px">{lead} Units are never added together, so there is no single percentage.</div>')


def dlg9(profile="Default", brief_html="", title="Start a crew", ap=None, changed=(), bud="profile", engine_err=None, redaction_off=False, ctx=""):
    err = (f'<div class="t8err">{ic("x")}<span>{engine_err}</span></div>' if engine_err else "")
    red = (f'<div class="t9note">{ic("eye")}<span>Redaction is off for this project.</span><span class="lnk">Open Settings › Secrets</span></div>' if redaction_off else "")
    bd = bud9(bud, profile, changed) if bud else ""
    return (f'<div class="cwdlg t8dlg"><h4>{title}{preview()}</h4>'
            '<div class="t8lab">Brief</div><div class="t8br">' + brief_html + '</div>' + (f'<div>{ctx}</div>' if ctx else '')
            + '<div class="t8lab">Profile</div><div class="t8prof"><b style="font-weight:500">' + profile + '</b>'
            f'<span style="color:var(--t3)">sets the lead, the permission mode and the Autopilot mode</span><span class="k">{ic("down")}</span></div>'
            + f'<div class="t8tbl">{rows9(profile, ap, changed)}</div>' + err + red + bd
            + f'<div class="ra"><span class="ghost">Cancel</span>{btn("Start crew", dis=bool(engine_err))}</div></div>')


def win9(dlg_html, h=940):
    return stage(window(MAP_BG() + modal(dlg_html), crew_n="4", style=f"height:{h}px"))


# ---- 1. budget: profile default prefills the dialog; Settings default; none
patch("crew-budget-start",
      lambda s: win9(dlg9("Careful", BRIEF_DEF, bud="profile")),
      lambda d: "One dialog starts a crew: the brief, a profile that sets the lead engine and tier, the permission mode and the Autopilot mode (each can be changed here), the budget per engine in its own unit, "
                "and the Autopilot mode with Full available and tagged Default. A profile may carry a default budget, which prefills the dialog; here the profile Careful does, and each line says where it came from. "
                "The person can change any line for this crew. Units are never mixed into one percentage.")
add_in(G9, "crew-budget-from-settings", "Starting a crew: the Settings default budget applies",
       "A profile with no budget of its own leaves the budget to the Settings default (Settings › Crew). The dialog shows the default per engine in its own unit and says each line comes from Settings, and the person can change any of them for this crew. "
       "The numbers are examples.",
       win9(dlg9("Default", BRIEF_DEF, bud="settings")))
add_in(G9, "crew-budget-none-dialog", "Starting a crew: no budget set",
       "With neither a profile budget nor a Settings default, the dialog says “No budget set” and offers Set a budget. Starting is allowed. The crew header then shows raw usage per engine, each in its own unit, and no percentage (crew-budget-none).",
       win9(dlg9("Default", BRIEF_DEF, bud="none"), h=900))

patch("crew-budget-none",
      lambda s: s.replace("No budget · Claude Code 412k tokens", "No budget set · Claude Code 412k tokens"),
      lambda d: "With no budget set (no profile budget and no Settings default) the header says “No budget set” and shows raw usage per engine, each in its own unit, and no percentage. The numbers are examples. "
                "The dialog for this case is crew-budget-none-dialog.")
# a budget stop is quiet ink, never amber (amber is for needs-you only) and never red
patch("crew-budget-exhausted",
      lambda s: s.replace('<div class="ln amb">Stopped · budget:', '<div class="ln t9q">Stopped · budget:'),
      lambda d: d + " The limit came from the profile, the Settings default or a change made in the Start a crew dialog (crew-budget-start).")

# ---- 2. permission mode and Autopilot mode are independent
add_in(G9, "crew-start-independent", "Permission mode and Autopilot mode are independent",
       "The permission mode decides what engines do without asking. Autopilot decides who answers the requests that still reach a gate, and what merges by itself. They need not agree: here the profile Hands-off gives Full access, "
       "and the person has set Autopilot to Off for this crew. The hard limits (secrets, writes outside the worktree, force-push to main and the rest) are policy rules that run before any mode, so the line under the Autopilot field says they apply in every mode.",
       win9(dlg9("Hands-off", BRIEF_DEF, ap="Off", changed=("ap",), bud="none")))

# ---- 3. redaction off: a notice row in the dialog and a badge on the crew header
add_in(G9, "crew-start-redaction-off", "Starting a crew while redaction is off",
       "When “What agents read” redaction is off for the project, the dialog shows a notice row, “Redaction is off for this project”, with a link to the setting. It doesn’t block starting. "
       "The ledger and Crew objects stay masked either way, because that rule is locked on.",
       win9(dlg9("Fast", BRIEF_DEF, bud="settings", redaction_off=True)))


def page_head_rb(**kw):
    return page_head(**kw).replace(preview() + "</h3>", preview() + RB + "</h3>", 1)


add_in("4. Crew map", "crew-header-redaction-off", "Crew header while redaction is off",
       "While “What agents read” redaction is off for the project, a small “Redaction off” badge sits beside Preview in the crew header, on every Crew view. It goes away when the setting is turned back on. This is the Crew map.",
       stage(window(page("Map", canvas(std_nodes() + std_labels(), std_edges()) + legend(), head=page_head_rb()), crew_n="4")))
add_in("5. Taskboard", "crew-header-redaction-off-board", "Crew header while redaction is off, on the Taskboard",
       "The same badge on the Taskboard header. It never replaces the tab strip or the usage line.",
       stage(window(page("Board", f'<div class="cwboard">{board_cols}</div>', inbox=4, head=page_head_rb()), crew_n="4")))
patch("crew-map", None, lambda d: d + " While redaction is off for the project the header also shows a “Redaction off” badge (crew-header-redaction-off).")
patch("crew-board", None, lambda d: d + " While redaction is off for the project the header also shows a “Redaction off” badge (crew-header-redaction-off-board).")

# ---- the two earlier dialog frames, rebuilt on the same dialog
patch("crew-start-prefilled",
      lambda s: win9(dlg9("Fast", BRIEF_BLK, title="Start a crew with this brief", ctx=CTX, changed=("perm",), bud="settings")))
patch("crew-start-profile-invalid",
      lambda s: win9(dlg9("Hands-off", BRIEF_DEF, engine_err="This profile uses Cursor, which is not installed. Pick another engine, or another profile.", bud=None), h=800))
