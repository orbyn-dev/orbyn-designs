"""Orbyn Crew part 23: the risk frames show only the three inputs risk.rs computes (2026-11-14).

Executed by crew.py (exec in its namespace) AFTER crew_part22.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and every edit
asserts that the text it replaces is there. No new CSS (the published page head is kept).

Facts verified by Engineering 2 against the code (crew/autopilot/merge/risk.rs, main, 2026-11-14). The tier is computed ONLY from
 (a) the changed paths: CI, test and sensitive paths (sensitive words such as auth, token, secret, key, session, crypto, signing, matched as path words);
 (b) the size: large = more than 20 files or 400 lines, plus a rolling total over the last 5 merges within a day (more than 60 files or 1200 lines);
 (c) the revert rate of each touched AREA (the first two path folders) and of the ENGINE over 60 days (200 per mille, counted only from 10 merges).
Each reason carries its sample size. Test coverage is not measured and is never a reason. There is NO "Raised from Medium" and NO "Security review · Same engine as author" input:
"Same engine as author" is only a BADGE on a reviewer tag (it never changes the risk tier). The area mode is the autonomy-by-area feature (4j, Planned): not an input to risk in v1.
"""
import re, json

P23_LOG = []

_ROW23 = ('<div style="display:grid;grid-template-columns:18px 104px minmax(0,1fr) auto;gap:0 8px;align-items:center;padding:6px 0;border-top:1px solid var(--line);font-size:12px;color:var(--t2)">'
          '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><b style="font-weight:500;color:var(--t1)">%s</b><span%s>%s</span><span class="rtag%s">%s</span></div>')


def _row23(icon, label, value, tag, raises, muted=False):
    return _ROW23 % (icon, label, ' style="color:var(--t3)"' if muted else "", value, "" if raises else " lo", tag)


def _p23_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("crew_part23: no section " + id_)


def _p23_put(i, field, txt):
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, txt if field == "t" else t, txt if field == "d" else d, txt if field == "s" else s)


def _p23_get(i, field):
    return {"t": SECTIONS[i][2], "d": SECTIONS[i][3], "s": SECTIONS[i][4]}[field]


def _plain(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()


def _p23(id_, old, new, where="s", verdict="reworded"):
    """Replace `old` with `new` once in the title (t), description (d) or stage markup (s) of a section."""
    i = _p23_idx(id_)
    txt = _p23_get(i, where)
    assert old in txt, ("crew_part23", id_, where, old[:160])
    _p23_put(i, where, txt.replace(old, new, 1))
    P23_LOG.append((id_, where, _plain(old)[:260], _plain(new)[:260], verdict))


def _p23_rx(id_, rx, new, where="s", verdict="reworded", flags=re.S):
    i = _p23_idx(id_)
    txt = _p23_get(i, where)
    m = re.search(rx, txt, flags)
    assert m, ("crew_part23: no match", id_, where, rx[:160])
    _p23_put(i, where, txt[:m.start()] + m.expand(new) + txt[m.end():])
    P23_LOG.append((id_, where, _plain(m.group(0))[:260], _plain(new)[:260] or "(removed)", verdict))


# the area-mode row in a reason list: the area mode is the autonomy-by-area feature (4j, Planned) and not an input to risk in v1
_AM23_RX = r'(<b style="font-weight:500;color:var\(--t1\)">Area mode</b>)<span>[^<]*</span><span class="rtag lo">(?:No effect|Raises risk)</span>'
_AM23_NEW = r'\1<span style="color:var(--t3)">Planned: after the autonomy-by-area slice</span><span class="rtag lo">No effect</span>'
_AMNOTE23 = "Area mode is the autonomy-by-area feature: it comes after the beta and is not an input to the tier in v1."

for _id in ["risk-reasons", "risk-high-full", "risk-high-on"]:
    _p23_rx(_id, _AM23_RX, _AM23_NEW, verdict="area mode is not a risk input in v1: Planned")

# ---------------------------------------------------------------- risk-reasons
_p23("risk-reasons", "The Medium card also shows its area’s mode: auth/ is on Full with 1 revert in 14 days, below the threshold.",
     "The Medium card also has an Area mode row, marked Planned: " + _AMNOTE23, where="d", verdict="area mode is not a risk input in v1")
# the rolling total over the last 5 merges within a day: one example, on the High card, after its Size row
_RR_SIZE23 = _row23("diff", "Size", "6 files · +412 −88", "Raises risk", True)
_i = _p23_idx("risk-reasons")
_s = _p23_get(_i, "s")
assert _s.count(_RR_SIZE23) == 1, _s.count(_RR_SIZE23)
_p23_put(_i, "s", _s.replace(_RR_SIZE23, _RR_SIZE23 + _row23("diff", "Rolling size", "Last 5 merges today · 71 files · +1,480 −310", "Raises risk", True)))
P23_LOG.append(("risk-reasons", "s", "(High card: Paths, Size, Revert rate)", "Rolling size · Last 5 merges today · 71 files · +1,480 −310 · Raises risk", "added: the rolling total is a risk input (more than 60 files or 1,200 lines in the last 5 merges within a day)"))
_i = _p23_idx("risk-reasons")
_d = _p23_get(_i, "d")
_RS23 = "The High card also shows the rolling size: the last 5 merges within a day add up to more than 60 files or 1,200 lines."
assert _RS23 not in _d
_p23_put(_i, "d", _d.rstrip() + " " + _RS23)
P23_LOG.append(("risk-reasons", "d", "", _RS23, "added: the rolling size example"))

# ---------------------------------------------------------------- risk-popover
_p23("risk-popover", "The popover lists the area’s mode too: here auth/ is on Full, with 1 revert in 14 days.",
     "The popover has an Area mode row too, marked Planned: " + _AMNOTE23, where="d", verdict="area mode is not a risk input in v1")
_p23("risk-popover", "The popover has an Area mode row too, marked Planned: " + _AMNOTE23, "The popover has an Area mode row too, marked Planned: " + _AMNOTE23 + " An engine’s revert rate is counted only from 10 merges, so “1 of 9” is not counted.", where="d", verdict="the engine rate counts only from 10 merges")
_p23("risk-popover", "<span>Area mode</span><b>Area auth is on Full: 1 revert in 14 days · 8 merges</b>",
     "<span>Area mode</span><b style=\"color:var(--t3);font-weight:400\">Planned: after the autonomy-by-area slice</b>", verdict="area mode is not a risk input in v1")
_p23("risk-popover", "auth/ 2 of 14 · Sonnet 5.5 in auth/ 1 of 9", "auth/ 2 of 14 · Sonnet 5.5 1 of 9: not counted", verdict="the engine rate counts only from 10 merges (9 is under 10)")

# ---------------------------------------------------------------- risk-high-full / risk-high-on
_p23("risk-high-full", "The reasons include the area’s mode: keys/ is on Full with no reverts in 14 days.",
     "The Area mode row is marked Planned: " + _AMNOTE23, where="d", verdict="area mode is not a risk input in v1")
_p23("risk-high-on", "The reasons include the area’s mode: here it follows the repo’s setting, On. An area can also drop from Full to On by itself, and then says why.",
     "The Area mode row is marked Planned: " + _AMNOTE23, where="d", verdict="area mode is not a risk input in v1")

# ---------------------------------------------------------------- risk-demoted (a target frame of the autonomy-by-area slice)
_i = _p23_idx("risk-demoted")
_s = _p23_get(_i, "s")
_m = re.search(r'(<b style="font-weight:500;color:var\(--t1\)">Area mode</b><span[^>]*>Area auth is on On: 2 reverts in 14 days · 9 merges</span>)<span class="rtag lo">No effect</span>', _s)
assert _m, "crew_part23: risk-demoted area mode row"
_p23_put(_i, "s", _s[:_m.start()] + _m.group(1) + '<span class="rtag lo">Planned</span>' + _s[_m.end():])
P23_LOG.append(("risk-demoted", "s", "Area auth is on On: 2 reverts in 14 days · 9 merges · No effect", "Area auth is on On: 2 reverts in 14 days · 9 merges · Planned", "area mode is not a risk input in v1: the row is a target of the autonomy-by-area slice"))
_p23("risk-demoted", "A task’s reasons include the mode of the area it touches. Here auth/ is on On because of 2 reverts in 14 days, and the reason says so, with the sample: “Area auth is on On: 2 reverts in 14 days”. The mode is shown for context and does not change the tier:",
     "Planned, with the autonomy-by-area slice (not in v1): a task shows the mode of the area it touches. Here auth/ is on On because of 2 reverts in 14 days, with the sample: “Area auth is on On: 2 reverts in 14 days”. The mode does not change the tier:",
     where="d", verdict="area mode is not a risk input in v1: this is the target frame")


# risk-demoted: the Low card's Area mode row and the explanation box are the same Planned target
_i = _p23_idx("risk-demoted")
_s = _p23_get(_i, "s")
_m = re.search(r'(<b style="font-weight:500;color:var\(--t1\)">Area mode</b><span[^>]*>Area docs is on Full: 0 reverts in 14 days · 12 merges</span>)<span class="rtag lo">No effect</span>', _s)
assert _m, "crew_part23: risk-demoted Low card area mode row"
_p23_put(_i, "s", _s[:_m.start()] + _m.group(1) + '<span class="rtag lo">Planned</span>' + _s[_m.end():])
P23_LOG.append(("risk-demoted", "s", "Area docs is on Full: 0 reverts in 14 days · 12 merges · No effect", "Area docs is on Full: 0 reverts in 14 days · 12 merges · Planned", "area mode is not a risk input in v1: the row is a target of the autonomy-by-area slice"))
_p23("risk-demoted", "<h6>Where the area mode comes from</h6>", "<h6>Where the area mode comes from (Planned)</h6>", verdict="the autonomy-by-area slice is Planned")

# ---------------------------------------------------------------- risk-raised: the tier from the code's reasons only
_p23("risk-raised", "Risk raised by a same-engine Security review", "High risk from the paths, the rolling size and the area’s revert rate", where="t", verdict="no same-engine raise: the tier has three inputs")
_i = _p23_idx("risk-raised")
_old_d = _p23_get(_i, "d")
_new_d = ("A change to auth/session.ts and auth/refresh.ts is High because of the reasons the code computes, each with its sample: the paths are auth paths (session, auth), the last 5 merges today add up to 64 files and "
          "1,600 lines, and 3 of the last 12 merges in auth/ were reverted (the engine’s own rate, 1 of 11, has no effect). A same-engine Security review does not enter the tier: it only carries a badge on its lane (see tag-same-engine-security). "
          "Under Full this High change merges by itself and sits at the top of the Review queue within 4 hours; under On it waits for you. The Area mode row is marked Planned: " + _AMNOTE23 + " Sample: counts are examples. " + _RULE22 +
          " Test coverage is not measured and is never a reason.")
_p23_put(_i, "d", _new_d)
P23_LOG.append(("risk-raised", "d", _plain(_old_d)[:260], _plain(_new_d)[:260], "false in v1: a same-engine Security review does not raise the tier; the frame shows the code's reasons only"))
_p23("risk-raised", '<b>Use next in the auth redirect</b> <span class="aprk rhi">High</span> <span class="rtag hi" style="margin-left:4px">Raised from Medium</span>',
     '<b>Refresh an expired session without a new sign-in</b> <span class="aprk rhi">High</span>', verdict="no “Raised from Medium”: the tier is computed from the reasons")
_p23_rx("risk-raised", r'<div class="cwbn">.*?</div>', "", verdict="no “Raised to High risk”: a same-engine review does not change the tier")
_RSN23 = (_row23("key", "Paths", "auth/session.ts, auth/refresh.ts (auth paths)", "Raises risk", True)
          + _row23("diff", "Size", "3 files · +96 −21", "No effect", False)
          + _row23("diff", "Rolling size", "Last 5 merges today · 64 files · +1,310 −290", "Raises risk", True)
          + _row23("restore", "Revert rate", "auth/ · 3 of 12 · Sonnet 5.5 · 1 of 11 · last 60 days", "Raises risk", True)
          + _row23("shield", "Area mode", "Planned: after the autonomy-by-area slice", "No effect", False, muted=True))
_p23_rx("risk-raised", r'(<h6><span class="aprk rhi">High</span><span style="margin-left:2px">Why High</span></h6><div style="display:flex;flex-direction:column">).*?(</div><div class="fbx" style="gap:3px"><h6>Merges by itself · top of your queue</h6>)',
        r'\1' + _RSN23.replace("\\", "\\\\") + r'\2', verdict="only the code's reasons, with their samples")
_p23("risk-raised", "<h6>Merges by itself · top of your queue</h6><p>Signing in to another engine lets Crew re-run the Security review there, and the tier can go back down.</p>",
     "<h6>Merges by itself under Full · top of your queue</h6><p>Review it within 4 hours. Under On, a High change waits for you before it merges.</p>", verdict="the tier does not depend on a same-engine review")

# ---------------------------------------------------------------- the same-engine badge: on the reviewer tag, never in the risk
_p23("tag-same-engine-security", "Tagging the author’s own engine for the Security review is allowed, with the “Same engine as author” badge, and it raises the task to High risk because the evidence is weaker. A same-engine code review is badged too but leaves the risk alone. The drawer says why the tier went up, and what it means under Full (merges by itself, top of the Review queue, review within 4 hours) and under On (waits for you before the merge). Crew still never lets a tag move the Security review below the lead tier.",
     "Tagging the author’s own engine for the Security review is allowed, with the “Same engine as author” badge: the badge says the evidence is weaker than a different vendor’s. It never changes the risk tier; this task is Medium because of its path. A same-engine code review is badged the same way. The drawer says what the badge means. Crew still never lets a tag move the Security review below the lead tier.",
     where="d", verdict="false in v1: the badge does not change the risk tier")
_p23("tag-same-engine-security", '<b>Use next in the auth redirect</b> <span class="aprk rhi">High</span> <span class="rtag hi" style="margin-left:4px">Raised from Medium</span>',
     '<b>Use next in the auth redirect</b> <span class="aprk rmd">Medium</span>', verdict="the tier is Medium from the path: no “Raised from Medium”")
_p23("tag-same-engine-security", '<span class="rtag hi">High risk</span>', "", verdict="the badge row has no risk chip: the badge never changes the risk")
_p23_rx("tag-same-engine-security", r'<div class="fbx"><h6>Why the task is now High risk</h6>.*?</p></div><div class="fbx"><h6>What that means</h6><p>.*?</p></div>',
        '<div class="fbx"><h6>What the badge means</h6><p>You may tag the author’s own engine for a Security review, and Crew allows it at the lead tier, as its own run. It is weaker evidence than a different vendor’s, so the lane carries the badge “Same engine as author”.</p></div>'
        '<div class="fbx"><h6>It does not change the risk</h6><p>The task is Medium because of its path (auth/redirect.ts, an auth path). The badge stays on the lane and in the PR proof. The tier comes only from the paths, the size and the revert rate.</p></div>',
        verdict="false in v1: the badge does not change the risk tier")

_p23("lane-same-engine-full", "badged “Same engine as author” on the lane and in the PR proof, and the task is raised to High risk so it sits at the top of the Review queue.",
     "badged “Same engine as author” on the lane and in the PR proof; the badge never changes the task’s risk.", where="d", verdict="false in v1: the badge does not change the risk tier")
_p23("lane-same-engine-full", '<span class="fbadge">Same engine as author</span><span class="fbadge">High risk</span>', '<span class="fbadge">Same engine as author</span>', verdict="the badge row has no risk chip")
_p23("lane-same-engine-full", "<h6>The task is now High risk</h6><p>Because the review is weaker evidence, the task was raised from Medium to High. It still merges by itself under Full, and it sits at the top of your Review queue.</p>",
     "<h6>The badge does not change the risk</h6><p>The review is weaker evidence than a different vendor’s, so the lane carries the badge. The task’s risk tier is unchanged: it comes only from the paths, the size and the revert rate.</p>",
     verdict="false in v1: the badge does not change the risk tier")

_p23("proof-same-engine", "<svg class=\"ic sm\" aria-hidden=\"true\"><use href=\"#i-alert\"/></svg><span>Raised to High risk because the Security review ran on the author’s engine</span>",
     "<svg class=\"ic sm\" aria-hidden=\"true\"><use href=\"#i-info\"/></svg><span>The Security review ran on the author’s engine: weaker evidence than a different vendor’s. The risk tier is unchanged.</span>",
     verdict="false in v1: the badge does not change the risk tier")
_p23("proof-same-engine", "With Full the task was raised to High risk and says so.", "The badge never changes the task’s risk, and the proof says so.", where="d", verdict="false in v1: the badge does not change the risk tier")

_p23("tag-same-engine", "A same-engine code review is badged but doesn’t raise the task’s risk; a same-engine Security review does (see the next frame).",
     "A same-engine review, code or Security, is badged and never changes the task’s risk (see the next frame).", where="d", verdict="false in v1: the badge does not change the risk tier")
_p23("crew-decisions", "a same-engine Security review also raises the task to High risk, a code review doesn’t.", "the badge says the evidence is weaker and never changes the task’s risk.", where="s", verdict="false in v1: the badge does not change the risk tier")

# nothing may survive that says a same-engine review or the area mode changes the tier
for _g, _id, _t, _d, _s in SECTIONS:
    _all = _plain(_t + " " + _d + " " + _s)
    for _bad in ("Raised from", "Raised to High", "raised to High", "raised from Medium", "raised the tier", "raised one tier", "Crew raised", "Why the task is now High risk", "Security review · Same engine"):
        assert _bad not in _all, ("crew_part23: risk wording left", _id, _bad)
for _id in ["risk-reasons", "risk-popover", "risk-high-full", "risk-high-on", "risk-raised"]:
    _all = _plain(SECTIONS[_p23_idx(_id)][4])
    assert "Area auth is on" not in _all and "Area keys is on" not in _all and "Follows the repo: Autopilot is On" not in _all, ("crew_part23: area mode left as a reason", _id)

try:
    import os
    os.makedirs("/tmp/risk-inputs", exist_ok=True)
    open("/tmp/risk-inputs/changes.json", "w", encoding="utf-8").write(json.dumps(P23_LOG, ensure_ascii=False))
except OSError:
    pass
