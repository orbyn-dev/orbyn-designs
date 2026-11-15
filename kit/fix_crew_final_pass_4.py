"""Crew final visual pass, round 4 (2026-11-12): 60 frames opened full size in Light, Dark and Dim (crew-budget-start .. watch-reverted in document order).

Executed by crew.py (exec in its namespace, after fix_crew_final_pass_3.py) so it reuses SECTIONS and the card helpers. crew.py rewrites the page,
so this is idempotent: every edit asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

- crew-board-expanded: the Passed column said 3 and held two cards, the Stopped · Cancelled column said 2 and held one. Each now holds the cards it counts.
- lanes-empty: the crew has two Claude Code workers, so the header no longer names Codex's weekly limit.
- report-proof: the claims list said 4 claims and left out the unverified claim that report-main, -stale and -rerun show for the same task; it now has 5 claims.
- report-add-check, report-preview-evidence: "orbyn-designs" named the private design repo; it says "this repo" / "design frame".
- risk-reasons, risk-popover, risk-raised, risk-demoted, tag-same-engine-security: "84% of touched lines" is a rate without a sample; it now reads
  "18 of 22 touched lines (82%)" (the diff is +18 -4 = 22 lines). risk-reasons, risk-high-full, risk-high-on: "61% of touched lines" is now
  "305 of 500 touched lines (61%)" (+412 -88 = 500).
- risk-high-full: the Checks node said 3 of 3 while the board card and risk-high-on say 5 of 5 for the same task; it says 5 of 5. The Why High card was cut by the window bottom;
  the window is 40 px taller.
- risk-raised: the Security review ran on the author's engine because no other vendor is signed in, but the header named Codex's weekly limit; it says "Codex not signed in".
- review-overdue, review-reverted, review-overdue-high: the chips count 7 to review with two rows listed; each frame now says "5 more below". review-overdue says
  "5 h ago" (the sample now is 16:02, as in review-queue); review-overdue-high says "18 h left" (rounded down like the other frames).
- review-batch: review-queue says 4 low-risk changes (11:05 to 14:12, 50k tokens) and its button opens this view; this view said 12 and showed 6. It now says 4 and shows those 4 rows.
- watch-broke, watch-bisecting: the first candidate (a7e19d2, merged 09:12) was "Fix a typo in the redirect error"; review-batch lists the 09:12 change as "Fix a broken link in the README". In watch-bisecting
  that candidate was never tested (a bisect that has tested 9be4410 and 5c2f7e0 is at 2 of at most 3 steps), so it reads "Not needed" instead of "Passes here".
"""
import re


def _fp4_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass_4: no section " + id_)


def _fp4_sub(id_, old, new, where="s", count=1):
    i = _fp4_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:90])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


# crew-board-expanded: cards that match the counts
_c_pass2 = card("docs", "Update the redirect section of the README", "Claude Code", "Haiku 5.5 · Low", (2, 2, 0), "44m ago", lease="read only")
_c_stop2 = card("test", "Add a flaky-test guard", "Codex", "GPT-5.5 · Low", (0, 2, 0), "52m ago", lease="auth/*.test.ts")
_old_cols = exp_cols
_new_cols = (col("Queued", "queued", [c_q]) + col("Routed", "routed", [c_r]) + col("Running", "running", [c_run1, c_run2]) + col("Verifying", "verifying", [c_ver])
             + col("Needs you", "needs", [c_need], amber=True)
             + col("Passed", "passed", [c_pass, card("test", "Run the redirect tests on main", "Codex", "GPT-5.5 · Low", (4, 4, 0), "31m ago", lease="read only"), _c_pass2], 3)
             + col("Stopped · Cancelled", "stopped", [c_stop, _c_stop2], 2))
_fp4_sub("crew-board-expanded", _old_cols, _new_cols)

# lanes-empty: two Claude Code workers, no Codex in the crew
_fp4_sub("lanes-empty", "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m", "Claude Code 412k of 1M tokens · 2h 14m")

# report-proof: the fifth claim
_fp4_sub("report-proof", "<span>4 claims · 3 verified · 1 stale</span>", "<span>5 claims · 3 verified · 1 stale · 1 unverified</span>")
_fp4_sub("report-proof",
         '<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Stale</span></div><span class="cmp"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div>',
         '<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Stale</span></div><span class="cmp"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div>'
         '<div class="clm cunv"><span class="cmi cunv"></span><div class="cmt"><b>The change doesn’t slow down login.</b><span class="cmn ">No check backs this. It is a statement by the worker, not a result.</span></div>'
         '<div class="cms"><span class="rtag lo">Unverified</span></div><span class="cmp"></span></div>')

# private repo name in sample text
_fp4_sub("report-add-check", "Against a design frame in orbyn-designs", "Against a design frame in this repo")
_fp4_sub("report-preview-evidence", "orbyn-designs · login-sign-in (v69)", "design frame · login-sign-in (v69)")

# coverage rates carry their sample
for _id in ("risk-reasons", "risk-popover", "risk-raised", "risk-demoted"):
    _fp4_sub(_id, "84% of touched lines", "18 of 22 touched lines (82%)")
for _id in ("risk-reasons", "risk-high-full", "risk-high-on"):
    _fp4_sub(_id, "61% of touched lines", "305 of 500 touched lines (61%)")
_fp4_sub("tag-same-engine-security", "2 files · +18 −4, 84% covered", "2 files · +18 −4, 18 of 22 lines covered (82%)")

# risk-high-full: checks and window height
_fp4_sub("risk-high-full", '<b>Checks</b><span class="s">3 of 3</span>', '<b>Checks</b><span class="s">5 of 5</span>')
_fp4_sub("risk-high-full", '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:790px">')

# risk-raised: the Security review ran on the author's engine because no other vendor is signed in
_fp4_sub("risk-raised", "Codex 62% of its weekly limit", "Codex not signed in")

# review lists that count 7 and list two rows
_more = '<div style="padding:10px 6px;color:var(--t3);font-size:12px">5 more below</div>'
for _id in ("review-overdue", "review-reverted", "review-overdue-high"):
    i = _fp4_idx(_id)
    g, i_, t, d, s = SECTIONS[i]
    _tail = "</div></div></div></div></main>"
    assert _tail in s, (_id, "tail")
    _k = s.rindex(_tail)
    s = s[:_k] + "</div></div>" + _more + "</div></div></main>" + s[_k + len(_tail):]
    SECTIONS[i] = (g, i_, t, d, s)
_fp4_sub("review-overdue", "It was due Sat 7 Nov, 10:40, 4 h ago.", "It was due Sat 7 Nov, 10:40, 5 h ago.")
_fp4_sub("review-overdue-high", "Review by Sun 8 Nov, 14:32 · 19 h left", "Review by Sun 8 Nov, 14:32 · 18 h left")

# review-batch: the batch review queue links to (4 changes, 11:05 to 14:12, 50k tokens)
_fp4_sub("review-batch", "Batch review · 12 low-risk changes", "Batch review · 4 low-risk changes")
_fp4_sub("review-batch", "<b>12 Low risk changes merged since Fri 6 Nov.</b> Every one passed all its checks. 6 are shown.",
         "<b>4 Low risk changes merged between 11:05 and 14:12.</b> Every one passed all its checks.")
_fp4_sub("review-batch", "Looks good for 12", "Looks good for 4")
_fp4_sub("review-batch", "12 changes · 160k tokens together · all checks passed", "4 changes · 50k tokens together · all checks passed")
for _name in ("Rename a test helper", "Fix a broken link in the README"):
    i = _fp4_idx("review-batch")
    g, i_, t, d, s = SECTIONS[i]
    _rx = re.compile(r'<div class="clm" style="grid-template-columns:20px minmax\(0,1fr\) auto"><span class="apck"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg></span>'
                     r'<div class="cmt"><b>' + re.escape(_name) + r'</b>.*?<span class="rtag lo">[^<]*</span></div>', re.S)
    assert _rx.search(s), ("review-batch", _name)
    s = _rx.sub("", s, count=1)
    SECTIONS[i] = (g, i_, t, d, s)

# watch frames: the 09:12 change and the untested candidate
_fp4_sub("watch-broke", "<b>Fix a typo in the redirect error</b><small>Merged 09:12</small>", "<b>Fix a broken link in the README</b><small>Merged 09:12</small>")
_fp4_sub("watch-bisecting", "<b>Fix a typo in the redirect error</b><small>Merged 09:12</small></div><span><span class=\"st ok\"><i class=\"sd\"></i>Passes here</span></span>",
         "<b>Fix a broken link in the README</b><small>Merged 09:12</small></div><span><span class=\"st neutral\"><i class=\"sd\"></i>Not needed</span></span>")
