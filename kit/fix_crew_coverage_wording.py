"""Crew coverage frames say where who-wrote-a-line appears later, and that it is Planned (pass 26, Products Research rulings).

Facts: the app's coverage screens (orbyn-engineering web/src/features/crew/capacity/coverage.tsx and live/LiveCoverage.tsx) draw no agent count and no person count
by authorship today. Their wording stays as built: "lines no person has reviewed · NN%", the tiles Reviewed, In your queue and Not in a queue, the column
"Agent-written lines" (the lines recorded) and the box line "Lines of a change that is neither reviewed nor waiting in your queue". Nothing built changes.
Meaning (orbyn-engineering PR #713, docs/crew/provenance-person-signal.md): agent = a worker identity; person = a commit the app made on a person action, or one a
person later attests; unknown counts as agent; v1 does not credit a person's manual commits.

Change: the one frame with the "How to read this" box, capacity-coverage, gets two Planned rows, "Agent or unconfirmed" and "Person", each with the Planned pill and
no number; its description and the description of capacity-coverage-area say the same. No frame draws an unknown count, a third column or a number about
authorship, and no frame implies that a person wrote the rest (audited: audit/pass-26-coverage-notes.md). capacity-coverage grows from 1200 to 1260 px so the legend is not clipped. Executed by crew.py (exec in its namespace, after
fix_crew_group_headers.py, before build()). Idempotent: crew.py rebuilds the page from its sources, every replacement asserts the text it replaces and how often it
occurs, and a second run changes nothing. Alone: `python3 kit/fix_crew_coverage_wording.py`.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CW = {}


def _cw_sub(id_, kind, old, new):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            break
    else:
        raise AssertionError(('fix_crew_coverage_wording: no section', id_))
    _g, _i, _t, _d, _h = SECTIONS[_k]
    if kind == 'desc':
        assert _d.count(old) == 1, ('fix_crew_coverage_wording desc', id_, _d.count(old), old[:80])
        SECTIONS[_k] = (_g, _i, _t, _d.replace(old, new), _h)
    else:
        assert _h.count(old) == 1, ('fix_crew_coverage_wording html', id_, _h.count(old), old[:80])
        SECTIONS[_k] = (_g, _i, _t, _d, _h.replace(old, new))
    _CW.setdefault(id_, []).append(kind)


_PILL = ('<span class="cwpv" style="height:16px;margin-right:6px;vertical-align:middle" '
         'title="Planned: the app draws no authorship count today">Planned</span>')

# ---- capacity-coverage: two Planned rows in "How to read this", before the Shares row
_cw_sub('capacity-coverage', 'html', '<span>Shares</span>',
        '<span>Agent or unconfirmed</span><b>' + _PILL + 'Where authorship appears later: lines an agent wrote, and lines no one has confirmed as a person’s. '
        'Lines Crew cannot confirm count here. No count is drawn yet</b>'
        '<span>Person</span><b>' + _PILL + 'Lines of a commit the app made on a person’s action, or that a person later attests. '
        'A person’s own commits are not credited. No count is drawn yet</b>'
        '<span>Shares</span>')
# the two rows add 55 px to the legend; the frame is a fixed 1200 px and clipped the box, so it grows to 1260 px (the page's own scroll box is unchanged)
_cw_sub('capacity-coverage', 'html', '<div class="app uni has-side collapsed" style="height:1200px">',
        '<div class="app uni has-side collapsed" style="height:1260px">')
_AUTH = ('Planned: who wrote a line. The app draws no agent or person count by authorship today, and the wording above is what it draws. Where authorship appears later, '
         'the page shows a person count and Agent or unconfirmed (an agent’s lines, and any line Crew cannot confirm as a person’s); both are drawn as Planned in “How to read this”, '
         'with no numbers, and nothing here says a person wrote the lines that are not agent’s. ')
_cw_sub('capacity-coverage', 'desc', 'Neutral throughout: this is information, not a failure.', _AUTH + 'Neutral throughout: this is information, not a failure.')
# ---- capacity-coverage-area: the file rows would carry the same split later
_cw_sub('capacity-coverage-area', 'desc', 'Planned: the app draws this screen on sample data',
        'Planned: who wrote a line. The file rows draw no agent or person count by authorship; where it appears later it is Agent or unconfirmed and a person count, with no numbers drawn yet. '
        'Planned: the app draws this screen on sample data')

print('crew coverage wording: %s' % ', '.join('%s (%s)' % (k, '+'.join(v)) for k, v in sorted(_CW.items())))
