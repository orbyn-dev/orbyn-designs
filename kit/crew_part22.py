"""Orbyn Crew part 22: v1 facts about .orbyn/crew.json, background crews, "Propose a check" and how risk is computed (2026-11-14).

Executed by crew.py (exec in its namespace) AFTER crew_part21.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and every edit
asserts that the text it replaces is there. No new CSS (the published page head is kept).

Facts verified by Engineering 2 against the code (main, 2026-11-14):

PART 1. .orbyn/crew.json in v1 is read for exactly four things: `lanes[]` (each with `lane`, optional `when.paths[]`, `locked`; a repo rule can only ADD a lane or tighten, never remove one),
`checks[]` (ONLY `run` is read: the repository's own checks, read at the commit before the merge), `allowed_hosts[]`, and `classes` (version, rules[] with name, paths, engines, reason).
NOT read in v1: a top-level `required` stage list, a check `name` or `when`. Orbyn only reads the file and never writes it.

PART 2. Background crews are kept on this device, in the service's data folder, never a repo file and not shared through git. Their triggers are not built yet (4h): only the stored state exists.

PART 3. "Create a check" is not built in v1 and an agent cannot edit crew.json (a diff touching it is a protected path: the merge is held for the person). A check reaches the file only when
(a) the person edits it ("Open in editor") or (b) a worker's pull request proposes it and the person reviews and merges that PR. The action is "Propose a check"; the flow is Proposed.

PART 4. Risk (crew/autopilot/merge/risk.rs) is computed from the diff's paths (CI, test and sensitive paths raise it), the size (more than 20 files or 400 lines is large) and the revert rate of the
area and of the engine over the last 60 days (200 per mille, counted from 10 merges). There is no "path class marked Low" (classes have no risk field) and test coverage is not measured: it is
never a reason. Nothing in the code lowers a tier: a reason either raises it or has no effect.
"""
import re, json

P22_LOG = []


def _p22_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("crew_part22: no section " + id_)


def _p22_put(i, field, txt):
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, txt if field == "t" else t, txt if field == "d" else d, txt if field == "s" else s)


def _p22_get(i, field):
    return {"t": SECTIONS[i][2], "d": SECTIONS[i][3], "s": SECTIONS[i][4]}[field]


def _p22(id_, old, new, where="s", count=1, verdict="reworded"):
    """Replace `old` with `new` in the title (t), description (d) or stage markup (s) of a section; count=0 replaces every occurrence."""
    i = _p22_idx(id_)
    txt = _p22_get(i, where)
    assert old in txt, ("crew_part22", id_, where, old[:140])
    n = txt.count(old)
    txt = txt.replace(old, new) if count == 0 else txt.replace(old, new, count)
    _p22_put(i, where, txt)
    P22_LOG.append((id_, where, re.sub(r"<[^>]+>", "", old)[:200], re.sub(r"<[^>]+>", "", new)[:200], verdict, n if count == 0 else 1))


def _p22_all(id_, old, new, verdict="reworded"):
    """Replace `old` with `new` in every field (title, description, stage markup) of a section where it occurs; at least one must."""
    i = _p22_idx(id_)
    hit = 0
    for f in ("t", "d", "s"):
        txt = _p22_get(i, f)
        if old in txt:
            n = txt.count(old)
            _p22_put(i, f, txt.replace(old, new))
            P22_LOG.append((id_, f, re.sub(r"<[^>]+>", "", old)[:200], re.sub(r"<[^>]+>", "", new)[:200], verdict, n))
            hit += 1
    assert hit, ("crew_part22: not found", id_, old[:140])


def _p22_dappend(id_, text, verdict="added"):
    i = _p22_idx(id_)
    d = _p22_get(i, "d")
    assert text not in d, ("crew_part22: already there", id_)
    _p22_put(i, "d", d.rstrip() + " " + text)
    P22_LOG.append((id_, "d", "", text[:200], verdict, 1))


def _p22_rmrow(id_, label, verdict="not a risk input"):
    """Remove the reason row (the rsn() grid row) whose label is `label` from the stage markup."""
    i = _p22_idx(id_)
    s = _p22_get(i, "s")
    rx = re.compile(r'<div style="display:grid;grid-template-columns:18px 104px minmax\(0,1fr\) auto;[^"]*">(?:(?!</div>).)*?<b[^>]*>' + re.escape(label) + r'</b>(?:(?!</div>).)*?</div>', re.S)
    found = rx.findall(s)
    assert found, ("crew_part22: no row", id_, label)
    out = rx.sub("", s)
    _p22_put(i, "s", out)
    for f in found:
        P22_LOG.append((id_, "s", re.sub(r"<[^>]+>", " ", f)[:200].strip(), "(row removed)", verdict, 1))


def _p22_rm_regex(id_, rx, verdict="not a risk input"):
    i = _p22_idx(id_)
    s = _p22_get(i, "s")
    found = re.findall(rx, s, re.S)
    assert found, ("crew_part22: nothing matches", id_, rx)
    _p22_put(i, "s", re.sub(rx, "", s, flags=re.S))
    for f in found:
        P22_LOG.append((id_, "s", re.sub(r"<[^>]+>", " ", f if isinstance(f, str) else "".join(f))[:200].strip(), "(removed)", verdict, 1))


# ================================================================ PART 1: what .orbyn/crew.json holds in v1
_J22_OLD = ('{\n  "version": 0,\n  "required": ["checks", "code_review", "security", "finding_check", "ci"],\n  "lanes": [\n'
            '    { "lane": "security", "when": { "paths": ["**/auth/**", "**/keys/**"] }, "locked": true },\n'
            '    { "lane": "accessibility", "when": { "paths": ["web/**"] } }\n  ],\n'
            '  "checks": [\n    { "name": "core tests", "run": "cargo test -p orbyn-core", "when": { "paths": ["crates/**"] } }\n  ]\n}')
_J22_NEW = ('{\n  "lanes": [\n'
            '    { "lane": "security", "when": { "paths": ["**/auth/**", "**/keys/**"] }, "locked": true },\n'
            '    { "lane": "accessibility", "when": { "paths": ["web/**"] } }\n  ],\n'
            '  "checks": [{ "run": "cargo test -p orbyn-core" }],\n'
            '  "allowed_hosts": ["api.github.com"],\n'
            '  "classes": { "version": 1, "rules": [\n'
            '    { "name": "billing", "paths": ["**/billing/**"],\n      "engines": ["codex"], "reason": "Payment code stays on Codex." }\n  ] }\n}')
_p22("lane-rules", _J22_OLD, _J22_NEW, verdict="false in v1: no required stage list, no check name or when; allowed_hosts and classes added")
_p22("lane-rules", '<div class="fbx" style="width:480px"><h6>.orbyn/crew.json <span', '<div class="fbx" style="width:700px"><h6>.orbyn/crew.json <span', verdict="layout: the JSON lines were wider than the box")
_p22("lane-rules", "in the repo · a rule can only add a lane or tighten one, never remove one</span>",
     "in the repo · lanes can only be added or tightened, never removed · Orbyn only reads it</span>", verdict="clarified")
# the table: the check row (a check has no name and no `when` in v1: it is the command, run before every merge)
_ROW22_RX = re.compile(r'(<div class="r" style="grid-template-columns:140px minmax\(0,1fr\) 150px 120px 110px;min-height:40px" title="Rule “core tests” in \.orbyn/crew\.json">)'
                       r'<b style="font-family:var\(--mono\);font-size:12px">core tests</b><span>Files under crates/\*\*</span><span>check: cargo test -p orbyn-core</span><span>check</span>'
                       r'<span class="ffs u">Not triggered</span></div>')
_i = _p22_idx("lane-rules")
_s = _p22_get(_i, "s")
assert _ROW22_RX.search(_s), "crew_part22: lane-rules check row"
_s = _ROW22_RX.sub(r'<div class="r" style="grid-template-columns:140px minmax(0,1fr) 150px 120px 110px;min-height:40px" title="A check in .orbyn/crew.json">'
                   r'<b style="font-family:var(--mono);font-size:12px">checks[0]</b><span>Every merge, at the commit before it</span><span>run: cargo test -p orbyn-core</span><span>check</span>'
                   r'<span class="ffs u">Before the merge</span></div>', _s)
_p22_put(_i, "s", _s)
P22_LOG.append(("lane-rules", "s", "core tests · Files under crates/** · check: cargo test -p orbyn-core · Not triggered", "checks[0] · Every merge, at the commit before it · run: cargo test -p orbyn-core · Before the merge", "false in v1: a check has no name and no `when`", 1))
_p22_dappend("lane-rules", "The file holds four things in v1: the lanes, the repository’s own checks (only each check’s run command is read, and it runs at the commit before the merge), the hosts the repo allows and the path classes. "
             "Nothing else in it is read: no stage list, no check names or conditions.")
_p22("lane-locked", "Files under **/auth/** or **/keys/** changed, or dependencies did", "Files under **/auth/** or **/keys/** changed", verdict="false in v1: the rule has paths only")
_p22("report-add-check", "<b>Repo-required checks</b><small>Inherited from .orbyn/crew.json</small>", "<b>The repo’s own checks</b><small>Read from .orbyn/crew.json: the command only</small>", verdict="clarified")
_p22("report-add-check", "the repo’s required checks", "the repo’s own checks (from .orbyn/crew.json)", where="d", verdict="clarified")

# ================================================================ PART 2: background crews are kept on this device; the triggers are not built yet
_BG22 = ("Background crews are kept on this device, in the service’s data folder: not in a repo file and not shared through git. "
         "Triggers are not built yet; they come after the beta (4h), and until then only the stored state exists.")
for _id in ["background-list", "background-templates", "background-new", "background-triggers", "background-runs", "background-empty", "background-narrow-panel", "background-budget-stopped"]:
    _p22_dappend(_id, _BG22, verdict="kept on this device; triggers not built")
_p22("background-triggers", '<div class="frh"><b>Triggers</b><span class="cwpv">Preview</span></div>', '<div class="frh"><b>Triggers</b><span class="cwpv">Preview</span><span class="cwpv">Not built yet</span></div>',
     verdict="triggers are not built")
_p22("background-list", '<span class="cwpv">Preview</span><span class="rtag lo">This device</span>', '<span class="cwpv">Preview</span><span class="rtag lo">This device</span><span class="cwpv">Triggers not built yet</span>', verdict="triggers are not built")
_p22("background-templates", '<div class="frh"><b>Templates</b><span class="cwpv">Preview</span></div>', '<div class="frh"><b>Templates</b><span class="cwpv">Preview</span><span class="cwpv">Triggers not built yet</span></div>', verdict="triggers are not built")
_p22("background-empty", 'lands its change in your Review queue.</p><span class="ghost" style="height:28px">See the templates</span>', 'lands its change in your Review queue. Triggers are not built yet.</p><span class="ghost" style="height:28px">See the templates</span>', verdict="triggers are not built")
_p22("background-new", '<span style="color:var(--t3)">Starts when</span>', '<span style="color:var(--t3)">Starts when <span class="cwpv">Not built yet</span></span>', verdict="triggers are not built")

# ================================================================ PART 3: "Create a check" becomes "Propose a check"
_PR22 = "Proposed: the final shape comes with the escape log slice. There is no backend for it in the beta."
# review-reverted
_p22("review-reverted", "A reverted item also offers “Create a check”, which opens the dialog that turns the revert into a permanent check (Escape flywheel).",
     "A reverted item also offers “Propose a check”, which opens the dialog that proposes a check from the revert (Escape flywheel).", where="d")
_p22_all("review-reverted", "Create a check", "Propose a check", verdict="Create a check is not built; it proposes")
_p22_dappend("review-reverted", _PR22)
# escape-create-check
_p22("escape-create-check", "Create a check from a revert: a test gap", "Propose a check from a revert: a test gap", where="t")
_p22("escape-create-check", "On a reverted item in the Review queue, “Create a check” opens this.", "On a reverted item in the Review queue, “Propose a check” opens this.", where="d")
_p22_all("escape-create-check", "Create a check", "Propose a check", verdict="Create a check is not built; it proposes")
_p22("escape-create-check", "Crew can write a check that fails on that merge and passes without it, so the same change can’t reach main again.",
     "A worker can propose a check that fails on that merge and passes without it, so the same change can’t reach main again. You review it as a pull request.", verdict="Crew does not write the repo's checks")
_p22("escape-create-check", "No cheap test could catch it, so Crew adds a repo rule or a tool step", "No cheap test could catch it, so a worker proposes a check or a tool step", verdict="Crew does not add repo rules")
_p22("escape-create-check", "If it doesn’t, Crew doesn’t add it and asks you", "If it doesn’t, nothing is proposed and Crew asks you", verdict="Crew does not add it")
_p22("escape-create-check", "The check is a normal task: it goes through review and the merge queue like any change. Until it merges, nothing about your tests changes.",
     "Proposing a check opens a task whose result is a pull request for you to review; nothing in your repo changes until you merge it. You can also add the check yourself: Open in editor.",
     verdict="an agent cannot edit crew.json: the person merges the PR or edits the file")
_p22("escape-create-check", '<div class="ra"><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Create the check</span></div>',
     '<div class="ra"><span class="ghost">Open in editor</span><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Propose the check</span></div>', verdict="Propose a check, beside Open in editor")
_p22_dappend("escape-create-check", _PR22)
# escape-create-check-tooling
_p22("escape-create-check-tooling", "Create a check from an escape: a tooling gap", "Propose a check from an escape: a tooling gap", where="t")
_p22("escape-create-check-tooling", "When no cheap test could have caught it, Crew says so and proposes a repo rule or a tool step instead, with the proof it must give.",
     "When no cheap test could have caught it, Crew says so and a worker proposes a check or a tool step instead, with the proof it must give.", where="d", verdict="Crew does not add repo rules")
_p22_all("escape-create-check-tooling", "Create a check", "Propose a check", verdict="Create a check is not built; it proposes")
_p22("escape-create-check-tooling", "Crew can add a rule that fails when a login route has no limit, so the same gap can’t reach main again.",
     "A worker can propose a check that fails when a login route has no limit, so the same gap can’t reach main again. You review it as a pull request.", verdict="Crew does not write the repo's checks")
_p22("escape-create-check-tooling", "The check, as a repo rule", "The check, as proposed", verdict="no repo rule: a check is a command")
_p22("escape-create-check-tooling", "A rule in CI, for changes that touch auth/", "A command in the repo’s own checks, run before every merge", verdict="false in v1: a check has no `when`")
_p22("escape-create-check-tooling", "The rule is a normal task: reviewed and merged like any change.",
     "Proposing the check opens a task whose result is a pull request for you to review; nothing in your repo changes until you merge it. You can also add it yourself: Open in editor.",
     verdict="an agent cannot edit crew.json: the person merges the PR or edits the file")
_p22("escape-create-check-tooling", '<div class="ra"><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Create the check</span></div>',
     '<div class="ra"><span class="ghost">Open in editor</span><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Propose the check</span></div>', verdict="Propose a check, beside Open in editor")
_p22_dappend("escape-create-check-tooling", _PR22)
# escape-check-invalid
_p22("escape-check-invalid", "Crew adds a check that fails on the bad commit and passes without it. When the check Crew wrote passes on both, it says so, doesn’t add it and asks.",
     "A proposed check must fail on the bad commit and pass without it. When the check the worker wrote passes on both, it says so, doesn’t propose it and asks.", where="d", verdict="Crew does not add checks")
_p22("escape-check-invalid", "A check is added when it fails on the bad commit and passes without it.", "A check is proposed only when it fails on the bad commit and passes without it.", verdict="Crew does not add checks")
_p22("escape-check-invalid", "Crew wrote “An expired session refreshes without a new sign-in” and ran it on 3be5a02. It passed, so it would not have caught this. Crew did not add it.",
     "A worker wrote “An expired session refreshes without a new sign-in” and ran it on 3be5a02. It passed, so it would not have caught this. It was not proposed.", verdict="Crew does not write or add the repo's checks")
_p22_all("escape-check-invalid", "Let Crew try again", "Let a worker try again", verdict="Crew does not write the repo's checks")
_p22("escape-check-invalid", "let Crew try again", "let a worker try again", where="d", verdict="Crew does not write the repo's checks")
_p22_dappend("escape-check-invalid", _PR22)
# escape-settings
_p22_all("escape-settings", "Create the check", "Propose the check", verdict="Create a check is not built; it proposes")
_p22("escape-settings", "A check is added when it fails on the bad commit and passes without it.", "A check is proposed only when it fails on the bad commit and passes without it.", verdict="Crew does not add checks")
_p22("escape-settings", "The check is a normal task: it goes through review, the merge queue and your Autopilot mode like any change.",
     "The proposal is a normal task whose result is a pull request: it goes through review, the merge queue and your Autopilot mode like any change, and only you can merge it to the file.", verdict="an agent cannot edit crew.json")
_p22("escape-settings", "Crew classifies it, writes the check, and counts the escape against", "Crew classifies it, proposes the check, and counts the escape against", verdict="Crew does not write the repo's checks")
_p22_dappend("escape-settings", _PR22)
# escape-detail
_p22("escape-detail", "Check written and proven", "Check proposed and proven", verdict="Crew does not write the repo's checks")
_p22("escape-detail", "Through the merge queue, like any change. It runs on every change that touches auth/.", "You reviewed and merged the pull request, through the merge queue like any change. It runs before every merge.",
     verdict="false in v1: a check has no `when`; the person merges the PR")
_p22("escape-detail", "On every change that touches auth/", "Before every merge", verdict="false in v1: a check has no `when`; the repo's checks run before every merge")
_p22("escape-detail", "the check it wrote and proved", "the check a worker proposed and proved", where="d", verdict="Crew does not write the repo's checks")
_p22_dappend("escape-detail", _PR22)
# escape-detail-tooling
_p22_all("escape-detail-tooling", "being written", "being proposed", verdict="Crew does not write the repo's checks")
_p22_all("escape-detail-tooling", "Being written", "Being proposed", verdict="Crew does not write the repo's checks")
_p22("escape-detail-tooling", "The check is a repo rule, shown being proposed (blue, because work is running)", "The check is a proposed check, a command in the repo’s own checks, shown being proposed (blue, because work is running)", where="d", verdict="no repo rule")
_p22("escape-detail-tooling", "A repo rule that every login route is in the rate-limit inventory.", "A proposed check that every login route is in the rate-limit inventory.", verdict="no repo rule")
_p22("escape-detail-tooling", "Crew adds a rule instead, so the gap is closed in CI and listed here as a tooling gap.", "A worker proposes a check or a tool step instead, so the gap is closed before the merge and listed here as a tooling gap.", verdict="Crew does not add repo rules")
_p22("escape-detail-tooling", "The check, as a repo rule", "The check, as proposed", verdict="no repo rule: a check is a command")
_p22("escape-detail-tooling", "A rule in CI, for changes that touch auth/", "A command in the repo’s own checks, run before every merge", verdict="false in v1: a check has no `when`")
_p22_dappend("escape-detail-tooling", _PR22)
# escape-log / escape-possible rows, dashboard, low sample, narrow frames
_p22("escape-possible", "It joins the log, Crew classifies it, writes a check, and counts it against", "It joins the log, Crew classifies it, offers to propose a check, and counts it against", verdict="Crew does not write the repo's checks")
for _id in ["escape-log", "escape-possible"]:
    _p22(_id, "A repo rule · runs in CI", "A proposed check · a command in the repo’s checks", verdict="no repo rule")
for _id, _n in [("escape-log", 1), ("escape-dashboard", 5), ("escape-low-sample", 1), ("escape-narrow-panel", 1)]:
    _p22_all(_id, "being written", "being proposed", verdict="Crew does not write the repo's checks")
for _id in ["escape-log", "escape-possible", "escape-narrow-panel", "escape-narrow-window"]:
    _p22_all(_id, "Being written", "Being proposed", verdict="Crew does not write the repo's checks")
_p22("escape-report", "Crew then offers to create a check, as for a revert.", "Crew then offers to propose a check, as for a revert.", where="d")
_p22("escape-report", "and offers to create a check.", "and offers to propose a check.")
for _id in ["escape-log", "escape-possible", "escape-report"]:
    _p22_dappend(_id, _PR22)
for _id in ["escape-log", "escape-possible", "escape-low-sample", "escape-empty"]:
    for _o, _n in [("the check it created", "the check proposed from it"), ("The check it created", "The check proposed from it")]:
        try:
            _p22_all(_id, _o, _n, verdict="Crew does not create the repo's checks")
        except AssertionError:
            pass


# ================================================================ PART 4: how risk is computed (v1)
_RULE22 = ("Risk comes from the paths changed (CI, test and sensitive paths raise it), the size (more than 20 files or 400 lines is large), "
           "and the revert rate of the area and of the engine over the last 60 days (20% or more raises it, counted from 10 merges).")
_COV22 = " Coverage shows only when the repo produces a coverage report. With none, the row says “Not measured” and has no effect on the tier."
_RISK22 = ["risk-reasons", "risk-popover", "risk-high-full", "risk-high-on", "risk-raised", "tag-same-engine-security", "flow-you-waiting-on"]
for _id in _RISK22:
    _p22(_id, _COV22, "", where="d", verdict="coverage is not measured and is never a risk reason")
# the reason rows: coverage is removed everywhere (grid rows and the popover's key/value list)
for _id in ["risk-reasons", "risk-high-full", "risk-high-on", "risk-raised", "risk-demoted"]:
    _p22_rmrow(_id, "Coverage", verdict="coverage is not measured and is never a risk reason")
_p22_rm_regex("risk-popover", r"<span>Coverage</span><b>[^<]*</b>", verdict="coverage is not measured and is never a risk reason")
_p22("flow-you-waiting-on", " · coverage 54 of 76 changed lines (71%)", "", verdict="coverage is not measured and is never a risk reason")
_p22("tag-same-engine-security", "auth/redirect.ts, 2 files · +18 −4, 18 of 22 lines covered (82%)", "auth/redirect.ts, 2 files · +18 −4", verdict="coverage is not measured and is never a risk reason")
# risk-reasons: the description and the rule
_p22("risk-reasons", "which paths it touches, how large it is, how much of the touched code the checks cover, and the 60-day revert rate of that area and that engine.",
     "which paths it touches, how large it is, and the 60-day revert rate of that area and that engine.", where="d", verdict="coverage is not measured and is never a risk reason")
_p22("risk-reasons", "A score from the four reasons above, shown with its parts. Changes to login, sessions or permissions, keys, crypto, migrations, CI, dependency changes and large diffs count as High unless the changes are in a path class marked Low in .orbyn/crew.json. Any other file in an auth path only raises the score. A tier is never hidden, and you can see why it is what it is.",
     _RULE22 + " Test coverage is not measured and is not a reason. A tier is never hidden, and you can see why it is what it is.", verdict="false in v1: no path class is marked Low; replaced by the rule the code computes")
# the effects must follow that rule: nothing lowers a tier, and a revert rate under 20% has no effect (the code counts it from 10 merges)
_i = _p22_idx("risk-reasons")
_s = _p22_get(_i, "s")
_n0 = _s.count('<span class="rtag lo">Lowers risk</span>')
assert _n0 == 3, _n0                                           # docs Paths, Size, Revert rate (the Coverage row of the Low card is gone)
_s = _s.replace('<span class="rtag lo">Lowers risk</span>', '<span class="rtag lo">No effect</span>')
_p22_put(_i, "s", _s)
P22_LOG.append(("risk-reasons", "s", "Low card: Paths docs/login.md, Size 1 file, Revert rate docs/ 0 of 31: Lowers risk", "No effect", "nothing in the code lowers a tier", 3))
_p22("risk-reasons", "<span>auth/ · 2 of 14 · last 60 days</span><span class=\"rtag\">Raises risk</span>", "<span>auth/ · 2 of 14 · last 60 days</span><span class=\"rtag lo\">No effect</span>",
     verdict="2 of 14 is 14%: under the 20% the code needs, so no effect")
# risk-raised / risk-demoted: nothing lowers a tier either
for _id in ["risk-raised", "risk-demoted"]:
    _i = _p22_idx(_id)
    _s = _p22_get(_i, "s")
    _n = _s.count('<span class="rtag lo">Lowers risk</span>')
    if _n:
        _s = _s.replace('<span class="rtag lo">Lowers risk</span>', '<span class="rtag lo">No effect</span>')
        _p22_put(_i, "s", _s)
        P22_LOG.append((_id, "s", "Lowers risk", "No effect", "nothing in the code lowers a tier", _n))
# risk-demoted: 2 of 15 is 13%; the area mode is shown for context and is not a risk input
_p22("risk-demoted", "<span>auth/ · 2 of 15 · last 60 days</span><span class=\"rtag\">Raises risk</span>", "<span>auth/ · 2 of 15 · last 60 days</span><span class=\"rtag lo\">No effect</span>",
     verdict="2 of 15 is 13%: under the 20% the code needs, so no effect")
_p22("risk-demoted", "<span>Area auth is on On: 2 reverts in 14 days · 9 merges</span><span class=\"rtag\">Raises risk</span>",
     "<span>Area auth is on On: 2 reverts in 14 days · 9 merges</span><span class=\"rtag lo\">No effect</span>", verdict="the area mode is not a risk input; it decides what waits for you")
_p22("risk-demoted", "It raises the weight of the area; the tier stays Medium, which still merges by itself under On. A High change in this area would wait for you before the merge.",
     "The mode is shown for context and does not change the tier: the tier stays Medium, which still merges by itself under On. A High change in this area would wait for you before the merge.",
     where="d", verdict="the area mode is not a risk input; it decides what waits for you")
# the one-sentence rule where a tier is explained (the popover's "How risk is scored", the card descriptions)
_p22_dappend("risk-reasons", _RULE22 + " Test coverage is not measured and is never a reason.", verdict="the rule as the code computes it")
_p22_dappend("risk-popover", _RULE22 + " Test coverage is not measured and is never a reason.", verdict="the rule as the code computes it")
for _id in ["risk-high-full", "risk-high-on", "risk-raised", "risk-demoted"]:
    _p22_dappend(_id, _RULE22, verdict="the rule as the code computes it")
# the "High unless" wording must not survive anywhere
for _g, _id, _t, _d, _s in SECTIONS:
    for _bad in ("marked Low", "High unless", "unless the changes are in a path class"):
        assert _bad not in (_t + _d + _s), ("crew_part22: risk wording left", _id, _bad)

try:
    open("/tmp/v1/changes.json", "w", encoding="utf-8").write(json.dumps(P22_LOG, ensure_ascii=False))
except OSError:
    pass
