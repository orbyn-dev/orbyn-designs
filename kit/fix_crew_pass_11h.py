"""Crew by-eye pass 11h (2026-11-17): Crew batch 3, the next 40 unseen frames of audit/rank-crew-10.json, opened in Light, Dark and Dim.
Executed by crew.py (exec in its namespace, after fix_crew_pass_10c.py, before build()); reuses _cs_sub (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page
from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src/features/crew/map/CrewPick.tsx (the Crew page is one select of the crews that have work: "label · N tasks, M finished"; no groups, no All projects filter, no search)
  web/src/features/crew/map/MapView.tsx (the empty Map is the title "No workers yet" and one sentence: no buttons)
  crates/orbyn-contracts/src/autopilot.rs (AutopilotWatch.bisect_progress: "Bisect progress is not stored; the outcome is")

I  flow-you-rule: the "Merged under a standing rule" panel (Rule docs-direct, Set by, Required stages, Edit the rule, Turn the rule off) had no Planned mark although the
   description says v1 reads no merge rules; only Open the PR carried one. A Planned pill on the panel heading and a sentence.
J  risk-high-full: the banner "it is at the top of your Review queue, with a 4-hour review window" and its Open in Review button are drawn as built; the beta has no Review tab.
   A Planned pill in the banner (the Review tab's own wording) and a sentence.
K  backtest-lane-picker: the per-engine backtest lines are a Planned feature, marked only in the page title; a Planned pill (the backtest's own) after the dialog's first sentence.
L  capacity-digest: the description said the Not sampled card lists "2 today"; the card says 4 and "2 shown".
M  crew-budget-exhausted: the description said where the limit came from twice, in two different ways; the second sentence is the full one.
N  crew-map-empty: the buttons Open the lead thread and How Crew works are not in the app (the empty Map is text only); a Planned pill beside them and a sentence.
O  crew-scope-all-projects: the grouped Crew page (All projects filter, Find a crew, "Remembered for you", project groups) is not built; the app's Crew page is one select. A Planned pill
   beside the Preview pill and a sentence.
Q  trust-reviewers (by eye) and trust-scores, trust-low-sample, trust-crew-vs-solo (by script): the tab strip had Trust active and no Review tab while the Review sub-tabs and a
   Review-area table were drawn under it; the 49 sibling Review-area frames show "Review Planned" as the active top tab. Trust off, Review Planned on.
R  watch-bisecting: "tested 2 of at most 4 steps" and the per-merge Passes here / Testing now / Fails here are bisect progress, which the service does not store; a Planned pill in the
   strip and a sentence.
"""
_P11H = {}


def _p11h(item, *ids):
    lst = _P11H.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


_RV_TITLE = "Planned: the beta has no Review tab; this view is drawn here and is reached another way"
_RV_PILL = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">Planned</span>' % _RV_TITLE

# ---- I. flow-you-rule
_SR_TITLE = "Planned: v1 reads no merge rules from .orbyn/crew.json, so a standing rule, who set it and the actions on it have no source yet"
_cs_sub("flow-you-rule", '<h4>Merged under a standing rule<span class="st ok">',
        '<h4>Merged under a standing rule<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">Planned</span><span class="st ok">' % _SR_TITLE)
_cs_sub("flow-you-rule", "so the rule shown here needs a source that isn’t built yet.",
        "so the rule shown here needs a source that isn’t built yet: the standing-rule panel, its rule, who set it, Edit the rule and Turn the rule off are Planned.", where="d")
_p11h("I", "flow-you-rule")

# ---- J. risk-high-full
_cs_sub("risk-high-full", "with a 4-hour review window.</span><span class=\"acts\"><span class=\"btn\">Open in Review</span></span>",
        "with a 4-hour review window.%s</span><span class=\"acts\"><span class=\"btn\">Open in Review</span></span>" % _RV_PILL)
_cs_sub("risk-high-full", "the banner above says where the change sits in the Review queue.",
        "the banner above says where the change sits in the Review queue; that banner and Open in Review are Planned (the beta has no Review tab, and the app’s Review button is inert).", where="d")
_p11h("J", "risk-high-full")

# ---- K. backtest-lane-picker
_RB_PILL = '<span class="cwpv" style="margin-left:6px;height:16px" title="Planned: the reviewer backtest is not built in v1">Planned</span>'
_cs_sub("backtest-lane-picker", "It is information: it doesn’t change which engine Auto picks.</p>",
        "It is information: it doesn’t change which engine Auto picks.%s</p>" % _RB_PILL)
_p11h("K", "backtest-lane-picker")

# ---- L. capacity-digest
_cs_sub("capacity-digest", "(2 today, each with its time)", "(4 today, the first 2 shown, each with its time)", where="d")
_p11h("L", "capacity-digest")

# ---- M. crew-budget-exhausted
_cs_sub("crew-budget-exhausted", "The limit came from the Start a crew dialog (crew-budget-start). The limit came from the profile,",
        "The limit came from the profile,", where="d")
_p11h("M", "crew-budget-exhausted")

# ---- N. crew-map-empty
_cs_sub("crew-map-empty", '<span class="ghost">How Crew works</span></div></div>',
        '<span class="ghost">How Crew works</span><span class="cwpv" style="height:16px;margin-left:0;align-self:center" title="Planned: the app’s empty Map is the text alone, with no buttons">Planned</span></div></div>')
_cs_sub("crew-map-empty", "because the lead starts workers.",
        "because the lead starts workers. Open the lead thread and How Crew works are Planned: the app’s empty Map shows the text alone.", where="d")
_p11h("N", "crew-map-empty")

# ---- O. crew-scope-all-projects
_CP_TITLE = "Planned: the app’s Crew page is one select of the crews that have work, with no All projects filter, project groups or search"
_cs_sub("crew-scope-all-projects", '<h3>Crew<span class="cwpv">Preview</span></h3><span class="sub">4 crews in 3 projects</span>',
        '<h3>Crew<span class="cwpv">Preview</span></h3><span class="cwpv" style="height:16px;margin-left:0" title="%s">Planned</span><span class="sub">4 crews in 3 projects</span>' % _CP_TITLE)
_cs_sub("crew-scope-all-projects", "so the list explains itself.",
        "so the list explains itself. Planned: the app has no All projects filter, project groups or search on the Crew page; it reads one select of the crews that have work "
        "(“Login redirect crew · 31 tasks, 7 finished”).", where="d")
_p11h("O", "crew-scope-all-projects")

# ---- Q. the Trust frames sit in the Review area: Review Planned is the active top tab, as in the 49 sibling frames
_TT_OLD_A = '<span class="">Approvals</span><span class="on">Trust</span>'
_TT_NEW_A = '<span class="">Approvals</span><span class="">Trust</span>'
_TT_OLD_B = '<span class="">Lanes</span></span><span class="end">'
_TT_NEW_B = '<span class="">Lanes</span><span class="on">Review%s</span></span><span class="end">' % _RV_PILL
for _i in ("trust-reviewers", "trust-scores", "trust-low-sample", "trust-crew-vs-solo"):
    _cs_sub(_i, _TT_OLD_A, _TT_NEW_A)
    _cs_sub(_i, _TT_OLD_B, _TT_NEW_B)
    _p11h("Q", _i)

# ---- R. watch-bisecting
_BS_TITLE = "Planned: the service stores the outcome of a bisect, not its progress, so the step count and each merge’s test result are a target"
_cs_sub("watch-bisecting", "The cause is between d03b8a1 and 2b8d6e1.</span>",
        'The cause is between d03b8a1 and 2b8d6e1.<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">Planned</span></span>' % _BS_TITLE)
_cs_sub("watch-bisecting", "You can watch it, and nothing needs you.",
        "You can watch it, and nothing needs you. The step count and each merge’s result (Passes here, Testing now, Fails here) are Planned: the service stores the outcome of a bisect, not its progress.", where="d")
_p11h("R", "watch-bisecting")

print("pass 11h:", {k: len(v) for k, v in _P11H.items()}, "frames:", sum(len(v) for v in _P11H.values()))
