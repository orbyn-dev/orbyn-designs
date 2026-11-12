"""Orbyn Crew part 19: 4i gaps found while Engineering built the guard and data-class routing (2026-11-13).

Executed by crew.py (exec in its namespace) AFTER crew_part18.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and
every edit asserts that the text it replaces is there. No new CSS: the page head of the published file is kept, so everything here reuses classes that are already in it.

What changed (all decided with Engineering 2; Orbyn never writes .orbyn/crew.json, it only reads it):
  1. Routing log, person-facing: the Approval log has a "Routing" filter that shows one row per routing decision (route-log, route-log-none).
  2. An invalid .orbyn/crew.json (route-class-invalid): every engine is blocked by the rule "crew.json invalid", nothing starts, the task waits in Needs you.
  3. Exit status unknown (guard-approved-person-unknown).
  4. classes-edit and classes-error no longer save to the file: classes-edit is the read-only detail of a class with one action, "Open in editor"; classes-error lists what Orbyn
     found wrong in the file, in words, with "Open in editor" and "Check again". "Add a class" is gone from every class frame (classes-list, classes-readonly, classes-narrow).
  5. guard-settings says what v1 matches: the command line (environment prefixes such as PGHOST and DATABASE_URL, --profile / --context / --project, URLs and git remotes), not env or config files.
  6. prod_targets and safe_targets are THIS DEVICE's lists (Settings > Crew), not part of .orbyn/crew.json, so a repo file can never loosen the guard.
  7. classes-test says "matched case-insensitively" next to the pattern.
  Also: the billing class allowed "Codex · Claude Code" in the class frames but "Codex" in the route cards, which made the "no engine is allowed" example impossible; it is Codex everywhere.
"""
import re

PLUS19 = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
USAGE19 = "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m"


def _p19_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("crew_part19: no section " + id_)


def _p19_sub(id_, old, new, where="s", count=1):
    i = _p19_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:100])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


def _p19_set(id_, s=None, d=None):
    i = _p19_idx(id_)
    g, i_, t, d0, s0 = SECTIONS[i]
    SECTIONS[i] = (g, i_, t, d0 if d is None else d, s0 if s is None else s)


def _p19_after(anchor, id_, title, desc, st):
    i = _p19_idx(anchor)
    SECTIONS.insert(i + 1, (SECTIONS[i][0], id_, title, desc, st))


# ================================================================ 4, 5, 6, 7: the class frames and the guard settings
_P19_N = {}


def _p19_rep(s, key, old, new):
    n = s.count(old)
    if n:
        s = s.replace(old, new)
        _P19_N[key] = _P19_N.get(key, 0) + n
    return s


def _p19_common(s):
    s = _p19_rep(s, "prod-src", "prod_targets<small>.orbyn/crew.json</small>", "prod_targets<small>This device’s list</small>")
    s = _p19_rep(s, "safe-src", "safe_targets<small>.orbyn/crew.json</small>", "safe_targets<small>This device’s list</small>")
    s = _p19_rep(s, "lists-para", "Both live in .orbyn/crew.json, and changing them is a reviewed change to the repo.",
                 "Both are this device’s lists, kept in Settings › Crew on this computer. They are not in .orbyn/crew.json, so a file in the repo can never loosen the guard.")
    s = _p19_rep(s, "match", "Targets are matched against the host names, profile names, project ids, context names and workspace names found in the command, its environment and the project’s config files.",
                 "Orbyn checks the command line: environment prefixes such as PGHOST and DATABASE_URL, the --profile, --context and --project flags, URLs and git remotes. It doesn’t read environment files or config files.")
    s = _p19_rep(s, "h6", "<h6>What is production-linked</h6>", "<h6>What is production-linked · this device’s lists</h6>")
    s = _p19_rep(s, "intro", "They are stored in .orbyn/crew.json in this repo, and that file is the authority: changing it is a normal reviewed change to the repo, with no separate owner role.",
                 "They are stored in .orbyn/crew.json in this repo, and that file is the authority. Orbyn reads it and never writes it: a change is made in the file’s editor and is a normal reviewed change to the repo, with no separate owner role.")
    s = _p19_rep(s, "billing", "Codex · Claude Code", "Codex")
    s = _p19_rep(s, "acts", f'<span class="btn">{PLUS19}Add a class</span><span class="ghost">Test a path</span><span class="ghost">Open .orbyn/crew.json</span>',
                 '<span class="btn">Open in editor</span><span class="ghost">Test a path</span>')
    s = _p19_rep(s, "acts-narrow", f'<span class="btn">{PLUS19}Add a class</span><span class="ghost">Test a path</span>', '<span class="btn">Open in editor</span><span class="ghost">Test a path</span>')
    s = _p19_rep(s, "acts-ro", f'<span class="btn" style="opacity:.4">{PLUS19}Add a class</span><span class="ghost">Test a path</span>',
                 '<span class="btn" style="opacity:.4">Open in editor</span><span class="ghost">Test a path</span>')
    return s


# the Settings column that the earlier final pass gave every Crew Settings frame (rebuilt frames need it too)
def _p19_settings_col(s):
    s = re.sub(_FP2_OLD_COL, lambda m: FP2_COLUMN, s, count=1, flags=re.S)
    assert "Find a setting" in s and 'class="split"' in s
    s = s.replace('<div class="cwsheet" style="max-width:760px">', '<div class="cwsheet" style="max-width:760px;margin-top:44px">', 1)
    m = re.search(r'<div class="app uni has-side collapsed" style="height:(\d+)px">', s)
    assert m
    if int(m.group(1)) < FP2_MIN_H:
        s = s.replace(m.group(0), '<div class="app uni has-side collapsed" style="height:%dpx">' % FP2_MIN_H, 1)
    return s


# ---- classes-edit: the read-only detail of one class, one action
def _ro_drawer():
    return ('<div class="fdr" style="width:400px"><div class="dh"><b>The class billing</b></div><div class="db">'
            + kvbox([("Name", "billing"), ("Where", "Rule 2 in .orbyn/crew.json"), ("Paths", '<span class="t12gl"><span>**/billing/**</span></span>'), ("Allowed engines", "Codex"), ("Lock", "Not locked")])
            + '<p style="margin:0;color:var(--t2);font-size:12.5px;line-height:1.5">Tasks that touch these paths are routed to Codex. A task that also touches another class can use the engines both allow.</p>'
            '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Orbyn reads this file and never writes it. To change the class, open the file in the editor: the change is a normal reviewed change to the repo, and Orbyn reads it again when it is saved.</p></div>'
            f'<div class="da">{btn("Open in editor")}{btn("Close", "ghost")}</div></div>')


_edit_s = with_extra(settings_win(CLS_HEAD + CLS_INTRO + cls_table(1) + CLS_ACTS + t12_lists(), 1180), _ro_drawer())
_edit_s = _p19_settings_col(_p19_common(_edit_s))
_p19_set("classes-edit", s=_edit_s)
_ie = _p19_idx("classes-edit")
SECTIONS[_ie] = (SECTIONS[_ie][0], "classes-edit", "A path class (read-only)",
                 "The detail of one class, read-only: its name, where it is in the file, the path patterns it covers, the engines allowed (or Any engine) and its lock. Orbyn reads .orbyn/crew.json and never writes it, so there is no Save, Add or Delete here: the one action is “Open in editor”, which opens the file. "
                 "A change there is a normal reviewed change to the repo, with no separate owner role, and Orbyn reads the file again when it is saved. A locked class can’t be loosened by personal settings, and agents never edit the file. The target lists below the classes are this device’s lists, not part of the file. "
                 "Sample: names, targets, commands and engines are examples.", _edit_s)

# ---- classes-error: what Orbyn found wrong in the file, in words
_ERR19 = (lambda t: f'<span class="t8err">{ic("alert")}<span>{t}</span></span>')
_problems = ('<div class="t12tb" style="grid-template-columns:130px minmax(0,1fr)"><div class="h">Rule</div><div class="h">What is wrong</div>'
             '<div><b>4 · keys</b></div><div>' + _ERR19("The path pattern **/keys/[ isn’t valid: the bracket isn’t closed.") + '</div>'
             '<div><b>4 · keys</b></div><div>' + _ERR19("No engine is chosen. List the engines allowed, or Any engine.") + '</div>'
             '<div><b>5 · billing</b></div><div>' + _ERR19("The name billing is already used by rule 2. Names must be different.") + '</div></div>')
_ban_err = (f'<div class="t12ban">{ic("alert")}<span><b style="font-weight:500;display:block">Orbyn can’t use .orbyn/crew.json yet</b>It found 3 problems. Until they are fixed, every engine is blocked by the rule “crew.json invalid”, '
            'nothing starts, and a task that needs routing waits in Needs you.</span><span class="acts"><span class="btn">Open in editor</span><span class="ghost">Check again</span></span></div>')
_err_s = settings_win(CLS_HEAD + CLS_INTRO + _ban_err + _problems
                      + '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Orbyn reads the file and never writes it. Fix the rules in the editor, then Check again; nothing is changed until the file is valid, and a mistake never silently becomes a rule.</p>'
                      + t12_lists(True), 1040)
_err_s = _p19_settings_col(_p19_common(_err_s))
_p19_set("classes-error", s=_err_s,
         d="When .orbyn/crew.json has a problem, Orbyn says what is wrong in words, with the rule number: a name used twice, a path pattern that is empty or isn’t valid, no engine chosen. "
           "The file is not used until it is fixed: every engine is blocked by the rule “crew.json invalid”, nothing starts, and a task that needs routing waits in Needs you (see the Route card for an invalid file). "
           "Orbyn reads the file and never writes it, so the actions are “Open in editor” and “Check again”, which reads the file again. A mistake never silently becomes a rule. Red marks the problems. "
           "Sample: rule numbers, names and patterns are examples. Workers run as you, with your machine’s permissions.")
_ie = _p19_idx("classes-error")
SECTIONS[_ie] = (SECTIONS[_ie][0], "classes-error", "Path classes: what is wrong in the file, in words", SECTIONS[_ie][3], SECTIONS[_ie][4])

# ---- the other class frames and the guard settings
for _id in ("classes-list", "classes-readonly", "classes-test", "classes-narrow", "guard-settings"):
    _i = _p19_idx(_id)
    _g, _i_, _t, _d, _s = SECTIONS[_i]
    SECTIONS[_i] = (_g, _i_, _t, _d, _p19_common(_s))

_p19_sub("classes-list", "That file is the authority: changing it is a normal reviewed change to the repo, with no separate owner role.",
         "That file is the authority, and Orbyn reads it and never writes it: “Open in editor” opens it, and changing it is a normal reviewed change to the repo, with no separate owner role.", where="d")
_p19_sub("classes-list", "prod_targets (always guarded) and safe_targets (exempt).",
         "prod_targets (always guarded) and safe_targets (exempt), which are this device’s lists, kept in Settings › Crew and not in the file.", where="d")
_p19_sub("classes-readonly", "and the add, edit and lock controls are dimmed.", "and Open in editor is dimmed.", where="d")
_p19_sub("classes-test", "Nothing is saved by testing.",
         "Nothing is saved by testing. Patterns match case-insensitively, and file names are unicode-normalised on macOS; the result says “matched case-insensitively” next to the pattern.", where="d")
_p19_sub("classes-test", "<span>Matches</span><b>auth-paths, by **/auth/**</b>", "<span>Matches</span><b>auth-paths, by **/auth/** · matched case-insensitively</b>")
# the added sentences make the page about 16 px taller than its 1400 px window
_p19_sub("classes-test", 'collapsed" style="height:1400px">', 'collapsed" style="height:1440px">')
_p19_sub("classes-narrow", "Editing opens full width.", "Open in editor opens the file, which Orbyn reads and never writes.", where="d")
_p19_sub("guard-settings", '<div style="display:flex;gap:8px"><span class="btn">Mark a target</span><span class="ghost">Open .orbyn/crew.json</span></div>',
         '<div style="display:flex;gap:8px"><span class="btn">Mark a target</span></div>')
_p19_sub("guard-settings", "Targets are matched against host names, profile names, project ids, context names and workspace names found in the command, its environment and the project’s config files.",
         "In this version Orbyn checks the command line: environment prefixes such as PGHOST and DATABASE_URL, the --profile, --context and --project flags, URLs and git remotes. It doesn’t read environment files or config files.", where="d")
_p19_sub("guard-settings", ".orbyn/crew.json can add prod_targets (always guarded) and safe_targets (exempt, for example a throwaway staging database); both lists are shown.",
         "prod_targets (always guarded) and safe_targets (exempt, for example a throwaway staging database) are this device’s lists, kept in Settings › Crew on this computer and not in .orbyn/crew.json, so a file in the repo can never loosen the guard; both lists are shown, and “Mark a target” adds to them.", where="d")
for _id in ("guard-denied", "guard-denied-no-second", "guard-approved"):
    _p19_sub(_id, "production-linked, marked by the rule prod-targets", "production-linked, listed in this device’s prod_targets")
for _k in ("prod-src", "safe-src", "lists-para", "match", "h6", "intro", "billing", "acts", "acts-narrow", "acts-ro"):
    assert _P19_N.get(_k), ("crew_part19: rule never matched", _k)
assert not any(("Add a class" in s) or ("Save</span>" in s) for g, i, t, d, s in SECTIONS if i.startswith("classes-")), "a class frame still adds or saves"
assert not any("Codex · Claude Code</div>" in s for g, i, t, d, s in SECTIONS if i.startswith("classes-"))

# ================================================================ 3. exit status unknown
_s = SECTIONS[_p19_idx("guard-approved-person")][4]
for _old, _new in (("<span>Approved at</span><b>16:02 · exit 0</b>", "<span>Approved at</span><b>16:02 · exit status unknown</b>"),
                   ('<span class="apchip ok">Approved by you</span><span class="apchip dim">Guard</span>', '<span class="apchip ok">Approved by you</span><span class="apchip dim">Guard</span><span class="apchip dim">Exit status unknown</span>'),
                   ("The ledger keeps your approval with the command and its exit status.",
                    "The ledger keeps your approval with the command. The engine never reported an exit status for it, so the ledger says “Exit status unknown” instead of a number; that isn’t a failure and isn’t a success."),
                   ('<span><span class="apchip ok">You · once</span></span><span><span class="apchip ok">Approved by you</span></span></div><div class="r">',
                    '<span><span class="apchip ok">You · once</span></span><span><span class="apchip ok">Approved by you</span><small style="margin-top:3px">Exit status unknown</small></span></div><div class="r">')):
    assert _old in _s, _old[:80]
    _s = _s.replace(_old, _new, 1)
_p19_after("guard-approved-person", "guard-approved-person-unknown", "Guard: approved by you, exit status unknown",
           "Like “approved by you”, but the engine never reported an exit status for the command (the process ended without one, or the engine doesn’t report it). The drawer says “Exit status unknown” in neutral ink (the row’s Result column, behind the drawer in this frame, says it too): it isn’t drawn as a pass or a failure, "
           "and the ledger keeps your approval, the command and the target as usual. You are the final authority and this isn’t counted as a second key. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
           _s)

# ================================================================ 1. the routing log (Approval log, Routing filter)
# crew.json is read as a commit and blob: the two short hashes say which version of the file made the decision
_RL_CJ = ("a1c4e7d", "5be90f2")


def _rl_row(time, task, cls, blocked, chosen, chip_html, sel=False):
    name, pats, paths, more = cls
    chips = "".join(f"<span>{p}</span>" for p in paths) + (f'<small style="display:inline-flex;margin-left:2px;white-space:nowrap">+{more} more</small>' if more else "")
    blk = "".join(f'<small style="white-space:normal;color:var(--t2)"><b style="display:inline;font-weight:500;color:var(--t1)">{e}</b> · {why}</small>' for e, why in blocked) if blocked \
        else '<small style="color:var(--t3)">No engine blocked</small>'
    ch = (f'<b>{chosen[0]}</b><small>{chosen[1]}</small>' if chosen[0] else f'<b style="color:var(--t3)">No engine</b><small>{chosen[1]}</small>')
    return (f'<div class="r{" sel" if sel else ""}" style="grid-template-columns:50px minmax(0,1.7fr) minmax(0,1.5fr) minmax(0,1.05fr) 104px 124px;align-items:start">'
            f'<span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3);padding-top:2px">{time}</span>'
            f'<div style="min-width:0"><b>{task}</b><small>Class {name} · {pats}</small><span class="t12gl" style="margin-top:4px">{chips}</span></div>'
            f'<div style="min-width:0;display:flex;flex-direction:column;gap:3px">{blk}</div>'
            f'<div style="min-width:0">{ch}</div>'
            f'<div style="min-width:0"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t1)">{_RL_CJ[0]}</span><small>blob {_RL_CJ[1]}</small></div>'
            f'<span>{chip_html}</span></div>')


_RL_HEAD = ('<div class="r h" style="grid-template-columns:50px minmax(0,1.7fr) minmax(0,1.5fr) minmax(0,1.05fr) 104px 124px"><span>Time</span><span>Task, class and sample paths</span><span>Blocked by a rule</span>'
            '<span>Chosen</span><span>crew.json</span><span>Result</span></div>')
_RL_AUTH = _rl_row("14:02", "Use next in the auth redirect", ("auth-paths", "**/auth/**", ["auth/redirect.ts", "auth/redirect.test.ts", "auth/session.ts"], 2),
                   [("Codex · GPT-5.5", "auth-paths allows Claude"), ("OpenCode · DeepSeek V4", "auth-paths allows Claude")],
                   ("Claude Code · Sonnet 5.5", "Allowed by auth-paths"), chip("Routed", "ok"))
_RL_DOCS = _rl_row("13:41", "Update the login docs", ("docs", "docs/**, *.md", ["docs/login.md", "README.md"], 0), [],
                   ("Claude Code · Sonnet 5.5", "Allowed: any engine"), chip("Routed", "ok"))
_RL_BILL = _rl_row("13:20", "Add the invoice rounding test", ("billing", "**/billing/**", ["billing/invoice.ts", "billing/round.ts", "billing/round.test.ts"], 2),
                   [("Claude Code · Sonnet 5.5", "billing allows Codex"), ("OpenCode · DeepSeek V4", "billing allows Codex")],
                   ("Codex · GPT-5.5", "Allowed by billing"), chip("Routed", "ok"))
_RL_NONE = _rl_row("14:20", "Show the invoice total after login", ("auth-paths and billing", "**/auth/**, **/billing/**", ["auth/redirect.ts", "billing/invoice.ts"], 0),
                   [("Claude Code · Sonnet 5.5", "billing allows Codex"), ("Codex · GPT-5.5", "auth-paths allows Claude"), ("OpenCode · DeepSeek V4, Cursor", "both rules")],
                   (None, "Waiting in Needs you"), chip("No engine allowed", "am"), sel=False)


def _rl_win(rows, n_routing, needs, sel_none=False, style=""):
    filt = (f'<div class="cwtool"><span>Show</span><span class="fil">Requests · 6</span><span class="fil on">Routing · {n_routing}</span>'
            '<span style="margin-left:auto">Routing is decided by code from .orbyn/crew.json, before any engine is scored</span></div>')
    flk = ('<div class="flk" style="margin-top:auto"><span>Result:</span>' + chip("Routed", "ok") + (chip("No engine allowed", "am") if sel_none else "")
           + '<span style="margin-left:auto">Every routing decision is in the ledger with its rule and the version of crew.json that made it. Sample: tasks, paths and engines are examples.</span></div>')
    body = (inbox_tool(counts=(f"Needs you · {needs}", "Approvals · 6")) + filt + aphead("Approval log", " " + chip("Routing · Today · Sat 7 Nov 2026", "dim"))
            + f'<div style="padding-top:8px"><div class="aplog" style="padding:0 20px">{_RL_HEAD}{rows}</div></div>' + flk)
    out = stage(cwin(body, tab="Inbox", inbox=needs, style=style))
    out = out.replace("Codex $3.20 of $10", "Codex 62% of its weekly limit")
    assert "$3.20" not in out and USAGE19 in out
    return out


_p19_after("approval-log", "route-log", "Approval log: routing decisions",
           "The Approval log has a “Routing” filter. Besides the requests agents make, every routing decision is one row: the task, the path class it touched with its pattern and up to three sample paths (then “N more”), "
           "each engine a rule blocked with the rule’s name and why, the engine chosen, and which version of .orbyn/crew.json made the decision (a commit and a blob, as short hashes). Routing is decided by code before any engine is scored, so this is a record, not a ranking. "
           "A task that touches no sensitive class says “Allowed: any engine”. Select a row for the whole decision; the same text is on the task’s Route card. Sample: tasks, paths, engines and hashes are examples. Workers run as you, with your machine’s permissions.",
           _rl_win(_RL_AUTH + _RL_DOCS + _RL_BILL, 3, 4))
_p19_after("route-log", "route-log-none", "Approval log: a routing decision with no engine allowed",
           "When the rules of the classes a task touches leave no engine, the routing row says “No engine allowed” in amber, because the task waits in Needs you and nothing starts. The row lists every engine with the rule that blocked it, "
           "and the version of .orbyn/crew.json that made the decision. The Needs you count includes the task. It never falls back to an engine a rule blocks. Sample: tasks, paths, engines and hashes are examples. Workers run as you, with your machine’s permissions.",
           _rl_win(_RL_NONE + _RL_AUTH + _RL_DOCS + _RL_BILL, 4, 5, sel_none=True, style="height:760px"))
_p19_sub("approval-log", "A request that carries a secret shows the value masked and says that one was hidden.",
         "A request that carries a secret shows the value masked and says that one was hidden. A “Routing” filter shows the routing decisions too (see route-log).", where="d")

# ================================================================ 2. an invalid .orbyn/crew.json (Route card)
_inv_left = ('<div class="col"><div class="fbx"><h6>The file</h6><div class="fkv"><span>File</span><b>.orbyn/crew.json</b><span>Problem</span><b>Rule 3 has no engines listed.</b><span>Read</span><b>14:20</b></div></div>'
             '<div class="fbx"><h6>What Orbyn does</h6><p>It can’t tell which engines the rules allow, so it blocks every engine until the file is valid. It never guesses and never falls back to an engine.</p></div></div>')
_inv_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>'
              + "".join(rej("lock", n, 'Blocked by rule: the file isn’t valid <span class="rtag" style="margin-left:4px">crew.json invalid</span>') for n in ("Claude Code · Sonnet 5.5", "Codex · GPT-5.5", "OpenCode · DeepSeek V4"))
              + rej("lock", "Cursor", "Blocked by rule: the file isn’t valid, and not signed in") + '</div>')
_inv_box = ('<div class="fbx amber" style="margin:0 20px 8px"><h6>What you can do</h6><p>Open the file in the editor and fix the rule, then Check again. The task keeps its place in Needs you and nothing starts until the file is valid. '
            'Nothing runs on an engine because a rule couldn’t be read.</p></div>')
_p19_after("route-class-none", "route-class-invalid", "Route card: .orbyn/crew.json isn’t valid",
           "When .orbyn/crew.json can’t be used, every engine is blocked by the rule “crew.json invalid”, nothing starts, and the task waits in Needs you with the problem in words (here “Rule 3 has no engines listed.”). "
           "The cases are: the file can’t be read, it is too big, it is a symlink, it has the wrong version, or a rule is bad (no engines listed, a path pattern that isn’t valid, a name used twice). The Route card lists every engine with the same reason, "
           "and offers “Open in editor” and “Check again”, which reads the file again. Orbyn never writes the file. The task is in Needs you, in amber; the decision is in the ledger and in the Approval log under Routing. "
           "Sample: rules and engines are examples.",
           stage(cls_page(f'<div style="padding:12px 20px 0"><div class="frh"><b>Why no engine was picked</b>{sp("needs")}</div></div>'
                          '<div class="cwstate" style="margin:6px 20px 0;max-width:none;flex:none"><b>.orbyn/crew.json isn’t valid, so no engine was started</b><p>Orbyn couldn’t use the file. Nothing was started. The decision is in the ledger.</p></div>'
                          f'<div class="rtc">{_inv_left}{_inv_right}</div>{_inv_box}<div style="padding:0 20px 12px"><div style="display:flex;gap:8px;flex-wrap:wrap"><span class="btn">Open in editor</span><span class="ghost">Check again</span></div>{RUNAS_UI}</div>')))
