"""Orbyn Crew part 8: the masked ledger (no secrets in any object) and ONE Start a crew dialog (profile, budget, Autopilot mode).

Executed by crew.py (exec in its namespace, after crew_part7.py). Reuses cwin(), ccrumb(), modal(), window(), page(), canvas(), std_nodes(),
std_edges(), legend(), drawer(), btn(), chip(), ic(), preview(), stage(), add_in(), SECTIONS.
Idempotent: crew.py rewrites the page. Class names start with t8 so they never collide with the Engineer styles.
Rules kept: amber only for needs-you, red only for failed or an error, no "first"/"only" claims in copy, nothing says "live" for an ACP engine.
"""

CSS += """
/* part 8: masked ledger and the Start a crew dialog */
#report-proof .app{height:790px}#report-proof .xdif{flex:none}
.t8m{display:inline-block;background:var(--sel);color:var(--t2);border-radius:4px;padding:0 5px;letter-spacing:1px;box-shadow:inset 0 0 0 1px var(--line);font-family:var(--mono);font-size:11.5px;line-height:18px;vertical-align:1px}
.t8mono{font-family:var(--mono);font-size:11.5px;color:var(--t1)}
.t8r{display:grid;grid-template-columns:64px 170px minmax(0,1fr) 270px;gap:14px;padding:9px 20px;border-bottom:1px solid var(--line);align-items:start;font-size:12.5px;color:var(--t1);line-height:1.5}
.t8r.h{padding-top:7px;padding-bottom:7px;color:var(--t3);font-size:11.5px;position:static;border-bottom:1px solid var(--line)}
.t8r .t{font-family:var(--mono);font-size:11.5px;color:var(--t3)}
.t8r .w{color:var(--t2)}
.t8r .n{color:var(--t3);font-size:12px}
.t8r.t8sel{background:var(--sel)}
.t8foot{display:flex;gap:8px;align-items:flex-start;padding:12px 20px;color:var(--t3);font-size:12px;line-height:1.5}
.t8foot .ic{flex:none;margin-top:2px}
.t8lock{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;background:var(--raise);color:var(--t1);font-size:12.5px}
.t8lock>.t8lt{flex:1;min-width:0}
.t8lock .t8swc{flex:none;display:inline-flex;align-items:center;gap:6px;color:var(--t2);font-size:12px;white-space:nowrap}
.t8sw{width:30px;height:18px;flex:none;border-radius:9px;background:var(--t3);position:relative;opacity:.55;flex:none}
.t8sw::after{content:"";position:absolute;right:2px;top:2px;width:14px;height:14px;border-radius:50%;background:var(--main)}
.t8dlg{width:600px;gap:9px}
.t8dlg .t8br{min-height:46px;border-radius:9px;background:var(--raise);padding:8px 10px;color:var(--t1);line-height:1.45}
.t8dlg .t8lab{color:var(--t3);font-size:12px}
.t8dlg .t8prof{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:9px;background:var(--raise);color:var(--t1)}
.t8dlg .t8prof .k{margin-left:auto;color:var(--t3);font-size:12px;white-space:nowrap}
.t8tbl{display:grid;grid-template-columns:150px minmax(0,1fr) 120px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden}
.t8tbl>div{padding:7px 10px;border-top:1px solid var(--line);min-width:0;color:var(--t1);display:flex;align-items:center;gap:6px}
.t8tbl>div:nth-child(-n+3){border-top:0}
.t8tbl>.t8l{color:var(--t3)}
.t8tbl>.t8f{color:var(--t3);font-size:11.5px;justify-content:flex-end;white-space:nowrap}
.t8tbl>.t8f.chg{color:var(--t1)}
.t8tbl .ch{margin-left:auto;color:var(--t3);display:inline-flex}
.t8seg{display:inline-flex;gap:2px;padding:2px;border-radius:9px;background:var(--bg);box-shadow:inset 0 0 0 1px var(--line);width:max-content}
.t8seg span{height:22px;padding:0 10px;border-radius:7px;display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--t2);white-space:nowrap}
.t8seg span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line2)}
.t8seg .dflt{font-size:11px;color:var(--t3)}
.t8bud{display:grid;grid-template-columns:minmax(0,1fr) 150px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden}
.t8bud>div{padding:6px 10px;border-top:1px solid var(--line);color:var(--t1);min-width:0}
.t8bud>div:nth-child(-n+2){border-top:0;color:var(--t3);font-size:11.5px}
.t8bud small{display:block;color:var(--t3);font-size:11px}
.t8err{display:flex;gap:6px;align-items:flex-start;color:var(--red);font-size:12px;line-height:1.45}
.t8err .ic{flex:none;margin-top:2px}
.t8ctx{display:inline-flex;align-items:center;gap:6px;height:22px;padding:0 8px;border-radius:7px;background:var(--sel);color:var(--t1);font-size:12px;white-space:nowrap}
"""


def mk(t="••••••••"):
    return f'<span class="t8m">{t}</span>'


def patch(id_, fn_s=None, fn_d=None):
    """Rewrite a section already in SECTIONS (the stage html, the description)."""
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            SECTIONS[i] = (g, i_, t, fn_d(d) if fn_d else d, fn_s(s) if fn_s else s)
            return
    raise SystemExit("patch: no section " + id_)


# ================================================================ 1. the masked ledger
G8 = "23. Ledger and starting a crew"


def lrow(t, who, what, note, sel=False):
    return f'<div class="t8r{" t8sel" if sel else ""}"><span class="t">{t}</span><span class="w">{who}</span><span>{what}</span><span class="n">{note}</span></div>'


LEDGER_ROWS = (
    lrow("14:02", "Codex · worker", f'Ran <span class="t8mono">npm run deploy</span> with <span class="t8mono">AWS_SECRET_ACCESS_KEY=</span>{mk()}', "Exit 0 · 9.7 s · 1 value hidden")
    + lrow("14:05", "Claude Code · lead", "Brief sent: fix the deploy script’s retry, evidence <span class=\"t8mono\">block 14:02</span>", "Nothing hidden")
    + lrow("14:09", "Codex · worker", f'Tried to write <span class="t8mono">.env.staging</span> {mk("••••••••••")}', "1 value hidden · stopped by the rule “No secrets in any object”", sel=False)
    + lrow("14:11", "OpenCode · worker", f'Read <span class="t8mono">config/staging.json</span>: <span class="t8mono">apiToken</span> {mk("••••••")}', "1 value hidden")
    + lrow("14:14", "Claude Code · lead", "Lease on <span class=\"t8mono\">scripts/deploy.sh</span> moved to Worker 2", "Nothing hidden"))

LEDGER_TOOL = ('<div class="cwtool"><span class="fil on">' + ic("list") + 'All entries' + ic("down") + '</span><span class="fil">Commands</span><span class="fil">Briefs</span><span class="fil">Leases</span><span class="fil">Approvals</span>'
               '<span class="srch" style="margin-left:auto">' + ic("search") + 'Find an entry</span></div>')
LEDGER_HEAD = '<div class="t8r h"><span>Time</span><span>Who</span><span>What happened</span><span>Notes</span></div>'
LEDGER_FOOT = (f'<div class="t8foot">{ic("lock")}<span>Secret values are masked before an entry is written, so there is nothing to reveal here. Reveal exists only where a value was shown on your own computer, in the terminal block, and it is local only. '
               'The ledger is hash-chained and never truncated.</span></div>')


def ledger_win(sel=None, extra=""):
    body = (ccrumb(["Report"], "Ledger") + '<div style="padding:10px 20px 6px;flex:none;color:var(--t2);font-size:12.5px">The ledger records what the crew did, in order, with the proof of each entry. Secret values never appear in it.</div>'
            + LEDGER_TOOL + LEDGER_HEAD + LEDGER_ROWS + LEDGER_FOOT)
    return stage(cwin(body, tab="Report", extra=extra))


add_in(G8, "crew-ledger-masked", "The ledger: secret values are masked",
       "The Crew ledger records what the crew did. A value that looks like a secret is masked before the entry is written, and the entry says how many values were hidden. "
       "Reveal is not offered here: it exists only on your own computer, in the terminal block where the value was shown, and it is local only. The masked entries look the same in Flow, the report and the PR proof. Sample data.",
       ledger_win())

lock_body = (
    f'<div class="t8lock">{ic("lock")}<span class="t8lt"><b style="font-weight:500">Hide secret values</b><br><span style="color:var(--t3);font-size:12px">In the ledger and in every Crew object</span></span><span class="t8swc"><span class="t8sw"></span>On</span></div>'
    '<div class="fbx"><h6>Why it is locked</h6><p>“No secrets in any object” is a hard rule. It can’t be turned off in Settings, by a repo rule or by a lead, because anything Crew stores is shared: the ledger, briefs, board facts, reports, proofs and the PR attestation.</p></div>'
    '<div class="fbx"><h6>What you can change</h6><p>Whether agents can read a secret on your computer is a per-project choice in Settings › Secrets. Turning it off shows a warning and a visible “Redaction off” indicator on the thread. It never un-hides anything in a Crew object.</p></div>'
    '<div class="fbx"><h6>This entry</h6><div class="fkv"><span>Time</span><b>14:09</b><span>Who</span><b>Codex · worker</b><span>Tried to write</span><b class="t8mono">.env.staging</b><span>Result</span><b>Stopped · 1 value hidden</b></div></div>')
add_in(G8, "crew-ledger-redaction-locked", "Redaction in the ledger is locked on",
       "Selecting an entry that was stopped by the rule opens why. The switch is shown, on and locked, with its reason, so people can see that it is a hard rule and not a setting someone forgot. "
       "Redaction of what agents read is a different, per-project choice in Settings › Secrets and is not locked.",
       stage(cwin(ccrumb(["Report"], "Ledger") + '<div style="padding:10px 20px 6px;flex:none;color:var(--t2);font-size:12.5px">The ledger records what the crew did, in order, with the proof of each entry. Secret values never appear in it.</div>'
                  + LEDGER_TOOL + LEDGER_HEAD + LEDGER_ROWS.replace('<div class="t8r"><span class="t">14:09</span>', '<div class="t8r t8sel"><span class="t">14:09</span>', 1) + LEDGER_FOOT,
                  tab="Report", extra=drawer("Redaction · locked on", f'<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="rtag">{ic("lock")}Hard rule</span></div>', lock_body,
                                              btn("Open Settings › Secrets", "ghost") + btn("Close", "ghost"), w=400))))

# the same masks where Crew shows command output or a request that carries a value
patch("report-proof",
      lambda s: s.replace("Tests: 3 passed, 3 total</div>", f'Tests: 3 passed, 3 total\n\nEnvironment\n  CI=true\n  SESSION_SECRET={mk()}</div><p style="margin:6px 0 0;color:var(--t3);font-size:11.5px">1 value hidden. Crew masks secret values before it keeps any output.</p>', 1),
      lambda d: d + " Secret values in the kept output are masked, and the line under it says how many were hidden.")
patch("approval-log", None, lambda d: d + " A request that carries a secret shows the value masked and says that one was hidden.")
_GEN = "Run the generated script scripts/gen.sh"
for _i, (_g, _id, _t, _d, _s) in enumerate(SECTIONS):
    if _GEN in _s:
        _s2 = _s.replace(_GEN, f'Run scripts/gen.sh, DEPLOY_TOKEN {mk("•••••")}')
        _s2 = _s2.replace("Claude Code · Sonnet 5.5 · medium risk</small>", "Claude Code · Sonnet 5.5 · medium risk · 1 value hidden</small>")
        SECTIONS[_i] = (_g, _id, _t, _d, _s2)

# ================================================================ 2. ONE Start a crew dialog
PROFILES = {
    "Default": ("Claude Code · Opus 5.5 · High", "Auto edits", "Full"),
    "Careful": ("Claude Code · Opus 5.5 · High", "Supervised", "On"),
    "Fast": ("Codex · GPT-5.5 · Medium", "Auto", "Full"),
    "Hands-off": ("Cursor · Auto · Medium", "Full access", "Full"),
}


def seg3(on, changed=False):
    items = ""
    for m in ("Off", "On", "Full"):
        cls = " on" if m == on else ""
        extra = ' <span class="dflt">Default</span>' if m == "Full" else ""
        items += f'<span class="{cls.strip()}">{m}{extra}</span>'
    return f'<span class="t8seg">{items}</span>'


def start_dlg(profile="Default", brief_html="", title="Start a crew", intro=None, engine_err=None, budget=True, ctx="", changed=()):
    eng, perm, ap = PROFILES[profile]
    tier_perm = {"Supervised": "", "Auto edits": "", "Auto": "", "Full access": ""}
    def frm(k):
        return "Changed here" if k in changed else f"From {profile}"
    rows = (f'<div class="t8l">Lead engine and tier</div><div>{eng}<span class="ch">{ic("down")}</span></div><div class="t8f{" chg" if "eng" in changed else ""}">{frm("eng")}</div>'
            f'<div class="t8l">Permission mode</div><div>{perm}<span class="ch">{ic("down")}</span></div><div class="t8f{" chg" if "perm" in changed else ""}">{frm("perm")}</div>'
            f'<div class="t8l">Autopilot mode</div><div>{seg3(ap)}</div><div class="t8f{" chg" if "ap" in changed else ""}">{frm("ap")}</div>')
    err = (f'<div class="t8err">{ic("x")}<span>{engine_err}</span></div>' if engine_err else "")
    bud = ""
    if budget:
        bud = ('<div class="t8lab">Budget, in each engine’s own unit</div><div class="t8bud"><div>Engine</div><div>Limit</div>'
               '<div><b style="font-weight:500">Claude Code</b><small>Counted in tokens</small></div><div class="t8mono">1,000,000 tokens</div>'
               '<div><b style="font-weight:500">Codex</b><small>Counted in cost</small></div><div class="t8mono">$10.00</div>'
               '<div><b style="font-weight:500">OpenCode</b><small>Counted in tokens</small></div><div class="t8mono" style="color:var(--t3)">No limit</div></div>'
               '<div class="t8lab" style="font-size:11.5px">Units are never added together, so there is no single percentage. Your default budget is in Settings › Crew.</div>')
    start_dis = bool(engine_err)
    return (f'<div class="cwdlg t8dlg"><h4>{title}{preview()}</h4>'
            + (f'<p>{intro}</p>' if intro else '')
            + '<div class="t8lab">Brief</div><div class="t8br">' + brief_html + '</div>' + (f'<div>{ctx}</div>' if ctx else '')
            + '<div class="t8lab">Profile</div><div class="t8prof"><b style="font-weight:500">' + profile + '</b>'
            f'<span style="color:var(--t3)">sets the lead, the permission mode and the Autopilot mode</span><span class="k">{ic("down")}</span></div>'
            + f'<div class="t8tbl">{rows}</div>' + err + bud
            + f'<div class="ra"><span class="ghost">Cancel</span>{btn("Start crew", dis=start_dis)}</div></div>')


BRIEF_DEF = "Fix the login redirect, then get the CLI and the API ready for review."
MAP_BG = lambda: page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4)

patch("crew-budget-start",
      lambda s: stage(window(MAP_BG() + modal(start_dlg("Default", BRIEF_DEF)), crew_n="4")),
      lambda d: "One dialog starts a crew: the brief, a profile that sets the lead engine and tier, the permission mode and the Autopilot mode (each can be changed here), the budget per engine in its own unit, "
                "and the Autopilot mode with Full selected and tagged Default. The default budget lives in Settings › Crew. A limit is optional, and units are never mixed into one percentage.")
patch("crew-budget-none", None, lambda d: d + " The budget is the one set in the Start a crew dialog (crew-budget-start); with none set, this is what the header shows.")
patch("crew-budget-exhausted", None, lambda d: d + " The limit came from the Start a crew dialog (crew-budget-start).")

CTX = f'<span class="t8ctx">{ic("term")}Block 14:02 · exit 1 · 1 value hidden</span>'
BRIEF_BLK = f'<span class="t8mono">npm run deploy</span> failed with exit 1. Find out why and fix the deploy script’s retry. The key was {mk()} in the block, and stays hidden.'
add_in(G8, "crew-start-prefilled", "Start a crew with this brief",
       "“Ask Crew to fix” on a terminal block, or a hand-written brief, opens this same dialog prefilled: the brief and a chip for the block it came from, with the block’s secrets still masked. "
       "The profile here is Fast, so the lead, the permission mode and the Autopilot mode come from it, and the person has changed the permission mode for this crew. Nothing starts until Start crew.",
       stage(window(MAP_BG() + modal(start_dlg("Fast", BRIEF_BLK, title="Start a crew with this brief", ctx=CTX, changed=("perm",))), crew_n="4")))

add_in(G8, "crew-start-profile-invalid", "A profile that can’t start",
       "A profile whose engine isn’t installed or isn’t signed in can’t start a crew. The dialog says so in one line under the table, keeps everything the person typed, and disables Start crew. "
       "Crew never swaps in another engine on its own: the person picks another engine or another profile.",
       stage(window(MAP_BG() + modal(start_dlg("Hands-off", BRIEF_DEF, engine_err="This profile uses Cursor, which is not installed. Pick another engine, or another profile.", budget=False)), crew_n="4")))
