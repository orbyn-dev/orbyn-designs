"""Crew, follow-up to the escape entries (Eng 1's answers): the way back from the escape settings to the log, the way back from the log to the Review card in the 320 px panel and
the 640 px window, and the Escapes row button reads "Open".
Executed by crew.py after fix_crew_escape_entries.py. Idempotent: every replacement asserts the text it replaces and how often it occurs, a frame already changed is skipped, and a second
run changes nothing. Alone: `python3 kit/fix_crew_back_links.py`.
  1. escape-settings: "Back to escapes" above the page title, back to the escape log (escape-log) for the same project and window.
  2. Panel and window escape-log frames: "Back to Review" on its own line above the title, back to the Review card. Wide frames keep the breadcrumb and the active Review tab in the strip.
  3. The Escapes row button in Settings > Crew reads "Open" (settings-crew, settings-crew-worker-provider*, entry-crew-settings-narrow-window).
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BL = {'changed': []}


def _bl_set(id_, fn):
    k = _en_idx(id_)
    g, i, t, d, h = SECTIONS[k]
    t2, d2, h2 = fn(t, d, h)
    if (t2, d2, h2) != (t, d, h):
        SECTIONS[k] = (g, i, t2, d2, h2)
        _BL['changed'].append(id_)


# ----------------------------------------------------------------------- 3. the Escapes row button
_OPEN_ESC = '>Open Escapes</span>'
for _id in ('settings-crew', 'settings-crew-worker-provider', 'settings-crew-worker-provider-any', 'settings-crew-worker-provider-narrow', 'settings-crew-worker-provider-saving',
            'settings-crew-worker-provider-error', 'settings-crew-worker-provider-error-narrow', 'entry-crew-settings-narrow-window'):
    def _f3(t, d, h, _id=_id):
        if _OPEN_ESC not in h:
            return t, d, h
        h = _en_sub(h, _OPEN_ESC, '>Open</span>')
        if _id == 'settings-crew':
            d = _en_sub(d, 'has only its sentence and Open Escapes.', 'has only its sentence and Open, the same button as the Review capacity row.')
        return t, d, h
    _bl_set(_id, _f3)

# ----------------------------------------------------------------------- 1. back from the escape settings to the log
_SET_H3 = '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Escapes<span class="cwpv">Preview</span></h3>'


def _f1(t, d, h):
    if 'Back to escapes' in h:
        return t, d, h
    h = _en_sub(h, _SET_H3, '<div style="display:flex">' + _back_link('Back to escapes') + '</div>' + _SET_H3)
    h = _bump(h, 30)
    d = d.rstrip() + (' Back: “Back to escapes” sits above the page title, on its own line, in the words the coverage map uses. It returns to the escape log (escape-log) for the same project and window, '
                      'and changes nothing. The app has no back control on this page today, so Engineering builds it, as it does for the coverage map.')
    return t, d, h


_bl_set('escape-settings', _f1)

# ----------------------------------------------------------------------- 2. back from the log to the Review card (panel and 640 px window)
_BACK_REV = _back_link('Back to Review')
_PAN = ('escape-narrow-panel', 'entry-crew-coverage-link-log-narrow-panel', 'entry-crew-possible-narrow-panel')
_WIN = ('escape-narrow-window', 'entry-crew-coverage-link-log-narrow-window', 'entry-crew-possible-narrow-window')
_NOTE_PAN = (' Back: “Back to Review” sits above the title, on its own line, and returns to the Review card (entry-crew-review-escapes-narrow-panel) with the project and window as they were; it changes nothing. '
             'Review is Planned in the beta, which opens the log from Settings › Crew › Escapes, so until the Review tab exists Back returns to the page the person came from. The app has no back control here today, so Engineering builds it.')
_NOTE_WIN = (' Back: “Back to Review” sits above the title, on its own line, and returns to the Review view (entry-crew-review-escapes-narrow-window) with the project and window as they were; it changes nothing. '
             'Review is Planned in the beta, which opens the log from Settings › Crew › Escapes, so until the Review tab exists Back returns to the page the person came from. The app has no back control here today, so Engineering builds it.')


def _mk(old, note):
    def _f(t, d, h):
        if 'Back to Review' in h:
            return t, d, h
        h = _en_sub(h, old, '<div style="display:flex">' + _BACK_REV + '</div>' + old)
        h = _bump(h, 30)
        return t, d.rstrip() + note, h
    return _f


for _id in _PAN:
    _bl_set(_id, _mk('<div class="t10hd"><b style="font-size:13px">', _NOTE_PAN))
for _id in _WIN:
    _bl_set(_id, _mk('<div class="t10hd"><b>Escape log</b>' if _id != 'entry-crew-possible-narrow-window' else '<div class="t10hd"><b>', _NOTE_WIN))

_OLD_Q = 'how a person gets back from it to this card is not drawn (an open question for the designer)'


def _fr(t, d, h):
    if _OLD_Q in d:
        d = _en_sub(d, _OLD_Q, 'its “Back to Review” returns to this card (the log frames in the panel draw it)')
    return t, d, h


_bl_set('entry-crew-review-escapes-narrow-panel', _fr)
_bl_set('entry-crew-review-escapes-narrow-window',
        lambda t, d, h: (t, d if 'Back to Review' in d else d.rstrip() + ' Opening the log shows “Back to Review” above its title (escape-narrow-window), which returns to this view.', h))

print('crew back links: changed', len(_BL['changed']), ':', ', '.join(_BL['changed']))
