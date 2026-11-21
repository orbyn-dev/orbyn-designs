"""Crew entry points, follow-up: the way back from the coverage map, the Review tab drawn as Planned, and no value on the Escapes row (Engineering's answers, read from the code).
Executed by crew.py after fix_crew_entry_points.py, so it works on the sections that kit built. Idempotent: every replacement asserts the text it replaces and how often it occurs,
a frame already changed (or already added) is skipped, and a second run changes nothing. Alone: `python3 kit/fix_crew_entry_back.py` (it then execs crew.py's namespace itself).

Answers from the code (Eng 1):
  1. The app has no back control on the coverage page: draw "Back to Review capacity" when the map is opened from the capacity sheet and "Back to escapes" when it is opened from the escape log
     header. New frames beside the existing coverage frames (the existing ids stay as they are): entry-crew-coverage-back-capacity and -log, each wide, in a 640 px window and in a 320 px panel.
  2. The Escapes row in Settings > Crew has no value ("Defaults" is gone). The two frames that drew a value being read or failing (entry-crew-settings-escapes-reading and -error) have nothing left
     to show, so they are retired.
  3. The beta has no Review tab: it is drawn as Planned, with the Escapes section reached through it. The beta enters the escape log from Settings > Crew > Escapes only; the frames say so.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_EB = {'new': [], 'changed': [], 'retired': []}
_LEFT = '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>'
_BETA = 'In the beta the escape log is entered from Settings › Crew › Escapes only.'


def _eb_set(id_, fn):
    k = _en_idx(id_)
    g, i, t, d, h = SECTIONS[k]
    t2, d2, h2 = fn(t, d, h)
    if (t2, d2, h2) != (t, d, h):
        SECTIONS[k] = (g, i, t2, d2, h2)
        _EB['changed'].append(id_)


# ======================================================================= 2. no value on the Escapes row
for _id in ('entry-crew-settings-escapes-reading', 'entry-crew-settings-escapes-error'):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == _id:
            del SECTIONS[_k]
            _EB['retired'].append(_id)
            break

_DEF_WIDE = '<span class="sv ro">Defaults</span>'
_DEF_NAR = '<span class="sv ro" style="justify-self:start">Defaults</span>'
_OLD_ROW_DESC = ('which reads this device’s thresholds and shows their defaults: the row shows “Defaults” and Open Escapes; reading and can’t read are entry-crew-settings-escapes-reading and -error. ')
_NEW_ROW_DESC = ('and shows this device’s thresholds, read only: the row has no value, like Review capacity, because the page reads its own thresholds, so the row draws none and has only its sentence and Open Escapes. '
                 + _BETA + ' ')
_OLD_COMMON = ('The row reads the same route for its value: “Defaults” while no person’s values are stored '
               '(none can be stored yet, so no other value is drawn). ')
_NEW_COMMON = 'The row has no value, as Review capacity has none: the page it opens reads its own thresholds. ' + _BETA + ' '
_WP = ('settings-crew-worker-provider', 'settings-crew-worker-provider-any', 'settings-crew-worker-provider-narrow', 'settings-crew-worker-provider-saving',
       'settings-crew-worker-provider-error', 'settings-crew-worker-provider-error-narrow')


def _no_default(t, d, h):
    if _DEF_WIDE in h:
        h = _en_sub(h, _DEF_WIDE, '')
    elif _DEF_NAR in h:
        h = _en_sub(h, _DEF_NAR, '')
    else:
        raise AssertionError(('no Defaults chip', t))
    return t, d, h


for _id in ('settings-crew',) + _WP + ('entry-crew-settings-narrow-window',):
    def _fn(t, d, h, _id=_id):
        if 'Defaults</span>' not in h:
            return t, d, h
        t, d, h = _no_default(t, d, h)
        if _id == 'settings-crew':
            d = _en_sub(d, _OLD_ROW_DESC, _NEW_ROW_DESC)
        elif _id == 'entry-crew-settings-narrow-window':
            d = _en_sub(d, _OLD_COMMON, _NEW_COMMON)
        return t, d, h
    _eb_set(_id, _fn)

# ======================================================================= 3. the Review tab is Planned in the beta
_TAB = 'class="on">Review</span>'
_TAB_PILL = ('class="on">Review<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
             'title="Planned: the beta has no Review tab. The beta enters the escape log from Settings › Crew › Escapes only">Planned</span></span>')
_PLANNED_TAB = ' The Review tab carries a Planned pill: the beta has no Review tab, and this Escapes section is reached through it once Engineering builds it. ' + _BETA
_PLANNED_NOTE = (' In the 320 px strip there is no room for a pill on the tab, so the row under it carries the Planned pill: the beta has no Review tab, and this Escapes section is reached through it once Engineering builds it. ' + _BETA)
_NP_NOTE = ('<div style="padding:0 10px 6px;display:flex;align-items:center;gap:6px;flex:none;font-size:11.5px;line-height:1.35;color:var(--t2)">'
            '<span class="cwpv" style="height:16px;margin-left:0;flex:none" title="Planned: the beta has no Review tab; this view is drawn here and is reached another way">Planned</span>'
            '<span>Review is not a tab in the beta. The escape log opens from Settings › Crew › Escapes.</span></div>')
_REVIEW_IDS = ('entry-crew-review-escapes', 'entry-crew-review-escapes-clear', 'entry-crew-review-escapes-empty', 'entry-crew-review-escapes-loading',
               'entry-crew-review-escapes-error', 'entry-crew-review-escapes-narrow-window', 'entry-crew-review-escapes-narrow-panel')
_LOG_IDS = ('entry-crew-coverage-link-log', 'entry-crew-coverage-link-log-narrow-window', 'entry-crew-coverage-link-log-narrow-panel')


def _planned_tab(t, d, h, _id=''):
    if 'no Review tab' in h:
        return t, d, h
    if 'class="cwpseg"' not in h:
        h = _en_sub(h, _TAB, _TAB_PILL)   # the 320 px strip has no room for the pill: its note row carries it
    if 'class="cwpseg"' in h:
        j = h.index('class="cwpseg"')
        end = '</span></span></div>'
        e = h.index(end, j) + len(end)
        assert h[e:e + 4] == '<div', (t, h[e:e + 30])
        h = h[:e] + _NP_NOTE + h[e:]
        if _id == 'entry-crew-coverage-link-log-narrow-panel':
            h = _re.sub(r'(<div class="app uni has-side" style="height:)(\d+)px', lambda m: m.group(1) + str(int(m.group(2)) + 40) + 'px', h, count=1)
    d = d.rstrip() + (_PLANNED_NOTE if 'class="cwpseg"' in h else _PLANNED_TAB)
    return t, d, h


for _id in _REVIEW_IDS + _LOG_IDS:
    _eb_set(_id, lambda t, d, h, _id=_id: _planned_tab(t, d, h, _id))


def _lead(t, d, h):
    return t, _en_sub(d, 'The Review tab is the way into the escape log.',
                      'Once the Review tab exists (Planned: the beta has none) it is the way into the escape log; today the beta enters the log from Settings › Crew › Escapes only.') if 'The Review tab is the way into' in d else d, h


_eb_set('entry-crew-review-escapes', _lead)


def _narrow_claim(t, d, h):
    old = 'which is the one way into the log, the possible list and the escape page: nothing opens them in the app today.'
    if old in d:
        d = _en_sub(d, old, 'which is the way into the log, the possible list and the escape page once the tab exists; today the beta opens the log from Settings › Crew › Escapes only.')
    return t, d, h


for _id in _REVIEW_IDS:
    _eb_set(_id, _narrow_claim)

# ======================================================================= 1. the way back from the coverage map
_BACK = ('<span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="%s">' + _LEFT
         + '<span style="text-decoration:underline;text-underline-offset:2px">%s</span></span>')


def _back_link(text):
    return _BACK % (text, text)


_BACK_FACTS = ('Back is one control, at the top of the page, on the left. The app has no back control on the coverage page today (read from the code), so Engineering builds it; the map itself is the existing capacity-coverage frame '
               'and reads GET /api/crew/capacity/coverage (built). The other capacity-coverage-* frames (loading, gaps, empty, low, error, picker, not begun) are drawn without it because they do not say where the person came from; '
               'each carries this control in the same place when it was reached this way. Back changes nothing and sends nothing; it returns to the page the person left, with its project and window as they were. '
               'The Review tab in the strip is Planned (the beta has none). Sample data: the project, areas and counts are examples. ')


def _back_frame(src_id, new_id, text, dest, title, intro, kind):
    if any(s[1] == new_id for s in SECTIONS):
        return
    h = _en_html(src_id)
    link = _back_link(text)
    if kind == 'wide':
        old = '<div class="flcr"><span style="color:var(--t3)">Dashboard</span><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg><b>'
        new = '<div class="flcr" style="gap:16px">' + link + '<b>'
        h = _en_sub(h, old, new)
    elif kind == 'window':
        old = '<div class="t10hd"><b>Review coverage<span class="cwpv"'
        h = _en_sub(h, old, '<div style="display:flex">' + link + '</div>' + old)
    else:
        old = '<div class="t10hd"><b style="font-size:13px">Review coverage<span class="cwpv"'
        h = _en_sub(h, old, '<div style="display:flex">' + link + '</div>' + old)
    if kind != 'wide':
        assert 'no Review tab' in h
    en_add = _en_add
    en_add(new_id, title, intro + ' ' + _BACK_FACTS + 'Opened from ' + dest + '.', h)
    _EB['new'].append(new_id)
    _EN['new'].remove(new_id)


_FROM_CAP = 'the Coverage link on the Review capacity sheet (entry-crew-coverage-link-capacity)'
_FROM_LOG = 'the Coverage link in the escape log header (entry-crew-coverage-link-log)'
_back_frame('capacity-coverage', 'entry-crew-coverage-back-capacity', 'Back to Review capacity', _FROM_CAP,
            'Review coverage, opened from Review capacity: Back to Review capacity',
            'Opened from the Coverage link on the Review capacity sheet, the map shows “Back to Review capacity” where the breadcrumb was, and Back returns to that sheet.', 'wide')
_back_frame('capacity-coverage-narrow-window', 'entry-crew-coverage-back-capacity-narrow-window', 'Back to Review capacity', _FROM_CAP,
            'Review coverage in a narrow window (640 px), opened from Review capacity: Back to Review capacity',
            'In a 640 px window the control sits above the page title, on its own line, in the same words.', 'window')
_back_frame('capacity-coverage-narrow-panel', 'entry-crew-coverage-back-capacity-narrow-panel', 'Back to Review capacity', _FROM_CAP,
            'Review coverage in a 320 px panel, opened from Review capacity: Back to Review capacity',
            'In the side panel the control sits above the page title, on its own line, in the same words.', 'panel')
_back_frame('capacity-coverage', 'entry-crew-coverage-back-log', 'Back to escapes', _FROM_LOG,
            'Review coverage, opened from the escape log: Back to escapes',
            'Opened from the Coverage link in the escape log header, the map shows “Back to escapes” where the breadcrumb was, and Back returns to the escape log (escape-log) for the same project and window.', 'wide')
_back_frame('capacity-coverage-narrow-window', 'entry-crew-coverage-back-log-narrow-window', 'Back to escapes', _FROM_LOG,
            'Review coverage in a narrow window (640 px), opened from the escape log: Back to escapes',
            'In a 640 px window the control sits above the page title, on its own line, in the same words.', 'window')
_back_frame('capacity-coverage-narrow-panel', 'entry-crew-coverage-back-log-narrow-panel', 'Back to escapes', _FROM_LOG,
            'Review coverage in a 320 px panel, opened from the escape log: Back to escapes',
            'In the side panel the control sits above the page title, on its own line, in the same words.', 'panel')

# the link frames now point at their back frame
_OLD_BACK_SENT = 'Where it was reached from decides its back: from this link its way back is the page the person came from. '
for _id, _b in (('entry-crew-coverage-link-capacity', 'entry-crew-coverage-back-capacity'),
                ('entry-crew-coverage-link-capacity-narrow', 'entry-crew-coverage-back-capacity-narrow-window')):
    def _fc(t, d, h, _b=_b):
        if _OLD_BACK_SENT in d:
            d = _en_sub(d, _OLD_BACK_SENT, 'The map opens in place with “Back to Review capacity” (' + _b + '); the app has no back control today, so Engineering builds it. ')
        return t, d, h
    _eb_set(_id, _fc)
for _id, _b in (('entry-crew-coverage-link-log', 'entry-crew-coverage-back-log'),
                ('entry-crew-coverage-link-log-narrow-window', 'entry-crew-coverage-back-log-narrow-window'),
                ('entry-crew-coverage-link-log-narrow-panel', 'entry-crew-coverage-back-log-narrow-panel')):
    def _fl(t, d, h, _b=_b):
        old = '(capacity-coverage, not redrawn)'
        if old in d:
            d = _en_sub(d, old, '(capacity-coverage, not redrawn; with “Back to escapes” it is ' + _b + ')')
        return t, d, h
    _eb_set(_id, _fl)

print('crew entry back: new', len(_EB['new']), ':', ', '.join(_EB['new']), '; changed', len(_EB['changed']), ':', ', '.join(_EB['changed']), '; retired', ', '.join(_EB['retired']))
