"""Orbyn Crew part 21: "Approve it myself" hands off to the system dialog, and what .orbyn/crew.json holds in v1 (2026-11-13).

Executed by crew.py (exec in its namespace) AFTER crew_part20.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and every edit
asserts that the text it replaces is there. No new CSS (the published page head is kept).

PART 1. guard-approve-myself ("Approve it myself" from a denied command or a Needs you item) is the SAME action as Approve once (approval-confirm): it hands off to the native OS dialog
and needs the Orbyn desktop app. In a plain browser tab it shows approval-browser's "Approving once needs the Orbyn desktop app." The frame now draws the click on "Approve it myself"
handing off to that dialog over the denied card (the target and the reason stay on the card behind it); there is no separate in-app dialog. guard-denied, guard-denied-no-second,
guard-needsyou and guard-approved-person say so.

PART 2. What .orbyn/crew.json is read for in v1 (confirmed by Engineering 2): (a) lanes (review lanes: `lane`, optional `when.paths`, `locked`; a repo rule can only ADD a lane or tighten,
never remove one), (b) allowed_hosts (hostnames the repo allows, read at the base commit; anything else beyond loopback is denied), (c) the repository's own checks (`required`, `checks` with
`run` and `when`, run at the commit before the merge), (d) classes (path classes: name, paths, engines, reason). Orbyn only reads the file and never writes it. NOT in the file in v1: stages,
destructive patterns, autonomy thresholds, prod_targets/safe_targets, engine lists outside the classes, triggers for background crews, post and exchange limits, merge authority. Every frame
claim of that kind is corrected below (the table of what was checked is in the PR body).
"""
import re

_G21 = "12. Guard"  # (not used for placement: the frames keep their groups)


def _p21_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("crew_part21: no section " + id_)


def _p21_sub(id_, old, new, where="s", count=1):
    i = _p21_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = {"s": s, "d": d, "t": t}[where]
    assert old in txt, ("crew_part21", id_, where, old[:120])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, txt if where == "t" else t, txt if where == "d" else d, txt if where == "s" else s)


def _p21_dappend(id_, text):
    i = _p21_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    assert text not in d
    SECTIONS[i] = (g, i_, t, d.rstrip() + " " + text, s)


# ================================================================ PART 1: "Approve it myself" -> the system dialog
_CMD21 = 'psql "$PROD_DATABASE_URL" -c "TRUNCATE audit_log"'


def _native21(cmd, worker, task):
    box = (f'<div role="alertdialog" aria-label="Approve this command once?" style="width:460px;box-sizing:border-box;padding:22px 22px 18px;border-radius:14px;'
           f'background:var(--main);color:var(--t1);box-shadow:0 24px 70px rgba(0,0,0,.38),0 0 0 .5px rgba(127,127,127,.5);font-family:{_SYS20};'
           f'display:grid;grid-template-columns:56px minmax(0,1fr);gap:0 16px">'
           f'<div>{_ICON20}</div><div style="min-width:0">'
           '<div style="font-size:13px;font-weight:700;line-height:1.3">Approve this command once?</div>'
           f'<div style="font-family:{_MONO20};font-size:11.5px;line-height:1.5;padding:8px 10px;margin-top:10px;border-radius:7px;background:rgba(127,127,127,.16);color:var(--t1);overflow-wrap:break-word">{cmd}</div>'
           f'<div style="margin-top:10px;font-size:12px;line-height:1.5;color:var(--t2)">Worker: {worker}<br>Task: {task}</div>'
           '<div style="margin-top:10px;font-size:12px;line-height:1.5;color:var(--t1)">This approves this one command. It cannot be reused.</div>'
           f'<div style="display:flex;justify-content:flex-end;gap:10px;margin-top:18px"><span style="{_BTN20};background:rgba(127,127,127,.22);color:var(--t1)">Cancel</span>'
           f'<span style="{_BTN20};background:#0b63ce;color:#fff;font-weight:500">Approve once</span></div></div></div>')
    # centred on the area left of the 420 px drawer, so the denied card (and its button) stays readable behind the scrim
    return f'<div class="cwov"><div style="margin-right:420px">{box}</div></div>'


_base = SECTIONS[_p21_idx("guard-denied-no-second")][4]
assert _base.count("</main>") == 1 and "Approve it myself" in _base
_new_frame = _base.replace("</main>", _native21(_CMD21, "Claude Code · Sonnet 5.5", "Truncate audit_log on prod-db-1") + "</main>", 1)
_i = _p21_idx("guard-approve-myself")
_g, _id, _t, _d, _s = SECTIONS[_i]
SECTIONS[_i] = (_g, _id, "Guard: approve it yourself, once",
                "“Approve it myself”, on a denied command or a Needs you item, is the same action as Approve once: it hands off to the system dialog, the one drawn by the operating system, not by Orbyn’s screens (see “Approve once: the system dialog”). "
                "Here the command was denied because no second vendor is signed in, the denied card stays open with its target and its reason, and pressing “Approve it myself” opens the dialog over it: “Approve this command once?”, the exact command, the worker and the task, "
                "“This approves this one command. It cannot be reused.”, and two buttons: Approve once, the first button and so the default button on macOS and Windows (the OS lays it out last, with the default look), and Cancel. Escape or closing the dialog cancels; approving needs a click on Approve once. Nothing runs until Approve once is pressed there. You can do this in any mode. It is logged, it doesn’t count as a second key, "
                "and it can’t be applied to several commands at once. It needs the Orbyn desktop app: in a plain browser tab the card says “Approving once needs the Orbyn desktop app.” (see “Approve once in a browser tab”) and keeps its other buttons. "
                "The OS draws the dialog, so Windows and Linux look different; only its text and its two buttons are Orbyn’s. Sample: commands and targets are examples. Workers run as you, with your machine’s permissions.",
                _new_frame)

_HANDOFF21 = ("“Approve it myself” opens the system dialog (“Approve this command once?”), which needs the Orbyn desktop app; in a plain browser tab it says “Approving once needs the Orbyn desktop app.” "
              "(see “Approve once: the system dialog” and “Approve once in a browser tab”).")
_p21_dappend("guard-denied", _HANDOFF21)
_p21_dappend("guard-denied-no-second", _HANDOFF21)
_p21_dappend("guard-needsyou", _HANDOFF21)
_p21_sub("guard-approved-person", "A command you approved yourself is logged as “Approved by you”,",
         "A command you approved yourself (in the system dialog, with Approve once) is logged as “Approved by you”,", where="d")

# ================================================================ PART 2: what .orbyn/crew.json holds in v1
_FILE21 = "the review lanes (a repo rule can add a lane or tighten one, never remove one), the hosts the repo allows, the repository’s own checks and the path classes"

# --- the system dialog: Approve once is the first (OK) button and Cancel the cancel button (macOS and Windows make the first button the default)
_p21_sub("approval-confirm",
         f'<span style="{_BTN20};background:rgba(127,127,127,.22);color:var(--t1)">Approve once</span><span style="{_BTN20};background:#0b63ce;color:#fff;font-weight:500">Cancel</span>',
         f'<span style="{_BTN20};background:rgba(127,127,127,.22);color:var(--t1)">Cancel</span><span style="{_BTN20};background:#0b63ce;color:#fff;font-weight:500">Approve once</span>')
_p21_sub("approval-confirm",
         "The buttons are Approve once and Cancel, and Cancel is the default button, so Return and Esc close the dialog and nothing runs. The approval goes through when Approve once is pressed there.",
         "The buttons are Approve once, the first button and so the default button on macOS and Windows (the OS lays it out last, with the default look), and Cancel. Escape or closing the dialog cancels; approving needs a click on Approve once. The approval goes through when Approve once is pressed there.",
         where="d")

# --- crew-decisions
_p21_sub("crew-decisions", "stages skipped by a repo rule", "skipped stages")
_p21_sub("crew-decisions", "PR review is optional by default and required when a rule says so.", "PR review is optional by default.")
_p21_sub("crew-decisions", "PR review is optional by default and becomes a lane in Code review when a rule requires it.", "PR review is optional by default.")
_p21_sub("crew-decisions", 'they live in <span class="num">.orbyn/crew.json</span> in the repo and can add stages or tighten, and never loosen.',
         f'<span class="num">.orbyn/crew.json</span> in the repo holds {_FILE21}; Orbyn reads it and never writes it.')
_p21_sub("crew-decisions", "“Run it anyway” stays on every skipped stage, because a rule can require stages or forbid skipping them, but can never forbid more verification.",
         "“Run it anyway” stays on every skipped stage.")
_p21_sub("crew-decisions", "are read-only defaults in Settings › Crew that a repo rule can lower.", "are read-only defaults in Settings › Crew; they aren’t read from the repo.")

# --- settings-crew
_p21_sub("settings-crew", "are read-only defaults; a repo rule can lower them, never raise them, and the rules themselves live in .orbyn/crew.json in the repo.",
         f"are read-only defaults and aren’t read from the repo. The repo’s .orbyn/crew.json holds {_FILE21}; Orbyn only reads it.", where="d")
_p21_sub("settings-crew", "How many messages two members may trade before the lead steps in. A repo rule can lower it.", "How many messages two members may trade before the lead steps in.")
_p21_sub("settings-crew", "A limit that stops a runaway conversation. A repo rule can lower it, never raise it.", "A limit that stops a runaway conversation.")
_p21_sub("settings-crew", "Rules live in .orbyn/crew.json in each repo and can add stages or tighten these limits. Personal defaults are on this page.",
         "Each repo’s .orbyn/crew.json holds review lanes (add or tighten, never remove), allowed hosts, the repository’s own checks and path classes. Orbyn only reads it. Personal defaults are on this page.")

# --- lanes-message
_p21_sub("lanes-message", ", and a repo rule can lower them, so a runaway conversation stops by itself.", ", so a runaway conversation stops by itself.", where="d")

# --- Flow: no stage rules in the file
_p21_sub("flow-skipped", "Flow: stages skipped by repo rules", "Flow: skipped stages", where="t")
_p21_sub("flow-skipped", "A stage a repo rule skips is drawn dotted", "A stage that Crew skips is drawn dotted", where="d")
_p21_sub("flow-skipped", "and the table under the graph says why and which rule did it.", "and the table under the graph says why and where the rule comes from (here, built in).", where="d")
_p21_sub("flow-skipped", "and PR review is optional (a lane in Code review when a rule requires it),", "and PR review is optional,", where="d")
_p21_sub("flow-skipped", "“Run it anyway” stays on every skipped stage: a rule in .orbyn/crew.json can require stages or forbid skipping them, but can never forbid more verification.",
         "“Run it anyway” stays on every skipped stage. In v1 .orbyn/crew.json carries no stage rules, so no file in the repo skips or requires a stage.", where="d")
_p21_sub("flow-skipped", "Optional by default; no rule in .orbyn/crew.json requires it here", "Optional by default")
_p21_sub("flow-all", "not reached · skipped by a repo rule · waiting", "not reached · skipped · waiting")
_p21_sub("flow-gates", "</svg></i>Skipped by a repo rule</span>", "</svg></i>Skipped</span>")
_p21_sub("flow-lanes-many", "PR review is optional; when a rule requires it, its lanes join Code review as dashed lanes.", "PR review is optional; when it is on for a task, its lanes join Code review as dashed lanes.", where="d")
_p21_sub("flow-pr-review", "PR review is optional by default and required when a rule says so; in this repo a rule in .orbyn/crew.json requires it, so its lanes sit in the Code review column.",
         "PR review is optional by default; here it is on for this task, so its lanes sit in the Code review column.", where="d")
_p21_sub("flow-you-rule", "When the repo gives standing merge authority (in .orbyn/crew.json), the merge says so:", "When a standing rule gives merge authority, the merge says so:", where="d")
_p21_dappend("flow-you-rule", "Target: v1 doesn’t read merge rules from .orbyn/crew.json, so the rule shown here needs a source that isn’t built yet.")
_p21_sub("flow-you-rule", "<b>You, in .orbyn/crew.json</b>", "<b>You</b>")
_p21_sub("flow-you-rule", "This repo gives standing merge authority to changes to documentation alone", "A standing rule gives merge authority to changes to documentation alone")

# --- Lanes: the real keys (`lane`, `when.paths`, `locked`)
_p21_sub("lane-rules", "a change under **/auth/** or **/keys/**, or to dependencies, always gets a Security lane.", "a change under **/auth/** or **/keys/** always gets a Security lane.", where="d")
_p21_sub("lane-rules", "(by its name field)", "(by its lane field)", where="d")
_p21_sub("lane-rules", "The rules file can only add or tighten, never loosen; personal defaults live in Settings.",
         "A rule in the file can only add a lane or tighten one, never remove one; Orbyn only reads the file; personal defaults live in Settings.", where="d")
_p21_sub("lane-rules", '    { "name": "security", "when": { "paths": ["**/auth/**", "**/keys/**"], "deps_changed": true }, "locked": true },\n    { "name": "accessibility", "when": { "paths": ["web/**"] } }',
         '    { "lane": "security", "when": { "paths": ["**/auth/**", "**/keys/**"] }, "locked": true },\n    { "lane": "accessibility", "when": { "paths": ["web/**"] } }')
_p21_sub("lane-rules", "Files under **/auth/** or **/keys/**, or dependencies changed", "Files under **/auth/** or **/keys/**")
_p21_sub("lane-rules", "in the repo · rules can only add or tighten, never loosen", "in the repo · a rule can only add a lane or tighten one, never remove one")
_p21_sub("lane-rules", "A rule can add a lane or require a stage.", "A rule can add a lane or tighten one.")

# --- Autonomy thresholds are Engineering's, not the repo file's
_p21_sub("autonomy-thresholds", "A repo rule can tighten them and never loosen them, and it says what counts as a revert and as an escape.",
         "Engineering sets the values; they are not read from the repo file.", where="d")
_p21_sub("autonomy-thresholds", "A repo rule in .orbyn/crew.json can tighten them (a lower count, a longer window, more merges needed) and never loosen them, and changing it is a reviewed change to the repo.",
         "Engineering sets the values; they are not read from the repo file.")

# --- Autopilot per crew: a background crew is not a line in the repo file
_p21_sub("autopilot-per-crew", "<small>.orbyn/crew.json</small>", "<small>Runs without a thread</small>")

# --- Background crews are kept on this device, not in the repo file
_p21_sub("background-list", "They are defined in .orbyn/crew.json in the repo, so they are reviewed like code; this page lists them with their trigger,",
         "They are kept on this device, not in the repo’s .orbyn/crew.json; this page lists them with their trigger,", where="d")
_p21_sub("background-list", '<span class="rtag lo">.orbyn/crew.json</span>', '<span class="rtag lo">This device</span>')
_p21_sub("background-templates", "the crew they create is a normal crew in .orbyn/crew.json.", "the crew they create is a normal crew.", where="d")
_p21_sub("background-new", "Saving writes it to .orbyn/crew.json, so it is reviewed like code.", "Saving keeps it on this device; Orbyn never writes .orbyn/crew.json.", where="d")
_p21_sub("background-new", "It is saved in .orbyn/crew.json so it can be reviewed like any other change.", "It is kept on this device.")

for _g_, _i_, _t_, _d_, _s_ in SECTIONS:
    for _bad in ("can add stages", "add stages or tighten", "a repo rule can lower", "stages skipped by a repo rule", "Skipped by a repo rule", "skipped by a repo rule",
                 "standing merge authority (in .orbyn/crew.json)", "when a rule requires it", "defined in .orbyn/crew.json", "Saving writes it to .orbyn/crew.json", "Set by</span><b>You, in .orbyn/crew.json"):
        assert _bad not in _d_ and _bad not in _s_ and _bad not in _t_, ("crew_part21: a false crew.json claim is still in", _i_, _bad)
