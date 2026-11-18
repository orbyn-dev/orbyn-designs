"""Crew rulings 13 (2026-11-18): Products Research rulings c2, e1, e2, f. Executed by crew.py (exec in its namespace, after fix_crew_background_12.py, before build()); reuses _cs_sub
(fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src/features/crew/settings/crew.tsx: the Crew settings page is flat rows in this order, with the engine names Claude Code, Codex, OpenCode, Cursor and Kimi CLI
  crates/orbyn-contracts/src/crew/review.rs: the Disagreement object is in the protocol; nothing in web/src draws a disagreement card
  crates/orbyn-core/src/crew/README.md: "No learning, trust score or counterfactual fork here: those are later slices"; docs/crew.md 4c/4d
  web/src/features/crew/oracle/report.tsx: the code's sample report reads "5 claims · 4 verified · 1 unverified" (a different task); the Report tab itself is Planned
  web/src/features/crew/autopilot/review/sampleMerge.ts (forecast.order): the forecast's agent reads "Claude Code · starts now" and "Claude Code · starts after 1 merge"

c2 settings-crew: the rows already follow crew.tsx (flat, same order); the engine names are the code's: "Claude Code 1M tokens · Codex 800k tokens", "Claude Code and Codex fill the tiers",
   OpenCode, Cursor, Kimi CLI (they read claude, codex, opencode, cursor, kimi). The sentences the design deliberately differs on (a repo rule can lower the exchange and post limits;
   Repo rules) are left as the Crew designs have them: that is a product ruling, not a layout one, and is listed in the pull request.
e1 disagree-card, disagree-tiebreak, disagree-resolved, disagree-you, disagree-history, disagree-narrow-panel (4c) and fork-menu, fork-compare, fork-few, fork-rate, fork-running,
   fork-picked, fork-inconclusive, fork-offline, fork-narrow-panel (4d): a Planned pill on the card (or on the page crumb for the Flow-stage frames) and a sentence in the description.
e2 report-narrow-panel: the header said "3 verified · 1 unverified" over three drawn claims (1 passed, 1 stale, 1 unverified) and a Report whose full frame
   (report-main) has five claims: 3 verified, 1 stale, 1 unverified. The Report has no code (not a tab in the beta), so there is no app data to check; the sample model's own numbers are
   used: the header counts the five claims ("3 of 5 verified", 1 stale, 1 unverified); the panel lists three of them, one of each result.
   report-narrow-window carries no count and is unchanged.
f  mergequeue-forecast: the two planned-order rows read "Claude Code · starts now" and "Claude Code · starts after 1 merge" (they read claude).
"""
import json as _json13
import os as _os13

_R13 = {}


def _r13(item, *ids):
    lst = _R13.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- c2. settings-crew: the code's engine names
_cs_sub("settings-crew", '<span class="sv">claude 1M tokens · codex 800k tokens</span>', '<span class="sv">Claude Code 1M tokens · Codex 800k tokens</span>')
_cs_sub("settings-crew", "claude and codex fill the tiers their own models give.", "Claude Code and Codex fill the tiers their own models give.")
_cs_sub("settings-crew", '<div class="setrow sub"><div><b>opencode</b>', '<div class="setrow sub"><div><b>OpenCode</b>')
_cs_sub("settings-crew", '<div class="setrow sub"><div><b>cursor</b>', '<div class="setrow sub"><div><b>Cursor</b>')
_cs_sub("settings-crew", '<div class="setrow sub"><div><b>kimi</b>', '<div class="setrow sub"><div><b>Kimi CLI</b>')
_r13("c2", "settings-crew")

# ---- e1. Planned: the disagreement card and the fork flow are not built
_PL_D = ('<span class="cwpv" title="Planned: the service has a Disagreement object, and no screen draws the card yet">Planned</span>')
_PL_F = ('<span class="cwpv" title="Planned: the counterfactual fork (re-run a stage on another engine) is a later slice; the app has no fork screen">Planned</span>')
_NOTE_D = (" The disagreement card is Planned (not built): the service’s protocol has a Disagreement object and nothing in the app draws the card, the tie-break check or its history yet, "
           "so this frame is a target.")
_NOTE_F = (" The fork is Planned (not built): re-running a stage on another engine and comparing the verified outcomes is a later slice, and the app has no fork menu, comparison or "
           "result history yet, so this frame is a target.")

for _sid in ("disagree-card", "disagree-tiebreak", "disagree-resolved", "disagree-you", "disagree-history"):
    _txt = _tb_get(_sid, "s")
    assert _txt.count('<div class="frh"><b>') == 1, (_sid, _txt.count('<div class="frh"><b>'))
    _a = _txt.index('<div class="frh"><b>')
    _b = _txt.index("</b>", _a) + 4
    if _PL_D not in _txt:
        _cs_edit(_sid, "s", _txt[_a:_b], _txt[_a:_b] + _PL_D)
    if _NOTE_D not in _tb_get(_sid, "d"):
        _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_D)
    _r13("e1", _sid)

_sid = "disagree-narrow-panel"
_old = '<span class="st warn"><i class="sd"></i>Needs you</span><span class="vend">Different vendors</span></div><div class="pos">'
if _PL_D not in _tb_get(_sid, "s"):
    _cs_sub(_sid, _old, _old.replace('</span></div><div class="pos">', '</span>' + _PL_D + '</div><div class="pos">'))
if _NOTE_D not in _tb_get(_sid, "d"):
    _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_D)
_r13("e1", _sid)

for _sid in ("fork-compare", "fork-few", "fork-rate", "fork-picked", "fork-inconclusive", "fork-narrow-panel"):
    _txt = _tb_get(_sid, "s")
    assert _txt.count('<div class="frh"><b>') == 1, (_sid, _txt.count('<div class="frh"><b>'))
    _a = _txt.index('<div class="frh"><b>')
    _b = _txt.index("</b>", _a) + 4
    if _PL_F not in _txt:
        _cs_edit(_sid, "s", _txt[_a:_b], _txt[_a:_b] + _PL_F)
    if _NOTE_F not in _tb_get(_sid, "d"):
        _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_F)
    _r13("e1", _sid)

_sid = "fork-menu"
_old = '<div class="phd">Try the Build stage on another engine<span class="cwpv">Preview</span></div>'
if _PL_F not in _tb_get(_sid, "s"):
    _cs_sub(_sid, _old, _old.replace("</div>", _PL_F + "</div>"))
if _NOTE_F not in _tb_get(_sid, "d"):
    _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_F)
_r13("e1", _sid)

for _sid in ("fork-running", "fork-offline"):
    _old = '<b>Use next in the auth redirect</b><span class="end">'
    if _PL_F not in _tb_get(_sid, "s"):
        _cs_sub(_sid, _old, '<b>Use next in the auth redirect</b>' + _PL_F + '<span class="end">')
    if _NOTE_F not in _tb_get(_sid, "d"):
        _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_F)
    _r13("e1", _sid)

# ---- e2. report-narrow-panel: the header counts the five claims of the report; the panel lists three of them (one of each result)
_NOTE_R = (" The header counts all five claims, as the full report does: 3 of 5 verified, 1 stale, 1 unverified. The panel has room to list three, one of each result; the other two are "
           "verified. The Report is Planned (it is not a tab in the beta), so there is no app data to check these numbers against; they are the sample’s.")
_sid = "report-narrow-panel"
if '<span class="rtag">1 stale</span>' not in _tb_get(_sid, "s"):
    _cs_sub(_sid, '<span class="rtag">3 verified</span><span class="rtag lo">1 unverified</span>',
            '<span class="rtag">3 of 5 verified</span><span class="rtag">1 stale</span><span class="rtag lo">1 unverified</span>')
assert '<span class="rtag">3 of 5 verified</span>' in _tb_get(_sid, "s")
if _NOTE_R not in _tb_get(_sid, "d"):
    _cs_edit(_sid, "d", _tb_get(_sid, "d"), _tb_get(_sid, "d") + _NOTE_R)
_r13("e2", _sid)
# report-narrow-window has no count header and draws no number that disagrees with the full report: unchanged

# ---- f. mergequeue-forecast: Claude Code
_sid = "mergequeue-forecast"
_cs_sub(_sid, "<small>claude · starts now</small>", "<small>Claude Code · starts now</small>")
_cs_sub(_sid, "<small>claude · starts after 1 merge</small>", "<small>Claude Code · starts after 1 merge</small>")
_r13("f", _sid)

print("crew rulings 13:", {k: v for k, v in _R13.items()})

if _os13.environ.get("RULINGS13_IDS"):
    _ids = sorted({_i for _v in _R13.values() for _i in _v})
    for _base in (_os13.path.dirname(HERE), _os13.path.join(_os13.path.dirname(_os13.path.dirname(HERE)), "pass-13-crew-5")):
        if not _os13.path.isdir(_base):
            continue
        _d = _os13.path.join(_base, "audit")
        _os13.makedirs(_d, exist_ok=True)
        _f = _os13.path.join(_d, "fix-pr-ids-13.json")
        _data = _json13.load(open(_f)) if _os13.path.exists(_f) else {}
        _cur = _data.get("crew-designs", [])
        for _i in _ids:
            if _i not in _cur:
                _cur.append(_i)
        _data["crew-designs"] = _cur
        _json13.dump(_data, open(_f, "w"), indent=1)
