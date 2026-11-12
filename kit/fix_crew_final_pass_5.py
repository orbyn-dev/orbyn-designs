"""Crew final visual pass, round 5 (2026-11-12): the four decisions from round 4, then the last 65 Crew frames that only had a header-strip look
(watch-asks .. capacity-coverage-error in document order), all opened full size in Light, Dark and Dim.

Executed by crew.py (exec in its namespace, after fix_crew_final_pass_4.py) so it reuses SECTIONS and CSS. crew.py rewrites the page, so this is
idempotent: every edit asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

Part 1 (decisions from round 4)
- approval-one-vendor: the frame says no second vendor is signed in, but its header named Codex's limit and its log held Codex and OpenCode workers and a
  "Keys disagree" row (which needs two vendors). Every worker is now on Claude Code, the header carries no Codex limit, and the 14:37 request is denied
  for the same reason as the 14:19 one.
- watch-broke, watch-bisecting, review-batch: main was last green at 09:00 and the list is "every merge since". It left out three Low risk merges that
  review-batch lists (12:30, 13:48, 14:12) and the 15:02 merge of "Rotate the signing key". It now has all 10 candidates; the bisect (10 candidates, at most 4 steps)
  is at step 3: it tested the 12:30 change (fails) and d03b8a1 (passes), so the cause is between d03b8a1 and 2b8d6e1, and 9be4410 is being tested.
  Each description says at what moment its list is shown.
- watch-reverted: the revert was "merged 15:33" while review-reverted, the digest and the escape frames say 15:34; it says 15:34.
- risk-demoted: the rate-limit task showed the redirect task's path and diff; it now has auth/login.ts (as the review queue says) and its own size and coverage.
- report-proof (and every Output block): the green check marks measured 3.98:1 in Light as a thin stroke; Light uses a darker green.
"""
import re

_FP5_CSS = '\n.app:not([data-th="dark"]):not([data-th="dim"]) .xdif .ad{color:#065f46}\n'
CSS += _FP5_CSS


def _fp5_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass_5: no section " + id_)


def _fp5_sub(id_, old, new, where="s", count=1):
    i = _fp5_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:90])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


# ---------------------------------------------------------------- approval-one-vendor: one vendor, Claude Code only
_fp5_sub("approval-one-vendor", "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m", "Claude Code 412k of 1M tokens · 2h 14m")
_fp5_sub("approval-one-vendor", "<small>Codex · GPT-5.5 · medium risk</small></div><span><span class=\"apchip ok\">Passed</span></span><span style=\"min-width:0\"><small style=color:var(--t2)>Yes: pinned",
         "<small>Claude Code · Sonnet 5.5 · medium risk</small></div><span><span class=\"apchip ok\">Passed</span></span><span style=\"min-width:0\"><small style=color:var(--t2)>Yes: pinned")
_fp5_sub("approval-one-vendor", "<small>OpenCode · DeepSeek V4</small>", "<small>Claude Code · Haiku 5.5</small>")
_fp5_sub("approval-one-vendor",
         "<small>Codex · GPT-5.5 · medium risk</small></div><span><span class=\"apchip ok\">Passed</span></span><span style=\"min-width:0\"><small style=color:var(--t2)>Yes: it matches the brief</small></span>"
         "<span><span class=\"apchip no\">OpenCode · no</span></span><span><span class=\"apchip no\">Keys disagree · denied</span></span>",
         "<small>Claude Code · Sonnet 5.5 · medium risk</small></div><span><span class=\"apchip ok\">Passed</span></span><span style=\"min-width:0\"><small style=color:var(--t2)>Yes: it matches the brief</small></span>"
         "<span><small style=color:var(--t3)>No second vendor signed in</small></span><span><span class=\"apchip no\">Denied · no second key</span></span>")
_fp5_sub("approval-one-vendor", "<b>Codex · GPT-5.5 · crew/redirect-tests</b>", "<b>Claude Code · Sonnet 5.5 · crew/redirect-tests</b>")
_fp5_sub("approval-one-vendor", "With one vendor signed in there is no second key,", "With one vendor signed in (every worker here runs on Claude Code) there is no second key,", where="d")

# ---------------------------------------------------------------- watch-broke / watch-bisecting / review-batch: the same ten merges since 09:00
_ROW_STYLE = 'grid-template-columns:70px minmax(0,1fr) 170px auto'
_NUM = 'font-family:var(--mono);font-size:11.5px;color:var(--t3)'


def _fp5_row(cls, h, title, when, status_html):
    return ('<div class="apmq %s" style="%s"><span class="num" style="%s">%s</span><div style="min-width:0"><b>%s</b><small>Merged %s</small></div><span>%s</span><span></span></div>'
            % (cls, _ROW_STYLE, _NUM, h, title, when, status_html))


_ST_NT = '<span class="st neutral"><i class="sd"></i>Not tested</span>'
_ST_NN = '<span class="st neutral"><i class="sd"></i>Not needed</span>'
_ST_OK = '<span class="st ok"><i class="sd"></i>Passes here</span>'
_ST_RUN = '<span class="st info"><i class="spin" aria-label="Working"></i>Testing now</span>'
_ST_ERR = '<span class="st err"><i class="sd"></i>Fails here</span>'

_NEW = [("2b8d6e1", "Add a test for returnTo removal", "12:30"), ("0e4f9a3", "Fix a typo in the redirect error", "13:48"), ("8a1c5d7", "Update the login docs", "14:12")]
_KEY = ("4d9e0b2", "Rotate the signing key", "15:02")


def _fp5_candidates(id_, status_for):
    """Rebuild the candidate rows of watch-broke / watch-bisecting: the existing six plus the three Low risk merges and the 15:02 merge, oldest first."""
    i = _fp5_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    # the six existing rows are each: <div class="apmq ..."> ... <span></span></div>
    start = s.index('<div class="lh"><b>Merges since the last green main</b>')
    end = s.index("Merged 14:50", start)
    end = s.index("<span></span></div>", end) + len("<span></span></div>")
    block = s[start:end]
    rows = re.findall(r'<div class="apmq [^"]*" style="[^"]*">.*?<span></span></div>', block, re.S)
    assert len(rows) == 6, (id_, len(rows))
    by_hash = {re.search(r'color:var\(--t3\)">([0-9a-f]{7})</span>', r).group(1): r for r in rows}
    order = ["a7e19d2", "5c2f7e0", "d03b8a1", "9be4410"]
    out = []
    for h in order:
        out.append(by_hash[h])
    for h, ti, w in _NEW:
        out.append(_fp5_row("", h, ti, w, _ST_NT))
    out.append(by_hash["c7f20b9"])
    out.append(by_hash["f1a0c63"])
    out.append(_fp5_row("", _KEY[0], _KEY[1], _KEY[2], _ST_NT))
    head = '<div class="lh"><b>Merges since the last green main</b><span>10 candidates · oldest at the top</span></div>'
    new_block = head + "".join(out)
    s = s[:start] + new_block + s[end:]
    SECTIONS[i] = (g, i_, t, d, s)
    return by_hash


_fp5_candidates("watch-broke", None)

# watch-bisecting: rebuild all ten rows with the states of a bisect that has tested the 12:30 change (fails) and d03b8a1 (passes) and is testing 9be4410
_fp5_candidates("watch-bisecting", None)
i = _fp5_idx("watch-bisecting")
g, i_, t, d, s = SECTIONS[i]
_states = {"a7e19d2": ("", _ST_NN), "5c2f7e0": ("", _ST_NN), "d03b8a1": ("", _ST_OK), "9be4410": ("run", _ST_RUN), "2b8d6e1": ("out", _ST_ERR),
           "0e4f9a3": ("", _ST_NN), "8a1c5d7": ("", _ST_NN), "c7f20b9": ("", _ST_NN), "f1a0c63": ("", _ST_NN), "4d9e0b2": ("", _ST_NN)}
for _h, (_cls, _st) in _states.items():
    _rx = re.compile(r'<div class="apmq [^"]*"( style="[^"]*"><span class="num" style="[^"]*">%s</span><div style="min-width:0"><b>[^<]*</b><small>Merged [0-9:]+</small></div><span>)<span class="st .*?</span></span>(<span></span></div>)' % _h, re.S)
    assert _rx.search(s), ("watch-bisecting row", _h)
    s = _rx.sub(lambda m: '<div class="apmq %s"' % _cls + m.group(1) + _st + "</span>" + m.group(2), s, count=1)
SECTIONS[i] = (g, i_, t, d, s)
_fp5_sub("watch-bisecting", "Bisecting: tested 2 of at most 3 steps. The cause is between 5c2f7e0 and 9be4410.", "Bisecting: tested 2 of at most 4 steps. The cause is between d03b8a1 and 2b8d6e1.")

_fp5_sub("watch-broke", "The list is every merge since main was last green.",
         "The list is every merge since main was last green. It is shown at 15:11, when main failed: main was last green at 09:00, so the list holds all 10 merges since then, "
         "including the Low risk changes that the Batch review lists (review-batch).", where="d")
_fp5_sub("review-batch", "A batch never includes a Medium or High change.",
         "A batch never includes a Medium or High change. It is shown at 16:02, after main was healthy again: these 4 are the Low risk changes still waiting for review, "
         "and the merges that main’s failure at 15:11 involved are listed in “Main broke” (watch-broke).", where="d")

# ---------------------------------------------------------------- watch-reverted: the revert merged at 15:34, as review-reverted, the digest and the escape frames say
_fp5_sub("watch-reverted", "5 of 5 checks on the combined state · merged 15:33", "5 of 5 checks on the combined state · merged 15:34")

# ---------------------------------------------------------------- risk-demoted: the rate-limit task's own path, size and coverage
_fp5_sub("risk-demoted", "<span>auth/redirect.ts (an auth path)</span>", "<span>auth/login.ts (an auth path)</span>")
_fp5_sub("risk-demoted", "<span>2 files · +18 −4</span>", "<span>2 files · +31 −3</span>")
_fp5_sub("risk-demoted", "<span>18 of 22 touched lines (82%)</span>", "<span>28 of 34 touched lines (82%)</span>")
# the revert rate matches the Trust frame: auth/ has 15 merges in 60 days
_fp5_sub("risk-demoted", "auth/ · 2 of 14 · last 60 days", "auth/ · 2 of 15 · last 60 days")

# the tip of main at 15:11 is now the 15:02 merge (4d9e0b2): the strip and the background run that fixes CI name it
_fp5_sub("watch-broke", "CI failed on f1a0c63:", "CI failed on 4d9e0b2:", count=2)
_fp5_sub("background-runs", "Fix failing CI · f1a0c63", "Fix failing CI · 4d9e0b2")
# ten rows need a taller window
for _id in ("watch-broke", "watch-bisecting"):
    _fp5_sub(_id, '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:860px">')

# ================================================================ Part 2: the last 65 frames that only had a header-strip look
# (and the consistency fixes found on the way). CSS first: tick labels and the sidebar's ⌘K hint measured 3.76 to 4.45:1 in Light from pixels.
_FP5_CSS2 = '\n.t10bars>div em{color:var(--t2)}\n.search kbd{color:var(--t2)}\n'
CSS += _FP5_CSS2


def _fp5_resub(id_, pattern, repl, count=1, where="s", flags=re.S):
    i = _fp5_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert re.search(pattern, txt, flags), (id_, where, pattern[:90])
    txt = re.sub(pattern, repl, txt, count=count, flags=flags)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


_MORE = '<div style="padding:10px 6px;color:var(--t3);font-size:12px">%s</div>'


def _fp5_more_tail(id_, text):
    """'N more below' after the last row of a list whose chips count more rows than are drawn (same pattern as round 4)."""
    i = _fp5_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    tail = "</div></div></div></div></main>"
    assert tail in s, (id_, "tail")
    k = s.rindex(tail)
    s = s[:k] + "</div></div>" + (_MORE % text) + "</div></div></main>" + s[k + len(tail):]
    SECTIONS[i] = (g, i_, t, d, s)


def _fp5_more_log(id_, text):
    i = _fp5_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    pat = '</span></div></div></div><div class="flk"'
    assert s.count(pat) == 1, (id_, "log tail", s.count(pat))
    s = s.replace(pat, '</span></div>' + (_MORE % text) + '</div></div><div class="flk"', 1)
    SECTIONS[i] = (g, i_, t, d, s)


# --- list chips that count more rows than the frame draws
_fp5_more_tail("background-budget-stopped", "6 more below")
_fp5_more_tail("review-demoted", "4 more below")
_fp5_more_tail("review-promoted", "5 more below")
_fp5_more_log("guard-held", "2 more below")
_fp5_more_log("guard-approved-person", "3 more below")

# --- watch-asks: the Needs you item it shows is one of the 4 in the Inbox (as watch-flaky and needsyou-inbox)
_fp5_sub("watch-asks", "Inbox · 3", "Inbox · 4")

# --- the day's merges: 10 (watch-broke), so the digest says 10: 1 High · 3 Medium · 6 Low
for _id in ("digest-daily", "capacity-digest"):
    _fp5_sub(_id, 'line-height:1.1">9</span><b style="font-weight:500;color:var(--t1)">Merged</b>', 'line-height:1.1">10</span><b style="font-weight:500;color:var(--t1)">Merged</b>')
    _fp5_sub(_id, "1 High · 5 Medium · 3 Low · 3 h 40 min of agent time", "1 High · 3 Medium · 6 Low · 3 h 40 min of agent time")
# capacity-digest: 6 Low changes, 1 in 4 rounded up = 2 sampled, 4 not sampled; the queue holds High 1 + Medium 2 + 2 sampled = 5
_fp5_sub("capacity-digest", 'line-height:1.1">4</span><b style="font-weight:500;color:var(--t1)">Waiting for your review</b>', 'line-height:1.1">5</span><b style="font-weight:500;color:var(--t1)">Waiting for your review</b>')
_fp5_sub("capacity-digest", 'line-height:1.1">2</span><b style="font-weight:500;color:var(--t1)">Not sampled</b><small style="color:var(--t3);font-size:12px">Low-risk changes you didn’t have to review · all checks passed</small>',
         'line-height:1.1">4</span><b style="font-weight:500;color:var(--t1)">Not sampled</b><small style="color:var(--t3);font-size:12px">Low-risk changes you didn’t have to review · all checks passed · 2 shown</small>')
_fp5_sub("capacity-digest", "Review · 4", "Review · 5")
_fp5_sub("capacity-digest", "Review queue · 4", "Review queue · 5")
_fp5_sub("capacity-digest", "Sampling is on: 1 of 3 low-risk changes was sampled for you. The 2 not sampled are listed here,", "Sampling is on: 2 of 6 low-risk changes were sampled for you. The 4 not sampled are listed here,")
_fp5_sub("capacity-digest", "limit (4 against 8)", "limit (5 against 8)", where="d")

# --- trust-scores: same repo, same 60 days as the dashboard (38 merges: 21 / 12 / 5 by engine, 14 / 15 / 9 by area, 2 reverts)
for _old, _new in [
    ("<b>2 of 31</b><small>reverted · 6%</small>", "<b>1 of 21</b><small>reverted · 5%</small>"),
    ("<b>4 of 31</b><small>reworked · 13%</small>", "<b>3 of 21</b><small>reworked · 14%</small>"),
    ("<div>31 merges</div>", "<div>21 merges</div>"),
    ("<b>1 of 18</b><small>reverted · 6%</small>", "<b>1 of 12</b><small>reverted · 8%</small>"),
    ("<b>3 of 18</b><small>reworked · 17%</small>", "<b>2 of 12</b><small>reworked · 17%</small>"),
    ("<div>18 merges</div>", "<div>12 merges</div>"),
    ("<b>0 of 4</b><small>too few for a rate</small>", "<b>0 of 5</b><small>too few for a rate</small>"),
    ("<b>1 of 4</b><small>too few for a rate</small>", "<b>1 of 5</b><small>too few for a rate</small>"),
    ("<div>4 merges</div>", "<div>5 merges</div>"),
    ("<b>0 of 31</b><small>reverted · 0%</small>", "<b>0 of 14</b><small>reverted · 0%</small>"),
    ("<b>1 of 31</b><small>reworked · 3%</small>", "<b>2 of 14</b><small>reworked · 14%</small>"),
    ("<b>2 of 14</b><small>reverted · 14%</small>", "<b>2 of 15</b><small>reverted · 13%</small>"),
    ("<b>3 of 14</b><small>reworked · 21%</small>", "<b>3 of 15</b><small>reworked · 20%</small>"),
    ("<div>14 merges</div>", "<div>15 merges</div>"),
    ("<div>31 merges</div>", "<div>14 merges</div>"),
    ("<b>keys/</b>", "<b>web/</b>"),
    ("<b>3 of 11</b><small>reverted · 27%</small>", "<b>0 of 9</b><small>too few for a rate</small>"),
    ("<b>2 of 11</b><small>reworked · 18%</small>", "<b>1 of 9</b><small>too few for a rate</small>"),
    ("<div>11 merges</div>", "<div>9 merges</div>"),
]:
    _fp5_sub("trust-scores", _old, _new)

# --- guard-denied-no-second: no second vendor is signed in, so every request is Claude Code's and nothing was decided by a second key
_fp5_sub("guard-denied-no-second", "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m", "Claude Code 412k of 1M tokens · 2h 14m")
_fp5_sub("guard-denied-no-second", "<small>Codex · GPT-5.5 · production-linked</small>", "<small>Claude Code · Sonnet 5.5 · production-linked</small>", count=2)
_fp5_sub("guard-denied-no-second", "<small>OpenCode · DeepSeek V4 · production-linked</small>", "<small>Claude Code · Haiku 5.5 · production-linked</small>")
_fp5_resub("guard-denied-no-second", r'<span>(?:<small[^>]*>|<span class="apchip[^"]*">)OpenCode · reviewing</(?:small|span)></span>', '<span><small style=color:var(--t3)>No second vendor is signed in</small></span>')
_fp5_resub("guard-denied-no-second", r'<span>(?:<small[^>]*>|<span class="apchip[^"]*">)Codex · no</(?:small|span)></span>', '<span><small style=color:var(--t3)>No second vendor is signed in</small></span>')
_fp5_resub("guard-denied-no-second", r'<span>(?:<small[^>]*>|<span class="apchip[^"]*">)Codex · yes</(?:small|span)></span>', '<span><small style=color:var(--t3)>No second vendor is signed in</small></span>')
for _res in ("Held for a second key", "Denied by the second key", "Approved by two keys"):
    _fp5_resub("guard-denied-no-second", r'<span class="apchip [a-z]+">' + _res + '</span>', '<span class="apchip no">Denied · no second key</span>')

# --- guard-needsyou: the first item says no second vendor is signed in; the other items name Claude Code only
_fp5_sub("guard-needsyou", "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m", "Claude Code 412k of 1M tokens · 2h 14m")
_fp5_sub("guard-needsyou", "Codex · OpenCode · conflicting board writes", "Claude Code · Sonnet 5.5 · Haiku 5.5 · conflicting board writes")
_fp5_sub("guard-needsyou", "3 questions from OpenCode, batched", "3 questions from Claude Code, batched")
_fp5_sub("guard-needsyou", "OpenCode · DeepSeek V4 · questions", "Claude Code · Haiku 5.5 · questions")

# --- guard-in-flow: the task whose Build (Codex) holds the guarded command is not "Use next in the auth redirect" (built by Claude Code, merged 14:32)
_fp5_sub("guard-in-flow", "Task: Use next in the auth redirect · 5 runs", "Task: Clean up the test orders · 5 runs", count=2)
_fp5_sub("guard-in-flow", "Use next in the auth redirect", "Clean up the test orders")

# --- the 12:10 merge is 9be4410 everywhere
for _id in ("escape-create-check", "escape-detail"):
    _i = _fp5_idx(_id)
    assert "8d41b7c" in SECTIONS[_i][4]
    SECTIONS[_i] = (SECTIONS[_i][0], SECTIONS[_i][1], SECTIONS[_i][2], SECTIONS[_i][3], SECTIONS[_i][4].replace("8d41b7c", "9be4410"))

# --- the 16:10 merge that restores the rate limit is a different change from the 14:50 "Add a rate limit to the login route"
for _id in ("review-demoted", "escape-create-check-tooling", "escape-report", "escape-detail-tooling"):
    _i = _fp5_idx(_id)
    assert "Add a rate limit to the login route" in SECTIONS[_i][4], _id
    SECTIONS[_i] = (SECTIONS[_i][0], SECTIONS[_i][1], SECTIONS[_i][2], SECTIONS[_i][3],
                    SECTIONS[_i][4].replace("Add a rate limit to the login route", "Restore the rate limit on the legacy login route"))

# --- escape-low-sample: orbyn-planner has Claude Code 3 merges and Codex 2 (dash-low-sample, trust-low-sample)
_fp5_sub("escape-low-sample", "<i>Claude Code</i><b>1 of 4</b></span><span><i>Codex</i><b>0 of 1</b>", "<i>Claude Code</i><b>1 of 3</b></span><span><i>Codex</i><b>0 of 2</b>")

# --- capacity-resumed: the paused tasks were paused at 16:52 (board, card) so the resume is later
_fp5_sub("capacity-resumed", "2 paused tasks began at 16:48.", "2 paused tasks began at 17:24.")

# --- capacity-coverage-low: orbyn-planner has 5 merges in 60 days (3 recorded + 2 earlier)
_fp5_sub("capacity-coverage-low", "14 earlier merges are Not measured", "2 earlier merges are Not measured")

# --- capacity-coverage: docs/ has Low changes waiting in the Review queue; 14 merges are not in the map (12 earlier, 2 with no note)
_fp5_sub("capacity-coverage", "<span><i>Reviewed</i>120</span><span><i>In your queue</i>0</span><span><i>Not in a queue</i>940</span>", "<span><i>Reviewed</i>120</span><span><i>In your queue</i>40</span><span><i>Not in a queue</i>900</span>")
_fp5_sub("capacity-coverage", "<div><b>1,060</b></div><div><b>120</b></div><div><b>0</b></div><div><b>940</b></div>", "<div><b>1,060</b></div><div><b>120</b></div><div><b>40</b></div><div><b>900</b></div>")
_fp5_sub("capacity-coverage", "<div><b>390</b></div><div><b>1,890</b></div>", "<div><b>430</b></div><div><b>1,850</b></div>")
_fp5_sub("capacity-coverage", "14 earlier merges are Not measured", "14 merges are not in it (12 earlier, 2 with no note) and are Not measured")
