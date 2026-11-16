"""Crew frames join-create, join-remote and tag-route follow the code (2026-11-16). Executed by crew.py (exec in its namespace, after fix_crew_merged_work.py,
before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the page from its sources; every edit asserts the text it replaces,
and text that is already new is skipped. Run `python3 kit/crew.py`, or alone `python3 kit/fix_crew_join_tag_route.py` (it then execs crew.py's namespace itself and
rewrites artifacts/crew-designs.html; a second run is a no-op).

Read only comparison with orbyn-dev/orbyn-engineering origin/main: crates/orbyn-core/src/crew/router.rs (reasons: "<role> role, <tier> tier.", "Assigned by you (@codex).",
"<model> fills the <tier> tier.", "Effort stays at medium.", "No measured results yet, so pass rates are seeded defaults.", then one score line per ranked engine),
crates/orbyn-core/src/crew/tiers.rs (a test brief is the builder role, worker tier), crates/orbyn-core/src/crew/score.rs (seeded pass rate 500; headroom 1000 minus 10 per
percent used, 500 when usage is not reported; score = (pass * 7 + headroom * 3) / 10), crates/orbyn-core/src/crew/tests/overrides.rs (an explicit engine wins over a higher
score, is still filtered, is never swapped, and the other engines stay visible with their scores), web/src/features/crew/board/CardMenu.tsx and map/MapView.tsx
("Reassign engine" is inert).

A  join-create, join-remote: the dialog title carried a Preview pill beside the Planned Add member button; the Planned pill alone says what the frame is. The Crew page's own
   Preview pill (the header, the sidebar entry) is unchanged. The other 11 dialogs with a title pill (budget, start, needs-you, background) are not join dialogs and are unchanged.
B  tag-route: the Route card as the core records it for a tagged task. The old card said the other engines were "Not considered: you chose the engine" and that a tag never carries a pass
   rate; the core still scores every engine (the person's engine wins over a higher score and the others stay visible as alternatives). Now: the four reasons in the core's own words
   plus the seeded-defaults reason, a score line for every engine (Sample data), the filter sentence, and Planned pills on the three actions (the app cannot reassign an engine).
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    # standalone: run the whole crew build, which execs this file in its own namespace
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_JT = {}


def _jt_log(item, i):
    _JT.setdefault(item, [])
    if i not in _JT[item]:
        _JT[item].append(i)


def _jt_sub(id_, where, old, new):
    txt = _tb_get(id_, where)
    if new in txt:
        return
    assert txt.count(old) == 1, ('fix_crew_join_tag_route', id_, where, txt.count(old), old[:100])
    _tb_put(id_, where, txt.replace(old, new))


# A: no Preview pill on the join dialogs' titles
for _i, _title in (('join-create', 'Add a member'), ('join-remote', 'Invite a remote agent')):
    _jt_sub(_i, 's', '<h4>%s<span class="cwpv">Preview</span></h4>' % _title, '<h4>%s</h4>' % _title)
    assert '<h4>%s<span class="cwpv">Preview' % _title not in _tb_get(_i, 's')
    _jt_log('A join dialog title has no Preview pill', _i)

# B: tag-route
_PLANNED = '<span class="cwpv" style="height:16px" title="Planned: the app has no Reassign engine action yet">Planned</span>'
_CARD_OLD = ('<p style="color:var(--t2)">Assigned by you (@codex). Crew still checked the filters, and codex passed all of them: installed, signed in, compatible with this kind of task.</p></div>')
_CARD_NEW = ('<p style="color:var(--t2)">builder role, worker tier.</p><p style="color:var(--t2)">Assigned by you (@codex).</p><p style="color:var(--t2)">GPT-5.5 fills the worker tier.</p>'
             '<p style="color:var(--t2)">Effort stays at medium.</p><p style="color:var(--t2)">No measured results yet, so pass rates are seeded defaults.</p>'
             '<p style="color:var(--t3);margin-top:6px">Your choice wins over the scores. Crew still checked the filters first, and codex passed all of them: installed, signed in, compatible with this kind of task.</p></div>')
_jt_sub('tag-route', 's', _CARD_OLD, _CARD_NEW)


def _rej(icon, name, text, cls=''):
    return ('<div class="rej%s"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><div><b>%s</b><small>%s</small></div></div>' % (cls, icon, name, text))


_RIGHT_OLD = (
    '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">The other engines</h5>'
    '<div class="rej"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg><div><b>claude · Sonnet 5.5</b><small>Not considered: you chose the engine</small></div></div>'
    '<div class="rej"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg><div><b>opencode · DeepSeek V4</b><small>Not considered: you chose the engine</small></div></div>')
_RIGHT_NEW = (
    '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine scored (Sample data)</h5>'
    + _rej('ok', 'codex · GPT-5.5', '380 for test briefs = pass rate 500 (seeded default) and headroom 100 (90% used). Chosen because you assigned it, not on its score', ' chosen')
    + _rej('x', 'claude · Sonnet 5.5', '500 for test briefs = pass rate 500 (seeded default) and headroom 500 (usage not reported). Scores higher and stays visible as an alternative')
    + _rej('x', 'opencode · DeepSeek V4', '500 for test briefs = pass rate 500 (seeded default) and headroom 500 (usage not reported). Scores higher and stays visible as an alternative'))
_jt_sub('tag-route', 's', _RIGHT_OLD, _RIGHT_NEW)

_ACT_OLD = '<span class="ghost">Change the tag</span><span class="ghost">Let Crew pick instead</span><span class="ghost">Re-route</span>'
_ACT_NEW = ('<span class="ghost">Change the tag%s</span><span class="ghost">Let Crew pick instead%s</span><span class="ghost">Re-route%s</span>' % (_PLANNED, _PLANNED, _PLANNED))
_jt_sub('tag-route', 's', _ACT_OLD, _ACT_NEW)

_D_OLD = _tb_get('tag-route', 'd')
_D_NEW = ('A task you tagged has a Route card too, with the same facts the core records for any route: the engine and model, the role and tier (a test task is a builder, worker tier), '
          'who assigned it (“Assigned by you (@codex)”), which model fills the tier, and that effort stays at medium. Your tag wins over the scores: here codex is chosen at a lower score, '
          'and every engine stays listed with its score (Sample data; with no measured results the pass rates are seeded defaults). Crew still checks the filters on the engine you chose and never '
          'swaps it for another: if it can’t take work, the task moves to Needs you. The card is Preview, and its three actions are Planned: the app has no Reassign engine action yet.')
if _D_OLD != _D_NEW:
    assert 'Assigned by you (@codex)' in _D_OLD and 'lists the other engines as not considered' in _D_OLD, ('tag-route description', _D_OLD[:80])
    _tb_put('tag-route', 'd', _D_NEW)
_jt_log('B tag-route card, description, Planned actions', 'tag-route')
for _k in sorted(_JT):
    print('crew join/tag-route: %s: %s' % (_k, ', '.join(_JT[_k])))
