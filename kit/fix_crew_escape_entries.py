"""Crew escape entries: the lead's rulings after Eng 1's #891, applied to the escape log frames.
Executed by crew.py after fix_crew_entry_back.py, so it works on the sections those kits built. Idempotent: every replacement asserts the text it replaces and how often it occurs, a frame already
changed (or already added) is skipped, and a second run changes nothing. Alone: `python3 kit/fix_crew_escape_entries.py` (it then execs crew.py's namespace itself).

Rulings:
  1. The Settings > Crew "Escapes" row opens the live escape log (escape-log). The frame texts that said it opens the thresholds now say it opens the log.
  2. The escape settings (escape-settings, the thresholds) get an entry: a "Settings" link in the escape log header, in place on every log frame, wide, in a 640 px window and in a 320 px panel.
  3. The possible-escapes list (escape-possible) gets an entry: a two-tab strip under the log header, "All escapes" and "Possible N", where N is the count the log already reads (3,310 at the limit, 0 when
     nothing waits). The tab opens escape-possible, in place; new frames draw the list in a 640 px window and a 320 px panel, empty, and the tab's count states.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_EE = {'new': [], 'changed': []}
_ROW_NOTE = ' The Settings › Crew › Escapes row opens the escape log; the log’s Settings link opens the escape settings.'


def _ee_set(id_, fn):
    k = _en_idx(id_)
    g, i, t, d, h = SECTIONS[k]
    t2, d2, h2 = fn(t, d, h)
    if (t2, d2, h2) != (t, d, h):
        SECTIONS[k] = (g, i, t2, d2, h2)
        _EE['changed'].append(id_)


# ======================================================================= 1. the Escapes row opens the log
def _fix_settings_crew(t, d, h):
    old = ('Escapes opens Settings › Crew › Escapes (escape-settings), and shows this device’s thresholds, read only: the row has no value, like Review capacity, because the page reads its own thresholds, '
           'so the row draws none and has only its sentence and Open Escapes. ')
    if old not in d:
        return t, d, h
    new = ('Escapes opens the escape log (escape-log), read from GET /api/crew/escapes: the row has no value, like Review capacity, because the log reads its own escapes, so the row draws none and has only its '
           'sentence and Open Escapes. The escape settings (escape-settings, the thresholds, read only) open from the Settings link in the log’s header. ')
    return t, _en_sub(d, old, new), h


_ee_set('settings-crew', _fix_settings_crew)


def _fix_narrow_settings(t, d, h):
    old1 = ('The page it opens is escape-settings, already read from GET /api/crew/escapes/thresholds, read only: editing the constants is Planned there. ')
    old2 = 'The row has no value, as Review capacity has none: the page it opens reads its own thresholds. '
    if old1 not in d:
        return t, d, h
    d = _en_sub(d, old1, 'The page it opens is the escape log (escape-log), read from GET /api/crew/escapes; the log’s Settings link opens escape-settings (the thresholds, read only: editing them is Planned there). ')
    d = _en_sub(d, old2, 'The row has no value, as Review capacity has none: the log it opens reads its own escapes. ')
    return t, d, h


_ee_set('entry-crew-settings-narrow-window', _fix_narrow_settings)


def _fix_escape_settings(t, d, h):
    if 'Settings link' in d:
        return t, d, h
    t = _en_sub(t, 'Settings › Crew › Escapes: the constants, read-only', 'Escape settings: the constants, read-only (opened from the escape log’s Settings link)')
    d = d + (' Opened from the Settings link in the escape log’s header (escape-log and the log frames beside it); the Settings › Crew › Escapes row does not open it, it opens the log. '
             'Not built yet: the Settings link, which Engineering builds.')
    return t, d, h


_ee_set('escape-settings', _fix_escape_settings)

# ======================================================================= 2 and 3. the Settings link and the tabs in the log header
_SET_LINK_TXT = '<span style="text-decoration:underline;text-underline-offset:2px">Settings</span>'
_SET_LINK = _LINK % (_SET_LINK_TXT + _RIGHT)


def _etabs(active, cnt):
    """The two-tab strip: All escapes, Possible N. cnt is the text of the count ('' draws none)."""
    n = ('<span style="margin-left:6px;font-variant-numeric:tabular-nums">%s</span>' % cnt) if cnt else ''
    a = ' aria-selected="%s" class="%s"'
    return ('<div style="display:flex"><span class="cwseg" role="tablist" aria-label="Escape log views">'
            '<span role="tab"' + a % (('true', 'on') if active == 'all' else ('false', '')) + '>All escapes</span>'
            '<span role="tab"' + a % (('true', 'on') if active == 'possible' else ('false', '')) + '>Possible' + n + '</span></span></div>')


_MARK = 'Possible escapes: the log’s count'  # marks a frame already given its entries (the tab strip's aria-label is checked instead)


def _edit_wide(h, cnt, active):
    k = h.index('<div class="t10hd"><b>Escape log</b>')
    e = h.index('</div>', k) + 6
    hd = h[k:e]
    assert hd.count('<span class="t10sel">') == 1
    hd = hd.replace('<span class="t10sel">', _SET_LINK + '<span class="t10sel">')
    return h[:k] + hd + _etabs(active, cnt) + h[e:]


def _edit_window(h, cnt, active):
    row = '<div style="display:flex;gap:6px;flex-wrap:wrap'
    k = h.index('<div class="t10hd"><b>Escape log</b>')
    j = h.index(row, k)
    r = h.index('<div class="t10g t10two">', j)
    seg = h[j:r]
    assert seg.count('<span class="cwseg">') == 1 and seg.count('</div>') == 1, seg
    if 'align-items:center' not in seg:
        seg = seg.replace('flex-wrap:wrap">', 'flex-wrap:wrap;align-items:center">', 1)
    seg = seg.replace('<span class="cwseg">', _SET_LINK + '<span class="cwseg">', 1)
    return h[:j] + seg + _etabs(active, cnt) + h[r:]


def _edit_panel(h, cnt, active):
    k = h.index('<div class="t10hd"><b style="font-size:13px">Escape log</b>')
    e = h.index('</div>', k) + 6
    if h[e:].startswith('<div style="display:flex"><span class="t10r"'):
        f = h.index('</div>', e)
        row = h[e:f].replace('<div style="display:flex">', '<div style="display:flex;gap:14px">') + _SET_LINK + '</div>'
        return h[:e] + row + _etabs(active, cnt) + h[f + 6:]
    row = '<div style="display:flex;gap:14px">' + _SET_LINK + '</div>'
    return h[:e] + row + _etabs(active, cnt) + h[e:]


def _bump(h, extra):
    return _re.sub(r'(<div class="app uni has-side[^"]*" style="(?:width:640px;)?height:)(\d+)px', lambda m: m.group(1) + str(int(m.group(2)) + extra) + 'px', h, count=1)


_WIDE = {'escape-log': ('2', 'all'), 'escape-possible': ('2', 'possible'), 'escape-empty': ('0', 'all'), 'escape-low-sample': ('0', 'all'),
         'escape-error': ('–', 'all'), 'escape-limit': ('3,310', 'all'), 'entry-crew-coverage-link-log': ('2', 'all')}
_WIN = {'escape-narrow-window': ('2', 'all'), 'entry-crew-coverage-link-log-narrow-window': ('2', 'all')}
_PAN = {'escape-narrow-panel': ('2', 'all'), 'entry-crew-coverage-link-log-narrow-panel': ('2', 'all')}

_NOTE_ALL = (' The header has a Settings link beside the project, which opens the escape settings (escape-settings, the thresholds, read only; editing them is Planned there), and a two-tab strip under it: '
             '“All escapes” (this log) and “Possible N”, which opens the possible-escapes list (escape-possible) for the same project and window. N is the count the log already reads from GET /api/crew/escapes '
             '(the Possible tile): ')
_NOTE_CNT = {'2': '2 here.', '0': '0 here, and the tab stays: opening it shows that nothing waits (entry-crew-possible-empty).',
             '–': 'it reads a dash here, because the log can’t be read; the tab still opens the list, which reads its own route.',
             '3,310': '3,310 here, drawn in full.'}
_NOTE_TAIL = ' Not built yet, and what Engineering builds: the Settings link and the tab strip; the log, the list and the settings page are built or drawn already. The Settings › Crew › Escapes row opens this log.'


def _entry_frame(id_, cnt, active, editor, extra):
    def fn(t, d, h):
        if 'aria-label="Escape log views"' in h:
            return t, d, h
        h = _bump(editor(h, cnt, active), extra)
        d = d.rstrip() + _NOTE_ALL + _NOTE_CNT[cnt] + _NOTE_TAIL
        return t, d, h
    _ee_set(id_, fn)


for _id, (_c, _a) in _WIDE.items():
    _entry_frame(_id, _c, _a, _edit_wide, 40)
for _id, (_c, _a) in _WIN.items():
    _entry_frame(_id, _c, _a, _edit_window, 40)
_entry_frame('escape-narrow-panel', '2', 'all', _edit_panel, 80)
_entry_frame('entry-crew-coverage-link-log-narrow-panel', '2', 'all', _edit_panel, 50)

# ======================================================================= the list in narrow shapes, empty, and the tab's count states
_PS = _en_html('escape-possible')
_CARDS = []
for _m in _re.finditer(r'<div class="fbx"><div class="t14r"><b>(.*?)</b>(.*?)</div><p>(.*?)</p><div class="fkv"><span>Why this one</span><b>(.*?)</b>', _PS, _re.S):
    _CARDS.append(_m.groups())
assert len(_CARDS) == 2, len(_CARDS)


def _card(g, wrap):
    title, chips, merged, why = g
    fl = ';flex-wrap:wrap' if wrap else ''
    return ('<div class="t14card"><b>' + title + '</b><div class="t14r" style="' + fl.lstrip(';') + '">' + chips + '</div><small>' + merged + '</small><small>' + why + '</small>'
            '<div class="t14r" style="flex-wrap:wrap"><span class="btn">Confirm</span><span class="ghost">Dismiss</span><span class="ghost">Open the merge</span></div></div>')


_BN2 = _bn('<b>2 possible escapes.</b> Crew is not sure. They aren’t counted unless you confirm them.')
_POSS_NOTE = (' It is the possible-escapes list (escape-possible) in a narrower shape: the same two cards, each with why Crew found it and Confirm, Dismiss and Open the merge, which are the list’s acts (both final '
              'in v1, no undo). Built: the list, Confirm and Dismiss. Sample data: the project, merges, dates and counts are examples.')

_NW = _en_html('escape-narrow-window')
_NW_PRE = _NW[:_NW.index('<div class="t10hd">')]
_NW_PRE = _re.sub(r'style="width:640px;height:\d+px"', 'style="width:640px;height:760px"', _NW_PRE)
_NW_HEAD = ('<div class="t10hd"><b>Escape log</b><span class="rtag lo">Sample data</span></div><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">'
            '<span class="t10sel">' + _FOLDER + 'orbyn-engineering' + _DOWN + '</span>' + _SET_LINK + '<span class="cwseg"><span>30 days</span><span class="on">60 days</span><span>90 days</span></span></div>')
_en_add('entry-crew-possible-narrow-window', 'Possible escapes in a narrow window (640 px)',
        'Below 640 px the list sits under the same header (the Settings link, the project and the window) and the tab strip with “Possible 2” selected; each possible escape is a card.' + _POSS_NOTE,
        _NW_PRE + _NW_HEAD + _etabs('possible', '2') + _BN2 + _card(_CARDS[0], True) + _card(_CARDS[1], True) + '</div></div></main></div></div></div>')

_NPL = _en_html('escape-narrow-panel')
_NP_K = _NPL.index('<div class="t10hd"><b style="font-size:13px">Escape log</b>')
_NP_PRE = _NPL[:_NP_K]
_NP_PRE = _re.sub(r'(<div class="app uni has-side" style=")height:\d+px', lambda m: m.group(1) + 'height:900px', _NP_PRE, count=1)
_NP_HEAD = ('<div class="t10hd"><b style="font-size:13px">Escape log</b><span class="rtag lo">Sample data</span></div><div style="display:flex;gap:14px">' + _SET_LINK + '</div>')
_en_add('entry-crew-possible-narrow-panel', 'Possible escapes in a 320 px panel',
        'In the side panel the list sits under the log’s title, the Settings link and the tab strip with “Possible 2” selected; each possible escape is a card and its three acts wrap.' + _POSS_NOTE,
        _NP_PRE + _NP_HEAD + _etabs('possible', '2') + _BN2.replace('class="cwbn"', 'class="cwbn" style="margin:0"', 1) + _card(_CARDS[0], True) + _card(_CARDS[1], True) + '</div></aside></main></div></div></div>')

# empty list: the log of a project with nothing found, with the tab selected
_EM = _en_html('escape-empty')
_EM_OLD = _EM[_EM.index('<div class="cwstate"'):_EM.index('</span></div></div></div></main>') + len('</span></div>')]
_EM_NEW = ('<div class="cwstate" style="margin:48px auto 0"><b>Nothing waits for you</b><p>No escape is waiting for a decision in the last 60 days. A revert appears here at once as a possible escape; '
           'so can a later fix or a failed check Crew notices. Each stays here until you confirm or dismiss it.</p></div>')
_EM2 = _EM.replace(_etabs('all', '0'), _etabs('possible', '0'))
assert _EM2 != _EM
_EM2 = _en_sub(_EM2, _EM_OLD, _EM_NEW)
_en_add('entry-crew-possible-empty', 'Possible escapes: nothing waits',
        'When the count is 0 the tab stays and the list says so: nothing is waiting, and what would put a possible escape here (a revert, a later fix on a line the merge added, a failed check on this device). '
        'This is a state, not a failure: it is neutral and blocks nothing. The list is the existing escape-possible. Built: the list. Sample data: the project and the merges are examples.', _EM2)

# the tab's count states: one box per state, drawn as the tab strip is drawn
_TS_STATES = [('Possible escapes waiting', '2', 'The count the log reads: the Possible tile.'),
              ('Nothing waiting', '0', 'The tab stays, with 0. It opens a list that says nothing waits (entry-crew-possible-empty).'),
              ('Many waiting', '3,310', 'Drawn in full, with its thousands separator; at the 5,000-escape limit (escape-limit) it is the count the log reads.'),
              ('Reading the log', '…', 'While the log is read: an ellipsis, read out as a status. The tab already opens the list, which reads its own route.'),
              ('Can’t read the log', '–', 'A dash, never a made-up zero (as in escape-error). The tab still opens the list.')]


def _ts_box(label, cnt, note, wide):
    inner = _etabs('all', cnt)
    if cnt in ('…', '–'):
        inner = inner.replace('<span style="margin-left:6px', '<span role="%s" style="margin-left:6px' % ('status' if cnt == '…' else 'alert'), 1)
    return '<div class="fbx"><h6>' + label + '</h6>' + inner + '<p>' + note + '</p></div>'


_EE_FRAME = _en_html('escape-empty')
_TS_PRE = _EE_FRAME[:_EE_FRAME.index('<div class="t14pg">') + len('<div class="t14pg">')]
_TS_PRE = _re.sub(r'(<div class="app uni has-side collapsed" style=")height:\d+px', lambda m: m.group(1) + 'height:820px', _TS_PRE, count=1)
_en_add('entry-crew-escape-tab-states', 'Escape log: the Possible tab, by count',
        'The tab strip in the escape log header says how many possible escapes wait, from the same read as the log’s Possible tile. Five states: some waiting, none, many, the log being read, and the log not readable. '
        'The count is never added to the confirmed count and never guessed. Not built: the tab strip, which Engineering builds. Sample data: the counts are examples.',
        _TS_PRE + '<div class="t10hd"><b>Escape log: the Possible tab</b><span class="rtag lo">Sample data</span></div>' + ''.join(_ts_box(a, b, c, True) for a, b, c in _TS_STATES) + '</div></div></main></div></div></div>')

_TP_PRE = _NP_PRE
_en_add('entry-crew-escape-tab-states-narrow-panel', 'Escape log in a 320 px panel: the Possible tab, by count',
        'The same five states in the side panel, where the strip is as wide as the panel allows and the count stays on the tab. Not built: the tab strip, which Engineering builds. Sample data: the counts are examples.',
        _TP_PRE + '<div class="t10hd"><b style="font-size:13px">Escape log: the Possible tab</b><span class="rtag lo">Sample data</span></div>'
        + ''.join(_ts_box(a, b, c, False) for a, b, c in _TS_STATES) + '</div></aside></main></div></div></div>')

print('crew escape entries: new', len(_EE['new']), ':', ', '.join(_EE['new']), '; changed', len(_EE['changed']), ':', ', '.join(_EE['changed']))
