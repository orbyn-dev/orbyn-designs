"""Orbyn Crew part 17 (slice 4n, U4): the reviewer backtest.

Executed by crew.py (exec in its namespace, after crew_part16.py and before fix_crew_no_dollars.py) so it reuses settings_win(), stage(), cwin(), ccrumb(), window(), dash_win(), sub_nav(), tmeta(), t10tile(), fbx(), tlx(),
bn15(), c15card(), srow(), mk(), chip(), sp(), ic(), preview(), modal(), thread_win(), panel_crew(), add_in(), patch(), RUNAS_UI and the part 10, 14, 15 and 16 classes (t10*, t14*, t15*).
Idempotent: crew.py rewrites the page. No new CSS: every piece reuses the t10, t14 and t15 classes, so the page head is unchanged.
Colour rules: ink for the interface, amber only for needs-you, red only for failed, blue only while work runs. A result that is partial or too small is neutral ("Not measured", "too few for a rate").
Copy: Preview where specified, no invented numbers (everything here is Sample or Proposed), no "first" or "only" claims, no progress bars, no dollar figures (each engine in its own unit, never added up).

What U4 is, as drawn here (plan.md: "Replay the review and verification stages, not whole runs, on this repo's past PRs whose outcomes are known (later reverts and fix commits). It measures which engines and lanes would have caught what, on your own repo.
It also gives the numbers for any cross-vendor claim"; slice 4n: "Replay review lanes and checks on this repo's past PRs with known outcomes, scoring each engine's recall and precision with sample sizes"; honest limit: "U4's replay is valid only for deterministic stages,
so it replays reviews and checks, never builders"; "U4 is a live evaluation, so it needs a run budget (evals.max_runs_per_pr is still unset)"; the lead's list: "A reviewer backtest report: per engine and lane, recall and precision against past PRs with known outcomes, with sample sizes.
Empty and too-small-history states, a running state, a cost line, and an honest note that it replays reviews and checks, never builders."):
  replay       Crew runs each review lane and the repo's checks again on merged PRs, as they were at merge time. It never replays the builder: building is not repeatable, so a replay of it would measure nothing.
  outcome      A PR's outcome is known 30 days after it merged (Proposed): it escaped (it was reverted, or a fix commit followed that the escape log ties to it) or it did not. A merge you marked "Not an escape" counts as no escape.
  recall       Of the PRs that escaped, how many a lane or the checks would have caught: "caught 6 of 9". A rate shows from 5 escapes (Proposed); below that the cell says "too few for a rate".
  precision    Of the findings a lane raised on the replayed PRs, how many matched an escape: "6 of 21". A rate shows from 10 findings (Proposed). A finding no revert or fix backed is "unmatched": that does not prove it was wrong.
  budget       The backtest uses engines like a real run does, so it needs a run budget per engine (each in its own unit). Without one it does not start. It shows an estimate per engine first and never goes past a budget.
  claims       Crew makes no claim that one engine, or one vendor, reviews better. The report is what happened on this repo, with the sample under every figure.
Story (all Sample): repo orbyn-engineering, 64 merged PRs (#392 to #455) from the last 180 days that are 30 days old or more; 55 had no revert or fix and 9 escaped (6 reverted, 3 fixed within 30 days).
Lanes replayed: Correctness · Claude Code · Sonnet 5.5 (64 PRs), Correctness · Codex · GPT-5.5 (64 PRs), Security · OpenCode · DeepSeek V4 (the 22 PRs that touch auth/ or keys/), and the checks (64 PRs).
"""

G17 = "29. Reviewer backtest"
SAMPLE17 = ("Sample: the repo, pull requests, engines, counts and tokens are examples. The history window (180 days), the outcome window (30 days), the thresholds (a recall rate from 5 escapes, a precision rate from 10 findings) and the budgets are Proposed: "
            "Engineering sets the real ones.")
REPO17 = "orbyn-engineering"
CC17 = "Claude Code · Sonnet 5.5"
CX17 = "Codex · GPT-5.5"
OC17 = "OpenCode · DeepSeek V4"
PRS17, CLEAN17, ESC17, REVT17, FIXD17 = 64, 55, 9, 6, 3
assert CLEAN17 + ESC17 == PRS17 and REVT17 + FIXD17 == ESC17
SEC_PRS17 = 22                       # PRs that touch auth/ or keys/, where the security lane runs
TOK17 = {"cc": 20, "cx": 14, "oc": 18}   # thousand tokens per replayed review (estimates from the size of each diff)
BUD17 = {"cc": "1.5M tokens", "cx": "1M tokens", "oc": "500k tokens"}
EST17 = {"cc": PRS17 * TOK17["cc"], "cx": PRS17 * TOK17["cx"], "oc": SEC_PRS17 * TOK17["oc"]}      # thousand tokens
assert EST17 == {"cc": 1280, "cx": 896, "oc": 396}


def kt(n):
    """thousand tokens -> text"""
    return f"{n / 1000:g}M tokens" if n >= 1000 else f"{n}k tokens"


# every escape: (pr, what, area, builder, outcome, claude caught, codex caught, security lane (None = not replayed), checks failed)
ESCAPES17 = [
    (412, "Rename the legacy returnTo helper", "web/", "cx", "Reverted", True, True, None, False),
    (418, "Rotate the signing key", "keys/", "cx", "Reverted", True, False, True, False),
    (425, "Revoke the old API tokens", "auth/", "cc", "Reverted", True, True, False, False),
    (431, "Retry the calendar feed on a timeout", "web/", "cx", "Fixed", False, True, None, True),
    (437, "Move the session cookie to SameSite=Lax", "auth/", "cx", "Reverted", True, False, True, True),
    (440, "Cache the feed token lookup", "web/", "cc", "Fixed", True, False, None, True),
    (446, "Batch the digest emails", "web/", "cx", "Fixed", True, True, None, False),
    (449, "Tighten the login rate limit", "auth/", "cc", "Reverted", False, True, True, False),
    (452, "Drop the unused export route", "web/", "cx", "Reverted", False, False, None, False),
]
assert len(ESCAPES17) == ESC17
assert sum(1 for e in ESCAPES17 if e[4] == "Reverted") == REVT17 and sum(1 for e in ESCAPES17 if e[4] == "Fixed") == FIXD17
CAUGHT_CC = sum(e[5] for e in ESCAPES17)
CAUGHT_CX = sum(e[6] for e in ESCAPES17)
SEC_ESC = [e for e in ESCAPES17 if e[7] is not None]
CAUGHT_OC = sum(1 for e in SEC_ESC if e[7])
CAUGHT_CK = sum(e[8] for e in ESCAPES17)
assert (CAUGHT_CC, CAUGHT_CX, CAUGHT_OC, len(SEC_ESC), CAUGHT_CK) == (6, 5, 3, 4, 3)
ANY17 = sum(1 for e in ESCAPES17 if e[5] or e[6] or e[7] or e[8])
assert ANY17 == 8                                              # #452 was caught by none
MULTI17 = sum(1 for e in ESCAPES17 if (bool(e[5]) + bool(e[6]) + bool(e[7]) + bool(e[8])) >= 2)
assert MULTI17 == 8
# findings raised on the 64 replayed PRs, and how they split
FIND = {"cc": (21, 6, 12, 3), "cx": (17, 5, 9, 3), "oc": (9, 3, 5, 1)}   # raised, matched an escape, on a PR with no escape, on an escaped PR about something else
for _k, (_r, _m, _n, _o) in FIND.items():
    assert _r == _m + _n + _o
assert FIND["cc"][1] == CAUGHT_CC and FIND["cx"][1] == CAUGHT_CX and FIND["oc"][1] == CAUGHT_OC
CHK_FAIL17 = 7                                                 # PRs where a check failed: 3 escaped, 4 did not
assert CHK_FAIL17 == CAUGHT_CK + 4
# by the builder's vendor: another vendor than the builder, and the same vendor
CC_ON_CX = sum(e[5] for e in ESCAPES17 if e[3] == "cx")        # Claude reviewing Codex-built escapes (another vendor)
CC_ON_CC = sum(e[5] for e in ESCAPES17 if e[3] == "cc")        # Claude reviewing Claude-built (same vendor)
CX_ON_CC = sum(e[6] for e in ESCAPES17 if e[3] == "cc")        # Codex reviewing Claude-built (another vendor)
CX_ON_CX = sum(e[6] for e in ESCAPES17 if e[3] == "cx")        # Codex reviewing Codex-built (same vendor)
N_CX_BUILT = sum(1 for e in ESCAPES17 if e[3] == "cx")
N_CC_BUILT = sum(1 for e in ESCAPES17 if e[3] == "cc")
assert (CC_ON_CX, CC_ON_CC, CX_ON_CC, CX_ON_CX, N_CX_BUILT, N_CC_BUILT) == (4, 2, 2, 3, 6, 3)
OTHER_V = CC_ON_CX + CX_ON_CC
SAME_V = CC_ON_CC + CX_ON_CX
assert (OTHER_V, SAME_V) == (6, 5)


def pct(n, d):
    return f"{round(n * 100 / d)}%"


def rate5(n, d, what="recall"):
    """recall style: a rate from 5 escapes"""
    return f"<b>{n} of {d}</b><small>{what} {pct(n, d)}</small>" if d >= 5 else f"<b>{n} of {d}</b><small>too few for a rate</small>"


def rate10(n, d, what="precision"):
    return f"<b>{n} of {d}</b><small>{what} {pct(n, d)}</small>" if d >= 10 else f"<b>{n} of {d}</b><small>too few for a rate</small>"


def cm(v):
    if v is None:
        return '<span style="color:var(--t3)">Not run</span>'
    return f'<b>{ic("check2")} Caught</b>' if v else '<span style="color:var(--t3)">Missed</span>'


def bt_head(sub="", acts=None, repo=REPO17):
    a = acts if acts is not None else '<span class="ghost">Settings</span><span class="btn">Run again</span>'
    return (f'<div class="t10hd"><span style="color:var(--t3);font-size:12.5px">Dashboard ›</span><b>Reviewer backtest</b><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>{sub}'
            f'<span class="t10sp"><span class="t10sel">{ic("folder")}{repo}{ic("down")}</span>{a}</span></div>')


def bt_win(body, style="", dlg=""):
    return dash_win('<div class="t14pg">' + body + '</div>' + (modal(dlg) if dlg else ""), style=style)


NOTE17 = ('<div class="fbx"><h6>What this tells you, and what it doesn’t</h6><p>It replays the review lanes and the checks on pull requests that already merged, as they were at merge time, and compares them with what happened next. '
          'It never replays the builder: building isn’t repeatable, so a replay of it would measure nothing. A model’s review can differ from one run to the next, so each replay is one sample, not a promise. '
          'Crew makes no claim that one engine, or one vendor, reviews better. This is what happened on this repo, with the sample under every figure.</p></div>')


def lane_tbl(rows, cols=None, widths=None):
    cols = cols or ["Lane", "Replayed", "Escapes it would have caught", "Findings raised", "Findings that matched an escape"]
    widths = widths or "minmax(0,1.5fr) minmax(0,.7fr) minmax(0,1.2fr) minmax(0,.8fr) minmax(0,1.2fr)"
    return tmeta(rows, cols, widths)


REPORT_ROWS = [
    (f"<b>Correctness · {CC17}</b><small>Anthropic</small>", f"<b>{PRS17} PRs</b>", rate5(CAUGHT_CC, ESC17), f"<b>{FIND['cc'][0]}</b>", rate10(FIND["cc"][1], FIND["cc"][0])),
    (f"<b>Correctness · {CX17}</b><small>OpenAI</small>", f"<b>{PRS17} PRs</b>", rate5(CAUGHT_CX, ESC17), f"<b>{FIND['cx'][0]}</b>", rate10(FIND["cx"][1], FIND["cx"][0])),
    (f"<b>Security · {OC17}</b><small>DeepSeek · runs on PRs that touch auth/ or keys/</small>", f"<b>{SEC_PRS17} PRs</b><small>of {PRS17}</small>", rate5(CAUGHT_OC, len(SEC_ESC)), f"<b>{FIND['oc'][0]}</b>", rate10(FIND["oc"][1], FIND["oc"][0])),
    ("<b>Checks</b><small>The repo’s tests, types and lint</small>", f"<b>{PRS17} PRs</b>", rate5(CAUGHT_CK, ESC17), f"<b>Failed on {CHK_FAIL17} PRs</b>", rate10(CAUGHT_CK, CHK_FAIL17, "of failed PRs")),
]
USED17 = (f'<div class="t10e"><span><i>Claude Code</i><b>{kt(EST17["cc"])}</b></span><span><i>Codex</i><b>{kt(EST17["cx"])}</b></span><span><i>OpenCode</i><b>{kt(EST17["oc"])}</b></span>'
          '<span><i>Checks</i><b>No tokens</b></span></div>')

# ---------------------------------------------------------------- 1. settings: not set, and set
SET17_COMMON = (srow("What it replays", "The review lanes and the repo’s checks, on merged pull requests whose outcome is known. Never the builder: building isn’t repeatable, so a replay of it would measure nothing.", "Reviews and checks"))
SET17_WHICH = srow("Which pull requests", "Merged PRs from the last 180 days that are 30 days old or more, so a revert or a fix has had time to happen. A PR escaped if it was reverted, or you marked its merge as an escape in the escape log. A merge you marked Not an escape counts as no escape.", "Last 180 days · Proposed", ro=False)
SET17_LANES = srow("Which lanes", "Every review lane in the repo’s lane rules, and the checks. A lane replays on the PRs it would have run on: the security lane on changes under auth/ or keys/.", "All lanes and the checks")
SET17_WHEN = srow("When it runs", "Crew starts it when you choose Run a backtest. It shows an estimate for each engine before it runs, and the run stops by itself if it would pass a budget.", "When you start it")


def settings17(unset):
    bud = (srow("Run budget", "A backtest uses engines the way a real run does, so each engine needs a budget, in its own unit. Without one the backtest doesn’t start, and Crew never goes past a budget.", "Not set", ro=False) if unset else
           srow("Run budget", "A backtest uses engines the way a real run does, so each engine has a budget in its own unit, never added up: Claude Code 1.5M tokens, Codex 1M tokens and OpenCode 500k tokens. Crew never goes past a budget.", "3 budgets · Proposed", ro=False))
    ban = (bn15("info", "<b>No run budget is set, so a backtest can’t start.</b> Nothing has run, and no figure is shown.", '<span class="btn">Set a run budget</span>')
           if unset else
           bn15("info", f"Last backtest: Sat 7 Nov, {PRS17} PRs, {ESC17} escapes. It used {kt(EST17['cc'])} of Claude Code, {kt(EST17['cx'])} of Codex and {kt(EST17['oc'])} of OpenCode.", '<span class="ghost">Open the report</span><span class="btn">Run a backtest</span>'))
    return (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Reviewer backtest{preview()}</h3>'
            '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Which of your review lanes, and which engines, would have caught the changes that later turned out wrong in this repo? A backtest replays them on your own history and shows the counts.</p>'
            + ban + f'<div class="cwdlgx">{SET17_COMMON}{SET17_WHICH}{SET17_LANES}{bud}{SET17_WHEN}</div>'
            + NOTE17 + f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>' + RUNAS_UI)


add_in(G17, "backtest-settings-unset", "Settings › Crew › Reviewer backtest: no run budget set",
       "Where a person sets up the backtest: what it replays (the review lanes and the checks, never the builder), which pull requests (merged, from the last 180 days, 30 days old or more), which lanes, and the run budget for each engine. "
       "With no budget the page says a backtest can’t start and that nothing has run. It is neutral: nothing failed and it doesn’t block any work. The page also says what a backtest does and doesn’t tell you. " + SAMPLE17,
       stage(settings_win(settings17(True), 830)))
add_in(G17, "backtest-settings", "Settings › Crew › Reviewer backtest: budgets set",
       f"The same page once each engine has a budget (Claude Code 1.5M tokens, Codex 1M tokens, OpenCode 500k tokens, Proposed; never added into one figure). It names the last backtest (Sat 7 Nov, {PRS17} PRs, {ESC17} escapes) with what it used, and offers to open its report or run another. " + SAMPLE17,
       stage(settings_win(settings17(False), 870)))

# ---------------------------------------------------------------- 2. the estimate, before it starts
EST_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{PRS17} reviews</b>", f"<b>about {kt(EST17['cc'])}</b>", f"<b>{BUD17['cc']}</b><small>within it</small>"),
              (f"<b>Correctness · {CX17}</b>", f"<b>{PRS17} reviews</b>", f"<b>about {kt(EST17['cx'])}</b>", f"<b>{BUD17['cx']}</b><small>within it</small>"),
              (f"<b>Security · {OC17}</b>", f"<b>{SEC_PRS17} reviews</b>", f"<b>about {kt(EST17['oc'])}</b>", f"<b>{BUD17['oc']}</b><small>within it</small>"),
              ("<b>Checks</b>", f"<b>{PRS17} runs</b>", "<b>No tokens</b>", "<b>Not needed</b>")]
DLG_EST17 = ('<div class="cwdlg" style="width:640px"><h4>Run a reviewer backtest</h4>'
             f'<p>Crew will replay the review lanes and the checks on {PRS17} merged pull requests in {REPO17} (#392 to #455, the last 180 days, 30 days old or more). It never replays the builder, and nothing is merged, reverted or changed.</p>'
             + tmeta(EST_ROWS17, ["Lane", "Replays", "Estimate", "Your budget"], "minmax(0,1.7fr) minmax(0,.8fr) minmax(0,1.1fr) minmax(0,1fr)")
             + '<p style="font-size:12px">The estimates come from the size of each diff and are not a quote. Each engine counts in its own unit and the amounts are never added up. Codex’s weekly limit is shared with your other work. '
               'Crew stops a lane by itself before it passes its budget, and you can stop the whole run at any time.</p>'
             '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Start the backtest</span></div></div>')
add_in(G17, "backtest-estimate", "Run a reviewer backtest: the estimate before it starts",
       f"Starting a backtest opens an estimate for each engine: how many replays, about how many tokens (from the size of each diff, so an estimate and not a quote), and the budget it must stay within. The checks use no tokens. "
       "It says what is replayed, that the builder is never replayed and that nothing is merged or changed, and that a lane stops by itself before passing its budget. " + SAMPLE17,
       stage(bt_win(bt_head(acts='<span class="ghost">Settings</span><span class="btn">Run a backtest</span>') + bn15("info", "No backtest has run in this repo yet. Choose Run a backtest to replay the lanes on its history.") + f'<div class="fbx"><h6>The last 180 days</h6><p>{PRS17} merged pull requests are 30 days old or more. {ESC17} of them were reverted or fixed.</p></div>', style="height:760px", dlg=DLG_EST17)))

# ---------------------------------------------------------------- 3. over budget: Needs you
BIG17 = {"prs": 130, "sec": 45}
BIG_EST = {"cc": BIG17["prs"] * TOK17["cc"], "cx": BIG17["prs"] * TOK17["cx"], "oc": BIG17["sec"] * TOK17["oc"]}
assert BIG_EST == {"cc": 2600, "cx": 1820, "oc": 810}
OB_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{BIG17['prs']} reviews</b>", f"<b>about {kt(BIG_EST['cc'])}</b>", f"<b>{BUD17['cc']}</b><small>over by {kt(BIG_EST['cc'] - 1500)}</small>"),
              (f"<b>Correctness · {CX17}</b>", f"<b>{BIG17['prs']} reviews</b>", f"<b>about {kt(BIG_EST['cx'])}</b>", f"<b>{BUD17['cx']}</b><small>over by {kt(BIG_EST['cx'] - 1000)}</small>"),
              (f"<b>Security · {OC17}</b>", f"<b>{BIG17['sec']} reviews</b>", f"<b>about {kt(BIG_EST['oc'])}</b>", f"<b>{BUD17['oc']}</b><small>over by {kt(BIG_EST['oc'] - 500)}</small>")]
DLG_OB17 = ('<div class="cwdlg" style="width:660px"><h4>This backtest is over your budget ' + sp("needs") + '</h4>'
            f'<p>You chose the last 365 days: {BIG17["prs"]} pull requests. The estimate for each engine is above its run budget, so Crew hasn’t started. Nothing has run.</p>'
            + tmeta(OB_ROWS17, ["Lane", "Replays", "Estimate", "Your budget"], "minmax(0,1.7fr) minmax(0,.8fr) minmax(0,1.1fr) minmax(0,1fr)")
            + '<div style="display:flex;flex-direction:column;gap:8px">'
              '<div class="t14opt on">' + ic("check2") + f'<span><b>Use the last 180 days instead</b><small>{PRS17} pull requests. It fits all three budgets (about {kt(EST17["cc"])}, {kt(EST17["cx"])} and {kt(EST17["oc"])}).</small></span></div>'
              '<div class="t14opt">' + ic("edit") + f'<span><b>Raise the budgets</b><small>To {kt(BIG_EST["cc"])} for Claude Code, {kt(BIG_EST["cx"])} for Codex and {kt(BIG_EST["oc"])} for OpenCode. It changes the setting for every backtest.</small></span></div>'
              '<div class="t14opt">' + ic("minus") + '<span><b>Run one lane</b><small>Choose the lane to replay. The others show Not run in the report.</small></span></div></div>'
            '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Use the last 180 days</span></div></div>')
add_in(G17, "backtest-over-budget", "Run a reviewer backtest: the estimate is over a budget",
       f"When the chosen range needs more than a budget (365 days: {BIG17['prs']} pull requests, so every lane is over), Crew doesn’t start. It asks in amber, because it needs the person, and shows each lane against its budget. "
       "The choices are written out: use the last 180 days (which fits), raise the budgets, or replay one lane. Nothing has run. " + SAMPLE17,
       stage(bt_win(bt_head(acts='<span class="ghost">Settings</span><span class="btn">Run a backtest</span>'), style="height:760px", dlg=DLG_OB17)))

# ---------------------------------------------------------------- 4. running
RUN = {"cc": 23, "cx": 19, "oc": 8}
assert (RUN["cc"] * TOK17["cc"], RUN["cx"] * TOK17["cx"], RUN["oc"] * TOK17["oc"]) == (460, 266, 144)
RUN_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{RUN['cc']} of {PRS17}</b><small>reviews replayed</small>", f"<b>{kt(RUN['cc'] * TOK17['cc'])}</b><small>of {BUD17['cc']}</small>"),
              (f"<b>Correctness · {CX17}</b>", f"<b>{RUN['cx']} of {PRS17}</b><small>reviews replayed</small>", f"<b>{kt(RUN['cx'] * TOK17['cx'])}</b><small>of {BUD17['cx']}</small>"),
              (f"<b>Security · {OC17}</b>", f"<b>{RUN['oc']} of {SEC_PRS17}</b><small>reviews replayed</small>", f"<b>{kt(RUN['oc'] * TOK17['oc'])}</b><small>of {BUD17['oc']}</small>"),
              ("<b>Checks</b>", f"<b>{PRS17} of {PRS17}</b><small>runs replayed</small>", "<b>No tokens</b>")]
RUN_TL = tlx([("16:02", "refresh", "Replay started", f"{PRS17} merged pull requests in {REPO17}, #392 to #455, starting with the oldest. Each review sees the diff and the checks as they were at merge time, never the later revert or fix.", False),
              ("16:09", "ok", "Checks replayed", f"The repo’s tests, types and lint ran on all {PRS17} merge states.", False),
              ("16:31", "refresh", "Reviews running", f"Claude Code is at {RUN['cc']} of {PRS17}, Codex at {RUN['cx']} of {PRS17}, OpenCode at {RUN['oc']} of {SEC_PRS17}. It will finish by itself; nothing needs you.", False)])
add_in(G17, "backtest-running", "Reviewer backtest: running",
       f"While a backtest runs the page says what it is doing in plain words, with counts per lane (reviews replayed, tokens used against the budget). It is blue because work is running. There is no bar and no estimate of when it will finish, "
       "and no result is shown until it has finished: a result on part of the history could mislead. Stop is available throughout. " + SAMPLE17,
       stage(bt_win(bt_head(sub=sp("running", "Running"), acts='<span class="ghost">Stop the backtest</span>')
                    + f'<div class="t14two"><div class="t14col">{lane_tbl(RUN_ROWS17, ["Lane", "Progress", "Used"], "minmax(0,1.7fr) minmax(0,1fr) minmax(0,1fr)")}</div>{RUN_TL.replace("as of 13:30", "as of 16:31")}</div>'
                    + '<div class="fbx"><h6>No result is shown until it has finished</h6><p>The counts above are progress. A result on part of the history can look better or worse than the whole. Crew shows the report when every lane is done, or the part that was replayed, labelled Partial, if you stop it.</p></div>', style="height:620px")))

# ---------------------------------------------------------------- 5. stopped by the person: a partial result
STOP = {"prs": 40, "sec": 14}
assert STOP["prs"] * TOK17["cc"] == 800 and STOP["prs"] * TOK17["cx"] == 560 and STOP["sec"] * TOK17["oc"] == 252
ESC40 = [e for e in ESCAPES17 if e[0] <= 431]          # PRs #392 to #431 are the first 40
assert len(ESC40) == 4
C40_CC, C40_CX = sum(e[5] for e in ESC40), sum(e[6] for e in ESC40)
SEC40 = [e for e in ESC40 if e[7] is not None]
C40_OC = sum(1 for e in SEC40 if e[7])
C40_CK = sum(e[8] for e in ESC40)
assert (C40_CC, C40_CX, len(SEC40), C40_OC, C40_CK) == (3, 3, 2, 1, 1)
PART_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{STOP['prs']} of {PRS17} PRs</b>", rate5(C40_CC, len(ESC40)), f"<b>{kt(STOP['prs'] * TOK17['cc'])}</b>"),
               (f"<b>Correctness · {CX17}</b>", f"<b>{STOP['prs']} of {PRS17} PRs</b>", rate5(C40_CX, len(ESC40)), f"<b>{kt(STOP['prs'] * TOK17['cx'])}</b>"),
               (f"<b>Security · {OC17}</b>", f"<b>{STOP['sec']} of {SEC_PRS17} PRs</b>", rate5(C40_OC, len(SEC40)), f"<b>{kt(STOP['sec'] * TOK17['oc'])}</b>"),
               ("<b>Checks</b>", f"<b>{STOP['prs']} of {PRS17} PRs</b>", rate5(C40_CK, len(ESC40)), "<b>No tokens</b>")]
add_in(G17, "backtest-stopped", "Reviewer backtest: stopped, a partial result",
       f"If the person stops a backtest, the part that was replayed is kept and labelled Partial: {STOP['prs']} of {PRS17} pull requests (#392 to #431), {len(ESC40)} escapes among them, so every cell says “too few for a rate” (a rate needs 5 escapes). "
       "The counts are exact for those pull requests and say so. It is neutral. Continue replays the other 24; Delete keeps nothing. " + SAMPLE17,
       stage(bt_win(bt_head(sub=chip("Partial"), acts='<span class="ghost">Delete the partial result</span><span class="btn">Continue from #432</span>')
                    + bn15("info", f"<b>You stopped this backtest at {STOP['prs']} of {PRS17} pull requests.</b> The counts below are for #392 to #431 and no others. They are exact for those and say little about the rest.")
                    + lane_tbl(PART_ROWS17, ["Lane", "Replayed", f"Escapes it would have caught (of the {len(ESC40)} in these)", "Used"], "minmax(0,1.6fr) minmax(0,.9fr) minmax(0,1.5fr) minmax(0,.9fr)")
                    + '<div class="fbx"><h6>Why there is no rate</h6><p>A recall rate needs 5 escapes, and the 40 pull requests replayed hold 4. Crew shows the counts and leaves the rate out. Continuing replays the other 24 pull requests and the full report replaces this one.</p></div>', style="height:700px")))

# ---------------------------------------------------------------- 6. the report
add_in(G17, "backtest-report", "Reviewer backtest: the report",
       f"The report for {PRS17} merged pull requests (#392 to #455) with known outcomes: {CLEAN17} had no revert or fix and {ESC17} escaped ({REVT17} reverted, {FIXD17} fixed within 30 days). For each lane and for the checks it shows what it replayed on, how many of the {ESC17} escapes it would have caught (recall), "
       "how many findings it raised and how many matched an escape (precision), as “n of N” with a rate where the sample allows: from 5 escapes for recall and 10 findings for precision. "
       f"Together, {ANY17} of the {ESC17} escapes were caught by at least one lane or the checks; #452 was caught by none. The cost line gives each engine’s tokens in its own unit. The page says what the backtest does and doesn’t tell you. " + SAMPLE17,
       stage(bt_win(bt_head(sub=chip("Sat 7 Nov"))
                    + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
                    + t10tile("Pull requests replayed", f"{PRS17}", "merged, #392 to #455, with a known outcome", f"Last 180 days, 30 days old or more · {CLEAN17} had no revert or fix, {ESC17} escaped: {REVT17} reverted, {FIXD17} fixed within 30 days")
                    + t10tile("Escapes caught by at least one lane or the checks", f"{ANY17} of {ESC17}", "#452 was caught by none", "Counts alone: 9 escapes is a small sample")
                    + t10tile("What it used", "Per engine", "each in its own unit, never added up", f"{PRS17} replays per lane · Sat 7 Nov", USED17) + '</div>'
                    + '<h5 class="t10h5">By lane</h5>' + lane_tbl(REPORT_ROWS)
                    + f'<div class="t14two"><div class="fbx"><h6>How to read the columns</h6><p>Escapes it would have caught: of the {ESC17} pull requests that escaped, how many this lane flagged when replayed. A rate shows from 5 escapes. '
                      'Findings that matched an escape: of the findings the lane raised, how many pointed at a change that was later reverted or fixed. A rate shows from 10 findings.</p></div>' + NOTE17 + '</div>', style="height:930px")))

# ---------------------------------------------------------------- 7. by the builder's vendor
VEND_ROWS17 = [(f"<b>{CC17}</b><small>reviewing a change built by Codex</small>", "<b>Another vendor</b>", f"<b>{CC_ON_CX} of {N_CX_BUILT}</b><small>too few for a rate</small>"),
               (f"<b>{CC17}</b><small>reviewing a change built by Claude Code</small>", "<b>The same vendor</b>", f"<b>{CC_ON_CC} of {N_CC_BUILT}</b><small>too few for a rate</small>"),
               (f"<b>{CX17}</b><small>reviewing a change built by Claude Code</small>", "<b>Another vendor</b>", f"<b>{CX_ON_CC} of {N_CC_BUILT}</b><small>too few for a rate</small>"),
               (f"<b>{CX17}</b><small>reviewing a change built by Codex</small>", "<b>The same vendor</b>", f"<b>{CX_ON_CX} of {N_CX_BUILT}</b><small>too few for a rate</small>")]
add_in(G17, "backtest-vendors", "Reviewer backtest: by the builder’s vendor",
       f"The same replays, split by whether the reviewer’s vendor is the builder’s: across the two correctness lanes, another vendor than the builder caught {OTHER_V} of {ESC17} escapes and the same vendor caught {SAME_V} of {ESC17}. "
       "Each cell rests on 3 or 6 escapes, so every one says “too few for a rate”, and the page says plainly that Crew makes no claim that a reviewer on another vendor catches more. It is the number to look at before anyone makes that claim about this repo. " + SAMPLE17,
       stage(bt_win(bt_head(sub=chip("Sat 7 Nov"), acts='<span class="ghost">Back to the report</span>')
                    + '<div class="t10g" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
                    + t10tile("Another vendor than the builder", f"{OTHER_V} of {ESC17}", "escapes caught, across both correctness lanes", f"{CC_ON_CX} of {N_CX_BUILT} by Claude Code on Codex’s changes, {CX_ON_CC} of {N_CC_BUILT} by Codex on Claude Code’s")
                    + t10tile("The same vendor as the builder", f"{SAME_V} of {ESC17}", "escapes caught, across both correctness lanes", f"{CC_ON_CC} of {N_CC_BUILT} by Claude Code on its own changes, {CX_ON_CX} of {N_CX_BUILT} by Codex on its own") + '</div>'
                    + '<h5 class="t10h5">Each reviewer, split by who built the change</h5>' + tmeta(VEND_ROWS17, ["Reviewer", "Reviewer’s vendor against the builder’s", "Escapes it would have caught"], "minmax(0,2fr) minmax(0,1.1fr) minmax(0,1.1fr)")
                    + f'<div class="fbx"><h6>Too few to compare</h6><p>{N_CX_BUILT} of the escapes were built by Codex and {N_CC_BUILT} by Claude Code. A difference of one escape in either group would swap these numbers. Crew makes no claim that a reviewer on another vendor catches more, and the backtest can’t show it on this much history. More history is what could show it.</p></div>', style="height:760px")))

# ---------------------------------------------------------------- 8. the escapes, one row each
ESC_ROWS17 = []
for pr, what, area, b, outc, c1, c2, c3, c4 in ESCAPES17:
    ESC_ROWS17.append((f"<b>#{pr}</b><small>{what}</small>", f"<b>{outc}</b><small>{'Codex' if b == 'cx' else 'Claude Code'} · {area}</small>", cm(c1), cm(c2), cm(c3), cm(c4)))
add_in(G17, "backtest-escapes", "Reviewer backtest: which reviewer would have caught which escape",
       f"The {ESC17} pull requests that escaped, one row each: what it was, how it escaped (reverted or fixed), who built it, and for each lane and the checks whether it would have caught it, missed it, or didn’t run (the security lane runs on changes under auth/ or keys/). "
       f"The columns add up to the report: Claude Code {CAUGHT_CC}, Codex {CAUGHT_CX}, OpenCode {CAUGHT_OC} of {len(SEC_ESC)}, the checks {CAUGHT_CK}. #452 was missed by every lane and the check. Each row opens the review that was replayed. " + SAMPLE17,
       stage(bt_win(bt_head(sub=chip("Sat 7 Nov"), acts='<span class="ghost">Back to the report</span>')
                    + tmeta(ESC_ROWS17, ["Pull request", "How it escaped", "Claude Code", "Codex", "OpenCode · Security", "Checks"], "minmax(0,2.2fr) minmax(0,1.2fr) minmax(0,.8fr) minmax(0,.8fr) minmax(0,.9fr) minmax(0,.8fr)")
                    + f'<div class="fbx"><h6>What the rows say</h6><div class="fkv"><span>At least one</span><b>{ANY17} of {ESC17} escapes</b><span>None</span><b>#452 · Drop the unused export route</b>'
                      f'<span>Two or more</span><b>{MULTI17} of the {ANY17} that were caught, so no escape depended on a single reviewer or check</b></div></div>', style="height:930px")))

# ---------------------------------------------------------------- 9. findings that no revert or fix backed
UNM_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{FIND['cc'][0]}</b>", f"<b>{FIND['cc'][1]}</b>", f"<b>{FIND['cc'][2]}</b>", f"<b>{FIND['cc'][3]}</b>"),
              (f"<b>Correctness · {CX17}</b>", f"<b>{FIND['cx'][0]}</b>", f"<b>{FIND['cx'][1]}</b>", f"<b>{FIND['cx'][2]}</b>", f"<b>{FIND['cx'][3]}</b>"),
              (f"<b>Security · {OC17}</b>", f"<b>{FIND['oc'][0]}</b>", f"<b>{FIND['oc'][1]}</b>", f"<b>{FIND['oc'][2]}</b>", f"<b>{FIND['oc'][3]}</b>")]
UNM_EX = tmeta([("<b>#397</b><small>Add a retry to the calendar feed</small>", "<b>“The retry loop has no upper bound.”</b>", "<b>No revert or fix in 30 days</b><small>The code has a limit three lines below</small>"),
                ("<b>#409</b><small>Rename the digest settings</small>", "<b>“The old key is still read in two places.”</b>", "<b>No revert or fix in 30 days</b><small>Nobody opened an issue</small>"),
                ("<b>#444</b><small>Use next in the auth redirect</small>", "<b>“An absolute URL in next isn’t checked.”</b>", "<b>Escaped for another reason</b><small>#444 was fixed for a different problem</small>")],
               ["Pull request", f"A finding from {CC17}", "What happened next"], "minmax(0,1.5fr) minmax(0,2fr) minmax(0,1.6fr)")
add_in(G17, "backtest-unmatched", "Reviewer backtest: findings that no revert or fix backed",
       f"Precision counts a finding as matched when a later revert or fix points at the same change. The rest are “unmatched”, split into findings on pull requests with no revert or fix and findings on an escaped pull request about something else. "
       f"For Claude Code, {FIND['cc'][1]} of {FIND['cc'][0]} matched, {FIND['cc'][2]} were on pull requests with no revert or fix and {FIND['cc'][3]} were about something else. The page says that unmatched doesn’t mean wrong: nobody may have looked. Three examples show what an unmatched finding is. " + SAMPLE17,
       stage(bt_win(bt_head(sub=chip("Sat 7 Nov"), acts='<span class="ghost">Back to the report</span>')
                    + lane_tbl(UNM_ROWS17, ["Lane", "Findings raised", "Matched an escape", "On a PR with no revert or fix", "On an escaped PR, about something else"], "minmax(0,1.5fr) minmax(0,.7fr) minmax(0,1fr) minmax(0,1.3fr) minmax(0,1.5fr)")
                    + '<h5 class="t10h5">Three unmatched findings from Claude Code</h5>' + UNM_EX
                    + '<div class="fbx"><h6>Unmatched isn’t the same as wrong</h6><p>A finding no revert or fix backed may have been right and never mattered, or right and nobody looked, or wrong. The backtest can’t tell these apart, so it doesn’t call a finding a false alarm. It counts them, and precision is the share that matched.</p></div>', style="height:780px")))

# ---------------------------------------------------------------- 10. a lane stopped: red only for the failed lane
FAILN = 31
assert FAILN * TOK17["cx"] == 434
ESC31 = [e for e in ESCAPES17 if e[0] <= 422]          # #392 to #422 are the first 31
assert len(ESC31) == 2
C31_CX = sum(e[6] for e in ESC31)
assert C31_CX == 1
LF_ROWS17 = [(f"<b>Correctness · {CC17}</b>", f"<b>{PRS17} PRs</b>", rate5(CAUGHT_CC, ESC17), f"<b>{kt(EST17['cc'])}</b>", pill("neutral", "Done")),
             (f"<b>Correctness · {CX17}</b>", f"<b>{FAILN} of {PRS17} PRs</b>", f"<b>{C31_CX} of {len(ESC31)}</b><small>of the escapes in these · too few for a rate</small>", f"<b>{kt(FAILN * TOK17['cx'])}</b>", sp("failed", "Stopped")),
             (f"<b>Security · {OC17}</b>", f"<b>{SEC_PRS17} PRs</b>", rate5(CAUGHT_OC, len(SEC_ESC)), f"<b>{kt(EST17['oc'])}</b>", pill("neutral", "Done")),
             ("<b>Checks</b>", f"<b>{PRS17} PRs</b>", rate5(CAUGHT_CK, ESC17), "<b>No tokens</b>", pill("neutral", "Done"))]
add_in(G17, "backtest-lane-failed", "Reviewer backtest: one lane stopped",
       f"If an engine can’t go on, its lane stops and the others carry on: Codex reached its weekly limit after {FAILN} of {PRS17} pull requests. The page says so in plain words in red (the lane failed), keeps what that lane replayed labelled as partial, and leaves the other lanes’ results as they are. "
       "Nothing is counted as a pass or a miss for the pull requests Codex didn’t replay. The choices are to continue Codex when its limit resets, or to report without it. " + SAMPLE17,
       stage(bt_win(bt_head(sub=sp("failed", "A lane stopped"), acts='<span class="ghost">Report without Codex</span><span class="btn">Continue Codex later</span>')
                    + bn15("alert", f"<b>The Codex lane stopped after {FAILN} of {PRS17} pull requests.</b> Codex reached its weekly limit. The other lanes finished. Nothing was changed, and no miss is counted for the {PRS17 - FAILN} pull requests it didn’t replay.", '<span class="ghost">Open Usage</span>', "red")
                    + lane_tbl(LF_ROWS17, ["Lane", "Replayed", "Escapes it would have caught", "Used", "State"], "minmax(0,1.6fr) minmax(0,.9fr) minmax(0,1.3fr) minmax(0,.9fr) minmax(0,.8fr)")
                    + '<div class="fbx"><h6>What happens to the Codex row</h6><p>It stays in the report as Partial, with just the pull requests it replayed. Continue Codex later replays the rest when its weekly limit has reset, and the row is complete again. The other lanes don’t run a second time.</p></div>', style="height:680px")))

# ---------------------------------------------------------------- 11. empty and too little history
add_in(G17, "backtest-empty", "Reviewer backtest: no history to replay",
       "A repo with no merged pull request that is 30 days old or more has nothing with a known outcome to replay. The page says so in one line, with what makes it available: pull requests that have been merged for 30 days. It doesn’t draw zeros as a result. " + SAMPLE17,
       stage(bt_win(bt_head(repo="orbyn-docs", acts='<span class="ghost">Settings</span>')
                    + '<div class="cwstate" style="margin:48px auto 0"><b>No pull requests with a known outcome yet</b><p>orbyn-docs has 3 merged pull requests, and the oldest merged 9 days ago. A backtest replays pull requests that merged at least 30 days ago, so a revert or a fix has had time to happen.</p>'
                      '<span class="ghost" style="height:28px">Open Settings › Crew › Reviewer backtest</span></div>', style="height:560px")))
LOW17 = {"prs": 14, "esc": 2}
add_in(G17, "backtest-low-history", "Reviewer backtest: too little history for a rate",
       f"A repo with {LOW17['prs']} pull requests of known outcome and {LOW17['esc']} escapes can run a backtest, and the report says what it rests on. Every cell shows its count with “too few for a rate”: a recall rate needs 5 escapes and a precision rate 10 findings (Proposed). "
       "The counts are exact. There is no percentage and no comparison between lanes. " + SAMPLE17,
       stage(bt_win(bt_head(repo="orbyn-planner", sub=chip("Sat 7 Nov"))
                    + bn15("info", f"<b>This repo has {LOW17['prs']} pull requests with a known outcome and {LOW17['esc']} escapes.</b> A recall rate shows from 5 escapes and a precision rate from 10 findings, so the table shows the counts it rests on.")
                    + lane_tbl([(f"<b>Correctness · {CC17}</b>", f"<b>{LOW17['prs']} PRs</b>", rate5(1, LOW17['esc']), "<b>5</b>", rate10(1, 5)),
                                (f"<b>Correctness · {CX17}</b>", f"<b>{LOW17['prs']} PRs</b>", rate5(2, LOW17['esc']), "<b>4</b>", rate10(2, 4)),
                                ("<b>Checks</b>", f"<b>{LOW17['prs']} PRs</b>", rate5(0, LOW17['esc']), "<b>Failed on 1 PR</b>", rate10(0, 1, "of failed PRs"))])
                    + '<div class="fbx"><h6>The two escapes</h6><div class="fkv"><span>#118</span><b>Update the calendar feed token · reverted · caught by Codex, missed by Claude Code and the checks</b>'
                      '<span>#127</span><b>Retry the feed sync on a timeout · fixed · caught by Claude Code and Codex</b></div></div>', style="height:640px")))

# ---------------------------------------------------------------- 12. the lane picker shows what the backtest found
PICK17 = ('<div class="cwdlg" style="width:620px"><h4>Add a reviewer: choose an engine</h4>'
          '<p>Each engine shows what the last backtest found on this repo, with its sample. It is information: it doesn’t change which engine Auto picks.</p>'
          '<div style="display:flex;flex-direction:column;gap:8px">'
          f'<div class="t14opt on">{ic("check2")}<span><b>Auto · a different engine from the author</b><small>Picks the engine by the route rules, and says why on the route card</small></span></div>'
          f'<div class="t14opt"><span style="width:14px;flex:none"></span><span><b>{CC17}</b><small>Backtest, Sat 7 Nov: caught {CAUGHT_CC} of {ESC17} past escapes · {FIND["cc"][1]} of {FIND["cc"][0]} findings matched · {PRS17} pull requests</small></span></div>'
          f'<div class="t14opt"><span style="width:14px;flex:none"></span><span><b>{CX17}</b><small>Backtest, Sat 7 Nov: caught {CAUGHT_CX} of {ESC17} past escapes · {FIND["cx"][1]} of {FIND["cx"][0]} findings matched · {PRS17} pull requests</small></span></div>'
          f'<div class="t14opt"><span style="width:14px;flex:none"></span><span><b>{OC17}</b><small>Backtest, Sat 7 Nov: security lane · caught {CAUGHT_OC} of {len(SEC_ESC)} past escapes · {SEC_PRS17} pull requests</small></span></div>'
          '<div class="t14opt"><span style="width:14px;flex:none"></span><span><b>Cursor · Auto</b><small>Not measured: it wasn’t in the last backtest</small></span></div></div>'
          '<p style="font-size:12px">Counts, not a ranking: with 9 escapes, one escape more or less changes the order. Crew makes no claim that one engine reviews better.</p>'
          '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Add reviewer</span></div></div>')
add_in(G17, "backtest-lane-picker", "Add a reviewer: what the backtest found for each engine",
       "In the Add a reviewer dialog each engine carries one line from the last backtest on this repo (counts and the number of pull requests behind them), or says Not measured if it wasn’t in it. It is information and says so: it doesn’t change what Auto picks, and it is not a ranking. "
       "This is a proposal for Products Research. " + SAMPLE17,
       stage(window(page("Lanes", '<div style="padding:10px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + c15card("Round 1", ["Correctness · Codex · Added by the brief", "Security · Codex · lead tier · Done"], "") + '</div>' + modal(PICK17), inbox=4), crew_n="4", style="height:760px")))

# ---------------------------------------------------------------- 13. narrow: panel (320 px) and window (640 px)
NAR_B = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
         '<div class="t10hd"><b style="font-size:13px">Reviewer backtest</b><span class="rtag lo">Sample data</span></div>'
         + c15card(f"{PRS17} pull requests replayed", [f"#392 to #455 · last 180 days · {CLEAN17} had no revert or fix", f"{ESC17} escaped: {REVT17} reverted, {FIXD17} fixed within 30 days"], chip("Sat 7 Nov"))
         + c15card(f"Correctness · {CC17}", [f"Would have caught {CAUGHT_CC} of {ESC17} · recall {pct(CAUGHT_CC, ESC17)}", f"{FIND['cc'][1]} of {FIND['cc'][0]} findings matched an escape"], "")
         + c15card(f"Correctness · {CX17}", [f"Would have caught {CAUGHT_CX} of {ESC17} · recall {pct(CAUGHT_CX, ESC17)}", f"{FIND['cx'][1]} of {FIND['cx'][0]} findings matched an escape"], "")
         + c15card(f"Security · {OC17}", [f"Would have caught {CAUGHT_OC} of {len(SEC_ESC)} · too few for a rate", f"{FIND['oc'][1]} of {FIND['oc'][0]} findings matched · too few for a rate"], "")
         + '<span style="color:var(--t3);font-size:11.5px">It replays reviews and checks, never builders. The table, the escapes and the notes are behind Open in Crew.</span></div>')
add_in(G17, "backtest-narrow-panel", "Reviewer backtest in a 320 px panel",
       "In the side panel the report is a card for what was replayed and one card per lane with its counts and rates (or “too few for a rate”). The honest note is one line. The table, the escapes and the unmatched findings are behind Open in Crew. Nothing scrolls sideways. " + SAMPLE17,
       stage(thread_win(panel_crew(NAR_B, width=320, active="Review"))))
add_in(G17, "backtest-narrow-window", "Reviewer backtest in a narrow window (640 px)",
       "Below 640 px the sidebar is behind the toggle and the report is one column: what was replayed, then one card per lane, with one line that says it replays reviews and checks, never the builder. " + SAMPLE17,
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Dashboard</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0"><div class="t10hd"><b>Reviewer backtest</b><span class="rtag lo">Sample data</span></div>'
                    + c15card(f"{PRS17} pull requests replayed", [f"#392 to #455 · last 180 days · {ESC17} escaped", "It replays reviews and checks, never the builder."], chip("Sat 7 Nov"))
                    + c15card(f"Correctness · {CC17}", [f"Would have caught {CAUGHT_CC} of {ESC17} · recall {pct(CAUGHT_CC, ESC17)}", f"{FIND['cc'][1]} of {FIND['cc'][0]} findings matched an escape · precision {pct(FIND['cc'][1], FIND['cc'][0])}"], "")
                    + c15card(f"Correctness · {CX17}", [f"Would have caught {CAUGHT_CX} of {ESC17} · recall {pct(CAUGHT_CX, ESC17)}", f"{FIND['cx'][1]} of {FIND['cx'][0]} findings matched an escape · precision {pct(FIND['cx'][1], FIND['cx'][0])}"], "")
                    + c15card(f"Security · {OC17}", [f"Would have caught {CAUGHT_OC} of {len(SEC_ESC)} · too few for a rate", f"{FIND['oc'][1]} of {FIND['oc'][0]} findings matched · too few for a rate"], "")
                    + c15card("Checks", [f"Would have caught {CAUGHT_CK} of {ESC17} · recall {pct(CAUGHT_CK, ESC17)}", f"Failed on {CHK_FAIL17} pull requests, {CAUGHT_CK} of which escaped"], "")
                    + '</div></div>', collapsed=True, crew_n="4", style="width:640px;height:700px")))

# ---------------------------------------------------------------- existing frames: minimal corrections
patch("settings-crew", lambda s: s.replace('<div class="setrow"><div><b>Daily digest</b>',
                                          '<div class="setrow"><div><b>Reviewer backtest</b><small>Replay your review lanes and checks on merged pull requests whose outcome is known, to see what each would have caught. Needs a run budget for each engine. Open Reviewer backtest.</small></div><span class="sv">Budget not set</span></div>'
                                          '<div class="setrow"><div><b>Daily digest</b>', 1).replace('height:1420px', 'height:1510px', 1) if 'Daily digest</b>' in s else s,
      lambda d: d + " A Reviewer backtest row opens Settings › Crew › Reviewer backtest (Budget not set by default).")
