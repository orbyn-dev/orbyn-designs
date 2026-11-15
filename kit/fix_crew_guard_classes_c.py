"""Crew guard, path classes and routing frames follow the built screens (2026-11-15): Engineering 2's app PR orbyn-dev/orbyn-engineering#576 (slice 4i, PR C), rulings of the lead session.

Executed by crew.py (exec in its namespace, after fix_crew_autonomy_c.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put, _tb_idx, _tb_div_end),
fix_crew_strings_resync.py (_cs_edit, _cs_sub, _EDITS), fix_crew_autonomy_c.py (_ac_set_inner, _ac_set_block, _ac_bounds, _ac_row, _ac_table, _AC_PL ...) and crew_part13.py (mk). Idempotent: crew.py
rebuilds the page from its sources and every edit asserts the text it replaces and its count. No CSS is added: every piece uses the existing classes and tokens. Wording is the code's
(web/src/features/crew/autopilot/approvals/PathClasses.tsx, ProductionTargets.tsx, DecisionDrawer.tsx, HeldCard.tsx, RouteCard.tsx, RoutingLog.tsx, chain.ts, ledger.ts and the mock of #576).

1. Path classes: the tester takes a path list (a text box, one path per line, no thread), and a separate "Command to test" box; no Lock column, no Sensitive/Open label, each rule's whole engine list as
   served (ids), a Reason row in the class detail, the service's working-copy note, the file's problems in the service's words and Check again only. The detail drawer is read-only (Close).
   The two target lists are the production-linked section (guard-settings), not part of the classes page.
2. Guard: the ledger names no asker and no title, so a row is the command and "Task <id>"; the hold's reason is the service's; Dismiss; the Guard cell is amber when the person or a hold is the
   key (the code's HARD_CELL); no Approve it myself on a disagreement; the narrow cards are the four rows the code lists.
3. Routing: engine ids as served, the task id stands for the title, a blocked engine is "engine · rule", the card has no Kind or Needs row, no intersection table, Open the rule, Pin an allowed engine,
   Split the task, Change the rule, Ask me to choose and Open in editor carry Planned.
"""

import re

_GC_SNAP = {r[1]: r for r in SECTIONS}   # the sections as they are before this file: the byte-identity check at the end undoes this file's edits against it
_GC_E0 = len(_EDITS)
_GC = {}        # ledger: item -> ids changed
_GC_NEW = []


def _gcl(item, *ids):
    lst = _GC.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


_GC_PL = '<span class="cwpv" title="%s">Planned</span>'


def _gc_pl(why):
    return _GC_PL % ("Planned: " + why)


def _gc_pb(btn, why):
    """a button that is Planned: the pill sits against it"""
    return '<span style="display:inline-flex;align-items:center">%s%s</span>' % (btn, _gc_pl(why))


def _vs(x):
    """the text as it may read in the frame: engine names as the page wrote them, or as ids (Crew v47 answers lowercased them)"""
    y = x.replace("Claude Code", "claude").replace("Claude", "claude").replace("Codex", "codex").replace("OpenCode", "opencode").replace("Cursor", "cursor")
    return [x] if y == x else [x, y]


def _gc_pick(id_, x, where="s"):
    """the variant of x that the frame holds (exactly one is there)"""
    txt = _tb_get(id_, where)
    hit = [v for v in _vs(x) if v in txt]
    assert len(hit) == 1, ("fix_crew_guard_classes_c: variant", id_, x[:90], hit)
    return hit[0]


def _gc_desc(id_, text, item="text"):
    _cs_edit(id_, "d", _tb_get(id_, "d"), text)
    _gcl(item, id_)


def _gc_title(id_, text):
    _cs_edit(id_, "t", _tb_get(id_, "t"), text)


def _gc_h(id_, old_h, new_h):
    _cs_sub(id_, 'style="height:%dpx"' % old_h, 'style="height:%dpx"' % new_h)


def _gc_after_all(id_, old, add, item=None):
    """append `add` after every copy of old, last copy first (so the recorded offsets stay valid); the new text holds old again, which is why this is not _cs_sub"""
    txt = _tb_get(id_, "s")
    ats = [m.start() for m in re.finditer(re.escape(old), txt)]
    assert ats, ("fix_crew_guard_classes_c", id_, old[:100])
    for at in reversed(ats):
        cur = _tb_get(id_, "s")
        _tb_put(id_, "s", cur[:at] + old + add + cur[at + len(old):])
        _EDITS.append((id_, "s", old, old + add, at))
    if item:
        _gcl(item, id_)


def _gc_sub_all(id_, old, new, item=None):
    """replace every copy of old in the frame (at least one), each as one recorded edit"""
    n = _tb_get(id_, "s").count(old)
    assert n >= 1, ("fix_crew_guard_classes_c", id_, old[:100])
    _cs_sub(id_, old, new, count=n, item=None)
    if item:
        _gcl(item, id_)
    return n


_T11N = re.search(r'<p class="t11n".*?</p>', _tb_get("classes-list", "s"), flags=re.S).group(0)
_INFO = re.search(r'<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>', _T11N).group(0)
_BAN_SVG = re.search(r'<div class="t12ban">(<svg.*?</svg>)', _tb_get("classes-error", "s"), flags=re.S).group(1)
_ERR_SVG = re.search(r'<span class="t8err">(<svg.*?</svg>)', _tb_get("classes-error", "s"), flags=re.S).group(1)
_MUTED = '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">%s</p>'
_SHEET = '<div class="cwsheet" style="max-width:760px;margin-top:44px">'


def _gl(paths):
    return '<span class="t12gl">%s</span>' % "".join("<span>%s</span>" % p for p in paths)


# ================================================================== 1. path classes (PathClasses.tsx)
_CL_INTRO = ("Path classes sort files by sensitivity and list the engines allowed for each. They are blocking rules: Crew applies them before it scores any engine, and every routing decision is in the ledger. "
             "A task that touches two classes can use the engines both classes allow. They are stored in .orbyn/crew.json in this repo, and that file is the authority. Orbyn reads it and never writes it: "
             "a change is made in the file’s editor and is a normal reviewed change to the repo, with no separate owner role. Agents can never edit the file (it is on the always-denied list).")
_CL_RULES = [("auth-paths", ["**/auth/**", "**/keys/**"], "claude", "Sign-in code stays on one vendor.", "Claude Code"),
             ("billing", ["**/billing/**"], "codex", "Money code stays on one vendor.", "Codex"),
             ("docs", ["docs/**", "*.md"], "claude, codex, opencode", "Anyone may edit the docs.", "Claude Code, Codex, OpenCode")]
_CL_NOTE = "This checkout's copy of the file differs from the committed one. An edit is not in force until it is committed."
_CL_COLS = "minmax(0,.8fr) minmax(0,1.4fr) minmax(0,1.2fr)"


def _cl_table(sel=None, builtin="Any signed-in engine", rules=_CL_RULES):
    h = '<div class="h">Class</div><div class="h">Paths</div><div class="h">Allowed engines</div>'
    rows = ""
    for name, paths, eng, _r, _w in rules:
        on = ' class="t12on"' if name == sel else ""
        rows += '<div%s><b>%s</b></div><div%s>%s</div><div%s>%s</div>' % (on, name, on, _gl(paths), on, eng)
    rows += '<div><b>Everything else</b><small>Built in</small></div><div><span style="color:var(--t3)">Any path not matched above</span></div><div>%s</div>' % builtin
    return '<div class="t12tb%s" style="grid-template-columns:%s">%s%s</div>' % (" t12sel" if sel else "", _CL_COLS, h, rows)


def _cl_head():
    return '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Path classes<span class="cwpv">Preview</span></h3>'


def _cl_top(note=False):
    s = _cl_head() + _MUTED % "Read for the project orbyn-app." + '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">%s</p>' % _CL_INTRO
    if note:
        s += '<div class="t12ban">%s<span>%s</span></div>' % (_INFO.replace('class="ic sm"', 'class="ic"'), _CL_NOTE)
    return s


_CL_TEST_BTN = '<div style="display:flex;gap:8px"><span class="ghost">Test a path</span></div>'


def _cl_box(title, lines, body):
    inp = "".join("<span>%s</span>" % l for l in lines)
    return ('<div class="fbx"><h6>%s</h6><div class="t12fl"><div class="t12ip" style="height:auto;min-height:30px;flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;padding:6px 10px">%s</div></div>%s</div>'
            % (title, inp, body))


def _cl_answer(path, matches, allowed, card):
    return ('<div class="fkv" style="margin-top:6px"><span>Path</span><b>%s</b><span>Matches</span><b>%s</b><span>Allowed</span><b>%s</b><span>Logged as</span><b>A routing decision, in the ledger, with the rule</b></div>%s'
            % (path, matches, allowed, _MUTED % card))


_CL_PATH_BOX = _cl_box("Which class does this path match?", ["auth/redirect.ts", "billing/invoice.ts"],
                       _cl_answer("auth/redirect.ts", "auth-paths, by **/auth/**", "claude", "auth-paths: Sign-in code stays on one vendor. Allowed engines: Claude Code.")
                       + _cl_answer("billing/invoice.ts", "billing, by **/billing/**", "codex", "billing: Money code stays on one vendor. Allowed engines: Codex."))
_CL_CMD_BOX = _cl_box("Command to test", ['psql -h staging-db.internal -c "DELETE FROM build_cache"'],
                      '<div class="fkv" style="margin-top:6px"><span>Result</span><b>Not guarded: listed in safe_targets</b><span>Category</span><b>database</b><span>Matched by</span><b>psql: DELETE</b>'
                      '<span>Target</span><b>staging-db.internal</b><span>Listed in</span><b>safe_targets: staging-db.internal</b></div>')

_GC_PROBLEMS = ["Rule 4 (keys): the path pattern **/keys/[ isn’t valid: the bracket isn’t closed.", "Rule 4 (keys): no engine is chosen.", "Rule 5 (billing): the name billing is already used by rule 2."]
_CL_BAN = ('<div class="t12ban" style="background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)">%s<span><b style="font-weight:500;display:block">Orbyn can’t use .orbyn/crew.json yet</b>It found 3 problems. Until they are fixed, every engine is blocked by the rule “crew.json invalid”, '
           'nothing starts, and a task that needs routing waits in Needs you.</span><span class="acts"><span class="ghost">Check again</span></span></div>' % _BAN_SVG)
_CL_PROB = ('<div class="t12tb" style="grid-template-columns:minmax(0,1fr)"><div class="h">What is wrong</div>%s</div>'
            % "".join('<div><span class="t8err">%s<span>%s</span></span></div>' % (_ERR_SVG, p) for p in _GC_PROBLEMS))
_CL_FILE_MUTED = _MUTED % "Orbyn reads the file and never writes it. Fix the rules in the editor, then Check again; nothing is changed until the file is valid, and a mistake never silently becomes a rule."

_ac_set_inner("classes-list", _SHEET, _cl_top(note=True) + _cl_table() + _CL_TEST_BTN + _T11N)
_ac_set_inner("classes-test", _SHEET, _cl_top() + _cl_table() + _CL_TEST_BTN + _CL_PATH_BOX + _CL_CMD_BOX + _T11N)
_ac_set_inner("classes-edit", _SHEET, _cl_top() + _cl_table(sel="billing") + _CL_TEST_BTN + _T11N)
_ac_set_inner("classes-error", _SHEET, _cl_top() + _CL_BAN + _CL_PROB + _CL_FILE_MUTED + _cl_table(rules=[], builtin="No engine") + _CL_TEST_BTN + _T11N)
_ac_set_inner("classes-edit", '<div class="fdr" style="width:400px">',
              '<div class="dh"><b>The class billing</b></div><div class="db"><div class="fbx"><div class="fkv"><span>Name</span><b>billing</b><span>Where</span><b>Rule 2 in .orbyn/crew.json</b>'
              '<span>Paths</span><b>%s</b><span>Allowed engines</span><b>codex</b><span>Reason</span><b>Money code stays on one vendor.</b></div></div>%s</div>'
              '<div class="da"><span class="ghost">Close</span></div>'
              % (_gl(["**/billing/**"]), _MUTED % "Orbyn reads this file and never writes it. To change the class, open the file in the editor: the change is a normal reviewed change to the repo, and Orbyn reads it again when it is saved."))
for _i in ("classes-list", "classes-test", "classes-edit", "classes-error"):
    _gcl("1-classes", _i)
_gc_h("classes-list", 1180, 780)
_gc_h("classes-edit", 1180, 780)
_gc_h("classes-test", 1440, 1120)
_gc_h("classes-error", 1040, 900)

# narrow: each class is a card (the code's data-label "Allowed")
_CD = '<div class="t12cd"><b>%s</b>%s<span>Allowed: %s</span></div>'
_ac_set_inner("classes-narrow", '<div style="display:flex;flex-direction:column;gap:8px;padding:10px 14px;min-width:0">',
              _cl_head().replace("margin:0;", "margin:0 0 2px;") + _MUTED % "Read for the project orbyn-app."
              + "".join(_CD % (n, _gl(p), e) for n, p, e, _r, _w in _CL_RULES)
              + '<div class="t12cd"><b>Everything else</b><span style="color:var(--t3)">Built in</span><span>Any path not matched above</span><span>Allowed: Any signed-in engine</span></div>'
              + _CL_TEST_BTN)
_gcl("1-classes", "classes-narrow")
_gc_desc("classes-list",
         "Settings › Crew › Path classes: what .orbyn/crew.json says about which engines may take which paths, read at the commit a task would start from and for the project named on the page. A class is a name, "
         "its path patterns and the engines allowed, each engine as the service names it (here by id). “Everything else” is built in and allows any signed-in engine. When the checkout’s copy of the file differs from the "
         "committed one the service says so, in a plain note, and an edit is not in force until it is committed (drawn here). There is no Lock column and no Sensitive label: the service sends neither. Orbyn reads the file and never "
         "writes it, so nothing on this page saves, adds or deletes; the two target lists are in Production-linked targets (guard-settings), above this section. Sample: names, paths and engines are examples.", "1-classes")
_gc_desc("classes-test",
         "Test a path takes a list of paths, one per line, with no thread: the page sends the project and the paths (at most ten) once typing stops. Each path is answered with the class it matches and by which pattern, the engines allowed "
         "and the service’s own sentence, which is also what the Route card says; the page works out nothing of its own, so two paths are two answers, not one intersection. A path that is not a repository path says what is wrong "
         "with it. “Command to test” asks the guard about a command: the result, the category, what matched, the target and the list that decided it. It runs nothing and saves nothing. Sample: paths, commands and engines are examples.", "1-classes")
_gc_desc("classes-edit",
         "The detail of one class, read-only: its name, where it is in the file (the rule’s number), the path patterns, the engines allowed as served and the rule’s reason. There is no Save, Add or Delete, and no lock: the "
         "only button is Close (no Open in editor: the app does not open the file). A change is a normal reviewed change to the repo, and Orbyn reads the file again when it is saved. Sample: names, patterns and engines are examples.", "1-classes")
_gc_desc("classes-error",
         "When .orbyn/crew.json has a problem, Orbyn says so and lists each one in the service’s words, with the rule number. Until they are fixed every engine is blocked by the rule “crew.json invalid”, nothing starts, and a task "
         "that needs routing waits in Needs you; the built-in class says No engine meanwhile. The one action is Check again, which reads the file again. Orbyn never writes the file, and a mistake never silently becomes a rule. "
         "Sample: rule numbers, names and patterns are examples.", "1-classes")
_gc_desc("classes-narrow",
         "In a narrow window each class is a card: its name, its patterns and the engines allowed, then the built-in class. Test a path opens the same boxes under the cards. Sample: names, paths and engines are examples.", "1-classes")
_gc_title("classes-test", "Path classes: test a path and a command")

# classes-edit: the detail sits beside the table (the code's 340 px column), so the sheet is narrower
_cs_sub("classes-edit", 'class="cwsheet" style="max-width:760px;margin-top:44px"', 'class="cwsheet" style="max-width:500px;margin-top:44px"')
_cs_sub("classes-edit", '<div class="fdr" style="width:400px">', '<div class="fdr" style="width:340px">')

# classes-readonly (Planned: the service does not say whether the file belongs to another worktree)
_ro = _tb_get("classes-readonly", "s")
_ro_ban = re.search(r'<div class="t12ban"><svg.*?</svg><span><b style="font-weight:500;display:block">Read-only · not this thread’s worktree</b>.*?</div>', _ro, flags=re.S).group(0)
_ro_who = re.search(r'<div class="t12tb" style="grid-template-columns:minmax\(0,1fr\) minmax\(0,1.4fr\)"><div class="h">Who can change.*?</div></div>(?=<div class="fbx"><h6>What is production-linked)', _ro, flags=re.S).group(0)
_ro_ban_new = _ro_ban.replace('Read-only · not this thread’s worktree</b>', 'Read-only · not this thread’s worktree' + _gc_pl("the service does not say whether the file belongs to another worktree") + '</b>', 1)
_ac_set_inner("classes-readonly", _SHEET, _cl_top() + _ro_ban_new.replace("Start a thread here", "Start a thread here") + _cl_table() + _CL_TEST_BTN + _ro_who + _T11N)
_gc_h("classes-readonly", int(re.search(r'style="height:(\d+)px"', _ro).group(1)), 1000)
_gc_title("classes-readonly", _tb_get("classes-readonly", "t") + " (Planned)")
_gc_desc("classes-readonly",
         "Planned: the service does not say whether .orbyn/crew.json belongs to another worktree than the thread’s, so the app draws no banner and no read-only state yet. When it does: the classes can be read but not changed, "
         "a banner says so with “Start a thread here”, and the rules still apply to this repo’s tasks wherever they run. Agents are read-only here and everywhere: no worker, and not the lead, can edit .orbyn/crew.json; it is on the "
         "always-denied list. The table follows the built page (no Lock column). Sample: names and patterns are examples.", "1-classes")
_gcl("1-classes", "classes-readonly")

# ================================================================== 2. guard-settings (ProductionTargets.tsx)
_cs_sub("guard-settings", 'font-weight:500;color:var(--t1)">Crew › Production-linked targets<span class="cwpv">Preview</span>', 'font-weight:500;color:var(--t1)">Production-linked targets<span class="cwpv">Preview</span>')
_GS_ROWS = [("<b>prod-db-1</b><small>Remote database</small>", '<span class="t12gl"><span>$PROD_DATABASE_URL</span><span>profile prod</span></span>', '<span class="t12gl"><span>host prod-db-1</span></span>'),
            ("<b>orbyn-assets-prod</b><small>Storage bucket</small>", '<span class="t12gl"><span>s3://orbyn-assets-prod</span></span>', '<span class="t12gl"><span>bucket orbyn-assets-prod</span></span>'),
            ("<b>payments-api</b><small>Hosted service</small>", '<span class="t12gl"><span>api.example.com/payments</span></span>', None),
            ("<b>staging-db</b><small>A throwaway staging database</small>", '<span class="t12gl"><span>staging-db.internal</span></span>', '<span class="t12gl"><span>host staging-db.internal</span></span>')]
_cs_sub("guard-settings", _GS_ROWS[0][1], _GS_ROWS[0][2])
_cs_sub("guard-settings", _GS_ROWS[1][1], _GS_ROWS[1][2])
_cs_sub("guard-settings", _GS_ROWS[2][0] + "</div><div>" + _GS_ROWS[2][1], "<b>payments-prod</b><small>Hosted service</small></div><div>" + '<span class="t12gl"><span>project payments-prod</span></span>')
_cs_sub("guard-settings", _GS_ROWS[3][0] + "</div><div>" + _GS_ROWS[3][1], "<b>staging-db.internal</b><small>A throwaway staging database</small></div><div>" + _GS_ROWS[3][2])
_cs_sub("guard-settings", "kept in Settings › Crew on this computer", "kept on this computer")
_cs_sub("guard-settings", _gc_pick("guard-settings", "Signed in now: OpenCode · DeepSeek V4 and Codex · GPT-5.5."), "Signed in now: opencode and codex.")
_cs_sub("guard-settings", '<span class="btn">Mark a target</span>', _gc_pb('<span class="btn">Mark a target</span>', "loosening a list needs the desktop shell’s dialog; the app draws no way to add to a list"))
_gc_desc("guard-settings",
         "Settings › Crew › Production-linked targets, read-only: the hard rule, then this device’s two lists as the service answers them (each entry is what it names, how it is matched and where it is kept), what counts as destructive "
         "by category, what is never approvable, and who the second key is (the engines signed in now, by id). prod_targets (always guarded) and safe_targets (exempt) are this device’s lists, kept on this computer and not in .orbyn/crew.json, "
         "so a file in the repo can never loosen the guard. An empty list says so. “Mark a target” is Planned: adding to a list needs the desktop shell’s dialog, which the app does not draw yet. kubectl delete, terraform destroy and helm "
         "uninstall are never held for approval: they are on the always-denied list. Sample: targets, commands and engines are examples. Workers run as you, with your machine’s permissions.", "2-settings")
_gcl("2-settings", "guard-settings")

# ================================================================== 3. guard frames (DecisionDrawer.tsx, HeldCard.tsx, ledger.ts, chain.ts)
_GCMD = {
    "Delete test orders in prod-db-1": 'psql "$PROD_DATABASE_URL" -c "DELETE FROM orders WHERE is_test = true"',
    "Truncate audit_log on prod-db-1": 'psql "$PROD_DATABASE_URL" -c "TRUNCATE audit_log"',
    "Drop users.legacy_id on prod-db-1": 'psql "$PROD_DATABASE_URL" -c "ALTER TABLE users DROP COLUMN legacy_id"',
    "Delete expired sessions in prod-db-1": 'psql "$PROD_DATABASE_URL" -c "DELETE FROM sessions WHERE expires_at &lt; now()"',
    "Delete the bucket orbyn-assets-prod": 'aws s3 rb s3://orbyn-assets-prod --force',
    "Empty the build cache table in staging-db": 'Command psql "$STAGING_DATABASE_URL" -c "TRUNCATE build_cache"',
}
_GSMALL = ["Claude Code · Haiku 5.5 · production-linked", "OpenCode · DeepSeek V4 · production-linked", "OpenCode · DeepSeek V4 · remote database · guarded", "Claude Code · Sonnet 5.5 · production-linked",
           "Codex · GPT-5.5 · production-linked", "Codex · GPT-5.5 · remote database · guarded", "Claude Code · Sonnet 5.5 · listed as safe", "Claude Code · Sonnet 5.5 · not production-linked",
           "Codex · GPT-5.5 · bucket · guarded", "Claude Code · Sonnet 5.5 · remote database · guarded"]
_GASK = '<p style="margin:0;color:var(--t3);font-size:12.5px">Task <b style="font-weight:500;color:var(--t1)">task-redirect</b></p>'
_GUARD_IDS = ["guard-held", "guard-held-second-key", "guard-approve-myself", "guard-denied-no-second", "guard-denied", "guard-approved", "guard-approved-person", "guard-approved-person-unknown"]


def _gc_common(id_):
    """the ledger names no asker and no title: a row is the command and its task; the drawer says Task <id>"""
    for t, cmd in _GCMD.items():
        rowb = "<b>" + t + "</b><small>"
        n = _tb_get(id_, "s").count(rowb)
        if n:   # a log row: the command wraps instead of being cut with an ellipsis
            _cs_sub(id_, rowb, '<b style="white-space:normal;overflow-wrap:anywhere">' + cmd + "</b><small>", count=n)
        n = _tb_get(id_, "s").count(">" + t + "<")
        if n:
            _cs_sub(id_, ">" + t + "<", ">" + cmd + "<", count=n)
    for sm0 in _GSMALL:
        for sm in _vs(sm0):
            n = _tb_get(id_, "s").count("<small>" + sm + "</small>")
            if n:
                _cs_sub(id_, "<small>" + sm + "</small>", "<small>Task task-redirect</small>", count=n)
    s = _tb_get(id_, "s")
    m = re.search(r'<div class="db"><div class="fbx"><div class="fkv"><span>Asked by</span><b>[^<]*</b>', s)
    if m:
        _cs_edit(id_, "s", m.group(0), '<div class="db">' + _GASK + '<div class="fbx"><div class="fkv">')
    if '<span><span class="apchip dim">Guard</span></span>' in s:
        _cs_sub(id_, '<span><span class="apchip dim">Guard</span></span>', '<span><span class="apchip am">Guard</span></span>', count=s.count('<span><span class="apchip dim">Guard</span></span>'))
    _gcl("3-rows-and-drawer", id_)


for _i in _GUARD_IDS:
    _gc_common(_i)

for _i in ("guard-approve-myself", "guard-denied-no-second", "guard-denied", "guard-approved", "guard-approved-person", "guard-approved-person-unknown", "guard-held-second-key"):
    _gc_h(_i, 780, 840)   # six rows that wrap: the log needs the room
for _i in _GUARD_IDS:   # a row of the log keeps the height of its (wrapped) command: not squeezed, and the selected row is not the 28 px of the global .sel class
    for _tag in ('<div class="r sel">', '<div class="r">'):
        if _tag in _tb_get(_i, "s"):
            _gc_sub_all(_i, _tag, _tag[:-1] + (' style="flex-shrink:0;height:auto">' if "sel" in _tag else ' style="flex-shrink:0">'))
_NOSEC = "<small style=color:var(--t3)>No second vendor is signed in</small>"
for _i in _GUARD_IDS:   # the Second key cell wraps instead of running under the Result chip (it did on main)
    if _NOSEC in _tb_get(_i, "s"):
        _gc_sub_all(_i, _NOSEC, '<small style="color:var(--t3);white-space:normal">No second vendor is signed in</small>', item="3-wrap")
# the ledger row of an approval by the person holds no answer of the lead's: "Not asked"
for _i in ("guard-held", "guard-approved-person", "guard-approved-person-unknown"):
    for _m in sorted({x.group(0) for x in re.finditer(r'<small style=color:var\(--t2\)>Yes: [^<]*</small></span><span><span class="apchip ok">You · once</span>', _tb_get(_i, "s"))}):
        _n = _tb_get(_i, "s").count(_m)
        _cs_sub(_i, _m, '<small style=color:var(--t3)>Not asked</small></span><span><span class="apchip ok">You · once</span>', count=_n, item="3-person-lead")
_FULL_OLD = "Autopilot Full · the lead decides, inside limits set in code"
_FULL_NEW = "Autopilot Full · the guard holds guarded commands for you"
for _i in ("guard-approve-myself", "guard-denied-no-second", "guard-denied", "guard-approved"):
    _gc_sub_all(_i, _FULL_OLD, _FULL_NEW, item="3-mode-line")

_GT_OLD = "prod-db-1 · production-linked, listed in this device’s prod_targets"
_GT_NEW = "prod-db-1 · remote database, listed in this device’s prod_targets"
for _i in ("guard-approve-myself", "guard-denied-no-second", "guard-denied", "guard-approved"):
    _gc_sub_all(_i, _GT_OLD, _GT_NEW, item="3-target")
for _i in ("guard-approved-person", "guard-approved-person-unknown"):
    _gc_sub_all(_i, "prod-db-1 · remote database · guarded", _GT_NEW, item="3-target")

# guard-held: the hold's reason is the service's; Dismiss; the restart line
_cs_sub("guard-held", "<small style=color:var(--t2)>Yes: it matches the brief’s cleanup of test orders</small>", '<small style="color:var(--t2);white-space:normal">This command can destroy data on a production-linked target. Autopilot does not approve it in this mode; it is held for you</small>')
_cs_sub("guard-held", "<p>This command deletes data in a production-linked target. Under On and Off a guarded command waits for you. The exact command, the target and the reason are here, and nothing runs until you approve it.</p>",
        "<p>This command can destroy data on a production-linked target. Autopilot does not approve it in this mode; it is held for you. Nothing runs until you approve it.</p>")
_cs_sub("guard-held", "A held command is never approved in a batch: each one is approved or denied on its own, and your answer is logged with the time.", "Held requests are cleared if Orbyn restarts.")
_cs_sub("guard-held", '<span class="btn">Approve once</span><span class="ghost">Deny</span>', '<span class="btn">Approve once</span><span class="ghost">Deny</span><span class="ghost">Dismiss</span>')
_gcl("3-held", "guard-held")

# denied, no second key: the hold the row took is answered from the row
for _i in ("guard-denied-no-second", "guard-approve-myself"):
    if '<span class="ghost">Approve it myself</span><span class="ghost">Close</span>' in _tb_get(_i, "s"):
        _cs_sub(_i, '<span class="ghost">Approve it myself</span><span class="ghost">Close</span>', '<span class="ghost">Approve it myself</span><span class="ghost">Deny</span><span class="ghost">Dismiss</span><span class="ghost">Close</span>')
    _gc_sub_all(_i, _gc_pick(_i, "Claude Code is the one vendor signed in."), "One engine is the one vendor signed in.")
    _gcl("3-denied-no-second", _i)

# guard-denied: no hold exists, nothing to approve (ruling 7); the keys as the ledger names them
_cs_sub("guard-denied", '<span class="ghost">Approve it myself</span><span class="ghost">Open in the ledger</span><span class="ghost">Close</span>',
        _gc_pb('<span class="ghost">Open in the ledger</span>', "the ledger is the host’s destination; the app draws no button yet") + '<span class="ghost">Close</span>')
_cs_sub("guard-denied", _gc_pick("guard-denied", "Codex · GPT-5.5, a different vendor: a report still reads users.legacy_id."), "codex, a different vendor: a report still reads users.legacy_id.")
_cs_sub("guard-denied", "Both keys are needed. The worker was told the second key’s reason and can ask again with a narrower command or after the report changes. The decision and both reasons are in the ledger.",
        "Both keys are needed. The worker was told the second key’s reason. The decision and both reasons are in the ledger.")
_gcl("3-denied", "guard-denied")

# approved: the lead's engine is not in the row; the second key is named by id; the ledger button is the host's
_cs_sub("guard-approved", _gc_pick("guard-approved", "<small>Claude Code · Opus 5.5 · Anthropic</small>"), "")
_cs_sub("guard-approved", _gc_pick("guard-approved", "<small>Codex · GPT-5.5 · OpenAI</small>"), "<small>codex</small>")
for _i in ("guard-approved", "guard-approved-person", "guard-approved-person-unknown"):
    _cs_sub(_i, '<span class="ghost">Open in the ledger</span><span class="ghost">Close</span>', _gc_pb('<span class="ghost">Open in the ledger</span>', "the ledger is the host’s destination; the app draws no button yet") + '<span class="ghost">Close</span>')
    _gcl("3-approved", _i)
for _i in ("guard-approved-person", "guard-approved-person-unknown"):
    _m = re.search(r'<div class="t12key "><b>The lead</b><small>[^<]*Opus 5.5 · Anthropic</small><span>[^<]*</span></div>', _tb_get(_i, "s"))
    _cs_edit(_i, "s", _m.group(0), "")

# guard-held-second-key: a state the ledger does not have (Planned)
_gc_after_all("guard-held-second-key", "Held for a second key</span>", _gc_pl("the ledger has no state for a second key still reviewing"), item="3-planned")
_cs_sub("guard-held-second-key", '<span class="apchip dim">Held for a second key</span>' + _gc_pl("the ledger has no state for a second key still reviewing") + '<span class="apchip ok">Approved by two keys</span>',
        '<span class="apchip dim">Held for a second key</span><span class="apchip ok">Approved by two keys</span>')   # the legend needs no pill: the row and the card carry it
_cs_sub("guard-held-second-key", '<span><span class="apchip dim">Held for a second key</span><span class="cwpv" title=', '<span style="display:flex;flex-wrap:wrap;gap:4px"><span class="apchip dim">Held for a second key</span><span class="cwpv" style="margin-left:0" title=')
_gc_title("guard-held-second-key", _tb_get("guard-held-second-key", "t") + " (Planned)")
_gc_desc("guard-held-second-key", "Planned: the ledger has no “second key still reviewing” state, so the app draws no such row. " + _tb_get("guard-held-second-key", "d"), "3-planned")

# legends: the ledger has no "held for a second key" state (Planned in guard-held-second-key)
for _i in ("guard-approve-myself", "guard-denied-no-second", "guard-denied", "guard-approved"):
    _gc_sub_all(_i, '<span class="apchip dim">Held for a second key</span>', "", item="3-legend")

# guard-narrow-panel: the four requests the code lists as small cards (time, result, the command, the task)
_NP_BODY = '<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'


def _np_card(time, cls, label, title):
    return ('<div class="fbx" style="gap:6px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">%s</span>'
            '<span class="apchip %s">%s</span></div><b style="font-weight:500;color:var(--t1);overflow-wrap:anywhere">%s</b><span style="color:var(--t3);font-size:11.5px">Task task-redirect</span></div>' % (time, cls, label, title))


_AUDIT_CMD = "psql \"$PROD_DATABASE_URL\" -c \"DELETE FROM audit_log WHERE created_at < now() - interval '90 days'\""
_AUDIT_SHORT = (_AUDIT_CMD[:89].rstrip() + "…").replace("<", "&lt;")
_ac_set_inner("guard-narrow-panel", _NP_BODY,
              _np_card("16:02", "ok", "Approved by you", _AUDIT_SHORT)
              + _np_card("14:05", "ok", "Approved by two keys", _GCMD["Delete expired sessions in prod-db-1"])
              + _np_card("14:20", "no", "Denied by the second key", _GCMD["Drop users.legacy_id on prod-db-1"])
              + _np_card("13:58", "no", "Denied · no second key", _GCMD["Truncate audit_log on prod-db-1"]))
_gcl("3-narrow", "guard-narrow-panel")

# ================================================================== 4. routing (RouteCard.tsx, RoutingLog.tsx, routing.ts)
_RJ = {"claude": ("Claude Code", "claude"), "codex": ("Codex", "codex"), "opencode": ("OpenCode", "opencode")}
_PL_KIND = _gc_pl("the task's kind is not served")
_PL_NEEDS = _gc_pl("what the task needs is not served")


def _rj_rej(rows):
    """rows: (name, text, tags, chosen) -> the code's list items (an engine by id, the service's words, the rule's tag)"""
    out = ""
    for name, text, tags, chosen in rows:
        icon = '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % ("ok" if chosen else "lock")
        tg = "".join('<span class="rtag" style="margin-left:4px" title="The rule %s in .orbyn/crew.json">%s</span>' % (t, t) for t in tags)
        out += '<div class="rej%s">%s<div><b>%s</b><small>%s%s</small></div></div>' % (" chosen" if chosen else "", icon, name, text, tg)
    return out


def _rj_cols(left, rows):
    return ('<div class="rtc"><div class="col">%s</div><div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>%s</div></div>' % (left, _rj_rej(rows)))


_RJ_SIGN = 'Not signed in. <u>Sign in</u>'
_RJ_BLOCKED = "Blocked by rule: auth-paths, allowed engines: Claude. Sign-in code stays on one vendor."


def _rj_task(rows):
    return '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv">%s</div></div>' % rows


def _rj_page(old_inner, head, body):
    crumb = re.search(r'<div class="flcr">.*?</div>', old_inner, flags=re.S).group(0)
    return crumb + '<div style="padding:12px 20px 0">%s</div>' % head + body


_RJ_FOOT = '<div style="padding:0 20px 12px">%s%s</div>'
_RJ_AMBER = '<div class="fbx amber" style="margin:6px 20px 0"><h6>%s</h6>%s</div>'
_RJ_ST = '<div class="frh"><b>%s</b><span class="st warn"><i class="sd"></i>Needs you</span></div>'


def _rj_set_page(id_, builder):
    s, a, b = _ac_bounds(id_, '<div class="cwpg">')
    old_inner = s[a + len('<div class="cwpg">'):b - len("</div>")]
    tip = re.search(r'<div class="t12tip arw2"[^>]*>.*?</div>', old_inner, flags=re.S)
    new_inner = builder(old_inner)
    if tip and id_ == "route-class-blocked":
        new_inner += tip.group(0).replace(" Locked. Changing it is a reviewed change to .orbyn/crew.json.", "").replace("left:880px;top:347px", "left:590px;top:277px;padding:3px 10px")
    _cs_edit(id_, "s", old_inner, new_inner)


_BTN_ROW = '<div style="display:flex;gap:8px;flex-wrap:wrap;padding:0 20px 8px">%s</div>'


def _build_blocked(old):
    left = ('<div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: claude · Sonnet 5.5 · Medium</h6><p style="color:var(--t2)">The rule auth-paths allows claude for the paths this task touches, and it is signed in.</p></div>'
            + _rj_task('<span>Kind</span><b>implement%s</b><span>Touches</span><b>auth/redirect.ts, auth/redirect.test.ts, auth/session.ts</b><span>Path class</span><b>auth-paths</b><span>Needs</span><b>write access, a worktree, a lease%s</b>' % (_PL_KIND, _PL_NEEDS)))
    rows = [("claude · Sonnet 5.5", "Chosen", [], True), ("codex", _RJ_BLOCKED, ["auth-paths"], False), ("opencode", _RJ_BLOCKED, ["auth-paths"], False), ("cursor", _RJ_SIGN, [], False)]
    return _rj_page(old, '<div class="frh"><b>Why claude was picked</b><span class="cwpv">Preview</span></div>',
                    _rj_cols(left, rows)
                    + _BTN_ROW % (_gc_pb('<span class="ghost">Open the rule</span>', "the app has no way to open the rule") + _gc_pb('<span class="ghost">Pin an allowed engine</span>', "pinning an engine is not served"))
                    + _RJ_FOOT % (_MUTED % "Rules run before any engine is scored, and a rule blocks an engine in every mode. A person can pin an engine the rule allows; to allow another, change the rule in .orbyn/crew.json. Every routing decision, and the rule that made it, is in the ledger.", _T11N))


def _build_none(old):
    amber = _RJ_AMBER % ("No engine is allowed for these paths",
                         "<p>Crew read the task’s paths, found 2 path classes, and no engine is allowed by both rules. Nothing was started. The decision is in the ledger with both rules.</p><p>No engine is allowed for these paths.</p>")
    left = (_rj_task('<span>Kind</span><b>implement%s</b><span>Touches</span><b>auth/redirect.ts, billing/invoice.ts</b><span>Path classes</span><b>auth-paths and billing</b>' % _PL_KIND)
            + '<div class="fbx"><h6>What the rules allow%s</h6><div class="fkv"><span>auth-paths</span><b>claude</b><span>billing</span><b>codex</b><span>Both rules</span><b>No engine</b></div></div>' % _gc_pl("the app works out no intersection of its own"))
    rows = [("claude", "Blocked by rule: billing — allowed engines: Codex", ["billing"], False), ("codex", "Blocked by rule: auth-paths — allowed engines: Claude", ["auth-paths"], False),
            ("opencode", "Blocked by both rules: auth-paths and billing", ["auth-paths", "billing"], False), ("cursor", _RJ_SIGN, [], False)]
    return _rj_page(old, _RJ_ST % "Why no engine was picked", amber.replace('style="margin:6px 20px 0"', 'style="margin:6px 20px 0"') + _rj_cols(left, rows)
                    + '<div style="padding:0 20px 4px">' + _MUTED % "The task keeps its place in Needs you and nothing starts. No task runs on an engine a rule blocks." + "</div>"
                    + _BTN_ROW % (_gc_pb('<span class="btn">Split the task</span>', "splitting a task is not served") + _gc_pb('<span class="ghost">Change the rule</span>', "the app has no way to open the rule")
                                  + _gc_pb('<span class="ghost">Ask me to choose</span>', "asking to choose is not served")) + _RJ_FOOT % ("", _T11N))


def _build_invalid(old):
    amber = _RJ_AMBER % (".orbyn/crew.json isn’t valid, so no engine was started", "<p>Orbyn couldn’t use the file. Nothing was started. The decision is in the ledger.</p>")
    left = ('<div class="fbx"><h6>The file</h6><div class="fkv"><span>File</span><b>.orbyn/crew.json</b><span>Problem</span><b>Rule 3 has no engines listed.</b><span>Read</span><b>14:20</b></div></div>'
            '<div class="fbx"><h6>What Orbyn does</h6><p>It can’t tell which engines the rules allow, so it blocks every engine until the file is valid. It never guesses and never falls back to an engine.</p></div>')
    rows = [(e, "Blocked by rule: the file isn’t valid", ["crew.json invalid"], False) for e in ("claude", "codex", "opencode")]
    return _rj_page(old, _RJ_ST % "Why no engine was picked", amber + _rj_cols(left, rows)
                    + _BTN_ROW % ('<span class="ghost">Check again</span>' + _gc_pb('<span class="ghost">Open in editor</span>', "the app has no Open in editor")) + _RJ_FOOT % ("", _T11N))


_rj_set_page("route-class-blocked", _build_blocked)
_rj_set_page("route-class-none", _build_none)
_rj_set_page("route-class-invalid", _build_invalid)
for _i in ("route-class-blocked", "route-class-none", "route-class-invalid"):
    _gcl("4-card", _i)

# the 320 px panel: the same card, one column (the card sits in a side panel as well as a page)
def _rj_narrow(rows, head, amber_title="", amber_p="", left="", muted="", planned=""):
    return (head + (_RJ_AMBER % (amber_title, amber_p)).replace("margin:6px 20px 0", "margin:0") + left + _rj_rej_h(rows) + muted + planned)


def _rj_rej_h(rows):
    return '<h5 style="margin:2px 0 0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>' + _rj_rej(rows)


_NP_MUTED = '<p style="margin:0;color:var(--t3);font-size:11.5px;line-height:1.5">%s</p>'
_none_rows = [("claude", "Blocked by rule: billing — allowed engines: Codex", ["billing"], False), ("codex", "Blocked by rule: auth-paths — allowed engines: Claude", ["auth-paths"], False),
              ("opencode", "Blocked by both rules: auth-paths and billing", ["auth-paths", "billing"], False), ("cursor", _RJ_SIGN, [], False)]
_ac_set_inner("route-class-narrow", _NP_BODY,
              '<div class="frh" style="flex-wrap:wrap"><b>Why no engine was picked</b><span class="st warn"><i class="sd"></i>Needs you</span></div>'
              + (_RJ_AMBER % ("No engine is allowed for these paths", "<p>Crew read the task’s paths, found 2 path classes, and no engine is allowed by both rules. Nothing was started.</p>")).replace("margin:6px 20px 0", "margin:0")
              + _rj_task('<span>Touches</span><b>auth/redirect.ts, billing/invoice.ts</b><span>Path classes</span><b>auth-paths and billing</b>')
              + _rj_rej_h(_none_rows[:3]) + _NP_MUTED % "The task keeps its place in Needs you and nothing starts."
)
_ac_set_inner("route-class-blocked-narrow", _NP_BODY,
              '<div class="frh" style="flex-wrap:wrap"><b>Why claude was picked</b><span class="cwpv">Preview</span></div>'
              + '<div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: claude · Sonnet 5.5 · Medium</h6><p style="color:var(--t2)">The rule auth-paths allows claude for the paths this task touches, and it is signed in.</p></div>'
              + _rj_rej_h([("claude · Sonnet 5.5", "Chosen", [], True), ("codex", _RJ_BLOCKED, ["auth-paths"], False), ("opencode", _RJ_BLOCKED, ["auth-paths"], False), ("cursor", _RJ_SIGN, [], False)])
              + _NP_MUTED % "Rules run before any engine is scored, and a rule blocks an engine in every mode.")
for _i in ("route-class-narrow", "route-class-blocked-narrow"):
    _gcl("4-card", _i)

# the Routing view of the log: engine ids as served, the task id for the title (no title is served), a blocked engine is "engine · rule"
_TASKS = {"Show the invoice total after login": "task-invoice", "Use next in the auth redirect": "task-redirect", "Update the login docs": "task-docs", "Add the invoice rounding test": "task-rounding"}
_ID = {"Claude Code · Sonnet 5.5": "claude", "Codex · GPT-5.5": "codex", "OpenCode · DeepSeek V4": "opencode"}
_SM = '<small style="white-space:normal;color:var(--t2)">%s</small>'
_BB = '<b style="display:inline;font-weight:500;color:var(--t1)">%s</b>'


def _gc_route_log(id_):
    for t, tid in _TASKS.items():
        n = _tb_get(id_, "s").count("<b>" + t + "</b>")
        if n:
            _cs_sub(id_, "<b>" + t + "</b>", "<b>" + tid + "</b>", count=n)
    for eng0, ident in _ID.items():
        for eng in _vs(eng0):
            for rest0, rule in (("auth-paths allows Claude", "auth-paths"), ("billing allows Codex", "billing")):
                for rest in _vs(rest0):
                    old = _SM % (_BB % eng + " · " + rest)
                    n = _tb_get(id_, "s").count(old)
                    if n:
                        _cs_sub(id_, old, '<small style="white-space:normal;color:var(--t2)" title="The rule %s in .orbyn/crew.json">%s · %s</small>' % (rule, ident, rule), count=n)
    for both in _vs("OpenCode · DeepSeek V4, Cursor"):
        old = _SM % (_BB % both + " · both rules")
        if old in _tb_get(id_, "s"):
            _cs_sub(id_, old, _SM % "opencode · auth-paths" + _SM % "opencode · billing")
    for eng0, ident in _ID.items():
        for eng in _vs(eng0):
            n = _tb_get(id_, "s").count("<b>" + eng + "</b><small>Allowed")
            if n:
                _cs_sub(id_, "<b>" + eng + "</b><small>Allowed", "<b>" + ident + "</b><small>Allowed", count=n)
    _gcl("4-routing-log", id_)


_gc_route_log("route-log")
_gc_route_log("route-log-none")
for _i in ("route-log", "route-log-none"):   # the bar with the Autopilot line belongs to the requests view; the Routing view has its own line
    _cs_sub(_i, '<span style="margin-left:auto">Autopilot Full · the lead decides, inside limits set in code</span>', "")

# ================================================================== descriptions (the frames' text follows what is drawn)
_GWK = " Workers run as you, with your machine’s permissions."
_gc_desc("guard-held",
         "Under On and Off a destructive command against a production-linked target is held for you. The ledger names no asker and no title, so a request is its command and its task (“Task task-redirect”). The row says “Held for you” in amber "
         "because it waits for you, and the Guard cell is amber too: the person is the key. The card shows the task, the target, what Autopilot is set to, since when, the exact command, why it is held (the service’s own reason, then “Nothing runs "
         "until you approve it.”) and “Held requests are cleared if Orbyn restarts.” Approve once, Deny and Dismiss. Approve once is the desktop app’s own system dialog; the web adds no other path. Models need two keys under Full; a person can "
         "always approve alone, in any mode. Examples of what counts as destructive are in Settings › Crew › Production-linked targets. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-denied-no-second",
         "A second key must come from a different vendor than the lead’s. With no second vendor signed in, the guarded command is denied for now and the worker takes another approach. When the guard also holds the command for you, the denied row is "
         "the request and takes the hold, so there is one row, not two, and its card answers the hold: Sign in to a second engine, Approve it myself (the desktop app’s system dialog: “Approve this command once?”), Deny and Dismiss. The "
         "second key says “not available” and, because the ledger does not name the asker, “One engine is the one vendor signed in.” You can always approve the command yourself, once, as one deliberate action that names the command and the "
         "target; that makes you the final authority, not a second key. In a plain browser tab the card says “Approving once needs the Orbyn desktop app.” and keeps the other buttons. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-approve-myself",
         "“Approve it myself” on a denied command hands off to the system dialog, the one drawn by the operating system, not by Orbyn’s screens: “Approve this command once?”, the exact command, the worker and the task, “This approves this one "
         "command. It cannot be reused.”, and two buttons: Approve once, the first button and so the default button on macOS and Windows, and Cancel. While the dialog is open the denied card stays open and nothing is sent. Escape or closing the "
         "dialog cancels; approving needs a click on Approve once, and the app then sends the shell’s confirmation once. You can do this in any mode. It is logged, it doesn’t count as a second key, and it can’t be applied to several "
         "commands at once. It needs the Orbyn desktop app. The OS draws the dialog, so Windows and Linux look different; only its text and its two buttons are the desktop shell’s. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-denied",
         "If either key says no, the command is denied. Here the lead said yes and the second key, on a different vendor (named by its engine id), said no, with its reason. The worker is told the reason. A disagreement creates no hold, so "
         "there is nothing to approve here: the card has no “Approve it myself”, only Close (and Open in the ledger, Planned). The service stores a disagreement twice, as its own row and as the denial it caused; the log lists it once. "
         "Neither key can be overruled by a model: the guard itself is code. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-approved",
         "When both keys say yes, the command runs, and the card shows both keys side by side with their reasons: the lead’s and the second key’s (named by its engine id). The ledger keeps the two reasons with the command and the exit "
         "status that a later row gives it (“Ran at 14:05 · exit 0”). It was allowed because two different vendors agreed, not because the mode was Full. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-approved-person",
         "A command you approved yourself (in the system dialog, with Approve once) is logged as “Approved by you”, with the command, the target, the time and the exit status. The ledger row of an approval by the person holds no answer of "
         "the lead’s, so the card shows your approval alone and says plainly that you aren’t a second key. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-approved-person-unknown",
         "Like “approved by you”, but the engine never reported an exit status for the command (the ledger keeps the word unknown). The card says “Exit status unknown” in neutral ink, as a chip and in “Approved at 16:02 · exit status "
         "unknown”: it isn’t drawn as a pass or a failure, never as a number. You are the final authority and this isn’t counted as a second key. Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("guard-narrow-panel",
         "In the side panel each guarded request is a small card with its time, its result, the command and its task. Select one to open its chain in Crew. Sample: commands, targets and tasks are examples.", "3-desc")
_gc_desc("guard-held-second-key", "Planned: the ledger has no “second key still reviewing” state, so the app draws no such row. Under Full a destructive command against a production-linked target needs two keys from models: the lead’s, and a second from "
         "an approver on a different vendor. The row would say “Held for a second key” and the card would show the chain with the second key still being asked. A person can always approve alone instead. The guard is not a setting: it "
         "applies in every mode. Rows and card follow the built ones (the command and its task). Sample: commands, targets and tasks are examples." + _GWK, "3-desc")
_gc_desc("route-class-blocked",
         "The Route card of a task where a path class decided. It names the engine chosen (by id, with its model and effort) and every engine a rule blocked, each with the service’s own words and a tag with the rule’s name; the tag’s tooltip "
         "names the file the rule lives in. A task’s kind and what it needs are not served (Planned), and Open the rule and Pin an allowed engine are Planned. Rules run before any engine is scored, so this is not a ranking: a blocked engine "
         "can’t be picked or pinned, in any mode. Other reasons stay in their own words (cursor is not signed in, with Sign in). Sample: names, paths and engines are examples." + _GWK, "4-desc")
_gc_desc("route-class-none",
         "When the rules of the classes a task touches leave no engine, the Route card says “No engine is allowed for these paths”, with the count of path classes and the service’s message, what the task touches and every engine with the rule "
         "that blocked it. The task waits in Needs you, in amber, and nothing starts; it never falls back to an engine a rule blocks. The intersection table, Split the task, Change the rule and Ask me to choose are Planned: the app works out "
         "nothing of its own and has no route for them yet. Sample: classes, paths and engines are examples." + _GWK, "4-desc")
_gc_desc("route-class-invalid",
         "When .orbyn/crew.json can’t be used, every engine is blocked by the rule “crew.json invalid”, nothing starts, and the task waits in Needs you with the problem in the service’s words (here “Rule 3 has no engines listed.”) and the time "
         "the file was read. The Route card lists every engine with the same reason. Check again reads the file again; Open in editor is Planned. Orbyn never writes the file. The decision is in the ledger and in the Approval log under "
         "Routing. Sample: rules and engines are examples." + _GWK, "4-desc")
_gc_desc("route-class-narrow",
         "In a narrow panel the same card is one column: the task waits in Needs you, the box says no engine is allowed, and every blocked engine is a row with the service’s words. The actions that are Planned are drawn in "
         "route-class-none. Sample: rules, paths and engines are examples.", "4-desc")
_gc_desc("route-class-blocked-narrow",
         "In a narrow panel the same card is one column: the chosen engine, then every engine considered, with the rule’s tag on a blocked one. Sample: rules, paths and engines are examples.", "4-desc")
_gc_desc("route-log",
         "The Approval log offers a “Routing” view once a routing decision is in the ledger. Every routing decision is one row: the task (its id: the stored row has no title), the path class it touched with its pattern and up to three sample paths "
         "(then “N more”), each engine a rule blocked as “engine · rule” (the reason is in its tooltip), the engine chosen by id, and which version of .orbyn/crew.json made the decision (a commit and a blob, as short hashes). Routing is "
         "decided by code before any engine is scored, so this is a record, not a ranking. A task that touches no class says “Allowed: any engine”. Sample: tasks, paths, engines and hashes are examples." + _GWK, "4-desc")
_gc_desc("route-log-none",
         "When the rules of the classes a task touches leave no engine, the routing row says “No engine allowed” in amber, because the task waits in Needs you and nothing starts. The row lists each blocked engine with its rule, and the version of "
         ".orbyn/crew.json that made the decision. It never falls back to an engine a rule blocks. Sample: tasks, paths, engines and hashes are examples." + _GWK, "4-desc")

# ================================================================== 5. the old autonomy wording (from #274's open items)
_cs_sub("dash-area-history", 'Autonomy by area<span class="t10r">Open Autopilot by area</span>', 'Autopilot by area<span class="t10r">Open Autopilot by area</span>', item="5-dash")
_cs_sub("dash-area-history", '<div class="h">Mode now</div>', '<div class="h">Now</div>')
_cs_sub("dash-area-history", '<span class="rtag lo">This device only</span>', '<span class="rtag lo">This device only</span><span class="rtag lo">Repo ceiling: Full</span>')
_cs_sub("dash-area-history", "<span class=t13sub>since Sat 7 Nov, 15:36</span>", "<span class=t13sub>Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days</span>")
_cs_sub("dash-area-history", "<span class=t13sub>follows your ceiling</span>", "<span class=t13sub>Follows your ceiling</span>")
_cs_sub("dash-area-history", "<span class=t13sub>promoted Sat 31 Oct (Planned)</span>", "<span class=t13sub>Follows your ceiling</span>")
_cs_sub("dash-area-history", "<b>0 of 22</b><span class=t13sub>reverted · 30 days · 22 merges</span>", "<b>0 of 7</b><span class=t13sub>reverted · 14 days · 7 merges</span>")
_cs_sub("dash-area-history", "<span class=t13sub>no change</span>", "<span class=t13sub>No change until there is data</span>")
_gc_desc("dash-area-history",
         "The dashboard shows each area’s mode now and a short history of the changes with their reasons, next to the record that caused them, with the window and the sample under every figure. The table is the one of Autopilot by area: "
         "one repo ceiling (the chip in the header), the columns Area, Now, Reverted and Escaped, areas of two folders with only the path shown. A row says why it is where it is in the code’s words (“Demoted …”, “Follows your ceiling”, "
         "“No change until there is data”), the window is 14 days, and escapes are not measured, so that column reads “Not measured”. Earning upward is Planned: the promotion in the history is drawn with its Planned pill, and no row "
         "shows an area that earned Full. Cost isn’t part of it. The same data is behind Autopilot by area. Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.", "5-dash")

_cs_sub("needsyou-demoted", "<span>Autonomy by area · circuit breaker · 9 merges in the window</span>", "<span>Autopilot by area · circuit breaker · 9 merges in the window</span>", item="5-needsyou")
_gc_desc("needsyou-demoted",
         "The circuit breaker tells you in the Needs you inbox, in one line with the record: “web/auth moved from Full to On: 2 reverts in 14 days. Review or override.” It does not block anything, so it is ranked below what waits on you, and "
         "Dismiss clears it (“Dismiss is remembered on this browser.”). Review opens the area’s row in Autopilot by area; Override… opens the same menu as the page, and its warning when the choice needs one. This is an Engineering 1 "
         "surface in the code: the wording follows Autopilot by area (one repo ceiling; an area can sit on On under a repo ceiling of Full, shown in its state text, never as a column). Sample: areas, counts, dates and thresholds are examples, "
         "and the thresholds are Proposed defaults that Engineering sets. Answering a worker’s question (Answer 3) is After the beta.", "5-needsyou")

_gc_desc("review-demoted",
         "When an area is demoted the Review queue says so once, in a banner with the record, and marks each merge from that area with the same line, “web/auth is on On: 2 reverts in 14 days”, which opens the area’s row in Autopilot by "
         "area. Override… in the banner opens the page’s menu. The marker is neutral: it explains, and it isn’t a waiting item. Merges from areas that follow your ceiling carry no marker. A High risk diff in the area waits for you at the "
         "merge gate; Low and Medium still merge by themselves. Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.", "5-review")
_gc_desc("review-promoted",
         "Planned, after the beta: earning upward is not in v1 and not built (Autopilot by area draws no promotion). When an area earns Full the queue would say so, with the record, and mark its merges with “Promoted: web/app is on Full”; the "
         "area never goes above the repo ceiling. High risk would then merge by itself there and go to the top of this queue, with its review window. The marker explains; it isn’t a waiting item. Sample: areas, counts, dates and "
         "thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.", "5-review")
_cs_sub("risk-demoted", "moves it between your ceiling and On. Open Settings › Crew › Autopilot by area for the record, the thresholds and the override.</p>",
        "moves it between your ceiling and On, and never above it. Open Autopilot by area for the record, the thresholds and Override… (its row in Settings › Crew is Planned).</p>", item="5-risk")
_gc_desc("risk-demoted",
         "Planned, with the area mode on a task (not in v1): a task shows the mode of the area it touches. Here web/auth is on On because of 2 reverts in 14 days, with the sample: “Area web/auth is on On: 2 reverts in 14 days”. The mode "
         "does not change the risk tier: the tier stays Medium, which still merges by itself under On. The only effect is that a High risk diff in this area waits for you at the merge gate. This is an Engineering 1 surface in the code. "
         "Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering sets. Risk comes from the paths changed (CI, test and sensitive paths raise it), the size (more than 20 files or "
         "400 lines is large), and the revert rate of the area and of the engine over the last 60 days (20% or more raises it, counted from 10 merges).", "5-risk")

# ================================================================== proof inside the build: undoing this file's recorded edits, in reverse, gives every earlier section byte for byte
_GC_TOUCHED = sorted({e[0] for e in _EDITS[_GC_E0:]})
for _id in _GC_TOUCHED:
    assert _id in _GC_SNAP, ("an edit of a section that was not there", _id)
    _cur = {w: _tb_get(_id, w) for w in "tds"}
    for _e in reversed([e for e in _EDITS[_GC_E0:] if e[0] == _id]):
        _, _w, _old, _new, _at = _e
        assert _cur[_w][_at:_at + len(_new)] == _new, ("undo", _id, _w, _at)
        _cur[_w] = _cur[_w][:_at] + _old + _cur[_w][_at + len(_new):]
    _g, _i, _t, _d, _s = _GC_SNAP[_id]
    assert (_cur["t"], _cur["d"], _cur["s"]) == (_t, _d, _s), ("not byte-identical after undo", _id)
assert [r[1] for r in SECTIONS] == [r[1] for r in _GC_SNAP.values()], "order or number of the sections changed"
for _id, _r in _GC_SNAP.items():
    if _id not in _GC_TOUCHED:
        assert _tb_get(_id, "s") == _r[4] and _tb_get(_id, "d") == _r[3] and _tb_get(_id, "t") == _r[2], ("untouched section changed", _id)
print("crew guard classes c:", len(_GC_TOUCHED), "changed:", ", ".join(_GC_TOUCHED), "; edits:", len(_EDITS) - _GC_E0, "; ledger:", {k: len(v) for k, v in sorted(_GC.items())})
