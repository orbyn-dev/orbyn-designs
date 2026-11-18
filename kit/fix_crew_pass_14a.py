"""Crew by-eye pass 14c (2026-11-18): Crew batch 6, the next 40 frames of audit/rank-crew-10.json with no credited by-eye pass (re-touched or never passed),
opened in Light, Dark and Dim. Executed by crew.py (exec in its namespace, after fix_crew_rulings_13.py, before build()); reuses _cs_sub (fix_crew_strings_resync.py).
Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering (634a9a80):
  web/src/features/crew/autopilot/approvals/EngineTiers.tsx (a mapped ACP engine row: name, Connects over ACP, id, Saved model, Current default, Mapped by you · tier · model; no "Pinned model" line)

R  fork-running: the description said the fork "appears as its own row under the stage"; the frame draws Build · fork and Checks · fork as graph nodes under the stage and no list row. Text now says node.
L  capacity-coverage-low: the description said "14 earlier merges are Not measured"; the banner of the frame says 2 earlier merges (orbyn-planner has 5 merges: 3 recorded + 2 earlier, as oracle-low-sample).
K  capacity-coverage-narrow-window: the docs/guides card said "In your queue 0 · Not in a queue 940"; capacity-coverage (and the sums 120 + 40 + 900 = 1,060) say 40 and 900.
C  contract-breaks, contract-breaks-ask, contract-changed, contract-consumers, contract-empty, contract-publish: the contract page (versions, the diff, consumers and their checks, Step in, Open the brief,
   Send the brief, Run their checks again) is not in the app: a contract is only a fact on the shared board in Lanes (class contract, key, author, revision; map.test.tsx "contract · implement · rev 2").
   A Planned pill after the breadcrumb and a sentence in the description (contract-node-alert already says its tree is Planned).
E  settings-acp-tier-editor: the Reconciled and Remote variants drew "Example ACP · Builder" with a "Pinned model:" line; the app row is the engine name, then Connects over ACP, the id,
   Saved model, Current default and "Mapped by you · Builder · model". Redrawn with the app's lines.
"""
_P14A = {}


def _p14a(item, *ids):
    lst = _P14A.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- E. settings-acp-tier-editor: the mapped row as the app draws it
_E_ROW = ('<b>Example ACP</b><small>Connects over ACP</small><code>example-acp</code>'
          '<small>Saved model: <code>example-model-id</code></small><small>Current default: <code>example-model-id</code></small>'
          '<small>Mapped by you · Builder · <code>example-model-id</code></small>')
_cs_sub("settings-acp-tier-editor", '<b>Example ACP · Builder</b><small>Mapped by you</small><code>Pinned model: example-model-id</code>', _E_ROW)
_cs_sub("settings-acp-tier-editor", '<b>Example ACP · Builder</b><br><code>Pinned model: example-model-id</code>', _E_ROW)
_p14a("E", "settings-acp-tier-editor")

# ---- R. fork-running: the fork is a node in the graph
_cs_sub("fork-running", "While the fork runs it appears as its own row under the stage, labelled Fork,",
        "While the fork runs it appears as its own node under the stage in the graph, labelled Fork,", where="d")
_p14a("R", "fork-running")

# ---- L. capacity-coverage-low: 2 earlier merges, as the banner says
_cs_sub("capacity-coverage-low", "(3 merges, 410 lines since Wed 4 Nov) and that 14 earlier merges are Not measured.",
        "(3 merges, 410 lines since Wed 4 Nov) and that 2 earlier merges are Not measured.", where="d")
_p14a("L", "capacity-coverage-low")

# ---- K. capacity-coverage-narrow-window: the docs/guides card matches the wide frame
_cs_sub("capacity-coverage-narrow-window", "Reviewed 120 · In your queue 0 · Not in a queue 940", "Reviewed 120 · In your queue 40 · Not in a queue 900")
_p14a("K", "capacity-coverage-narrow-window")

# ---- C. the contract page is Planned
_C_TITLE = "Planned: the contract page (versions, diff, consumers and their checks) is not built; the beta shows a contract only as a fact on the shared board in Lanes"
_C_PILL = '<span class="cwpv" style="height:16px;margin-left:8px;flex:none;white-space:nowrap" title="%s">Planned</span>' % _C_TITLE
_C_LINE = (" The contract page is Planned: in the app a contract is only a fact on the shared board in Lanes, with its class, key, author and revision;"
           " versions, the diff, consumers and their checks, and the actions on this page are not built.")
for _id, _old, _desc_end in [
    ("contract-breaks", '<b>POST /api/login · next</b></div><div style="padding:10px 20px 0">', "With Autopilot Off the lead asks you first (next screen)."),
    ("contract-breaks-ask", '<b>POST /api/login · next</b></div><div style="padding:10px 20px 0">', "Nothing else is blocked while it waits."),
    ("contract-changed", '<b>POST /api/login · next</b></div><div style="padding:10px 20px 0">', "Dependents Crew can’t see are listed too, as not covered."),
    ("contract-consumers", '<b>POST /api/login · next</b></div><div class="rpg">', "a consumer without a check is listed as Unverified, not left out."),
    ("contract-empty", '<b>Contract facts</b></div><div class="rpg">', "There is no empty table."),
    ("contract-publish", '<b>Contract facts</b></div><div class="rpg">', "Contract facts sit on the shared board with the other facts."),
]:
    _b, _rest = _old.split("</b>", 1)
    _cs_sub(_id, _old, _b + "</b>" + _C_PILL + _rest)
    _cs_sub(_id, _desc_end, _desc_end + _C_LINE, where="d")
    _p14a("C", _id)

print("pass 14a:", {k: len(v) for k, v in _P14A.items()}, "frames:", sum(len(v) for v in _P14A.values()))
